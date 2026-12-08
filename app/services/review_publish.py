"""ReviewPublishService (V2 Phase 2B.3).

Extracts review/publish's persistence orchestration out of the HTTP route
handler (`app/main.py`'s `review_publish()`) into its own workflow
service, per this phase's explicit instruction: "Do not leave a large
multi-object transaction embedded directly in the route handler."

This service knows nothing about HTTP requests, redirects, or Jinja
templates -- it receives already-parsed, already-form-validated input
(`PublishRequest`) and returns a plain `PublishResult` the route
translates into a response. It receives its repository/unit-of-work
dependencies through `app.composition` (`get_repositories()`/
`get_unit_of_work()`), never instantiating a concrete JSON repository
itself.

## Why the Draft-lifecycle callables are injected, not imported

Drafts have no repository (Phase 2B.1 explicitly scoped only 9 object
types; Drafts live in `inbox/`, not `data/`) -- `get_draft()`/
`move_draft_attachments()`/`delete_draft()` stay defined in `app/main.py`
as documented filesystem exceptions. This module cannot import them
directly: `app/main.py` imports this module, so the reverse import would
be circular. The route passes its own current function references in
at call time instead -- this also means `unittest.mock`/`monkeypatch`
patches applied to `app.main.delete_draft` before a request are honored,
since the route looks the name up fresh from the module namespace on
every call rather than binding it once at import time.

## The attachment/rollback interaction this phase's audit found

`move_draft_attachments()` physically moves files out of `inbox/` before
the structured-data transaction begins (evidence attachments must be
known before the Evidence record can be schema-validated and created).
If a later step in the same publish attempt fails and the transaction
rolls back, those files must move back to `inbox/` too -- otherwise a
retry's own `move_draft_attachments()` call finds nothing to move (its
source directory is already empty) and silently produces an Evidence
record with no attachments, even though the original draft had some.
`restore_draft_attachments` (injected the same way) reverses the move on
rollback so a retry behaves exactly as if the failed attempt never
happened.
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
from datetime import date
from hashlib import sha256
from pathlib import Path
import re
from typing import Any, Callable

from app.repositories.base import DuplicateRecord
from app.services.entity_identity import berry_scopes_disjoint, canonical_entity_id, living_entities, match_named_entity, recorded_berry_ids
from app.services.company_identity import canonical_ids, explicit_mapping
from app.services.company_identity_context import configured_redirects
from app.services.evidence_claim_review import prepare_candidate_proposition
from app.services.review_events import EventAppendResult, append_review_event, remove_created_event
from app.services.source_completeness import source_completeness

PUBLICATION_IDENTITY_FIELDS = (
    "title",
    "source_url",
    "source_id",
    "published_date",
    "source_type",
    "evidence_role",
    "discovered_item_id",
)


def _norm(value: Any) -> str:
    if value is None:
        return ""
    return " ".join(str(value).strip().split())


def normalize_article_for_trust(article: Any) -> dict[str, Any] | None:
    if not isinstance(article, dict):
        return None
    normalized = deepcopy(article)
    paragraphs = []
    for offset, row in enumerate(normalized.get("paragraphs") or []):
        if not isinstance(row, dict):
            continue
        text = str(row.get("text") or "").strip()
        if not text:
            continue
        index = row.get("index")
        if not isinstance(index, int):
            index = offset
        paragraphs.append({"index": index, "text": text})
    if paragraphs:
        normalized["paragraphs"] = paragraphs
    elif "paragraphs" in normalized:
        del normalized["paragraphs"]
    return normalized


def trusted_publication_conflicts(existing: dict[str, Any], proposed: dict[str, Any]) -> list[str]:
    """Return human-readable identity conflicts between a trusted record and a draft.

    Summary, why_it_matters, tags, and berry/entity suggestions are not identity.
    A later human review of the same publication must not overwrite trusted data.
    """

    conflicts: list[str] = []
    existing_status = existing.get("status")
    existing_review = existing.get("review_state", existing_status)
    if existing_status != "published" or existing_review not in {None, "published"}:
        conflicts.append(
            f"existing record is {existing_status}/{existing_review}, not a trusted published publication"
        )
    for field_name in PUBLICATION_IDENTITY_FIELDS:
        left = _norm(existing.get(field_name))
        right = _norm(proposed.get(field_name))
        if left and right and left != right:
            conflicts.append(f"{field_name}: trusted={left!r} draft={right!r}")
    return conflicts


@dataclass
class PublishRequest:
    """Already-parsed, already-form-validated input for one publish
    attempt. Everything here is a plain value -- no Request, no Form, no
    template concerns."""

    draft: dict[str, Any]
    draft_id: str
    title: str
    source_type: str
    source_name: str
    source_url: str
    published_date: str | None
    captured_date: str
    summary: str
    why_it_matters: str
    tags: list[str]
    selected_berries: list[str]
    all_entity_names_by_type: dict[str, list[str]]
    facts_input: list[dict[str, str]]
    relationships_input: list[dict[str, Any]]
    priority: dict[str, dict[str, str]]
    strategic_question_text: list[str]
    reviewer: str
    existing_entity_ids: list[str] = field(default_factory=list)
    catalog_variety_scope: tuple[str, str] | None = None


@dataclass
class PublishResult:
    """Created and already-published are success outcomes. Conflict and
    schema errors are controlled failures. Never both success and errors."""

    evidence_id: str | None = None
    schema_errors: list[str] = field(default_factory=list)
    outcome: str = "created"
    conflicts: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return self.outcome in {"created", "already_published"} and not self.schema_errors and not self.conflicts


class ReviewPublishService:
    def __init__(
        self,
        repositories: Any,
        unit_of_work_factory: Callable[[], Any],
        get_validator: Callable[[str], Any],
        unique_entity_id: Callable[[str, str, set[str]], str],
        append_unique: Callable[[list[str], str], list[str]],
        move_draft_attachments: Callable[[str, str, list[dict[str, str]]], list[dict[str, str]]],
        restore_draft_attachments: Callable[[str, str, list[dict[str, str]]], None],
        delete_draft: Callable[[str], None],
        review_events_inbox: Path | None = None,
        identity_redirects=None,
    ) -> None:
        self._repos = repositories
        self._unit_of_work_factory = unit_of_work_factory
        self._get_validator = get_validator
        self._unique_entity_id = unique_entity_id
        self._append_unique = append_unique
        self._move_draft_attachments = move_draft_attachments
        self._restore_draft_attachments = restore_draft_attachments
        self._delete_draft = delete_draft
        self._review_events_inbox = review_events_inbox
        self._identity_redirects = identity_redirects

    def publish(self, request: PublishRequest) -> PublishResult:
        if request.catalog_variety_scope is not None:
            name, berry = request.catalog_variety_scope
            if (not name.strip() or not recorded_berry_ids({"berry_id": berry})
                    or not request.draft.get("catalog_handoff") or request.selected_berries != [berry]
                    or request.all_entity_names_by_type.get("variety") != [name]):
                return PublishResult(schema_errors=["Keep catalog source review scoped to its checked variety name and berry."])
        # --- entity match-or-create -----------------------------------
        entities_idx = {e["id"]: e for e in self._repos.entities.list() if e.get("id")}
        decisions = configured_redirects(self._identity_redirects)
        redirects = explicit_mapping(entities_idx, decisions)
        existing_ids = set(entities_idx) | set(redirects)
        entity_ids: list[str] = []
        new_entity_ids: set[str] = set()
        name_to_id: dict[str, str] = {}
        entities_by_id: dict[str, dict[str, Any]] = deepcopy(entities_idx)
        matching_by_id = deepcopy(entities_idx)

        missing_existing_ids = [value for value in request.existing_entity_ids
                                if canonical_entity_id(value, entities=entities_idx, redirects=redirects) not in entities_idx]
        if missing_existing_ids:
            return PublishResult(schema_errors=[
                "Linked entity IDs no longer resolve: " + ", ".join(sorted(missing_existing_ids))
            ])
        entity_ids.extend(canonical_ids(request.existing_entity_ids, entities=entities_idx, redirects=redirects))
        # Retired labels remain valid search terms for their explicit survivor.
        # The alias union is a matching projection, never an edit to the source.
        for old_id, old in entities_idx.items():
            survivor_id = canonical_entity_id(old_id, entities=entities_idx, redirects=redirects)
            if survivor_id != old_id and survivor_id in matching_by_id:
                survivor = matching_by_id[survivor_id]
                survivor["aliases"] = list(dict.fromkeys([*(survivor.get("aliases") or []),
                    *[label for label in [old.get("name"), *(old.get("aliases") or [])] if label and label != survivor.get("name")]]))
        # Seed IDs need not have entity files. Their reviewed decision aliases
        # are still identity labels, so publishing them must reuse the survivor.
        for decision in decisions if isinstance(decisions, list) else []:
            survivor_id = canonical_entity_id(str(decision.get("surviving_id") or ""), entities=entities_idx, redirects=redirects)
            survivor = matching_by_id.get(survivor_id)
            labels = decision.get("aliases") or []
            if survivor is not None and isinstance(labels, list):
                survivor["aliases"] = list(dict.fromkeys([*(survivor.get("aliases") or []),
                    *[label.strip() for label in labels if isinstance(label, str) and label.strip() and label != survivor.get("name")]]))

        for entity_type, names in request.all_entity_names_by_type.items():
            for name in names:
                scoped = entity_type == "variety" and request.catalog_variety_scope is not None
                matched, ambiguous = match_named_entity(name, entity_type, living_entities(list(matching_by_id.values()), redirects=redirects),
                    berry_id=request.catalog_variety_scope[1] if scoped else "")
                if ambiguous:
                    return PublishResult(schema_errors=[
                        f"Ambiguous {entity_type} name {name!r} matches "
                        + ", ".join(ambiguous)
                        + "; resolve the canonical identity before publishing."
                    ])
                if matched:
                    if scoped:
                        return PublishResult(schema_errors=["This variety name is already recorded for this berry or has an unknown berry. Reopen identity review before adding a catalog record."])
                    if (entity_type == "variety" and len(request.selected_berries) == 1
                            and berry_scopes_disjoint({"berry_id": request.selected_berries[0]}, matched)):
                        return PublishResult(schema_errors=["The matching variety belongs to another berry. Use variety identity review to add a separate record."])
                    name_to_id[name] = matched["id"]
                    entity_ids.append(matched["id"])
                    continue
                entity_id = self._unique_entity_id(entity_type, name, existing_ids)
                existing_ids.add(entity_id)
                new_entity = {
                    "id": entity_id,
                    "record_type": "entity",
                    "entity_type": entity_type,
                    "name": name,
                    "aliases": [],
                    "status": "unverified",
                    "description": "",
                    "roles": [],
                    "berry_ids": list(request.selected_berries),
                    "evidence_ids": [],
                    "fact_ids": [],
                    "relationship_ids": [],
                    "attributes": {},
                }
                entities_by_id[entity_id] = new_entity
                matching_by_id[entity_id] = new_entity
                new_entity_ids.add(entity_id)
                name_to_id[name] = entity_id
                entity_ids.append(entity_id)

        entity_ids = list(dict.fromkeys(entity_ids))
        evidence_id = request.draft_id

        # --- Facts ------------------------------------------------------
        fact_ids: list[str] = []
        facts_to_save: list[dict[str, Any]] = []
        for i, fact_input in enumerate(request.facts_input, start=1):
            fact_id = f"fact-{evidence_id[3:]}-{i}"
            facts_to_save.append(
                {
                    "id": fact_id,
                    "record_type": "fact",
                    "statement": fact_input["statement"],
                    "classification": fact_input["classification"],
                    "confidence": fact_input["confidence"],
                    "status": "active",
                    "reviewer": request.reviewer,
                    "created_at": date.today().isoformat(),
                    "evidence_ids": [evidence_id],
                    "entity_ids": list(entity_ids),
                }
            )
            fact_ids.append(fact_id)

        # --- Relationships ------------------------------------------------
        relationship_ids: list[str] = []
        relationships_to_save: list[dict[str, Any]] = []
        for i, rel_input in enumerate(request.relationships_input, start=1):
            rel_id = f"rel-{evidence_id[3:]}-{i}"
            relationships_to_save.append(
                {
                    "id": rel_id,
                    "record_type": "relationship",
                    "subject_id": name_to_id[rel_input["subject"]],
                    "predicate": rel_input["predicate"],
                    "object_id": name_to_id[rel_input["object"]],
                    "status": "active",
                    "evidence_ids": [evidence_id],
                    "effective_date": rel_input["effective_date"],
                    "notes": "",
                }
            )
            relationship_ids.append(rel_id)

        # --- Strategic Questions ------------------------------------------
        strategic_questions = self._repos.strategic_questions.list()
        sq_ids: list[str] = []
        for text in request.strategic_question_text:
            needle = text.strip().lower()
            for sq in strategic_questions:
                if sq.get("id", "").lower() == needle or sq.get("title", "").lower() == needle:
                    sq_ids.append(sq["id"])
                    break

        # --- Evidence -------------------------------------------------
        entity_ids = list(dict.fromkeys(entity_ids))
        evidence_record = {
            "id": evidence_id,
            "record_type": "evidence",
            "status": "published",
            "source_type": request.source_type,
            "title": request.title,
            "source_name": request.source_name,
            "source_url": request.source_url,
            "published_date": request.published_date,
            "captured_date": request.captured_date,
            "summary": request.summary,
            "why_it_matters": request.why_it_matters,
            "submitted_by": request.draft.get("submitted_by", ""),
            "berry_ids": list(request.selected_berries),
            "geography_ids": [eid for eid in entity_ids if entities_by_id[eid]["entity_type"] == "geography"],
            "entity_ids": entity_ids,
            "fact_ids": fact_ids,
            "relationship_ids": relationship_ids,
            "strategic_question_ids": sq_ids,
            "tags": request.tags,
            "attachments": [],
            "priority": request.priority,
            "review_state": "published",
            "reviewed_by": request.reviewer,
            "reviewed_at": date.today().isoformat(),
        }

        # Trusted Evidence Semantics Repair V1: an ordinary Publication
        # (evidence_role="publication_artifact") that publishes with no
        # analyst-supplied facts_input is an APPROVED SOURCE, not yet
        # TRUSTED EVIDENCE -- see evidence_claim_review.evidence_trust_tier().
        # The candidate claim proposition must be computed from the DRAFT
        # here, before it is deleted below: structured registry fields
        # (cpvo_filing/patent_filing) are deliberately not carried onto the
        # published record (see the preserved-fields list a few lines
        # down), so this is the only point where they are still available.
        if request.draft.get("evidence_role") == "publication_artifact" and not fact_ids:
            candidate_statement, candidate_origin = prepare_candidate_proposition(request.draft)
            evidence_record["pending_claim"] = {
                "candidate_statement": candidate_statement,
                "origin": candidate_origin,
            }

        # Intake drafts may carry optional, schema-supported publication
        # metadata that the general review form does not edit. Preserve it
        # through the same human-review transaction instead of dropping it.
        # This is format-neutral: legacy text drafts simply omit these keys.
        for field_name in (
            "source_id",
            "media_format",
            "transcript",
            "evidence_role",
            "parent_evidence_id",
            "artifact_locator",
            "extraction_provenance",
            "transcript_provenance",
            "transcript_excerpt",
            "discovered_item_id",
            "discovery_provenance",
            "publisher_description",
            "article",
            "relevance_tier",
            "does_not_prove",
            "source_artifact",
            "social_observation",
            "workspace_capture",
            "verification_state",
            "information_confidence",
            "confidence",
            "source_authority",
        ):
            if field_name not in request.draft:
                continue
            value = deepcopy(request.draft[field_name])
            if field_name == "article":
                value = normalize_article_for_trust(value)
                if value is None:
                    continue
            evidence_record[field_name] = value

        if request.draft.get("submitted_by") == "berry-landscape-intake" and request.source_url == request.draft.get("source_url"):
            for field_name in ("event_date", "event_type", "landscape_event_key"):
                if request.draft.get(field_name):
                    evidence_record[field_name] = request.draft[field_name]
            provenance = request.draft.get("discovery_provenance") or {}
            for field_name in ("announcement_date", "effective_date", "prior_event_key"):
                if provenance.get(field_name):
                    evidence_record[field_name] = provenance[field_name]
            evidence_record["evidence_links"] = [deepcopy(link) for link in request.draft.get("evidence_links", [])
                                                 if link.get("status") == "proposed" and link.get("target_evidence_id")
                                                 and self._repos.evidence.get(link["target_evidence_id"]) is not None]

        # Publishing a visibly warned thin candidate is an explicit analyst
        # acceptance of source incompleteness, not a new trust state. Rich
        # source artifacts remain carried verbatim through this transaction.
        completeness_probe = {**request.draft, **evidence_record}
        derived_completeness = source_completeness(completeness_probe)
        if derived_completeness["class"] in {"THIN_DESCRIPTION", "NO_CONTENT"}:
            derived_completeness["operator_accepted_thin"] = True
        evidence_record["source_completeness"] = derived_completeness

        existing_trusted = self._repos.evidence.get(evidence_id)
        shared_store = bool(getattr(self._repos.evidence, "information_store_enabled", False))
        updating_source = bool(shared_store and existing_trusted is not None
                               and existing_trusted.get("status") != "published")
        if updating_source:
            # Review edits the existing item. Check the originally loaded source,
            # since the analyst may intentionally edit its title or summary.
            baseline = {**existing_trusted, "status": "published", "review_state": "published"}
            original = {**request.draft, "status": "published", "review_state": "published"}
            conflicts = trusted_publication_conflicts(baseline, original)
            if conflicts:
                return PublishResult(evidence_id=evidence_id, outcome="conflict", conflicts=conflicts)
        elif existing_trusted is not None:
            conflicts = trusted_publication_conflicts(existing_trusted, evidence_record)
            if conflicts:
                return PublishResult(
                    evidence_id=evidence_id,
                    outcome="conflict",
                    conflicts=conflicts,
                    schema_errors=[],
                )
            if not shared_store:
                self._delete_draft(request.draft_id)
            return PublishResult(evidence_id=evidence_id, outcome="already_published")

        if shared_store:
            previous = existing_trusted or request.draft
            evidence_record = {**previous, **evidence_record,
                               "publication_scope": previous.get("publication_scope", "private"),
                               "information": {**(previous.get("information") or {}), "review_status": "reviewed"}}
            evidence_record["review_history"] = [*(previous.get("review_history") or []), {
                "action": "source_review", "reviewer": request.reviewer,
                "reviewed_at": evidence_record.get("reviewed_at"),
            }]
            for record in [*facts_to_save, *relationships_to_save]:
                record["publication_scope"] = evidence_record["publication_scope"]
            for entity_id in new_entity_ids:
                entities_by_id[entity_id]["publication_scope"] = evidence_record["publication_scope"]

        if request.draft.get("evidence_role") == "atomic_evidence":
            original_statement = request.draft.get("summary") or request.draft.get("title") or ""
            evidence_record["review_outcome"] = {
                "decision": "approved",
                "edited_before_approval": (
                    request.title != request.draft.get("title")
                    or request.summary != request.draft.get("summary")
                ),
                "original_normalized_statement": original_statement,
            }

        schema_errors = [e.message for e in self._get_validator("evidence.schema.json").iter_errors(evidence_record)]
        if schema_errors:
            return PublishResult(schema_errors=schema_errors)

        # All validation passed: link entities to this evidence/facts/
        # relationships, then persist everything together so a failed
        # publish leaves no orphans.
        moved_attachments = self._move_draft_attachments(
            request.draft_id, evidence_id, request.draft.get("attachments", [])
        )
        evidence_record["attachments"] = moved_attachments
        new_entity_ids_frozen = frozenset(new_entity_ids)
        uow = self._unit_of_work_factory()
        review_event: EventAppendResult | None = None
        try:
            with uow:
                for entity_id in set(entity_ids):
                    entity = entities_by_id[entity_id]
                    entity["evidence_ids"] = self._append_unique(entity.get("evidence_ids", []), evidence_id)
                    entity["fact_ids"] = list(dict.fromkeys([*entity.get("fact_ids", []), *fact_ids]))
                    related_rel_ids = [
                        r["id"]
                        for r in relationships_to_save
                        if r["subject_id"] == entity_id or r["object_id"] == entity_id
                    ]
                    entity["relationship_ids"] = list(
                        dict.fromkeys([*entity.get("relationship_ids", []), *related_rel_ids])
                    )
                    if entity_id in new_entity_ids_frozen:
                        uow.entities.create(entity)
                    else:
                        uow.entities.update(entity_id, entity)
                for fact in facts_to_save:
                    uow.facts.create(fact)
                for relationship in relationships_to_save:
                    uow.relationships.create(relationship)
                if updating_source:
                    uow.evidence.update(evidence_id, evidence_record)
                else:
                    uow.evidence.create(evidence_record)
                if self._review_events_inbox is not None:
                    source = self._repos.sources.get(request.draft.get("source_id")) if request.draft.get("source_id") else None
                    review_event = append_review_event(
                        self._review_events_inbox,
                        workflow="atomic_evidence_review" if request.draft.get("evidence_role") == "atomic_evidence" else "publication_review",
                        object_id=request.draft_id,
                        object_type="atomic_evidence_draft" if request.draft.get("evidence_role") == "atomic_evidence" else "publication_draft",
                        action="publish", prior_state=str(request.draft.get("review_state") or request.draft.get("status") or "pending"),
                        new_state="published", actor=request.reviewer, subject=request.draft, source=source,
                    )
                # Draft removal is the final publish operation. Keeping it
                # inside the unit of work means an unlink failure
                # compensates every structured write and leaves the draft
                # safely retryable instead of stranded beside a committed
                # Evidence record with the same deterministic id.
                if not shared_store:
                    self._delete_draft(request.draft_id)
        except DuplicateRecord:
            if review_event:
                remove_created_event(review_event)
            if moved_attachments:
                self._restore_draft_attachments(request.draft_id, evidence_id, moved_attachments)
            raced = self._repos.evidence.get(evidence_id)
            if raced is None:
                raise
            conflicts = trusted_publication_conflicts(raced, evidence_record)
            if conflicts:
                return PublishResult(
                    evidence_id=evidence_id,
                    outcome="conflict",
                    conflicts=conflicts,
                )
            if not shared_store:
                self._delete_draft(request.draft_id)
            return PublishResult(evidence_id=evidence_id, outcome="already_published")
        except Exception:
            # The structured-data transaction rolled back (or never
            # committed) -- undo the one side effect the unit of work
            # cannot see or compensate itself: the attachment files moved
            # out of inbox/ before the transaction began. Without this, a
            # retry's own move_draft_attachments() call would find its
            # source directory already empty and silently publish with no
            # attachments.
            if moved_attachments:
                self._restore_draft_attachments(request.draft_id, evidence_id, moved_attachments)
            if review_event:
                remove_created_event(review_event)
            raise

        return PublishResult(evidence_id=evidence_id, outcome="created")

    def approve_claim(self, request: "ApproveClaimRequest") -> "ApproveClaimResult":
        """Trusted Evidence Semantics Repair V1 -- the second, distinct
        trust decision: which explicit factual claim from an already-
        approved source Publication should enter trusted Evidence.
        Reuses the Fact schema unchanged (adds three optional, additive
        fields -- `origin`, `proposed_statement`, `edited_before_approval`
        -- the schema has no `additionalProperties: false`, so this is
        not a migration) and the same review_events audit trail, under a
        new `workflow="evidence_claim_review"` value rather than a
        second Evidence model. Never touches the source Publication's own
        record beyond appending to `fact_ids`; never mutates unrelated
        legacy Evidence."""
        evidence = self._repos.evidence.get(request.evidence_id)
        if evidence is None:
            return ApproveClaimResult(schema_errors=["Source Evidence record not found."])
        if evidence.get("status") != "published":
            return ApproveClaimResult(schema_errors=["Source Evidence record is not an approved, published source."])

        # A source can mention many cultivars. A separately reviewed atomic
        # proposition may use an explicit, existing subset/context rather than
        # inheriting every source-level entity onto that one Fact.
        entity_ids = list(evidence.get("entity_ids") or [])
        if request.entity_ids is not None:
            entity_ids = list(dict.fromkeys(request.entity_ids))
            missing = [entity_id for entity_id in entity_ids if self._repos.entities.get(entity_id) is None]
            if missing:
                return ApproveClaimResult(schema_errors=["Claim entity ids do not resolve: " + ", ".join(missing)])

        existing_fact_ids = list(evidence.get("fact_ids") or [])
        for existing_fact_id in existing_fact_ids:
            existing_fact = self._repos.facts.get(existing_fact_id)
            if (
                existing_fact is not None
                and _norm(existing_fact.get("statement")) == _norm(request.statement)
                and existing_fact.get("origin") == request.origin
            ):
                if request.entity_ids is not None and set(existing_fact.get("entity_ids") or []) != set(entity_ids):
                    return ApproveClaimResult(schema_errors=["Existing claim has different entity scope; review its identity before retrying."])
                return ApproveClaimResult(fact_id=existing_fact_id)
        # Unified sources can retain IDs containing dots, underscores or other
        # safe characters that the Fact schema does not allow. Keep established
        # ev-* Fact IDs and use an exact source-identity digest for other IDs.
        source_key = (request.evidence_id[3:]
                      if re.fullmatch(r"ev-[a-z0-9-]+", request.evidence_id)
                      else "source-" + sha256(request.evidence_id.encode("utf-8")).hexdigest()[:32])
        fact_id = f"fact-{source_key}-{len(existing_fact_ids) + 1}"
        edited = _norm(request.statement) != _norm(request.proposed_statement)
        fact_record = {
            "id": fact_id,
            "record_type": "fact",
            "statement": request.statement,
            "classification": request.classification,
            "confidence": request.confidence,
            "status": "active",
            "reviewer": request.reviewer,
            "created_at": date.today().isoformat(),
            "evidence_ids": [request.evidence_id],
            "entity_ids": entity_ids,
            # Additive, schema-permissive provenance fields -- the same
            # kind of disclosure atomic_evidence's review_outcome already
            # makes for transcript-derived content, now available for
            # Publication-derived claims too.
            "origin": request.origin,
            "proposed_statement": request.proposed_statement,
            "edited_before_approval": edited,
            "reviewed_at": date.today().isoformat(),
        }
        if str(request.origin or "").startswith("cultivar_measurement:"):
            # A private research claim may cite an already public source.
            # Its human review is independent of authorization to publish it.
            fact_record["publication_scope"] = "private"
        elif bool(getattr(self._repos.evidence, "information_store_enabled", False)):
            fact_record["publication_scope"] = evidence.get("publication_scope", "private")
        schema_errors = [e.message for e in self._get_validator("fact.schema.json").iter_errors(fact_record)]
        if schema_errors:
            return ApproveClaimResult(schema_errors=schema_errors)

        updated_evidence = deepcopy(evidence)
        updated_evidence["fact_ids"] = self._append_unique(existing_fact_ids, fact_id)
        updated_evidence.pop("pending_claim", None)

        uow = self._unit_of_work_factory()
        review_event: EventAppendResult | None = None
        try:
            with uow:
                uow.facts.create(fact_record)
                uow.evidence.update(request.evidence_id, updated_evidence)
                for entity_id in entity_ids:
                    entity = self._repos.entities.get(entity_id)
                    if entity is None:
                        continue
                    updated_entity = deepcopy(entity)
                    updated_entity["fact_ids"] = self._append_unique(list(entity.get("fact_ids") or []), fact_id)
                    uow.entities.update(entity_id, updated_entity)
                if self._review_events_inbox is not None:
                    review_event = append_review_event(
                        self._review_events_inbox,
                        workflow="evidence_claim_review",
                        object_id=fact_id,
                        object_type="fact",
                        action="approve_claim",
                        prior_state="proposed",
                        new_state="approved",
                        actor=request.reviewer,
                        subject={
                            "evidence_id": request.evidence_id,
                            "statement": request.statement,
                            "proposed_statement": request.proposed_statement,
                            "edited_before_approval": edited,
                            "origin": request.origin,
                        },
                        source=None,
                    )
        except Exception:
            if review_event:
                remove_created_event(review_event)
            raise
        return ApproveClaimResult(fact_id=fact_id)

    def reject_claim(self, *, evidence_id: str, reviewer: str, reason: str) -> None:
        """Records that a proposed claim was reviewed and declined without
        creating a Fact or touching the source Publication's trust state
        at all -- the source stays an approved, published source; it
        simply has no approved claim yet."""
        if self._review_events_inbox is not None:
            append_review_event(
                self._review_events_inbox,
                workflow="evidence_claim_review",
                object_id=evidence_id,
                object_type="evidence",
                action="reject_claim",
                prior_state="proposed",
                new_state="no_approved_claim",
                actor=reviewer,
                subject={"evidence_id": evidence_id, "reason": reason},
                source=None,
            )


@dataclass
class ApproveClaimRequest:
    evidence_id: str
    statement: str
    proposed_statement: str
    classification: str
    confidence: str
    reviewer: str
    origin: str
    entity_ids: list[str] | None = None


@dataclass
class ApproveClaimResult:
    fact_id: str | None = None
    schema_errors: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return bool(self.fact_id) and not self.schema_errors
