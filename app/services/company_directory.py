"""Organization presentation and personal marks; no canonical intelligence writes."""
import json
from copy import deepcopy
import unicodedata
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from app.services import feed_first, personal_digest, seed_roster, company_identity
from app.services.company_identity_context import configured_redirects, tier_matches
from app.services.company_profile_identity import project_profiles, source_revisions, history_token, contact_key
from app.services.entity_logo_overrides import project_logo_overrides
from app.services.entity_identity import canonical_entity_id
from app.services.analyst_state_io import atomic_json, serialized_write
from app.services.map_regions import public_source_url

TIERS = {"untiered": "Untiered", "tier1": "Tier 1", "tier2": "Tier 2", "tier3": "Tier 3", "watch": "Legacy watch", "muted": "Muted"}
CURRENT_TIERS = {key: TIERS[key] for key in ("untiered", "tier1", "tier2", "tier3")}
PROFILE_FILE = "company_profile_overrides.json"


def assignment_tiers(current):
    """Offer current tiers while retaining this organization's stored legacy value."""
    choices = dict(CURRENT_TIERS)
    if current and current not in choices:
        choices[current] = f"{TIERS[current]} (existing)" if current in TIERS else "Existing tier — choose a current tier to change"
    return choices


def load_profiles(inbox_dir):
    path = Path(inbox_dir) / PROFILE_FILE
    if not path.exists():
        return {"version": 1, "profiles": {}, "history": []}
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict) or value.get("version") != 1 or not isinstance(value.get("profiles"), dict) or not isinstance(value.get("history"), list):
        raise ValueError("Profile history cannot be read; restore the saved file before editing")
    return value


