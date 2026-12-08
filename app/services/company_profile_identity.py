"""Read projections of private profiles across explicitly retired company IDs.

Original profile rows and history remain untouched. Conflicting saved link
values are held until an analyst explicitly resolves them on the canonical ID.
"""
from copy import deepcopy
from hashlib import sha256
import json

from app.services.company_identity import alias_groups, canonical_ids

LINK_FIELDS = ("website", "linkedin", "socials")


def contact_key(entity_id, person_id):
    return "identity-contact-" + sha256(f"{entity_id}|{person_id}".encode()).hexdigest()[:24]


def source_revisions(profiles, group):
    return {key: (profiles.get(key) or {}).get("revision", 0) for key in group}


def project_profiles(profiles, *, entities=None, redirects=None):
    index = {key: {} for key in profiles}
    index.update(entities or {})
    result = {}
    for canonical, group in alias_groups(index, redirects).items():
        sources = {key: profiles[key] for key in group if key in profiles}
        if not sources:
            continue
        row = deepcopy(profiles.get(canonical) or {"revision": 0, "people": {}})
        revisions = source_revisions(profiles, group)
        if any(key != canonical for key in sources):
            row["revision"] = "identity-" + sha256(json.dumps(revisions, sort_keys=True).encode()).hexdigest()[:24]
        row["identity_source_revisions"] = revisions
        row["identity_conflicts"] = []
        for field in LINK_FIELDS:
            values = {key: deepcopy(value[field]) for key, value in sources.items() if field in value}
            resolution = (row.get("identity_resolutions") or {}).get(field) or {}
            if resolution.get("source_revisions") == revisions:
                # A reset is a deliberate absence, not an invitation to revive
                # a value from an older profile alias.
                if field not in (profiles.get(canonical) or {}):
                    row.pop(field, None)
                continue
            unique = {json.dumps(value, sort_keys=True) for value in values.values()}
            if len(unique) == 1:
                row[field] = next(iter(values.values()))
            elif len(unique) > 1:
                row.pop(field, None)
                row["identity_conflicts"].append({"field": field, "values_by_id": values})
        people = {}
        for key, profile in sources.items():
            if key == canonical:
                continue
            for person_id, person in (profile.get("people") or {}).items():
                people[contact_key(key, person_id)] = {**deepcopy(person), "identity_origin": {"entity_id": key, "person_id": person_id}}
        # An explicit edit/hide of a projected contact on the canonical row
        # supersedes its display while the original alias row remains intact.
        people.update(deepcopy((profiles.get(canonical) or {}).get("people") or {}))
        row["people"] = people
        row["research_acceptances"] = {marker: deepcopy(value) for profile in sources.values() for marker, value in (profile.get("research_acceptances") or {}).items()}
        result[canonical] = row
    return result


def resolve_id(entity_id, *, entities=None, redirects=None):
    return canonical_ids([entity_id], entities=entities, redirects=redirects)[0]


def history_token(entity_id, revision):
    return f"{entity_id}::{revision}"
