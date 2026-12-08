"""Company Compare V1 and Company Variety Portfolio Intelligence V1 --
presentation only, derived from existing trusted objects. No score, no
ranking: shows real Company<->Variety relationship roles, rights/IP,
commercial and geographic footprint, and Signal/Assessment presence,
reusing the exact same helpers Variety Compare V1 already proved
(variety_footprint, present_variety_intelligence, the ROLE_BUCKETS
role-distinction discipline, and the shared source_type humanization)
rather than re-deriving any of that logic."""

from __future__ import annotations

from copy import deepcopy
from typing import Any

from app.services.intelligence_feed import present_feed_item
from app.services.entity_identity import canonical_entity_id
from app.services.variety_workspace import (
    ROLE_BUCKETS,
    ROLE_LABEL,
    SOURCE_TYPE_LABEL,
    _is_observation,
    _is_rights_record,
    _party,
    _rights_kind,
    present_variety_intelligence,
    variety_footprint,
)

COMPARE_MAX_COMPANIES = 5
RECENT_INTELLIGENCE_LIMIT = 5
PORTFOLIO_RECENT_MOVES_LIMIT = 10


def _humanize_source_type(source_type: str) -> str:
    if not source_type:
        return "Unspecified source"
    return SOURCE_TYPE_LABEL.get(source_type, source_type.replace("_", " ").title())


def _company_portfolio_roles(
    company_id: str, *, relationships: list[dict[str, Any]], entities: dict[str, dict[str, Any]]
) -> dict[str, list[dict[str, Any]]]:
    """Which varieties this Company holds each real role toward, never
    collapsed to a generic "has variety". Mirrors variety_footprint()'s own
    role-bucket discipline, read from the Company's own outgoing edges."""
    roles: dict[str, list[dict[str, Any]]] = {bucket: [] for bucket, _pred, _label in ROLE_BUCKETS}
    predicate_to_bucket = {pred: bucket for bucket, pred, _label in ROLE_BUCKETS}
    parties: dict[tuple[str, str], dict[str, Any]] = {}
    for rel in relationships:
        if rel.get("subject_id") != company_id:
            continue
        bucket = predicate_to_bucket.get(rel.get("predicate"))
        if not bucket:
            continue
        variety = entities.get(str(rel.get("object_id") or ""))
        if not variety or variety.get("entity_type") != "variety":
            continue
        identity = (bucket, variety["id"])
        party = parties.get(identity)
        if party is None:
            party = _party(variety)
            if not party:
                continue
            party["berry_ids"] = [str(value) for value in (variety.get("berry_ids") or []) if value]
            party["role_relationships"] = []
            parties[identity] = party
            roles[bucket].append(party)
        # A deduplicated role does not discard another recorded basis, status,
        # territory note or citation. No role is inferred from brands/partners.
        basis = {field: deepcopy(rel[field]) for field in (
            "id", "subject_id", "predicate", "object_id", "status", "notes",
            "confidence", "evidence_ids", "effective_date", "territory",
        ) if field in rel}
        if basis not in party["role_relationships"]:
            party["role_relationships"].append(basis)
    return roles


def _portfolio_variety_ids(roles: dict[str, list[dict[str, Any]]]) -> list[str]:
    seen: set[str] = set()
    ordered: list[str] = []
    for parties in roles.values():
        for party in parties:
            vid = party.get("id")
            if vid and vid not in seen:
                seen.add(vid)
                ordered.append(vid)
    return ordered