def presentation_config():
    from app.runtime_config import resolve_data_dir
    path = resolve_data_dir() / "configuration/organization-directory.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def catalog(entities, *, logos=None, profiles=None, state=None, redirects=None, relationships=(), presentation=None):
    redirects = configured_redirects(redirects)
    state = company_identity.project_state(state or {}, entities=entities, redirects=redirects)
    profiles = project_profiles(profiles or {}, entities=entities, redirects=redirects)
    groups = company_identity.alias_groups(entities, redirects)
    logos = project_logo_overrides(logos or {}, entities=entities, redirects=redirects)
    mapping = company_identity.explicit_mapping(entities, redirects)
    resolve = lambda value: canonical_entity_id(value, entities=entities, redirects=mapping)
    presentation = presentation_config() if presentation is None else presentation
    settings = presentation.get("organizations") or {}
    research = presentation.get("research_entities") or {}
    rows = {}
    for entity in entities.values():
        if entity.get("entity_type") not in {"company", "brand", "breeding_program"}:
            continue
        if resolve(entity["id"]) != entity["id"]:
            continue
        attrs = entity.get("attributes") or {}
        rows[entity["id"]] = {**entity, "website": public_source_url(attrs.get("official_website") or attrs.get("website") or entity.get("website")),
                              "linkedin": public_source_url(attrs.get("linkedin") or attrs.get("linkedin_url")), "socials": [],
                              "profile_url": f"/entities/{entity['entity_type']}/{entity['id']}", "logo_url": "", "is_registry": False}
    for seed in seed_roster.build_roster(entities.values(), redirects=redirects):
        key = resolve(seed["id"])
        row = rows.get(key) or {"id": key, "name": seed["canonical_name"], "aliases": seed.get("aliases") or [],
                                "entity_type": "company", "status": "unverified", "berry_ids": ["berry-"+c for c in seed.get("crops") or []], "description": ""}
        rows[key] = {**row, "aliases": list(dict.fromkeys([*(row.get("aliases") or []), seed["canonical_name"], *(seed.get("aliases") or [])])), "website": row.get("website") or public_source_url(seed.get("official_website") or seed.get("resolved_website")),
                     "linkedin": row.get("linkedin") or "", "socials": seed_roster.official_social_channels(seed),
                     "profile_url": row.get("profile_url") or seed_roster.profile_url(seed),
                     "logo_url": seed_roster.logo_display_url(seed, logo_overrides=logos), "is_registry": bool(seed.get("is_registry"))}
    lists = personal_digest.company_lists(state)
    for key, row in rows.items():
        if not row.get("linkedin"):
            row["linkedin"] = next((public_source_url(link.get("url")) for link in row.get("socials") or [] if link.get("platform") == "linkedin"), "")
        row["socials"] = [link for link in row.get("socials") or [] if link.get("url") != row.get("linkedin")]
        override = profiles.get(key) or {}
        for field in ("website", "linkedin", "socials"):
            if field in override:
                row[field] = override[field]
            if any(conflict["field"] == field for conflict in override.get("identity_conflicts") or []):
                row[field] = [] if field == "socials" else ""
        chosen_logo = logos.get(key) or {}
        row["logo_conflicts"] = chosen_logo.get("identity_conflicts") or []
        row["logo_url"] = "" if row["logo_conflicts"] else chosen_logo.get("url") or row.get("logo_url") or ""
        row["canonical"] = key in entities
        row["favorite"] = bool((state.get("entity_favorites") or {}).get(key))
        row["tier"] = (state.get("entity_tiers") or {}).get(key) or "untiered"
        row["identity_conflicts"] = [conflict for conflict in state.get("identity_conflicts") or [] if conflict.get("entity_id") == key]
        row["profile_conflicts"] = override.get("identity_conflicts") or []
        row["tier_label"] = "Conflicting saved tiers" if any(c.get("field") == "entity_tiers" for c in row["identity_conflicts"]) else TIERS.get(row["tier"], "Unrecognized legacy tier")
        row["tier_choices"] = assignment_tiers(row["tier"])
        row["lists"] = [group for group in lists if key in group.get("company_ids", [])]
        row["edited"] = any(field in override for field in ("website", "linkedin", "socials"))
        row["website_edited"] = "website" in override
        row["website"] = public_source_url(row.get("website"))
        row["linkedin"] = public_source_url(row.get("linkedin"))
        row["socials"] = [{**s, "url": public_source_url(s.get("url"))} for s in row.get("socials") or []]
        attrs = row.get("attributes") or {}
        config = settings.get(key) or {}
        row["legal_name"] = str(attrs.get("legal_name") or row["name"])
        row["display_name"] = config.get("display_name") or row["name"]
        row["directory_kind"] = config.get("directory_kind") or row["entity_type"]
        row["identity_aliases"] = list(dict.fromkeys([row["name"], row["legal_name"], *(row.get("aliases") or []), *[name for old in groups.get(key, ()) for name in [str((entities.get(old) or {}).get("name") or ""), *((entities.get(old) or {}).get("aliases") or [])] if name]]))
        if isinstance(redirects, list):
            row["identity_aliases"] = list(dict.fromkeys([*row["identity_aliases"], *[alias for decision in redirects if resolve(decision.get("retired_id")) == key for alias in decision.get("aliases") or []]]))
        row["aliases"] = row["identity_aliases"]
        row["related_organizations"] = []
        row["research_references"] = [{"id": ref_id, "reason": detail.get("reason"), "href": f"/entities/{(entities.get(ref_id) or {}).get('entity_type', 'company')}/{ref_id}"} for ref_id, detail in research.items() if key in detail.get("related_ids", [])]
        row["directory_visible"] = key not in research
    relation_index = {}
    for relationship in relationships:
        if relationship.get("status") != "active":
            continue
        subject, target = resolve(relationship.get("subject_id")), resolve(relationship.get("object_id"))
        if subject not in rows or target not in rows or subject == target:
            continue
        relation_index.setdefault(subject, []).append((relationship, target, True))
        relation_index.setdefault(target, []).append((relationship, subject, False))
    for key, row in rows.items():
        links = []
        for relationship, other, outgoing in relation_index.get(key, []):
            if not rows[other]["directory_visible"]:
                continue
            predicate = relationship.get("predicate", "related_to")
            relation = ({"owns": "Owns", "part_of": "Part of", "partners_with": "Partner of"} if outgoing else {"owns": "Owned by", "part_of": "Has member", "partners_with": "Partner of"}).get(predicate)
            if not relation:
                relation = ("Related organization · " + predicate.replace("_", " ") + (" (outgoing)" if outgoing else " (incoming)"))
            links.append((other, {"relation": relation, "predicate": predicate, "direction": "outgoing" if outgoing else "incoming", "basis": "Stored relationship", "status": relationship.get("status"), "confidence": relationship.get("confidence"), "source_refs": relationship.get("evidence_ids") or []}))
        links.extend((item["id"], {"relation": item["label"], "basis": item["basis"], "status": "source-referenced", "source_refs": []}) for item in (settings.get(key) or {}).get("related", []) if item["id"] in rows)
        # Display sourced programme context in both directions without adding
        # a new canonical relationship or asserting an ownership predicate.
        links.extend((other, {"relation": "Related programme" if rows[other]["directory_kind"] == "breeding_program" else "Related organization", "basis": item["basis"], "status": "source-referenced", "source_refs": []}) for other, setting in settings.items() if other in rows for item in setting.get("related", []) if item["id"] == key)
        seen = set()
        for other, detail in links:
            marker = (other, detail["relation"])
            if marker in seen:
                continue
            seen.add(marker)
            related = rows[other]
            row["related_organizations"].append({"id": other, "name": related["name"], "display_name": related["display_name"], "entity_type": related["directory_kind"], "href": related["profile_url"], **detail})
    return rows


