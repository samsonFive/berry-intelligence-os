"""Explicit identities preserve account data without conflating organizations."""
import json
from copy import deepcopy

import pytest

from app.services import company_directory as directory, seed_roster, feed_first
from app.services.company_identity import project_state
from app.services.company_profile_identity import project_profiles, contact_key

REDIRECTS = [{"retired_id": "old", "surviving_id": "company-a", "aliases": ["Former exact name"]}]
ENTITIES = {
    "company-a": {"id": "company-a", "name": "Legal A Ltd", "entity_type": "company", "status": "active", "attributes": {"website": "https://example.org"}},
    "old": {"id": "old", "name": "Former A", "entity_type": "company", "attributes": {"merged_into": "company-a"}},
    "program-a": {"id": "program-a", "name": "A breeding", "entity_type": "breeding_program", "status": "unverified"},
    "research-a": {"id": "research-a", "name": "Paper affiliation", "entity_type": "breeding_program", "status": "unverified"},
}


def test_catalog_one_identity_and_distinct_programme_and_research_retained(monkeypatch):
    monkeypatch.setattr(seed_roster, "build_roster", lambda existing, **kwargs: [])
    raw = {"entity_favorites": {"old": True}, "entity_tiers": {"old": "tier1", "company-a": "tier2"}, "company_lists": {"list-a": {"name": "Watch", "company_ids": ["old"]}}}
    original = deepcopy(raw)
    config = {"organizations": {"company-a": {"display_name": "A"}, "program-a": {"related": [{"id": "company-a", "label": "Programme of", "basis": "Imported programme record"}]}}, "research_entities": {"research-a": {"reason": "Affiliation only", "related_ids": ["company-a"]}}}
    rows = directory.catalog(ENTITIES, state=raw, redirects=REDIRECTS, presentation=config)
    assert "old" not in rows and "program-a" in rows and "research-a" in rows
    company = rows["company-a"]
    assert company["name"] == "Legal A Ltd" and company["display_name"] == "A"
    assert "Former exact name" in company["identity_aliases"]
    assert company["favorite"] and company["lists"][0]["company_ids"] == ["company-a"]
    assert company["tier_label"] == "Conflicting saved tiers"
    assert company["related_organizations"][0]["id"] == "program-a"
    assert company["related_organizations"][0]["relation"] == "Related programme"
    assert company["research_references"][0]["id"] == "research-a"
    # Directory filters operate on the projected account state and retained tiers.
    state = project_state(raw, entities=ENTITIES, redirects=REDIRECTS)
    assert directory.directory(rows, state, {"tier": "tier1"})["matching"] == 1
    assert directory.directory(rows, state, {})["total"] == 2
    assert raw == original


def test_relationship_direction_is_explicit(monkeypatch):
    monkeypatch.setattr(seed_roster, "build_roster", lambda existing, **kwargs: [])
    rel = {"subject_id": "company-a", "object_id": "program-a", "predicate": "owns", "status": "active"}
    rows = directory.catalog(ENTITIES, redirects=REDIRECTS, relationships=[rel], presentation={})
    assert rows["company-a"]["related_organizations"][0]["relation"] == "Owns"
    assert rows["program-a"]["related_organizations"][0]["relation"] == "Owned by"


def test_profile_projection_retains_alias_contacts_and_holds_differing_links(tmp_path):
    source = {"version": 1, "profiles": {"old": {"revision": 3, "website": "https://old.example.org", "people": {"p": {"name": "Jane", "role": "Former research head", "highlighted": True}}}, "company-a": {"revision": 2, "website": "https://current.example.org", "people": {"p": {"name": "John", "role": "Breeder"}}}}, "history": []}
    original = deepcopy(source)
    path = tmp_path / directory.PROFILE_FILE
    path.write_text(json.dumps(source), encoding="utf-8")
    projected = project_profiles(source["profiles"], redirects=REDIRECTS)["company-a"]
    assert "website" not in projected
    assert projected["identity_conflicts"][0]["values_by_id"] == {"company-a": "https://current.example.org", "old": "https://old.example.org"}
    person_id = contact_key("old", "p")
    assert projected["people"][person_id]["highlighted"]
    assert projected["people"]["p"]["name"] == "John"
    with pytest.raises(ValueError, match="confirm resolving"):
        directory.edit_profile(tmp_path, entity_id="old", redirects=REDIRECTS, payload={"revision": projected["revision"], "website": "https://chosen.example.org"})
    directory.edit_profile(tmp_path, entity_id="old", redirects=REDIRECTS, payload={"revision": projected["revision"], "website": "https://chosen.example.org", "resolve_identity_conflicts": "1"})
    saved = directory.load_profiles(tmp_path)
    assert saved["profiles"]["old"] == original["profiles"]["old"]
    resolved = project_profiles(saved["profiles"], redirects=REDIRECTS)["company-a"]
    assert resolved["website"] == "https://chosen.example.org" and not resolved["identity_conflicts"]
    with pytest.raises(ValueError, match="changed in another"):
        directory.edit_profile(tmp_path, entity_id="old", redirects=REDIRECTS, payload={"revision": projected["revision"], "action": "hide_person", "person_id": person_id})
    directory.edit_profile(tmp_path, entity_id="company-a", redirects=REDIRECTS, payload={"revision": resolved["revision"], "action": "hide_person", "person_id": person_id})
    saved = directory.load_profiles(tmp_path)
    final = project_profiles(saved["profiles"], redirects=REDIRECTS)["company-a"]
    assert final["people"][person_id]["hidden"] and final["website"] == "https://chosen.example.org"
    assert saved["profiles"]["old"] == original["profiles"]["old"]
    assert saved["history"][0]["entity_id"] == "company-a"


