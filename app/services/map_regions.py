"""Shared private profile-region annotations over canonical geographic edges.

This is analyst working state, never a second published relationship/trust store.
An annotation cannot approve a relationship. Automated collection never writes it.
"""
import json
from copy import deepcopy
from datetime import UTC, date, datetime
from pathlib import Path
from uuid import uuid4

from app.services.analyst_state_io import atomic_json, serialized_write
from app.services.geography_hierarchy import resolve_geography_scope
from app.services.feed_first_reader import is_public_http_url
from app.services.company_identity import explicit_mapping
from app.services.company_identity_context import configured_redirects
from app.services.entity_identity import canonical_entity_id
from app.services.company_source_scope import links as company_source_links


def public_source_url(value):
    value = str(value or "")
    try:
        from urllib.parse import urlsplit
        parts = urlsplit(value)
        return value if not parts.username and not parts.password and is_public_http_url(value) else ""
    except ValueError:
        return ""

FILENAME = "profile_region_annotations.json"
ACTIVITIES = {
    "company": ("Operations (unspecified)", "Growing", "Breeding / research", "Packing / processing", "Sales / distribution", "Headquarters"),
    "variety": ("Growing (unspecified)", "Commercial growing", "Trial", "Announced planting", "Historical growing"),
}


def load(inbox_dir):
    path = Path(inbox_dir) / FILENAME
    if not path.exists():
        return {"version": 1, "entries": {}, "history": []}
    # Fail visibly rather than overwrite a damaged history with an empty store.
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict) or value.get("version") != 1 or not isinstance(value.get("entries"), dict) or not isinstance(value.get("history"), list):
        raise ValueError("Region history cannot be read; restore the saved file before editing")
    return value


def organization_resolver(entities=None, redirects=None):
    """Project explicit company identities only; leave geographic scope alone."""
    entities = entities or {}
    mapping = explicit_mapping(entities, configured_redirects(redirects))
    def resolve(value):
        resolved = canonical_entity_id(value, entities=entities, redirects=mapping)
        return resolved if entities.get(resolved, {}).get("entity_type") == "company" else value
    return resolve


def supporting_sources(entity_id, records, relationships, facts=(), *, entities=None, redirects=None):
    """Metadata only. A linked source is a reading aid, never a location edge."""
    resolve = organization_resolver(entities, redirects)
    entity_id = resolve(entity_id)
    support = {key for rel in relationships if resolve(rel.get("subject_id")) == entity_id
               for key in rel.get("evidence_ids", [])}
    support.update(key for fact in facts if fact.get("status") == "active" and entity_id in map(resolve, fact.get("entity_ids") or [])
                   for key in fact.get("evidence_ids", []))
    mapping = explicit_mapping(entities, configured_redirects(redirects))
    def linked_source(row):
        # Fact/relationship lineage also supplies a recorded association. Add
        # it only to this matching projection, so the shared exclusion rule
        # can still block a correction against either identity spelling.
        scoped = {**row, "entity_ids": [*(row.get("entity_ids") or []), entity_id]} if row.get("id") in support else row
        linked, _ = company_source_links(scoped, [], entities=entities or {}, redirects=mapping)
        return entity_id in linked
    fields = ("id", "title", "status", "summary", "published_date", "source_name", "source_url", "entity_ids", "company_ids", "geography_ids")
    return sorted([{key: row[key] for key in fields if key in row} for row in records if linked_source(row)],
                  key=lambda row: (row.get("published_date") or "", row.get("id") or ""), reverse=True)