def initial(name):
    value = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()[:1].upper()
    return value if "A" <= value <= "Z" else "#"


def matches_marks(ids, state, *, favorites="", tier="", list_id=""):
    ids = set(ids)
    if favorites == "1" and not any((state.get("entity_favorites") or {}).get(key) for key in ids):
        return False
    if tier and not any(tier_matches(key, state, tier) for key in ids):
        return False
    if list_id:
        group = next((g for g in personal_digest.company_lists(state) if g["id"] == list_id), None)
        if not group:
            raise ValueError("Company list is unavailable")
        if not ids.intersection(group.get("company_ids") or []):
            return False
    return True


def directory(rows, state, params, *, redirects=None):
    state = company_identity.project_state(state, redirects=configured_redirects(redirects))
    filters = {key: str(params.get(key) or "") for key in ("q", "letter", "berry", "tier", "list", "favorites", "kind")}
    if filters["tier"] and filters["tier"] not in TIERS or filters["favorites"] not in {"", "1"} or filters["kind"] not in {"", "company", "brand", "breeding_program", "registry"}:
        raise ValueError("Choose supported directory filters")
    if filters["letter"] and (len(filters["letter"]) != 1 or filters["letter"] not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ#"):
        raise ValueError("Choose one alphabetical group")
    if filters["list"] and filters["list"] not in {g["id"] for g in personal_digest.company_lists(state)}:
        raise ValueError("Company list is unavailable")
    berries = set(filter(None, filters["berry"].split(",")))
    available = []
    for row in rows.values():
        if not row.get("directory_visible", True):
            continue
        if not matches_marks([row["id"]], state, favorites=filters["favorites"], tier=filters["tier"], list_id=filters["list"]):
            continue
        if berries and not berries.intersection(row.get("berry_ids") or []):
            continue
        kind = "registry" if row["is_registry"] else row.get("directory_kind", row["entity_type"])
        if filters["kind"] and filters["kind"] != kind:
            continue
        if filters["q"].casefold() not in " ".join([row.get("display_name", row["name"]), *(row.get("aliases") or [])]).casefold():
            continue
        available.append(row)
    letters = {initial(row.get("display_name", row["name"])) for row in available}
    selected = sorted([r for r in available if not filters["letter"] or initial(r.get("display_name", r["name"])) == filters["letter"]], key=lambda r: r.get("display_name", r["name"]).casefold())
    return {"rows": selected, "letters": letters, "matching": len(selected), "total": sum(r.get("directory_visible", True) for r in rows.values()), "research_reference_count": sum(not r.get("directory_visible", True) for r in rows.values()), "filters": filters,
            "tiers": TIERS, "lists": personal_digest.company_lists(state)}


@serialized_write
def mark(inbox_dir, *, entity_id, action, value="", allowed, entities=None, redirects=None):
    redirects = configured_redirects(redirects)
    entity_id = company_identity.canonical_ids([entity_id], entities=entities, redirects=redirects)[0]
    if entity_id not in allowed:
        raise ValueError("Choose an organization from the directory")
    path = feed_first.state_path(inbox_dir)
    if path.exists():
        raw = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict) or any(key in raw and not isinstance(raw[key], dict) for key in ("entity_favorites", "entity_tiers", "company_lists")) or "entity_mark_history" in raw and not isinstance(raw["entity_mark_history"], list):
            raise ValueError("Personal history cannot be read; restore it before editing")
    state = feed_first.load_state(inbox_dir)
    projected = company_identity.project_state(state, entities=entities, redirects=redirects)
    before = {"favorite": bool(projected.get("entity_favorites", {}).get(entity_id)), "tier": projected["entity_tiers"].get(entity_id) or "untiered"}
    if action == "favorite":
        if value not in {"0", "1"}:
            raise ValueError("Choose a favorite status")
        state.setdefault("entity_favorites", {})[entity_id] = value == "1"
    elif action == "tier":
        if value not in TIERS:
            raise ValueError("Choose a supported tier")
        if value == "untiered":
            state["entity_tiers"].pop(entity_id, None)
        else:
            state["entity_tiers"][entity_id] = value
    elif action in {"join", "leave"}:
        group = state["company_lists"].get(value)
        if not group or group.get("archived"):
            raise ValueError("Company list is unavailable")
        members = set(group.get("company_ids") or [])
        if action == "join":
            members.add(entity_id)
        else:
            members = {key for key in members if company_identity.canonical_ids([key], entities=entities, redirects=redirects) != [entity_id]}
        group["company_ids"] = sorted(members)
        group["updated_at"] = datetime.now(UTC).isoformat()
    else:
        raise ValueError("Choose a supported personal action")
    state.setdefault("entity_mark_history", []).append({"entity_id": entity_id, "action": action, "value": value, "before": before, "at": datetime.now(UTC).isoformat()})
    feed_first.save_state(inbox_dir, state)