def present_company_compare(
    company_ids: list[str],
    *,
    entities: dict[str, dict[str, Any]],
    relationships: list[dict[str, Any]],
    published_evidence: list[dict[str, Any]],
    facts: list[dict[str, Any]],
    evidence_by_id: dict[str, dict[str, Any]],
    signals: list[dict[str, Any]],
    assessments: list[dict[str, Any]],
    berry_labels: dict[str, str],
    redirects: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Company Compare V1 -- a side-by-side, trusted-intelligence-only
    comparison workspace for up to COMPARE_MAX_COMPANIES companies. Callers
    pass already-loaded base lists (the same ones every other entity route
    already fetches once); this function performs no new corpus scan of
    its own. No synthetic score, no winner: the analyst interprets the
    evidence."""
    entity_list = list(entities.values())
    seen: set[str] = set()
    deduped_ids: list[str] = []
    for cid in company_ids:
        resolved = canonical_entity_id(cid, entities=entities, redirects=redirects)
        if resolved and resolved not in seen:
            seen.add(resolved)
            deduped_ids.append(resolved)
    selected_ids = deduped_ids[:COMPARE_MAX_COMPANIES]
    overflow_ids = deduped_ids[COMPARE_MAX_COMPANIES:]

    cards: list[dict[str, Any]] = []
    invalid_ids: list[str] = []

    for cid in selected_ids:
        company = entities.get(cid)
        if not company or company.get("entity_type") != "company":
            invalid_ids.append(cid)
            continue

        roles = _company_portfolio_roles(cid, relationships=relationships, entities=entities)
        portfolio_variety_ids = _portfolio_variety_ids(roles)
        portfolio_varieties = [entities[vid] for vid in portfolio_variety_ids if vid in entities]

        # Berry portfolio: reuse the exact same field the Company profile
        # page already renders as chips (entity.berry_ids) -- not
        # re-derived here, so Compare never diverges from what the
        # single-company profile itself already shows for that company.
        berry_ids = [str(b) for b in (company.get("berry_ids") or []) if b]

        rights_published: list[dict[str, Any]] = []
        rights_seen: set[str] = set()
        countries: set[str] = set()
        retailers: set[str] = set()
        commercial_obs_count = 0
        product_group_counts: dict[str, int] = {}
        product_group_labels: dict[str, str] = {}
        intelligence_evidence_ids: set[str] = set()

        for variety in portfolio_varieties:
            vid = variety["id"]
            footprint = variety_footprint(
                vid,
                entities=entity_list,
                relationships=relationships,
                published_evidence=published_evidence,
                signals=signals,
            )
            for row in footprint.get("rights_filings", {}).get("published") or []:
                if row.get("id") and row["id"] not in rights_seen:
                    rights_seen.add(row["id"])
                    enriched = dict(row)
                    enriched["kind"] = _rights_kind(row)
                    enriched["variety_name"] = variety.get("name")
                    enriched["variety_href"] = f"/entities/variety/{vid}"
                    enriched["href"] = f"/evidence/{row['id']}"
                    rights_published.append(enriched)
            countries.update(footprint.get("countries_observed") or [])
            retailers.update(footprint.get("retailers_observed") or [])
            commercial_obs_count += len(footprint.get("commercial_observations") or [])

            variety_facts = [f for f in facts if vid in (f.get("entity_ids") or [])]
            vi = present_variety_intelligence(
                variety, entities=entities, facts=variety_facts, evidence_by_id=evidence_by_id
            )
            for group in vi["groups"]:
                product_group_counts[group["key"]] = product_group_counts.get(group["key"], 0) + len(group["rows"])
                product_group_labels[group["key"]] = group["label"]
                for row in group["rows"]:
                    if row.get("evidence_id"):
                        intelligence_evidence_ids.add(row["evidence_id"])

        company_linked_evidence = [r for r in published_evidence if cid in (r.get("entity_ids") or [])]

        # Rights/IP or commercial observations linked directly to the
        # company itself (rare, but real when present) join the same
        # already-deduplicated sets rather than a second parallel list.
        for record in company_linked_evidence:
            if _is_rights_record(record) and record.get("id") not in rights_seen:
                rights_seen.add(record["id"])
                rights_published.append(
                    {
                        "id": record["id"],
                        "title": record.get("title"),
                        "kind": _rights_kind(record),
                        "published_date": record.get("published_date"),
                        "variety_name": None,
                        "variety_href": "",
                        "href": f"/evidence/{record['id']}",
                    }
                )
            if _is_observation(record):
                commercial_obs_count += 1
                countries.update(record.get("geography_ids") or [])

        rights_published.sort(key=lambda r: str(r.get("published_date") or ""), reverse=True)

        geo_relationship_ids = {
            str(rel.get("object_id"))
            for rel in relationships
            if rel.get("subject_id") == cid and rel.get("predicate") == "operates_in"
        }
        geo_ids = countries | geo_relationship_ids
        geographies = [
            _party(entities.get(gid)) or {"id": gid, "name": gid, "href": ""} for gid in sorted(geo_ids)
        ]
        retailer_parties = [party for party in (_party(entities.get(rid)) for rid in sorted(retailers)) if party]

        company_facts = [f for f in facts if cid in (f.get("entity_ids") or [])]
        company_signals = [s for s in signals if cid in (s.get("entity_ids") or [])]
        company_assessments = [a for a in assessments if cid in (a.get("entity_ids") or [])]

        source_type_counts: dict[str, int] = {}
        for record in company_linked_evidence:
            label = _humanize_source_type(str(record.get("source_type") or ""))
            source_type_counts[label] = source_type_counts.get(label, 0) + 1

        recent_sorted = sorted(
            company_linked_evidence,
            key=lambda r: str(r.get("published_date") or r.get("captured_date") or ""),
            reverse=True,
        )[:RECENT_INTELLIGENCE_LIMIT]
        recent_cards = [present_feed_item(r, entities=entities, berry_labels=berry_labels) for r in recent_sorted]

        source_ids = {r.get("id") for r in company_linked_evidence if r.get("id")} | intelligence_evidence_ids | rights_seen
        dates = [
            d
            for d in (
                [r.get("published_date") for r in company_linked_evidence]
                + [r.get("published_date") for r in rights_published]
            )
            if d
        ]
        coverage = {
            "evidence_count": len(company_linked_evidence),
            "fact_count": len(company_facts),
            "signal_count": len(company_signals),
            "assessment_count": len(company_assessments),
            "variety_count": len(portfolio_varieties),
            "geography_count": len(geo_ids),
            "source_count": len(source_ids),
            "latest_date": max(dates) if dates else "",
        }

        product_groups = [
            {"key": key, "label": product_group_labels[key], "count": count}
            for key, count in product_group_counts.items()
        ]

        cards.append(
            {
                "id": cid,
                "href": f"/entities/company/{cid}",
                "timeline_href": f"/entities/company/{cid}?tab=intelligence#intelligence-timeline",
                "name": company.get("name") or cid,
                "aliases": list(company.get("aliases") or []),
                "berry_ids": berry_ids,
                "berries": [berry_labels.get(b, b) for b in berry_ids],
                "roles": roles,
                "portfolio_variety_ids": portfolio_variety_ids,
                "rights_published": rights_published,
                "geographies": geographies,
                "retailers": retailer_parties,
                "commercial_observation_count": commercial_obs_count,
                "product_groups": product_groups,
                "signals": [
                    {"id": s.get("id"), "title": s.get("title"), "status": s.get("status"), "href": f"/signals/{s['id']}"}
                    for s in company_signals
                ],
                "assessments": [
                    {
                        "id": a.get("id"),
                        "title": a.get("title"),
                        "confidence": a.get("confidence"),
                        "ai_proposed": bool(a.get("ai_proposed")),
                        "href": f"/assessments/{a['id']}",
                    }
                    for a in company_assessments
                ],
                "recent_cards": recent_cards,
                "coverage": coverage,
                "source_type_counts": sorted(source_type_counts.items(), key=lambda kv: -kv[1]),
            }
        )

    role_matrix = _build_role_matrix(cards)

    return {
        "companies": cards,
        "invalid_ids": invalid_ids,
        "overflow_ids": overflow_ids,
        "role_labels": ROLE_LABEL,
        "role_matrix": role_matrix,
        "count": len(cards),
        "max_reached": len(cards) >= COMPARE_MAX_COMPANIES,
    }


def _build_role_matrix(cards: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Only roles actually represented by at least one compared company --
    avoids a giant sparse table of every possible role bucket."""
    rows: list[dict[str, Any]] = []
    for bucket, _predicate, label in ROLE_BUCKETS:
        counts = [len(card["roles"].get(bucket) or []) for card in cards]
        if any(counts):
            rows.append({"bucket": bucket, "label": label, "counts": counts})
    return rows


def present_company_portfolio(
    company_id: str,
    *,
    entities: dict[str, Any],
    relationships: list[dict[str, Any]],
    published_evidence: list[dict[str, Any]],
    facts: list[dict[str, Any]],
    evidence_by_id: dict[str, dict[str, Any]],
    signals: list[dict[str, Any]],
    assessments: list[dict[str, Any]],
    berry_labels: dict[str, str],
    strategic_questions: list[dict[str, Any]] | None = None,
) -> dict[str, Any] | None:
    """Company Variety Portfolio Intelligence V1 -- a single Company's
    derived Variety portfolio, answering "what does this Company's
    captured Variety/genetics footprint look like" the way Company Compare
    answers "how do 2-4 Companies differ." Returns None for an unknown or
    non-company id (the route turns that into a 404).

    Reuses every primitive Company Compare V1 already proved rather than
    re-deriving portfolio logic: _company_portfolio_roles() (all
    ROLE_BUCKETS, not company_profile_context()'s develops-only field,
    TD-099), variety_footprint(), and present_variety_intelligence(). No
    corpus re-scan beyond one pass per portfolio Variety -- callers pass
    the same already-loaded base lists every other entity route already
    fetches once."""
    company = entities.get(company_id)
    if not company or company.get("entity_type") != "company":
        return None

    entity_list = list(entities.values())
    roles = _company_portfolio_roles(company_id, relationships=relationships, entities=entities)
    portfolio_variety_ids = _portfolio_variety_ids(roles)

    variety_role_buckets: dict[str, list[str]] = {vid: [] for vid in portfolio_variety_ids}
    variety_role_relationships: dict[str, list[dict[str, Any]]] = {vid: [] for vid in portfolio_variety_ids}
    for bucket, parties in roles.items():
        for party in parties:
            vid = party.get("id")
            if vid in variety_role_buckets:
                variety_role_buckets[vid].append(bucket)
                for relationship in party["role_relationships"]:
                    if relationship not in variety_role_relationships[vid]:
                        variety_role_relationships[vid].append(relationship)

    variety_rows: list[dict[str, Any]] = []
    recent_candidates: list[dict[str, Any]] = []
    portfolio_evidence_ids: set[str] = set()
    portfolio_evidence: list[dict[str, Any]] = []
    berries_seen: dict[str, list[dict[str, Any]]] = {}

    for vid in portfolio_variety_ids:
        variety = entities.get(vid)
        if not variety:
            continue
        footprint = variety_footprint(
            vid,
            entities=entity_list,
            relationships=relationships,
            published_evidence=published_evidence,
            signals=signals,
        )
        variety_facts = [f for f in facts if vid in (f.get("entity_ids") or [])]
        vi = present_variety_intelligence(variety, entities=entities, facts=variety_facts, evidence_by_id=evidence_by_id)
        group_counts = {g["key"]: len(g["rows"]) for g in vi["groups"]}
        product_sensory_count = group_counts.get("product_sensory", 0) + group_counts.get("postharvest_quality", 0)
        production_agronomic_count = group_counts.get("production_agronomic", 0)

        rights_published = footprint.get("rights_filings", {}).get("published") or []
        commercial_observations = footprint.get("commercial_observations") or []
        variety_signals = footprint.get("signals") or []

        variety_linked_evidence = [r for r in published_evidence if vid in (r.get("entity_ids") or [])]
        for record in variety_linked_evidence:
            rid = record.get("id")
            if rid and rid not in portfolio_evidence_ids:
                portfolio_evidence_ids.add(rid)
                portfolio_evidence.append(record)

        for row in rights_published:
            recent_candidates.append(
                {
                    "kind": "Rights / IP",
                    "date": row.get("published_date") or "",
                    "title": row.get("title") or "",
                    "variety_name": variety.get("name"),
                    "href": f"/evidence/{row['id']}" if row.get("id") else "",
                }
            )
        for obs in commercial_observations:
            recent_candidates.append(
                {
                    "kind": "Commercial observation",
                    "date": obs.get("observed_at") or "",
                    "title": f"Commercial observation -- {variety.get('name')}",
                    "variety_name": variety.get("name"),
                    "href": f"/evidence/{obs['id']}" if obs.get("id") else "",
                }
            )

        dates = [d for d in (footprint.get("first_observed"), footprint.get("latest_observed")) if d]
        dates += [str(r.get("published_date") or "") for r in rights_published if r.get("published_date")]
        dates += [str(r.get("published_date") or r.get("captured_date") or "") for r in variety_linked_evidence]
        latest_activity = max((d for d in dates if d), default="")

        row_berries = [str(b) for b in (variety.get("berry_ids") or []) if b]
        row = {
            "id": vid,
            "name": variety.get("name") or vid,
            "href": f"/entities/variety/{vid}",
            "timeline_href": f"/entities/variety/{vid}#intelligence-timeline",
            "berry_ids": row_berries,
            "berries": [berry_labels.get(b, b) for b in row_berries],
            "roles": sorted({ROLE_LABEL.get(b, b) for b in variety_role_buckets.get(vid, [])}),
            "role_relationships": variety_role_relationships[vid],
            "rights_count": len(rights_published),
            "commercial_observation_count": len(commercial_observations),
            "product_sensory_count": product_sensory_count,
            "production_agronomic_count": production_agronomic_count,
            "geographies": footprint.get("countries_observed") or [],
            "evidence_count": len(variety_linked_evidence),
            "signals": variety_signals,
            "latest_activity": latest_activity,
            "has_trusted_evidence": bool(variety_linked_evidence or rights_published or commercial_observations),
        }
        variety_rows.append(row)
        for b in row_berries or ["_unspecified"]:
            berries_seen.setdefault(b, []).append(row)

    variety_rows.sort(key=lambda r: (str(r["latest_activity"]) == "", str(r["latest_activity"])), reverse=True)

    berry_groups = [
        {"id": b, "label": berry_labels.get(b, b), "rows": sorted(rows, key=lambda r: r["name"])}
        for b, rows in berries_seen.items()
        if b != "_unspecified"
    ]
    berry_groups.sort(key=lambda g: g["label"])

    company_linked_evidence = [r for r in published_evidence if company_id in (r.get("entity_ids") or [])]
    for record in company_linked_evidence:
        rid = record.get("id")
        if rid and rid not in portfolio_evidence_ids:
            portfolio_evidence_ids.add(rid)
            portfolio_evidence.append(record)
        date = record.get("published_date") or record.get("captured_date") or ""
        if date:
            recent_candidates.append(
                {
                    "kind": "Evidence",
                    "date": str(date),
                    "title": record.get("title") or "",
                    "variety_name": None,
                    "href": f"/evidence/{rid}" if rid else "",
                }
            )

    recent_candidates.sort(key=lambda r: str(r.get("date") or ""), reverse=True)
    recent_moves = [r for r in recent_candidates if r.get("date")][:PORTFOLIO_RECENT_MOVES_LIMIT]

    source_type_counts: dict[str, int] = {}
    for record in portfolio_evidence:
        label = _humanize_source_type(str(record.get("source_type") or ""))
        source_type_counts[label] = source_type_counts.get(label, 0) + 1

    company_signals = [s for s in signals if company_id in (s.get("entity_ids") or [])]
    company_assessments = [a for a in assessments if company_id in (a.get("entity_ids") or [])]

    linked_strategic_question_ids: set[str] = set()
    for record in portfolio_evidence + company_signals + company_assessments:
        linked_strategic_question_ids.update(record.get("strategic_question_ids") or [])
    linked_strategic_questions = [
        {"id": sq["id"], "title": sq.get("title") or sq["id"], "href": f"/strategic-questions/{sq['id']}"}
        for sq in (strategic_questions or [])
        if sq.get("id") in linked_strategic_question_ids
    ]

    varieties_with_evidence = sum(1 for r in variety_rows if r["evidence_count"] > 0)
    varieties_with_rights = sum(1 for r in variety_rows if r["rights_count"] > 0)
    varieties_with_commercial = sum(1 for r in variety_rows if r["commercial_observation_count"] > 0)
    varieties_with_signals = sum(1 for r in variety_rows if r["signals"])
    varieties_sparse = sum(1 for r in variety_rows if not r["has_trusted_evidence"])

    coverage = {
        "total_varieties": len(variety_rows),
        "varieties_with_evidence": varieties_with_evidence,
        "varieties_with_rights": varieties_with_rights,
        "varieties_with_commercial": varieties_with_commercial,
        "varieties_with_signals": varieties_with_signals,
        "varieties_sparse": varieties_sparse,
        "source_count": len({r.get("id") for r in portfolio_evidence if r.get("id")}),
    }

    berry_ids = [str(b) for b in (company.get("berry_ids") or []) if b]

    return {
        "company": {
            "id": company_id,
            "name": company.get("name") or company_id,
            "href": f"/entities/company/{company_id}",
            "compare_href": f"/entities/company/compare?ids={company_id}",
            "timeline_href": f"/entities/company/{company_id}?tab=intelligence#intelligence-timeline",
        },
        "berry_ids": berry_ids,
        "berries": [berry_labels.get(b, b) for b in berry_ids],
        "roles_present": sorted({label for labels in (r["roles"] for r in variety_rows) for label in labels}),
        "variety_rows": variety_rows,
        "berry_groups": berry_groups,
        "recent_moves": recent_moves,
        "coverage": coverage,
        "source_type_counts": sorted(source_type_counts.items(), key=lambda kv: -kv[1]),
        "signals": [
            {"id": s.get("id"), "title": s.get("title"), "status": s.get("status"), "href": f"/signals/{s['id']}"}
            for s in company_signals
        ],
        "assessments": [
            {
                "id": a.get("id"),
                "title": a.get("title"),
                "confidence": a.get("confidence"),
                "ai_proposed": bool(a.get("ai_proposed")),
                "href": f"/assessments/{a['id']}",
            }
            for a in company_assessments
        ],
        "linked_strategic_questions": linked_strategic_questions,
    }