def prepare_from_source(entity_id, *, source_id="", fact_id="", entities, records, relationships, facts=(), redirects=None):
    """Prepare a new unsaved annotation, preserving the source's literal summary.

    Place mentions are offered as choices only: company offices, sale markets,
    patent territories and co-mentions cannot establish growing/operating scope.
    Neither publication date nor an active Fact becomes a location effective date.
    """
    resolve = organization_resolver(entities, redirects)
    entity_id = resolve(entity_id)
    statements = {f["id"]: f for f in facts if f.get("status") == "active" and entity_id in map(resolve, f.get("entity_ids") or [])}
    fact = statements.get(fact_id) if fact_id else None
    if fact_id and not fact:
        raise ValueError("Choose a reviewed statement linked to this profile")
    sources = {r["id"]: r for r in supporting_sources(entity_id, records, relationships, facts, entities=entities, redirects=redirects)}
    if fact and not source_id:
        source_id = next((key for key in fact.get("evidence_ids", []) if key in sources), "")
    source = sources.get(source_id) if source_id else None
    if source_id and (not source or fact and source_id not in fact.get("evidence_ids", [])):
        raise ValueError("Choose a source linked to this profile and statement")
    if not source and not fact:
        raise ValueError("Choose a linked article or reviewed statement")
    source = source or {}
    mentioned = set(source.get("geography_ids") or []) | set(source.get("entity_ids") or [])
    if fact:
        mentioned.update(fact.get("entity_ids") or [])
        mentioned.update(fact.get("geography_ids") or [])
    places = sorted([entities[key] for key in mentioned if entities.get(key, {}).get("entity_type") == "geography"],
                    key=lambda row: row["name"].casefold())
    published = source.get("published_date") or ""
    # Keep dates exact; do not guess a date from a headline, capture or timestamp.
    try:
        source_date = published if date.fromisoformat(published).isoformat() == published else ""
    except (ValueError, TypeError):
        source_date = ""
    return {"source": source, "statement": fact or {}, "places": places,
            "draft": {"source_id": source_id, "fact_id": fact_id, "source_date": source_date,
                      "source_url": public_source_url(source.get("source_url")), "status": "proposed",
                      "activity": "", "geography_id": "", "observed_on": "", "locality": "", "notes": ""}}


def catalog(entities, relationships, records, private=None, *, redirects=None):
    resolve = organization_resolver(entities, redirects)
    records = {r["id"]: r for r in records if r.get("id")}
    rows = {}
    for rel in relationships:
        actor, place = entities.get(resolve(rel.get("subject_id")), {}), entities.get(rel.get("object_id"), {})
        kind = actor.get("entity_type")
        if kind not in ACTIVITIES or place.get("entity_type") != "geography":
            continue
        predicate = rel.get("predicate")
        if predicate not in ({"operates_in"} if kind == "company" else {"grows", "trials"}):
            continue
        key = rel.get("id")
        if not key or rel.get("status") not in {"active", "historical", "disputed"}:
            continue
        support = [records[eid] for eid in rel.get("evidence_ids", []) if eid in records]
        rows[key] = {"id": key, "entity_id": actor["id"], "geography_id": place["id"],
                     "identity_source_entity_id": rel.get("subject_id"),
                     "activity": "Operations (unspecified)" if kind == "company" else "Trial" if predicate == "trials" else "Growing (unspecified)",
                     "status": rel["status"], "observed_on": rel.get("effective_date") or "", "source_date": "",
                     "source_id": support[0]["id"] if support else "", "source_url": public_source_url(support[0].get("source_url")) if support else "",
                     "evidence_ids": rel.get("evidence_ids", []), "locality": "", "notes": rel.get("notes") or "",
                     "basis": "Existing relationship", "revision": 0,
                     "scope_note": "Relationship scope needs review" if "substituted predicate" in (rel.get("notes") or "").lower() else ""}
    for key, row in (private or {}).get("entries", {}).items():
        if row.get("removed"):
            rows.pop(key, None)
        else:
            rows[key] = {**row, "entity_id": resolve(row.get("entity_id")), "identity_source_entity_id": row.get("identity_source_entity_id") or row.get("entity_id"), "basis": "User annotation · not reviewed"}
    result = []
    for row in rows.values():
        actor, place = entities.get(row.get("entity_id"), {}), entities.get(row.get("geography_id"), {})
        if actor.get("entity_type") not in ACTIVITIES or place.get("entity_type") != "geography":
            continue
        result.append({**row, "name": actor["name"], "kind": actor["entity_type"], "country": place["name"],
                       "berry_ids": actor.get("berry_ids") or [], "profile_url": f"/entities/{actor['entity_type']}/{actor['id']}",
                       "source_url": public_source_url(row.get("source_url"))})
    return result