def links(text):
    result = []
    for line in str(text or "").splitlines():
        if not line.strip():
            continue
        parts = [part.strip() for part in line.split("|")]
        if len(parts) != 3 or not parts[0] or len(parts[0]) > 50 or len(parts[1]) > 120:
            raise ValueError("Use Platform | handle | URL for each social link; handle or URL may be blank")
        if parts[2] and not public_source_url(parts[2]) or not (parts[1] or parts[2]):
            raise ValueError("Use a public social link or a handle")
        result.append({"platform": parts[0], "handle": parts[1], "url": parts[2]})
    if len(result) > 20:
        raise ValueError("Use at most 20 social links")
    return result


@serialized_write
def edit_profile(inbox_dir, *, entity_id, payload, known_people=(), reviewer="", entities=None, redirects=None):
    redirects = configured_redirects(redirects)
    entity_id = company_identity.canonical_ids([entity_id], entities=entities, redirects=redirects)[0]
    state = load_profiles(inbox_dir)
    old = state["profiles"].get(entity_id) or {"revision": 0, "people": {}}
    projected = project_profiles(state["profiles"], entities=entities, redirects=redirects).get(entity_id) or old
    if str(payload.get("revision", "")) != str(projected["revision"]):
        raise ValueError("Profile changed in another view; reload before saving")
    row = {**old, "people": dict(old.get("people") or {})}
    action = payload.get("action") or "profile"
    groups = company_identity.alias_groups({**{key: {} for key in state["profiles"]}, **(entities or {})}, redirects)
    group = groups.get(entity_id, (entity_id,))
    resolves_links = action in {"profile", "reset", "restore_links"}
    if projected.get("identity_conflicts") and action == "profile" and payload.get("resolve_identity_conflicts") != "1":
        raise ValueError("Saved profile links differ across prior names; choose values and confirm resolving the differences")
    if action == "reset":
        for field in ("website", "linkedin", "socials"):
            row.pop(field, None)
    elif action == "profile":
        for field in ("website", "linkedin"):
            value = str(payload.get(field) or "").strip()
            if value and not public_source_url(value):
                raise ValueError("Use complete public http or https profile links")
            row[field] = value
        row["socials"] = links(payload.get("socials"))
    elif action in {"restore_links", "restore_contact_version"}:
        version = str(payload.get("restore_revision") or "")
        change = next((change for change in state["history"] if change.get("entity_id") in group and version in {
            history_token(change.get("entity_id"), (change.get("after") or {}).get("revision")),
            str((change.get("after") or {}).get("revision")) if change.get("entity_id") == entity_id else ""
        }), None)
        snapshot = deepcopy(change.get("after")) if change else None
        if not snapshot:
            raise ValueError("That saved profile version is unavailable; reload the history")
        if action == "restore_links":
            for field in ("website", "linkedin", "socials"):
                if field in snapshot:
                    row[field] = deepcopy(snapshot[field])
                else:
                    row.pop(field, None)
        else:
            key = str(payload.get("person_id") or "")
            source_id = change["entity_id"]
            contacts = snapshot.get("people") or {}
            contact = contacts.get(key) if source_id == entity_id else next((person for person_id, person in contacts.items() if contact_key(source_id, person_id) == key), None)
            if not contact:
                raise ValueError("That contact is not present in the selected company version")
            row["people"][key] = deepcopy(contact)
        # Never revive an unsafe historical link. Preserve the history itself.
        restored = row if action == "restore_links" else row["people"][key]
        for field in ("website", "linkedin"):
            if restored.get(field) and not public_source_url(restored[field]):
                raise ValueError("This saved version contains a link that is no longer supported; edit it manually")
        for link in restored.get("socials") or []:
            if link.get("url") and not public_source_url(link["url"]):
                raise ValueError("This saved version contains a social link that is no longer supported; edit it manually")
    elif action in {"person", "hide_person", "restore_person"}:
        key = str(payload.get("person_id") or "")
        if key and key not in projected.get("people", {}) and key not in known_people:
            raise ValueError("Person is not linked to this company")
        key = key or "contact-" + uuid4().hex
        person = dict((projected.get("people") or {}).get(key) or {})
        if action == "person":
            name = str(payload.get("name") or "").strip()
            if not name or len(name) > 150:
                raise ValueError("Choose a person name of 1–150 characters")
            linkedin = str(payload.get("linkedin") or "").strip()
            if linkedin and not public_source_url(linkedin):
                raise ValueError("Use a complete public LinkedIn link")
            person.update(name=name, role=str(payload.get("role") or "").strip()[:150], linkedin=linkedin,
                          socials=links(payload.get("socials")), highlighted=payload.get("highlighted") == "1", hidden=False)
        else:
            person["hidden"] = action == "hide_person"
        row["people"][key] = person
    else:
        raise ValueError("Choose a supported profile action")
    row["revision"] = old["revision"] + 1
    # Carry only still-valid explicit choices across a contact edit. A newly
    # changed alias revision must reopen the difference rather than disappear.
    old_revisions = source_revisions(state["profiles"], group)
    new_revisions = {**old_revisions, entity_id: row["revision"]}
    resolutions = deepcopy(old.get("identity_resolutions") or {})
    for field, resolution in resolutions.items():
        if resolution.get("source_revisions") == old_revisions:
            resolution["source_revisions"] = new_revisions
    if resolves_links and len(group) > 1:
        for field in ("website", "linkedin", "socials"):
            resolutions[field] = {"source_revisions": new_revisions}
    if resolutions:
        row["identity_resolutions"] = resolutions
    row["updated_at"] = datetime.now(UTC).isoformat()
    state["history"].append({"entity_id": entity_id, "action": action, "before": old, "after": row, "reviewer": reviewer, "at": row["updated_at"]})
    state["profiles"][entity_id] = row
    atomic_json(Path(inbox_dir) / PROFILE_FILE, state)
    return row


