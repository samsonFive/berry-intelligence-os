"""Explicit company redirects preserve watch interests and original metadata."""
from copy import deepcopy
import json

import pytest

from app.services import watchlist


REDIRECTS = {"company-old": "company-current"}
ENTITIES = {"company-current": {"id": "company-current", "entity_type": "company", "name": "Canonical Company", "berry_ids": []}}


def _save(inbox, watches, **metadata):
    inbox.mkdir(parents=True, exist_ok=True)
    path = watchlist.state_path(inbox)
    path.write_text(json.dumps({"watches": watches, **metadata}), encoding="utf-8")
    return path


def _watch(object_id="company-old", **extra):
    return {"watch_type": "company", "object_id": object_id, "created_at": "2026-01-01T00:00:00+00:00", "last_seen_at": None, **extra}


def test_old_watch_is_watched_and_add_is_noop_without_rewriting_metadata(tmp_path):
    old = _watch(notes="Keep my watch note", extra={"source": "manual"})
    path = _save(tmp_path, [old], social_profiles=[{"name": "Preserve separate scope"}], migration_notes="Keep")
    original, stamp = path.read_bytes(), path.stat().st_mtime_ns
    assert watchlist.is_watched(tmp_path, "company", "company-current", entities=ENTITIES, redirects=REDIRECTS)
    watchlist.add_watch(tmp_path, "company", "company-current", entities=ENTITIES, redirects=REDIRECTS)
    projected = watchlist.load_watches(tmp_path, entities=ENTITIES, redirects=REDIRECTS, raw=False)
    assert projected[0]["object_id"] == "company-current"
    assert projected[0]["notes"] == old["notes"]
    assert projected[0]["identity_records"] == [old]
    assert watchlist.load_watches(tmp_path, raw=True) == [old]
    assert watchlist.load_watches(tmp_path) == [old]
    assert path.read_bytes() == original and path.stat().st_mtime_ns == stamp


def test_new_watch_uses_canonical_id_and_family_removal_retains_original_rows(tmp_path):
    watchlist.add_watch(tmp_path, "company", "company-old", redirects=REDIRECTS)
    assert watchlist.load_watches(tmp_path, raw=True)[0]["object_id"] == "company-current"
    old, current = _watch(notes="Old note"), _watch("company-current", notes="Current note")
    unrelated = {"watch_type": "variety", "object_id": "company-old", "last_seen_at": None}
    path = _save(tmp_path, [old, current, unrelated], migration_notes="Preserve me")
    watchlist.remove_watch(tmp_path, "company", "company-old", redirects=REDIRECTS)
    payload = json.loads(path.read_text(encoding="utf-8"))
    assert payload["watches"] == [unrelated]
    assert payload["migration_notes"] == "Preserve me"
    assert payload["watch_change_history"][0]["removed"] == [old, current]
    assert not watchlist.is_watched(tmp_path, "company", "company-current", redirects=REDIRECTS)
    before = path.read_bytes()
    watchlist.remove_watch(tmp_path, "company", "company-current", redirects=REDIRECTS)
    assert path.read_bytes() == before


def test_seen_updates_family_timestamp_but_preserves_saved_ids_and_other_metadata(tmp_path):
    old, current = _watch(notes="Old note"), _watch("company-current", notes="Current note")
    other = _watch("company-unrelated", notes="Separate interest")
    _save(tmp_path, [old, current, other])
    watchlist.mark_watch_seen(tmp_path, "company", "company-current", redirects=REDIRECTS)
    raw = watchlist.load_watches(tmp_path, raw=True)
    assert raw[0]["object_id"] == "company-old" and raw[1]["object_id"] == "company-current"
    assert raw[0]["last_seen_at"] == raw[1]["last_seen_at"] and raw[0]["last_seen_at"]
    assert raw[0]["notes"] == old["notes"] and raw[1]["notes"] == current["notes"]
    assert raw[2] == other


