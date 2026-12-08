"""Existing saved work stays reachable through the canonical company."""
from copy import deepcopy
from types import SimpleNamespace

from starlette.requests import Request

from app.services import feed_first

OLD, CURRENT = "company-former", "company-current"
REDIRECTS = [{"retired_id": OLD, "surviving_id": CURRENT}]
ENTITIES = {CURRENT: {"id": CURRENT, "entity_type": "company", "name": "Current Nursery"}}


def request(path, query=b""):
    return Request({"type": "http", "method": "GET", "path": path, "query_string": query, "headers": []})


def test_previous_directory_redirect_preserves_search_and_scope(monkeypatch):
    from app import main
    monkeypatch.setattr(main, "AUTHORING_MODE", True)
    monkeypatch.setattr(main, "living_catalog", lambda: list(ENTITIES.values()))
    response = main.entity_list(request("/entities/company", b"view=legacy&q=Nursery&berry=strawberry"), "company", view="legacy")
    assert response.status_code == 303
    assert response.headers["location"] == "/entities/company?q=Nursery&berry=strawberry"


def test_reviewed_statements_keep_their_original_ids_and_history():
    row = {"id": "statement-original", "entity_ids": [OLD], "statement": "Original quotation",
           "statement_state": "trusted_analyst", "canonical_fact_id": "fact-original", "reviewer": "analyst"}
    state = {"statements": {"ev-original": [row]}}
    before = deepcopy(state)
    assert feed_first.statements_for_entity(state, CURRENT, entities=ENTITIES, redirects=REDIRECTS) == [row]
    assert state == before


def test_workspace_notes_under_retired_id_are_visible_without_rewriting_sqlite(monkeypatch):
    from app import main, living_workspace_routes
    item = {"id": "note-original", "entity_ids": [OLD], "text": "Retained private note", "revision": 7}
    before = deepcopy(item)
    store = SimpleNamespace(rows=lambda kind: [item])
    monkeypatch.setattr(living_workspace_routes, "context", lambda req: (None, store, None))
    monkeypatch.setattr(main, "entity_index", lambda: ENTITIES)
    monkeypatch.setattr(main, "identity_redirects", lambda: REDIRECTS)
    assert living_workspace_routes.entity_material(request("/api/workspaces/entity/" + CURRENT), CURRENT) == {"items": [item]}
    assert item == before


def test_saved_deep_reports_and_jobs_keep_original_company_ids(monkeypatch, tmp_path):
    from app import company_report_routes as routes
    from app.services import company_deep_reports, report_library
    jobs = {"job-old": {"id": "job-old", "created_at": "2026-11-01", "company": {"id": OLD}},
            "job-new": {"id": "job-new", "created_at": "2026-12-01", "company": {"id": CURRENT}}}
    reports = [{"id": "saved-original", "company_ids": [OLD]}]
    before = deepcopy((jobs, reports))
    main = SimpleNamespace(INBOX_DIR=tmp_path, identity_redirects=lambda: REDIRECTS, _report_library_roots=lambda: [],
                           templates=SimpleNamespace(TemplateResponse=lambda **kwargs: kwargs["context"]))
    monkeypatch.setattr(routes, "context", lambda identity: (main, ENTITIES, ENTITIES[CURRENT]))
    monkeypatch.setattr(routes, "availability", lambda inbox: (False, "No research invoked"))
    monkeypatch.setattr(company_deep_reports, "load", lambda inbox: {"jobs": jobs})
    monkeypatch.setattr(company_deep_reports, "view", lambda job: job)
    monkeypatch.setattr(report_library, "list_combined_finished_reports", lambda roots: reports)
    redirect = routes.company_reports(request("/companies/" + OLD + "/reports"), OLD)
    assert redirect.status_code == 303 and redirect.headers["location"] == "/companies/" + CURRENT + "/reports"
    model = routes.company_reports(request("/companies/" + CURRENT + "/reports"), CURRENT)
    assert [job["id"] for job in model["jobs"]] == ["job-new", "job-old"]
    assert model["finished_reports"] == reports and (jobs, reports) == before


def test_active_deep_report_under_former_id_is_reused_without_rewrite_or_duplicate_run(monkeypatch, tmp_path):
    from app.services import company_deep_reports as research
    entities = {**ENTITIES, OLD: {"id": OLD, "entity_type": "company", "name": "Former Nursery"}}
    monkeypatch.setattr(research.directory, "catalog", lambda entities, **kwargs: entities)
    job, created = research.reserve(tmp_path, entities, OLD, "original-request-token", redirects=[])
    assert created and job["company"]["id"] == OLD
    original = {p.relative_to(tmp_path): p.read_bytes() for p in tmp_path.rglob("*.json")}
    for token in ("original-request-token", "new-request-token"):
        retained, created = research.reserve(tmp_path, entities, CURRENT, token, redirects=REDIRECTS)
        assert not created and retained["id"] == job["id"] and retained["company"]["id"] == OLD
    assert {p.relative_to(tmp_path): p.read_bytes() for p in tmp_path.rglob("*.json")} == original