def test_reset_suppresses_older_profile_alias_without_deleting_it(tmp_path):
    source = {"version": 1, "profiles": {"old": {"revision": 1, "website": "https://old.example.org", "people": {}}}, "history": []}
    (tmp_path / directory.PROFILE_FILE).write_text(json.dumps(source), encoding="utf-8")
    row = project_profiles(source["profiles"], redirects=REDIRECTS)["company-a"]
    directory.edit_profile(tmp_path, entity_id="old", redirects=REDIRECTS, payload={"revision": row["revision"], "action": "reset"})
    saved = directory.load_profiles(tmp_path)
    assert saved["profiles"]["old"] == source["profiles"]["old"]
    assert "website" not in project_profiles(saved["profiles"], redirects=REDIRECTS)["company-a"]


def test_alias_history_contact_restore_uses_source_and_version(tmp_path):
    source = {"version": 1, "profiles": {"old": {"revision": 1, "people": {"p": {"name": "Jane"}}}}, "history": [{"entity_id": "old", "before": {}, "after": {"revision": 1, "people": {"p": {"name": "Jane"}}}}]}
    (tmp_path / directory.PROFILE_FILE).write_text(json.dumps(source), encoding="utf-8")
    history = directory.profile_history_rows(source["history"], "company-a", redirects=REDIRECTS)
    row = project_profiles(source["profiles"], redirects=REDIRECTS)["company-a"]
    directory.edit_profile(tmp_path, entity_id="company-a", redirects=REDIRECTS, payload={"revision": row["revision"], "action": "restore_contact_version", "restore_revision": history[0]["restore_token"], "person_id": history[0]["contacts"][0]["id"]})
    assert directory.load_profiles(tmp_path)["profiles"]["old"] == source["profiles"]["old"]


def test_retired_id_mark_write_uses_canonical_and_preserves_alias_state(tmp_path):
    state = feed_first.empty_state()
    state["entity_favorites"] = {"old": True}
    feed_first.save_state(tmp_path, state)
    directory.mark(tmp_path, entity_id="old", action="favorite", value="0", allowed={"company-a"}, redirects=REDIRECTS)
    raw = feed_first.load_state(tmp_path)
    assert raw["entity_favorites"]["old"] is True
    assert raw["entity_favorites"]["company-a"] is False
    assert not project_state(raw, redirects=REDIRECTS)["entity_favorites"]["company-a"]
    assert raw["entity_mark_history"][-1]["entity_id"] == "company-a"


def test_old_research_job_accepts_on_canonical_profile_with_alias_revision(tmp_path, monkeypatch):
    from app.services import company_profile_research as research
    from app.services import company_identity_context
    monkeypatch.setattr(company_identity_context, "configured_redirects", lambda redirects=None: REDIRECTS if redirects is None else redirects)
    source = {"version": 1, "profiles": {"old": {"revision": 2, "website": "https://old.example.org", "people": {}}}, "history": []}
    (tmp_path / directory.PROFILE_FILE).write_text(json.dumps(source), encoding="utf-8")
    job, _ = research.reserve(tmp_path, {"id": "old", "name": "Former A", "website": "https://example.org"}, "identity-research-token-long")
    response = {"provider_id": "fixture", "provider_status": "completed", "text": json.dumps({"proposals": [{"kind": "website", "value": "https://example.org/new", "source_url": "https://example.org/about", "source_note": "Company page"}]}), "citations": [{"url": "https://example.org/about", "title": "Company"}]}
    job = research.apply_result(tmp_path, job["id"], response, revision=job["revision"])
    before = project_profiles(source["profiles"], redirects=REDIRECTS)["company-a"]
    research.accept(tmp_path, job["id"], job["proposals"][0]["id"], profile_revision=before["revision"], replace=True)
    saved = directory.load_profiles(tmp_path)
    assert saved["profiles"]["old"] == source["profiles"]["old"]
    canonical = project_profiles(saved["profiles"], redirects=REDIRECTS)["company-a"]
    assert canonical["website"] == "https://example.org/new"
    assert job["id"] + ":" + job["proposals"][0]["id"] in canonical["research_acceptances"]