def test_duplicate_watch_projection_preserves_records_and_uses_genuine_seen_timestamp():
    originals = [_watch(created_at="2025-01-01T00:00:00+00:00", notes="Original"),
                 _watch("company-current", created_at="2026-01-01T00:00:00+00:00", last_seen_at="2026-07-01T00:00:00+00:00", notes="Second")]
    before = deepcopy(originals)
    projected = watchlist.project_watches(originals, entities=ENTITIES, redirects=REDIRECTS)
    assert len(projected) == 1 and originals == before
    assert projected[0]["identity_records"] == originals
    assert projected[0]["created_at"] == "2025-01-01T00:00:00+00:00"
    assert projected[0]["last_seen_at"] == "2026-07-01T00:00:00+00:00"
    assert watchlist.project_watches(projected, entities=ENTITIES, redirects=REDIRECTS) == projected


def test_company_watch_card_resolves_direct_links_and_respects_exclusions(monkeypatch):
    records = [
        {"id": "ev-old", "entity_ids": ["company-old"], "published_date": "2026-01-01"},
        {"id": "ev-current", "entity_ids": ["company-current"], "published_date": "2026-02-01"},
        {"id": "ev-excluded", "entity_ids": ["company-old", "company-current"], "association_corrections": [
            {"entity_id": "company-old", "field": "entity_ids", "action": "exclude"}]},
        {"id": "ev-other-field", "company_ids": ["company-old"], "entity_ids": []},
    ]
    original = deepcopy(records)
    monkeypatch.setattr("app.services.monitor_workspace.failing_source_health_rows", lambda *a, **kw: [{"id": "source-a", "reason": "blocked"}])
    card = watchlist.present_watch(_watch(), entities=ENTITIES, published_evidence=records,
        signals=[{"id": "signal-a", "entity_ids": ["company-old"]}],
        assessments=[{"id": "assessment-a", "entity_ids": ["company-old"], "created_at": "2026-03-01T00:00:00+00:00"}],
        recommendations=[], strategic_questions=[], sources=[{"id": "source-a", "linked_competitor_ids": ["company-old"]}],
        berry_labels={}, redirects=REDIRECTS)
    assert card["object_id"] == "company-current" and card["name"] == "Canonical Company"
    assert card["href"] == "/entities/company/company-current"
    assert card["evidence_count"] == 2 and card["signal_count"] == card["assessment_count"] == 1
    assert card["monitoring"] == {"status": "degraded", "reason": "blocked"}
    assert records == original


def test_explicit_redirects_do_not_merge_names_or_cross_account_interests(tmp_path):
    entities = {**ENTITIES, "company-same-name": {"id": "company-same-name", "entity_type": "company", "name": "Canonical Company"}}
    first, second = tmp_path / "first", tmp_path / "second"
    _save(first, [_watch(), _watch("company-same-name")])
    _save(second, [])
    rows = watchlist.load_watches(first, entities=entities, redirects=REDIRECTS, raw=False)
    assert {row["object_id"] for row in rows} == {"company-current", "company-same-name"}
    assert watchlist.load_watches(second, entities=entities, redirects=REDIRECTS) == []


def test_canonical_ui_projection_keeps_existing_engine_notification_ids_and_saved_state(tmp_path):
    from datetime import UTC, datetime
    from app.services.watchtower.compose import compose_watchtower
    from app.services.watchtower.generate import _alert_id
    from app.services.watchtower.store import apply_alert_action

    path = _save(tmp_path, [_watch()])
    before = path.read_bytes()
    legacy_alert_id = _alert_id("NEW_TRUSTED_EVIDENCE", "company", "company-old", "ev-old")
    apply_alert_action(tmp_path, legacy_alert_id, "dismiss")
    displayed = watchlist.load_watches(tmp_path, entities=ENTITIES, redirects=REDIRECTS, raw=False)
    assert displayed[0]["object_id"] == "company-current"
    assert watchlist.load_watches(tmp_path)[0]["object_id"] == "company-old"
    model = compose_watchtower(inbox_dir=tmp_path,
        published_evidence=[{"id": "ev-old", "title": "Recorded development", "entity_ids": ["company-old"], "published_date": "2026-12-07"}],
        strategic_questions=[], entities=ENTITIES, berry_labels={}, now=datetime(2026, 12, 7, 12, tzinfo=UTC), persist=False)
    assert len(model["alerts"]) == 1
    assert model["alerts"][0]["id"] == legacy_alert_id
    assert model["alerts"][0]["state"] == "dismissed"
    assert path.read_bytes() == before


