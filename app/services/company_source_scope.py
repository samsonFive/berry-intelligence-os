"""Read-only company scope for older reviewed sources with missing entity links.

Reuse canonical conservative recall; a textual mention is not a reviewed link.
Never resolve provisional identities or write back inferred associations.
"""
from app.services.entity_alias_recall import match_evidence_to_entity
from app.services.company_identity import canonical_ids, explicit_mapping, project_state
from app.services.company_identity_context import configured_redirects, tier_matches
from app.services.entity_identity import canonical_entity_id


def source_reviewed(record):
    return (record.get("status") == "published" and not record.get("live")
            and record.get("trust_state") != "LIVE"
            and (record.get("submitted_by") != "auto" or record.get("review_state") == "validated"))


def candidates(entities, state, filters, *, subscribed=False, redirects=None):
    redirects = configured_redirects(redirects)
    state = project_state(state, entities=entities, redirects=redirects)
    wanted = {filters.get("company")} - {None, ""}
    # List keys, rather than optional record IDs, are the persisted identity.
    subscriptions = set(state.get("digest_subscriptions") or [])
    for list_id, group in (state.get("company_lists") or {}).items():
        if not isinstance(group, dict) or group.get("archived"):
            continue
        if list_id == filters.get("list") or (subscribed and list_id in subscriptions):
            wanted.update(group.get("company_ids") or [])
    if filters.get("favorites") == "1":
        wanted.update(key for key, value in (state.get("entity_favorites") or {}).items() if value)
    if filters.get("tier"):
        wanted.update(key for key, row in entities.items()
                      if row.get("entity_type") == "company"
                      and tier_matches(key, state, filters["tier"]))
    wanted = canonical_ids(wanted, entities=entities, redirects=redirects)
    return [entities[key] for key in sorted(wanted) if key in entities
            and entities[key].get("entity_type") == "company"
            and entities[key].get("canonical") is not False]


def links(record, subjects, *, entities=None, redirects=None):
    # Keep malformed legacy-link handling at the same boundary: News' early
    # scope probe catches this and lets its original relevance screen decide.
    raw_linked = set(record.get("entity_ids") or []) | set(record.get("company_ids") or [])
    redirects = configured_redirects(redirects)
    entities = entities if entities is not None else {row["id"]: row for row in subjects}
    mapping = redirects if isinstance(redirects, dict) else explicit_mapping(entities, redirects)
    resolve = lambda value: canonical_entity_id(str(value or ""), entities=entities, redirects=mapping)
    # An exclusion applies to the identity, including its retired aliases. A
    # redirect must never restore an association the user explicitly excluded.
    blocked = set(map(resolve,
        [row.get("entity_id") for row in record.get("association_corrections") or []
         if row.get("field") in {"entity_ids", "company_ids"} and row.get("action") == "exclude"],
        ))
    linked = set(map(resolve, raw_linked)) - blocked
    mentions = []
    if source_reviewed(record):
        for entity in subjects:
            entity_id = resolve(entity["id"])
            if entity_id in linked or entity_id in blocked:
                continue
            match = match_evidence_to_entity(entity, record)
            if match:
                linked.add(entity_id)
                mentions.append({"id": entity_id, "name": entity.get("name") or entity_id,
                                 "alias": match.alias, "field": match.field})
    return linked, mentions
