"""Confirmed aliases retain source fidelity and account-scoped discovery."""
from copy import deepcopy
from datetime import UTC, date, datetime
import json

import pytest
from jsonschema import Draft202012Validator

from app.composition import get_repositories, get_unit_of_work
from app.repositories.paths import SCHEMAS_DIR
from app.services import company_source_scope, feed_first, news_workspace, personal_digest
from app.services.review_publish import PublishRequest, ReviewPublishService


OLD, CURRENT = "company-previous", "company-current"
REDIRECTS = [{"retired_id": OLD, "surviving_id": CURRENT}]
ENTITIES = {CURRENT: {"id": CURRENT, "entity_type": "company", "name": "Heritage Nursery",
                      "aliases": ["Heritage Berries"], "berry_ids": ["berry-strawberry"]}}


def source(**changes):
    return {"id": "ev-identity-source", "title": "Heritage Berries expands strawberry breeding",
            "summary": "More strawberry plants for growers.", "status": "published", "source_type": "trade_press",
            "published_date": "2026-12-01", "source_url": "https://example.org/strawberry-breeding",
            "source_name": "Berry Journal", "berry_ids": ["berry-strawberry"],
            "entity_ids": [OLD, CURRENT], "article": {"paragraphs": [{"index": 0, "text": "Original retained source passage."}]}, **changes}


def personal():
    return {"entity_favorites": {OLD: True}, "entity_tiers": {OLD: "tier1"},
            "company_lists": {"list-breeders": {"name": "Breeders", "company_ids": [OLD]}},
            "digest_subscriptions": ["list-breeders"]}


def test_retired_and_current_ids_produce_one_chip_and_preserve_source_and_marks():
    record, state = source(), personal()
    before = deepcopy((record, state))
    chips = feed_first.present_entities(record, ENTITIES, state, redirects=REDIRECTS)
    assert [(row["id"], row["favorite"], row["tier"]) for row in chips] == [(CURRENT, True, "tier1")]
    assert (record, state) == before


@pytest.mark.parametrize("params", [{"company": OLD}, {"company": CURRENT}, {"favorites": "1"},
                                    {"tier": "tier1"}, {"list": "list-breeders"}])
def test_aliases_keep_news_discoverable_through_each_saved_scope(params):
    record, state = source(entity_ids=[OLD]), personal()
    before = deepcopy((record, state))
    model = news_workspace.model(records={record["id"]: record}, entities=ENTITIES, relationships=[], facts=[],
        state=state, params=params, redirects=REDIRECTS, now=datetime(2026, 12, 7, tzinfo=UTC))
    assert model["matching_ids"] == [record["id"]]
    assert [row["id"] for row in model["cards"][0]["entities"]] == [CURRENT]
    assert (record, state) == before


def test_digest_subscription_survives_alias_resolution_without_resubscribing():
    record, state = source(entity_ids=[OLD]), personal()
    before = deepcopy((record, state))
    model = personal_digest.digest_model(records={record["id"]: record}, entities=ENTITIES,
        state=state, reading={}, params={"list": "list-breeders"}, today=date(2026, 12, 7), redirects=REDIRECTS)
    assert model["matching"] == 1
    assert model["cards"][0]["origins"] == [{"key": "list-breeders", "label": "Breeders"}]
    assert (record, state) == before


def test_operator_confirmed_planasa_identity_keeps_sources_lists_and_profile_edits():
    from pathlib import Path
    from app.services import company_directory
    from app.services.entity_identity import load_identity_redirects
    root = Path(__file__).resolve().parents[1]
    survivor = json.loads((root / "data/entities/companies/company-planasa.json").read_text(encoding="utf-8"))
    old_id = "company-plantas-de-navarra"
    old = {"id": old_id, "name": "Plantas de Navarra", "entity_type": "company", "status": "unverified", "berry_ids": ["berry-raspberry"]}
    entities = {survivor["id"]: survivor, old_id: old}
    decisions = load_identity_redirects(root / "data")
    record = source(entity_ids=[old_id, survivor["id"]])
    state = {"entity_favorites": {old_id: True}, "company_lists": {"list-breeders": {"name": "Breeders", "company_ids": [old_id]}}}
    profiles = {old_id: {"revision": 3, "website": "https://saved-profile.example.org", "people": {"person-saved": {"name": "Saved contact"}}}}
    before = deepcopy((record, state, profiles, entities))
    rows = company_directory.catalog(entities, profiles=profiles, state=state, redirects=decisions)
    assert old_id not in rows and rows[survivor["id"]]["favorite"]
    assert rows[survivor["id"]]["website"] == "https://saved-profile.example.org"
    assert [group["id"] for group in rows[survivor["id"]]["lists"]] == ["list-breeders"]
    assert [chip["id"] for chip in feed_first.present_entities(record, entities, state, redirects=decisions)] == [survivor["id"]]
    model = news_workspace.model(records={record["id"]: record}, entities=entities, relationships=[], facts=[], state=state,
        params={"company": survivor["id"], "list": "list-breeders"}, redirects=decisions, now=datetime(2026, 12, 7, tzinfo=UTC))
    assert model["matching_ids"] == [record["id"]]
    assert (record, state, profiles, entities) == before