def scoped(rows, query, relationships, state, *, kind, company="", list_id="", tier="", favorites="", status="", activity="", entity_id="", as_of="", entities=None, redirects=None):
    from app.services.company_identity import project_state
    from app.services.company_directory import matches_marks
    mapping = explicit_mapping(entities, configured_redirects(redirects))
    resolve = lambda value: canonical_entity_id(str(value or ""), entities=entities, redirects=mapping)
    state = project_state(state, entities=entities, redirects=mapping)
    company = resolve(company) if company else ""
    if entity_id and kind == "company":
        entity_id = resolve(entity_id)
    scope = set()
    for key in query.geography_ids:
        scope.update(resolve_geography_scope(key, relationships=relationships).all_ids)
    from app.services.personal_digest import company_lists
    groups = company_lists(state)
    group = next((row for row in groups if row["id"] == list_id), None)
    if list_id and group is None:
        raise ValueError("Company list is unavailable")
    result = []
    for row in rows:
        if row["kind"] != kind or (scope and row["geography_id"] not in scope) or (query.country_codes and not scope):
            continue
        if entity_id and row["entity_id"] != entity_id:
            continue
        if as_of and row.get("observed_on") and row["observed_on"] > as_of:
            continue
        if query.commodities() and not set(query.commodities()).intersection(row["berry_ids"]):
            continue
        if status and row["status"] != status or activity and row["activity"] != activity:
            continue
        # Company scope on varieties uses actual stored roles, never photo associations.
        actors = {resolve(row["entity_id"])} if kind == "company" else {
            resolve(rel["subject_id"]) for rel in relationships if rel.get("object_id") == row["entity_id"]
            and rel.get("predicate") in {"owns", "develops", "licenses", "grows", "trials", "markets", "distributes"}
            and rel.get("status") == "active"}
        if company and company not in actors:
            continue
        if not matches_marks(actors, state, favorites=favorites, tier=tier, list_id=list_id):
            continue
        result.append(row)
    return sorted(result, key=lambda row: (row["name"].casefold(), row["country"].casefold(), row["id"]))