@pytest.mark.parametrize("kind", ["brand", "breeding_program"])
def test_related_organization_watches_keep_distinct_identity_and_correct_profile_route(kind):
    key = f"{kind}-related"
    entities = {key: {"id": key, "entity_type": kind, "name": "Related organization"}}
    card = watchlist.present_watch(_watch(key), entities=entities, published_evidence=[], signals=[], assessments=[],
        recommendations=[], strategic_questions=[], sources=[], berry_labels={}, redirects=[])
    assert card["object_id"] == key and card["href"] == f"/entities/{kind}/{key}"


def test_monitor_alias_filters_match_saved_favorites_lists_without_get_writes(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient
    from app import main
    from app.services import feed_first

    monkeypatch.setattr(main, "INBOX_DIR", tmp_path)
    monkeypatch.setattr(main, "AUTHORING_MODE", True)
    monkeypatch.setattr(main, "identity_redirects", lambda: REDIRECTS)
    monkeypatch.setattr(main, "entity_index", lambda: ENTITIES)
    for name in ("all_relationships", "published_evidence", "all_signals", "all_assessments", "all_recommendations", "load_strategic_questions", "load_sources"):
        monkeypatch.setattr(main, name, lambda: [])
    path = _save(tmp_path, [_watch(notes="Preserve note")])
    feed_path = feed_first.state_path(tmp_path)
    feed_path.write_text(json.dumps({"entity_favorites": {"company-old": True},
        "entity_tiers": {"company-old": "tier1"},
        "company_lists": {"saved": {"name": "Saved list", "company_ids": ["company-old"], "archived": False}}}), encoding="utf-8")
    before = {file: file.read_bytes() for file in (path, feed_path)}
    response = TestClient(main.app).get("/monitor?company=company-old&favorites=1&tier=tier1&list=saved")
    assert response.status_code == 200 and "Canonical Company" in response.text
    assert 'href="/watches/open?watch_type=company&amp;object_id=company-current"' in response.text
    assert "1 matching subjects" in response.text
    assert "Unavailable subject" not in response.text
    assert all(file.read_bytes() == content for file, content in before.items())


def test_watch_routes_resolve_old_links_without_duplicate_creation_or_metadata_loss(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient
    from app import main

    monkeypatch.setattr(main, "INBOX_DIR", tmp_path)
    monkeypatch.setattr(main, "AUTHORING_MODE", True)
    monkeypatch.setattr(main, "identity_redirects", lambda: REDIRECTS)
    monkeypatch.setattr(main, "entity_index", lambda: ENTITIES)
    original = _watch(notes="Keep this original metadata")
    path = _save(tmp_path, [original], migration_notes="Retain unrelated state")
    client = TestClient(main.app)
    before = path.read_bytes()
    response = client.post("/watches/toggle", data={"watch_type": "company", "object_id": "company-current", "action": "add"}, follow_redirects=False)
    assert response.status_code == 303 and path.read_bytes() == before
    response = client.get("/watches/open?watch_type=company&object_id=company-old", follow_redirects=False)
    assert response.status_code == 303 and response.headers["location"] == "/entities/company/company-current"
    stored = watchlist.load_watches(tmp_path, raw=True)[0]
    assert stored["object_id"] == "company-old" and stored["notes"] == original["notes"] and stored["last_seen_at"]
    response = client.post("/watches/toggle", data={"watch_type": "company", "object_id": "company-old", "action": "remove"}, follow_redirects=False)
    assert response.status_code == 303
    payload = json.loads(path.read_text(encoding="utf-8"))
    assert payload["watches"] == [] and payload["migration_notes"] == "Retain unrelated state"
    assert payload["watch_change_history"][0]["removed"] == [stored]
