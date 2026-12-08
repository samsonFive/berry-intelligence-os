from copy import deepcopy
import json

import pytest

from app.services.company_identity import alias_groups, canonical_ids, explicit_mapping, project_state
from app.services.entity_identity_merge import merge_canonical_entities
from app.services.company_identity_reconciliation import build_reconciliation_manifest, compare_preservation


REDIRECTS = [{"retired_id": "company-old", "surviving_id": "company-current", "state": "confirmed_duplicate"}]


def test_alias_groups_include_absent_retired_ids_and_explicit_chains_only():
    entities = {"company-current": {"id": "company-current", "name": "Example"},
                "company-unrelated": {"id": "company-unrelated", "name": "Example"}}
    redirects = [*REDIRECTS, {"retired_id": "seed-old", "surviving_id": "company-old"}]
    assert alias_groups(entities, redirects)["company-current"] == ("company-current", "company-old", "seed-old")
    assert alias_groups(entities, redirects)["company-unrelated"] == ("company-unrelated",)
    assert canonical_ids(["seed-old", "company-current", "company-unrelated"], entities=entities, redirects=redirects) == ["company-current", "company-unrelated"]


@pytest.mark.parametrize("redirects", [
    {"company-a": "company-b", "company-b": "company-a"},
    {"company-a": "company-a"},
    [{"retired_id": "company-a", "surviving_id": "company-b"}, {"retired_id": "company-a", "surviving_id": "company-c"}],
])
def test_conflicting_or_cyclic_identity_decisions_fail_closed(redirects):
    with pytest.raises(ValueError):
        explicit_mapping(redirects=redirects)


def test_state_projection_retains_saved_state_without_mutating_original_or_other_accounts():
    state = {"entity_favorites": {"company-old": True},
             "entity_tiers": {"company-old": "tier1", "company-current": "tier2"},
             "company_lists": {"list-a": {"name": "Saved", "company_ids": ["company-old", "company-current", "company-other"]}},
             "entity_mark_history": [], "digest_subscriptions": ["list-a"],
             "decisions": {"article-a": {"read": True}}}
    original = deepcopy(state)
    projected = project_state(state, redirects=REDIRECTS)
    assert state == original
    assert projected["entity_favorites"] == {"company-current": True}
    assert projected["entity_tiers"] == {"company-current": "untiered"}
    assert projected["company_lists"]["list-a"]["company_ids"] == ["company-current", "company-other"]
    assert projected["decisions"] == original["decisions"]
    assert projected["digest_subscriptions"] == ["list-a"]
    assert projected["identity_conflicts"] == [{"entity_id": "company-current", "field": "entity_tiers", "values_by_id": original["entity_tiers"]}]
    assert project_state(projected, redirects=REDIRECTS) == projected
    assert project_state({}, redirects=REDIRECTS)["entity_favorites"] == {}


def test_latest_personal_actions_do_not_resurrect_retired_favorites_tiers_or_membership():
    history = [{"entity_id": "company-old", "action": "favorite", "value": "1", "at": "2026-12-01T00:00:00+00:00"},
               {"entity_id": "company-current", "action": "favorite", "value": "0", "at": "2026-12-07T00:00:00+00:00"},
               {"entity_id": "company-current", "action": "tier", "value": "untiered", "at": "2026-12-07T00:00:00+00:00"},
               {"entity_id": "company-current", "action": "leave", "value": "list-a", "at": "2026-12-07T00:00:01+00:00"}]
    state = {"entity_favorites": {"company-old": True, "company-current": False},
             "entity_tiers": {"company-old": "tier1"}, "entity_mark_history": history,
             "company_lists": {"list-a": {"company_ids": ["company-old"], "updated_at": "2026-12-07T00:00:00+00:00"}}}
    projected = project_state(state, redirects=REDIRECTS)
    assert projected["entity_favorites"] == {"company-current": False}
    assert projected["entity_tiers"] == {"company-current": "untiered"}
    assert projected["company_lists"]["list-a"]["company_ids"] == []
    assert projected["entity_mark_history"] == history
    assert projected["identity_conflicts"] == []


def test_later_list_editor_revision_wins_over_older_leave_and_join_history():
    state = {"company_lists": {"list-a": {"company_ids": ["company-old"], "updated_at": "2026-12-07T12:00:00+00:00"},
                               "list-b": {"company_ids": [], "updated_at": "2026-12-07T12:00:00+00:00"}},
             "entity_mark_history": [{"entity_id": "company-old", "action": "leave", "value": "list-a", "at": "2026-12-01T00:00:00+00:00"},
                                     {"entity_id": "company-old", "action": "join", "value": "list-b", "at": "2026-12-01T00:00:00+00:00"}]}
    projected = project_state(state, redirects=REDIRECTS)
    assert projected["company_lists"]["list-a"]["company_ids"] == ["company-current"]
    assert projected["company_lists"]["list-b"]["company_ids"] == []


def test_new_explicit_choice_clears_stale_projection_conflict():
    projected = project_state({"entity_tiers": {"company-old": "tier1", "company-current": "tier2"}}, redirects=REDIRECTS)
    assert projected["identity_conflicts"]
    projected["entity_mark_history"] = [{"entity_id": "company-current", "action": "tier", "value": "tier3"}]
    resolved = project_state(projected, redirects=REDIRECTS)
    assert resolved["entity_tiers"] == {"company-current": "tier3"}
    assert resolved["identity_conflicts"] == []