@serialized_write
def edit(inbox_dir, *, payload, entities, relationships, records, facts=(), reviewer="", redirects=None):
    resolve = organization_resolver(entities, redirects)
    payload = {**payload, "entity_id": resolve(payload.get("entity_id"))}
    state = load(inbox_dir)
    rows = {row["id"]: row for row in catalog(entities, relationships, records, state, redirects=redirects)}
    key = str(payload.get("id") or "")
    research_origin = None
    if payload.get("research_job") or payload.get("research_proposal"):
        if key or payload.get("action") == "remove":
            raise ValueError("A source suggestion prepares a new entry; it cannot replace an existing edit")
        from app.services.region_source_research import get_proposal
        job, proposal, prepared = get_proposal(inbox_dir, str(payload.get("entity_id") or ""), str(payload.get("research_job") or ""),
                                               str(payload.get("research_proposal") or ""), entities=entities, records=records,
                                               relationships=relationships, facts=facts, redirects=redirects)
        suggestion_key = "region-suggestion-" + proposal["id"]
        if suggestion_key in state["entries"]:
            existing = state["entries"][suggestion_key]
            if existing.get("removed"):
                raise ValueError("This suggestion was already used and removed. Inspect its history or add a new manual entry")
            return existing  # response-loss replay cannot overwrite later edits
        research_origin = {"job_id": job["id"], "proposal_id": proposal["id"], "proposal": deepcopy(proposal),
                           "source_url": job["source"]["url"], "captured_at": job["updated_at"], "model": job.get("model") or ""}
        # The analyst may correct place/activity/date/notes, but cannot attach the
        # proposal's provenance to an unrelated source or reviewed statement.
        payload = {**payload, "source_id": prepared["draft"]["source_id"], "fact_id": prepared["draft"]["fact_id"],
                   "source_url": prepared["draft"]["source_url"], "source_date": prepared["draft"]["source_date"]}
    old = rows.get(key)
    if key and old is None:
        raise ValueError("Region no longer exists; reload before editing")
    if old and str(old["revision"]) != str(payload.get("revision", "")):
        raise ValueError("This region changed in another view; reload before saving")
    action = str(payload.get("action") or "save")
    if action not in {"save", "remove"} or action == "remove" and not old:
        raise ValueError("Choose a valid region action")
    key = key or (suggestion_key if research_origin else "region-" + uuid4().hex)
    if action == "remove":
        row = {**old, "removed": True}
    else:
        entity_id, geo_id = str(payload.get("entity_id") or ""), str(payload.get("geography_id") or "")
        actor = entities.get(entity_id, {})
        if actor.get("entity_type") not in ACTIVITIES or entities.get(geo_id, {}).get("entity_type") != "geography":
            raise ValueError("Choose a known company or variety and geography")
        if old and old["entity_id"] != entity_id:
            raise ValueError("An existing region cannot be moved to another profile")
        activity = str(payload.get("activity") or "")
        status = str(payload.get("status") or "proposed")
        if activity not in ACTIVITIES[actor["entity_type"]] or status not in {"proposed", "active", "historical", "disputed"}:
            raise ValueError("Choose a supported activity and location status")
        dates = {}
        for field in ("observed_on", "source_date"):
            value = str(payload.get(field) or "")
            if value:
                if date.fromisoformat(value).isoformat() != value:
                    raise ValueError("Use dates in YYYY-MM-DD format")
            dates[field] = value
        source_id = str(payload.get("source_id") or "")
        fact_id = str(payload.get("fact_id") or "")
        fact = next((f for f in facts if f.get("id") == fact_id and f.get("status") == "active" and entity_id in map(resolve, f.get("entity_ids") or [])), None) if fact_id else None
        if fact_id and not fact:
            raise ValueError("Choose a reviewed statement linked to this profile")
        if fact and not source_id:
            source_id = next((key for key in fact.get("evidence_ids", []) if any(r.get("id") == key for r in records)), "")
        linked = next((r for r in records if r.get("id") == source_id), None) if source_id else None
        if fact:
            if source_id and source_id not in fact.get("evidence_ids", []):
                raise ValueError("Supporting source must belong to the selected statement")
        allowed_sources = {source["id"] for source in supporting_sources(entity_id, records, relationships, facts, entities=entities, redirects=redirects)}
        if source_id and source_id not in allowed_sources:
            raise ValueError("Choose a source linked to this profile")
        source_url = str(payload.get("source_url") or "").strip()
        if source_url and public_source_url(source_url) != source_url:
            raise ValueError("Use a complete public http or https source link")
        if linked and not source_url:
            source_url = public_source_url(linked.get("source_url"))
        notes = str(payload.get("notes") or "").strip()
        if len(notes) > 4000:
            raise ValueError("Keep location notes within 4,000 characters; nothing has been saved")
        row = {"id": key, "entity_id": entity_id, "geography_id": geo_id, "activity": activity, "status": status,
               "source_id": source_id, "fact_id": fact_id, "source_url": source_url, "evidence_ids": [source_id] if source_id else [],
               "locality": str(payload.get("locality") or "").strip()[:120], "notes": notes, **dates}
        if research_origin or (old or {}).get("research_origin"):
            row["research_origin"] = research_origin or deepcopy(old["research_origin"])
        if (old or {}).get("identity_source_entity_id"):
            row["identity_source_entity_id"] = old["identity_source_entity_id"]
    row["revision"] = (old or {}).get("revision", 0) + 1
    row["updated_at"] = datetime.now(UTC).isoformat(timespec="seconds")
    state["history"].append({"action": action, "before": deepcopy(state["entries"].get(key) or old), "after": row.copy(), "reviewer": reviewer, "at": row["updated_at"]})
    state["entries"][key] = row
    atomic_json(Path(inbox_dir) / FILENAME, state)
    return row