def profile_history_rows(history, entity_id, *, entities=None, redirects=None):
    """Readable, scoped recovery choices; contact restoration stays per person."""
    result = []
    group = company_identity.alias_groups(entities, configured_redirects(redirects)).get(entity_id, (entity_id,))
    for original in history:
        if original.get("entity_id") not in group:
            continue
        change = deepcopy(original)
        before, after = change.get("before") or {}, change.get("after") or {}
        contacts = [{"id": key, **value} for key, value in (after.get("people") or {}).items()
                    if value != (before.get("people") or {}).get(key)]
        if change["entity_id"] != entity_id:
            contacts = [{**value, "id": contact_key(change["entity_id"], value["id"])} for value in contacts]
        try:
            stamp = datetime.fromisoformat(change.get("at") or "")
            at_label = stamp.astimezone(UTC).strftime("%b %d, %Y · %H:%M UTC") if stamp.tzinfo else "Date not recorded"
        except (ValueError, TypeError):
            at_label = "Date not recorded"
        result.append({**change, "restore_token": history_token(change["entity_id"], after.get("revision")), "at_label": at_label, "contacts": contacts,
                       "can_restore_links": any(before.get(key) != after.get(key) or (key in before) != (key in after)
                                                for key in ("website", "linkedin", "socials"))})
    return result[-30:][::-1]