def test_merge_retains_relationship_ids_evidence_status_dates_and_qualifications():
    entities = [{"id": "company-current", "entity_type": "company", "name": "Example", "attributes": {}},
                {"id": "company-old", "entity_type": "company", "name": "Old Example", "attributes": {}}]
    relationships = [
        {"id": "rel-current", "subject_id": "company-current", "predicate": "owns", "object_id": "brand-a",
         "evidence_ids": ["evidence-current"], "status": "active", "start_date": "2026-01-01", "territory": "Spain"},
        {"id": "rel-historical", "subject_id": "company-old", "predicate": "owns", "object_id": "brand-a",
         "evidence_ids": ["evidence-historical"], "status": "historical", "end_date": "2025-12-31", "territory": "Peru"},
        {"id": "rel-third", "subject_id": "company-old", "predicate": "owns", "object_id": "brand-a",
         "evidence_ids": ["evidence-current"], "status": "disputed", "qualification": "minority stake only"},
    ]
    original = deepcopy(relationships)
    merged = merge_canonical_entities(surviving_id="company-current", retired_id="company-old", entities=entities, relationships=relationships)
    assert relationships == original
    assert {row["id"] for row in merged["relationships"]} == {row["id"] for row in relationships}
    for before, after in zip(original, merged["relationships"]):
        assert {k: v for k, v in before.items() if k != "subject_id"} == {k: v for k, v in after.items() if k != "subject_id"}
        assert after["subject_id"] == "company-current"
    assert merged["audit"]["duplicate_relationships_dropped"] == []
    assert merged["audit"]["coincident_relationships_preserved"][0]["relationship_ids"] == [row["id"] for row in relationships]
    assert merged["entities"][0]["relationship_ids"] == [row["id"] for row in relationships]
    repeated = merge_canonical_entities(surviving_id="company-current", retired_id="company-old", entities=merged["entities"], relationships=merged["relationships"])
    assert repeated["entities"] == merged["entities"]
    assert repeated["relationships"] == merged["relationships"]


def _json(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")


def test_manifest_hashes_sources_and_finds_nested_private_references_without_copying_values(tmp_path):
    data, inbox = tmp_path / "data", tmp_path / "inbox"
    _json(data / "entities/company/company-current.json", {"id": "company-current", "entity_type": "company"})
    _json(data / "evidence/source.json", {"id": "ev-a", "summary": "Preserve this complete source text", "entity_ids": ["company-old"]})
    _json(inbox / "accounts/account-a/company_profile_overrides.json", {
        "profiles": {"company-current": {"website": "https://current.example"}, "company-old": {"website": "https://private-edited.example"}},
        "history": [{"entity_id": "company-old", "after": {"people": {"person-a": {"notes": "private contact note"}}}}]})
    _json(inbox / "accounts/account-b/analyst_state.json", {"company_lists": {"saved": {"company_ids": ["company-old"]}}})
    original = {p: p.read_bytes() for root in (data, inbox) for p in root.rglob("*.json")}
    manifest = build_reconciliation_manifest(data_dir=data, inbox_dir=inbox, redirects=REDIRECTS)
    assert manifest["mode"] == "dry_run" and manifest["writes"] is False
    assert manifest["summary"]["json_files"] == 4
    assert manifest["summary"]["exact_references"] == 4
    assert manifest["conflicts"][0]["entity_id"] == "company-current"
    assert any(row["pointer"] == "/history/0/entity_id" for row in manifest["references"])
    encoded = json.dumps(manifest)
    assert "private contact note" not in encoded and "private-edited.example" not in encoded and "Preserve this complete" not in encoded
    assert all(p.read_bytes() == content for p, content in original.items())
    assert build_reconciliation_manifest(data_dir=data, inbox_dir=inbox, redirects=REDIRECTS) == manifest
    assert compare_preservation(manifest, manifest)["preserved"] is True
    _json(data / "evidence/source.json", {"id": "ev-a", "summary": "changed"})
    comparison = compare_preservation(manifest, build_reconciliation_manifest(data_dir=data, inbox_dir=inbox, redirects=REDIRECTS))
    assert comparison["preserved"] is False
    assert comparison["changed"] == [{"scope": "data", "path": "evidence/source.json"}]


def test_manifest_discloses_uninspected_stores_bad_json_and_missing_survivors(tmp_path):
    data, inbox = tmp_path / "data", tmp_path / "inbox"
    data.mkdir()
    inbox.mkdir()
    (inbox / "history.sqlite").write_bytes(b"not inspected")
    (inbox / "broken.json").write_text("{", encoding="utf-8")
    manifest = build_reconciliation_manifest(data_dir=data, inbox_dir=inbox, redirects=REDIRECTS)
    assert {row["code"] for row in manifest["errors"]} == {"invalid_json", "missing_survivor"}
    assert manifest["uninspected_files"] == [{"scope": "inbox", "path": "history.sqlite", "reason": "non_json_store"}]
    assert compare_preservation(manifest, manifest)["preserved"] is False


def test_manifest_refuses_related_entity_decisions(tmp_path):
    with pytest.raises(ValueError, match="confirmed-duplicate"):
        build_reconciliation_manifest(data_dir=tmp_path, inbox_dir=tmp_path,
                                      redirects=[{"retired_id": "company-a", "surviving_id": "company-b", "state": "likely_related"}])