@pytest.mark.parametrize("excluded_id", [OLD, CURRENT])
def test_redirects_never_restore_explicitly_excluded_associations(excluded_id):
    record = source(association_corrections=[{"field": "entity_ids", "entity_id": excluded_id, "action": "exclude"}])
    assert company_source_scope.links(record, list(ENTITIES.values()), entities=ENTITIES, redirects=REDIRECTS) == (set(), [])
    assert feed_first.present_entities(record, ENTITIES, personal(), redirects=REDIRECTS) == []


@pytest.mark.parametrize("tier", ["tier1", "tier2"])
def test_conflicting_retained_tiers_remain_searchable_without_choosing_a_winner(tier):
    record, state = source(), personal()
    state["entity_tiers"][CURRENT] = "tier2"
    model = news_workspace.model(records={record["id"]: record}, entities=ENTITIES, relationships=[], facts=[],
        state=state, params={"tier": tier}, redirects=REDIRECTS, now=datetime(2026, 12, 7, tzinfo=UTC))
    assert model["matching"] == 1
    chip = model["cards"][0]["entities"][0]
    assert chip["tier"] == "untiered" and chip["identity_conflicts"]
    assert state["entity_tiers"] == {OLD: "tier1", CURRENT: "tier2"}


@pytest.mark.parametrize("retired_file_exists,registry_label", [(False, False), (True, False), (False, True)])
def test_real_publish_resolves_selected_retired_id_without_creating_duplicate_or_editing_old_record(tmp_path, retired_file_exists, registry_label):
    data = tmp_path / "data"
    repos = get_repositories(data, SCHEMAS_DIR)
    survivor = {**ENTITIES[CURRENT], "record_type": "entity", "status": "active", "evidence_ids": [], "fact_ids": [], "relationship_ids": []}
    repos.entities.create(survivor)
    retired = {**survivor, "id": OLD, "name": "Historic Nursery", "aliases": [], "status": "historical", "attributes": {"merged_into": CURRENT}}
    if retired_file_exists:
        repos.entities.create(retired)
    created = []
    def mint(*args):
        created.append(args)
        return "company-unexpected"
    service = ReviewPublishService(repos, lambda: get_unit_of_work(data, SCHEMAS_DIR, "entities", "facts", "relationships", "evidence"),
        lambda name: Draft202012Validator(json.loads((SCHEMAS_DIR / name).read_text(encoding="utf-8"))),
        mint, lambda values, item: list(dict.fromkeys([*values, item])), lambda *args: [], lambda *args: None,
        lambda *args: None, identity_redirects=[{**REDIRECTS[0], "aliases": ["Historic Registry Nursery"]}])
    record = source(id="ev-identity-publish", entity_ids=[])
    request = PublishRequest(draft=record, draft_id=record["id"], title=record["title"], source_type="trade_press",
        source_name=record["source_name"], source_url=record["source_url"], published_date="2026-12-01", captured_date="2026-12-07",
        summary=record["summary"], why_it_matters="A recorded breeding development.", tags=[], selected_berries=["berry-strawberry"],
        all_entity_names_by_type={"company": ["Historic Registry Nursery" if registry_label else ("Historic Nursery" if retired_file_exists else "Heritage Berries")]},
        facts_input=[], relationships_input=[], priority={key: {"level": "none", "rationale": ""}
            for key in ("reading", "testing", "commercial_position", "monitoring")},
        strategic_question_text=[], reviewer="analyst", existing_entity_ids=[OLD, CURRENT])
    result = service.publish(request)
    assert result.ok, result
    saved = repos.evidence.get(record["id"])
    assert saved["entity_ids"] == [CURRENT] and not created
    assert repos.entities.get(CURRENT)["aliases"] == survivor["aliases"]
    if retired_file_exists:
        assert repos.entities.get(OLD) == retired
    assert saved["article"] == record["article"]
