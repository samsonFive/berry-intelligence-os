from copy import deepcopy
import json

import pytest

from app.services import map_regions

ENTITIES = {
    "company-a": {"id": "company-a", "name": "Current company", "entity_type": "company"},
    "company-b": {"id": "company-b", "name": "Other company", "entity_type": "company"},
    "geography-a": {"id": "geography-a", "name": "Place", "entity_type": "geography"},
}
REDIRECTS = [{"retired_id": "company-old", "surviving_id": "company-a"}]
ENTRY = {"id": "saved-region", "entity_id": "company-old", "geography_id": "geography-a", "activity": "Breeding / research", "status": "proposed", "revision": 3, "notes": "Trial only; no commercial scale", "source_id": "source-old", "source_url": "https://example.org/source", "observed_on": "", "source_date": "2026-09-01"}
SOURCE = {"id": "source-old", "title": "Original source", "entity_ids": ["company-old"], "source_url": ENTRY["source_url"]}


def test_retired_location_rows_keep_ids_and_provenance_without_get_writes():
    private = {"version": 1, "entries": {ENTRY["id"]: deepcopy(ENTRY)}, "history": [{"before": {}, "after": deepcopy(ENTRY)}]}
    original = deepcopy(private)
    rows = map_regions.catalog(ENTITIES, [], [SOURCE], private, redirects=REDIRECTS)
    assert rows[0]["id"] == ENTRY["id"] and rows[0]["entity_id"] == "company-a"
    assert rows[0]["identity_source_entity_id"] == "company-old"
    assert rows[0]["notes"] == ENTRY["notes"] and rows[0]["source_url"] == ENTRY["source_url"]
    assert private == original
    assert map_regions.supporting_sources("company-a", [SOURCE], [], entities=ENTITIES, redirects=REDIRECTS)[0]["id"] == SOURCE["id"]


def test_canonical_location_edit_keeps_original_row_in_history_and_rejects_other_company(tmp_path):
    original = {"version": 1, "entries": {ENTRY["id"]: deepcopy(ENTRY)}, "history": []}
    (tmp_path / map_regions.FILENAME).write_text(json.dumps(original), encoding="utf-8")
    saved = map_regions.edit(tmp_path, payload={**ENTRY, "entity_id": "company-a", "notes": "Updated qualification"}, entities=ENTITIES, relationships=[], records=[SOURCE], redirects=REDIRECTS)
    state = map_regions.load(tmp_path)
    assert saved["id"] == ENTRY["id"] and saved["entity_id"] == "company-a"
    assert saved["identity_source_entity_id"] == "company-old"
    assert state["history"][0]["before"] == ENTRY
    assert saved["source_id"] == ENTRY["source_id"] and saved["source_url"] == ENTRY["source_url"]
    with pytest.raises(ValueError, match="another profile"):
        map_regions.edit(tmp_path, payload={**saved, "entity_id": "company-b"}, entities=ENTITIES, relationships=[], records=[SOURCE], redirects=REDIRECTS)


def test_alias_removal_tombstone_still_suppresses_same_location_edge():
    rel = {"id": ENTRY["id"], "subject_id": "company-old", "object_id": "geography-a", "predicate": "operates_in", "status": "active"}
    private = {"entries": {ENTRY["id"]: {**ENTRY, "removed": True}}}
    assert not map_regions.catalog(ENTITIES, [rel], [], private, redirects=REDIRECTS)


def test_retired_location_check_remains_visible_and_prevents_duplicate_request(tmp_path):
    from app.services import region_source_research as research
    prepared = map_regions.prepare_from_source("company-a", source_id=SOURCE["id"], entities=ENTITIES, records=[SOURCE], relationships=[], redirects=REDIRECTS)
    old_actor = {**ENTITIES["company-a"], "id": "company-old"}
    job, _ = research.reserve(tmp_path, old_actor, prepared, "old-location-request-token", redirects=[])
    reused, created = research.reserve(tmp_path, ENTITIES["company-a"], prepared, "current-location-request-token", entities=ENTITIES, redirects=REDIRECTS)
    assert reused["id"] == job["id"] and not created
    assert reused["scope"]["entity_id"] == "company-old"
    assert research.views(tmp_path, "company-a", ENTITIES, [], redirects=REDIRECTS)[0]["id"] == job["id"]