def people_for(entity_id, entities, relationships, discovered, overrides, *, redirects=None):
    redirects = configured_redirects(redirects)
    mapping = company_identity.explicit_mapping(entities, redirects)
    resolve = lambda ids: [canonical_entity_id(value, entities=entities, redirects=mapping) for value in ids if value]
    rows = {}
    for person in discovered:
        if entity_id in resolve(person.get("entity_ids", [])):
            rows[person["id"]] = {"id": person["id"], "name": person["canonical_name"], "role": "", "basis": "Named in stored records", "linkedin": "", "socials": [], "highlighted": False, "hidden": False}
    for rel in relationships:
        if rel.get("status") != "active":
            continue
        a = resolve([rel.get("subject_id")])
        b = resolve([rel.get("object_id")])
        a, b = (a[0] if a else None), (b[0] if b else None)
        key = b if a == entity_id else a if b == entity_id else None
        person = entities.get(key) or {}
        if person.get("entity_type") == "person":
            rows[key] = {"id": key, "name": person["name"], "role": "", "basis": "Stored relationship: " + rel["predicate"].replace("_", " "), "linkedin": "", "socials": [], "highlighted": False, "hidden": False}
    for key, value in overrides.get("people", {}).items():
        rows[key] = {"id": key, "role": "", "linkedin": "", "socials": [], "highlighted": False, "hidden": False,
                     **rows.get(key, {}), **value, "basis": "User-edited contact · not reviewed"}
        rows[key]["linkedin"] = public_source_url(rows[key].get("linkedin"))
        rows[key]["socials"] = [{**link, "url": public_source_url(link.get("url"))} for link in rows[key].get("socials") or []]
        if rows[key].get("research_source"):
            rows[key]["research_source"] = {**rows[key]["research_source"], "source_url": public_source_url(rows[key]["research_source"].get("source_url"))}
            from app.services.company_profile_research import readable_note
            provenance = rows[key]["research_source"]
            source_refs = [{"reference_ids": provenance.get("reference_ids", [])}]
            provenance["source_note_display"], provenance["unresolved_reference"] = readable_note(provenance.get("source_note"), source_refs)
            if rows[key]["role"] == (provenance.get("value") or {}).get("role"):
                rows[key]["role"], _ = readable_note(rows[key]["role"], source_refs)
    return sorted(rows.values(), key=lambda row: (not row["highlighted"], row.get("name", "").casefold()))