@pytest.mark.parametrize("excluded_id", ["company-old", "company-a"])
@pytest.mark.parametrize("field", ["entity_ids", "company_ids"])
def test_location_source_exclusions_survive_identity_redirects_and_lineage(tmp_path, excluded_id, field):
    source = {**SOURCE, "association_corrections": [{"field": field, "entity_id": excluded_id, "action": "exclude"}]}
    relationship = {"id": "relationship", "subject_id": "company-old", "evidence_ids": [SOURCE["id"]]}
    fact = {"id": "fact", "status": "active", "entity_ids": ["company-old"], "evidence_ids": [SOURCE["id"]]}
    before = deepcopy(source)
    assert not map_regions.supporting_sources("company-a", [source], [relationship], [fact], entities=ENTITIES, redirects=REDIRECTS)
    with pytest.raises(ValueError, match="Choose a source linked"):
        map_regions.prepare_from_source("company-a", source_id=SOURCE["id"], entities=ENTITIES,
                                        records=[source], relationships=[relationship], facts=[fact], redirects=REDIRECTS)
    with pytest.raises(ValueError, match="Choose a source linked"):
        map_regions.edit(tmp_path, payload={**ENTRY, "id": "", "entity_id": "company-a", "fact_id": fact["id"]},
                         entities=ENTITIES, relationships=[relationship], records=[source], facts=[fact], redirects=REDIRECTS)
    assert source == before
    assert not (tmp_path / map_regions.FILENAME).exists()


@pytest.mark.parametrize("lineage", ["relationship", "fact"])
def test_location_source_keeps_explicit_lineage_without_exclusions(lineage):
    source = {**SOURCE, "entity_ids": []}
    relationships = [{"id": "relationship", "subject_id": "company-old", "evidence_ids": [SOURCE["id"]]}] if lineage == "relationship" else []
    facts = [{"id": "fact", "status": "active", "entity_ids": ["company-old"], "evidence_ids": [SOURCE["id"]]}] if lineage == "fact" else []
    sources = map_regions.supporting_sources("company-a", [source], relationships, facts, entities=ENTITIES, redirects=REDIRECTS)
    assert [row["id"] for row in sources] == [SOURCE["id"]]


@pytest.mark.parametrize("filters", [{"favorites": "1"}, {"list_id": "saved"}, {"tier": "tier1"},
                                     {"company": "company-old"}, {"company": "company-a"}])
def test_map_scope_keeps_saved_marks_and_explicit_company_alias_filters(filters):
    from app.services.global_explorer import IntelligenceQuery
    private = {"entries": {ENTRY["id"]: deepcopy(ENTRY)}}
    state = {"entity_favorites": {"company-old": True}, "entity_tiers": {"company-old": "tier1"},
             "company_lists": {"saved": {"name": "Saved companies", "company_ids": ["company-old"]}}}
    before = deepcopy((private, state))
    rows = map_regions.catalog(ENTITIES, [], [SOURCE], private, redirects=REDIRECTS)
    scoped = map_regions.scoped(rows, IntelligenceQuery(), [], state, kind="company", entities=ENTITIES, redirects=REDIRECTS, **filters)
    assert [row["id"] for row in scoped] == [ENTRY["id"]]
    assert (private, state) == before


def test_map_scope_keeps_conflicting_tiers_discoverable_and_alias_variety_roles():
    from app.services.global_explorer import IntelligenceQuery
    state = {"entity_tiers": {"company-old": "tier1", "company-a": "tier2"}}
    before = deepcopy(state)
    row = {"id": "variety-region", "entity_id": "variety-a", "kind": "variety", "name": "Variety A", "country": "Place",
           "geography_id": "geography-a", "berry_ids": [], "status": "active", "activity": "Commercial growing"}
    relationships = [{"subject_id": "company-old", "object_id": "variety-a", "predicate": "develops", "status": "active"}]
    for tier in ("tier1", "tier2"):
        scoped = map_regions.scoped([row], IntelligenceQuery(), relationships, state, kind="variety", company="company-a",
                                   tier=tier, entities=ENTITIES, redirects=REDIRECTS)
        assert [result["id"] for result in scoped] == ["variety-region"]
    assert not map_regions.scoped([row], IntelligenceQuery(), relationships, state, kind="variety", company="company-b",
                                 entities=ENTITIES, redirects=REDIRECTS)
    assert state == before
