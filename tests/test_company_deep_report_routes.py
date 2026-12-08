"""Company report routes respect private authoring, ownership and paid-run boundaries."""
from copy import deepcopy
import json
from pathlib import Path
from types import SimpleNamespace

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.testclient import TestClient
import pytest

import app.main as main
from app import company_report_routes as routes, company_routes
from app.services import company_deep_reports as research
from app.services import company_deep_report_artifacts as artifacts


@pytest.fixture
def workspace(monkeypatch, tmp_path):
    entities = {key: {"id": key, "name": name, "entity_type": "company", "aliases": [], "attributes": {"official_website": "https://nursery.example.org"}}
                for key, name in (("company-a", "Example Nursery"), ("company-b", "Other Berries"))}
    rows = {key: {**row, "profile_url": "/entities/company/" + key} for key, row in entities.items()}
    inbox = tmp_path / "inbox"
    captured = []
    class Templates:
        def TemplateResponse(self, *, request, name, context):
            captured.append((name, context))
            return HTMLResponse("Private company report list")
    monkeypatch.setattr(main, "AUTHORING_MODE", True)
    monkeypatch.setattr(main, "INBOX_DIR", inbox)
    monkeypatch.setattr(main, "templates", Templates())
    monkeypatch.setattr(main, "_report_library_roots", lambda: [inbox / "finished_reports"])
    monkeypatch.setattr(company_routes, "context", lambda: (main, entities, {}, {}, rows))
    monkeypatch.setattr(research.directory.seed_roster, "build_roster", lambda entities, **kwargs: [])
    monkeypatch.setenv("BIOS_REMOTE_INTERACTIVE", "false")
    monkeypatch.delenv("BIOS_BASIC_AUTH", raising=False)
    def no_provider(*args, **kwargs):
        raise AssertionError("This test must not contact a research provider")
    monkeypatch.setattr(routes, "client_factory", no_provider)
    monkeypatch.setattr(routes, "availability", lambda inbox: (True, ""))
    app = FastAPI()
    app.include_router(routes.router)
    return SimpleNamespace(client=TestClient(app), inbox=inbox, entities=entities, rows=rows, captured=captured)


def _reserve(workspace, company="company-a", token="request-token-000001"):
    return research.reserve(workspace.inbox, workspace.entities, company, token)[0]


def _finish(workspace, job, *, status="ready"):
    ready = deepcopy(job)
    ready.update(status=status, revision=job["revision"] + 1)
    for track in ready["tracks"]:
        track["status"] = "ready"
    ready["tracks"][0].update(
        sections=[{"heading": "Business finding", "paragraphs": [{"text": "The company identifies a nursery operation.", "source_urls": ["https://source.example.org/filing"]}]}],
        citations=[{"url": "https://source.example.org/filing", "title": "Filing", "reference_ids": ["web:1"]}])
    if status == "partial":
        ready["tracks"][-1]["status"] = "failed"
    state = research.load(workspace.inbox)
    state["jobs"][job["id"]] = ready
    research._save(workspace.inbox, state)
    return ready


def _cheap_assets(monkeypatch):
    monkeypatch.setattr(artifacts, "render", lambda job: {"html": b"<h1>Saved cited finding</h1>", "pdf": b"%PDF-fixture", "title": "Example report", "page_count": 1})


def test_get_only_reads_company_jobs_and_saved_reports_without_provider_or_writes(workspace, monkeypatch):
    own = _reserve(workspace)
    other = _reserve(workspace, "company-b", "request-token-000002")
    def no_mutation(*args, **kwargs):
        raise AssertionError("A GET must not start, check, publish or cancel research")
    for name in ("submit", "check", "cancel", "reserve"):
        monkeypatch.setattr(research, name, no_mutation)
    monkeypatch.setattr(artifacts, "publish", no_mutation)
    before = (workspace.inbox / research.FILENAME).read_bytes()
    assert workspace.client.get("/companies/company-a/reports").status_code == 200
    template, context = workspace.captured[-1]
    assert template == "company_deep_reports.html"
    assert [j["id"] for j in context["jobs"]] == [own["id"]]
    assert all(j["id"] != other["id"] for j in context["jobs"])
    assert (workspace.inbox / research.FILENAME).read_bytes() == before
    assert not (workspace.inbox / "finished_reports").exists()


def test_start_replays_same_request_or_existing_active_job_without_duplicate_submission(workspace, monkeypatch):
    submissions = []
    def submit(inbox, key, factory):
        submissions.append(key)
        return research.load(inbox)["jobs"][key]
    monkeypatch.setattr(research, "submit", submit)
    for token in ("request-token-000001", "request-token-000001", "request-token-000099"):
        response = workspace.client.post("/companies/company-a/reports/start", data={"token": token}, follow_redirects=False)
        assert response.status_code == 303
        assert response.headers["location"].startswith("/companies/company-a/reports#company-report-")
    jobs = research.load(workspace.inbox)["jobs"]
    assert len(jobs) == 1 and submissions == list(jobs)
    conflict = workspace.client.post("/companies/company-b/reports/start", data={"token": "request-token-000001"}, follow_redirects=False)
    assert conflict.status_code == 422 and len(submissions) == 1


@pytest.mark.parametrize("headers", [{"origin": "https://unrelated.example.org"}, {"sec-fetch-site": "cross-site"}])
def test_cross_site_posts_never_reserve_or_submit(workspace, headers):
    response = workspace.client.post("/companies/company-a/reports/start", data={"token": "request-token-000001"}, headers=headers)
    assert response.status_code == 403
    assert not workspace.inbox.exists()


def test_disabled_research_does_not_create_a_job_or_contact_provider(workspace, monkeypatch):
    monkeypatch.setattr(routes, "availability", lambda inbox: (False, "Company research is paused"))
    response = workspace.client.post("/companies/company-a/reports/start", data={"token": "request-token-000001"})
    assert response.status_code == 503 and not workspace.inbox.exists()


def test_authoring_off_and_unknown_company_cannot_run_reports(workspace, monkeypatch):
    assert workspace.client.get("/companies/not-a-company/reports").status_code == 404
    assert workspace.client.post("/companies/not-a-company/reports/start", data={"token": "request-token-000001"}).status_code == 404
    monkeypatch.setattr(main, "AUTHORING_MODE", False)
    assert workspace.client.get("/companies/company-a/reports").status_code == 404
    assert workspace.client.post("/companies/company-a/reports/start", data={"token": "request-token-000001"}).status_code == 403
    assert not workspace.inbox.exists()


@pytest.mark.parametrize("action", ["resume", "check", "recover", "cancel", "save"])
def test_company_cannot_act_on_another_companys_run(workspace, monkeypatch, action):
    job = _reserve(workspace, "company-b")
    def no_action(*args, **kwargs):
        raise AssertionError("Cross-company run must not reach a mutation or provider")
    for name in ("submit", "check", "cancel"):
        monkeypatch.setattr(research, name, no_action)
    monkeypatch.setattr(artifacts, "publish", no_action)
    before = (workspace.inbox / research.FILENAME).read_bytes()
    response = workspace.client.post(f"/companies/company-a/reports/{job['id']}/{action}", data={"revision": job["revision"]}, follow_redirects=False)
    assert response.status_code == 404
    assert (workspace.inbox / research.FILENAME).read_bytes() == before


@pytest.mark.parametrize("action", ["resume", "check", "recover", "cancel", "save"])
def test_stale_view_is_rejected_before_provider_or_publish(workspace, monkeypatch, action):
    job = _reserve(workspace)
    def no_action(*args, **kwargs):
        raise AssertionError("Stale revision must fail before a side effect")
    for name in ("submit", "check", "cancel"):
        monkeypatch.setattr(research, name, no_action)
    monkeypatch.setattr(artifacts, "publish", no_action)
    response = workspace.client.post(f"/companies/company-a/reports/{job['id']}/{action}", data={"revision": 999}, follow_redirects=False)
    assert response.status_code == 409


@pytest.mark.parametrize("status", ["ready", "partial"])
def test_explicit_check_automatically_saves_completed_cited_report(workspace, monkeypatch, status):
    job = _reserve(workspace)
    checked = []
    def check(inbox, key, factory, **kwargs):
        checked.append((key, kwargs))
        return _finish(workspace, job, status=status)
    monkeypatch.setattr(research, "check", check)
    _cheap_assets(monkeypatch)
    response = workspace.client.post(f"/companies/company-a/reports/{job['id']}/check", data={"revision": job["revision"]}, follow_redirects=False)
    assert response.status_code == 303 and len(checked) == 1
    root = workspace.inbox / "finished_reports"
    catalog = json.loads((root / "library.json").read_text())
    assert catalog["reports"][0]["id"] == job["id"]
    assert catalog["reports"][0]["company_ids"] == ["company-a"]
    assert (root / job["id"] / "report.pdf").read_bytes() == b"%PDF-fixture"


def test_manual_save_is_idempotent_and_redirects_to_existing_library_reader(workspace, monkeypatch):
    job = _finish(workspace, _reserve(workspace))
    _cheap_assets(monkeypatch)
    for _ in range(2):
        response = workspace.client.post(f"/companies/company-a/reports/{job['id']}/save", data={"revision": job["revision"]}, follow_redirects=False)
        assert response.status_code == 303
        assert response.headers["location"] == "/reports/library/" + job["id"]
    catalog = json.loads((workspace.inbox / "finished_reports/library.json").read_text())
    assert len(catalog["reports"]) == 1


def test_immediately_completed_provider_tracks_are_saved_without_needing_a_poll(workspace, monkeypatch):
    starts = []
    class ImmediateProvider:
        def start(self, prompt):
            starts.append(prompt)
            if "Prepare the executive summary" in prompt:
                text = json.dumps({"executive_summary": [{"text": "The company reports a nursery operation.", "source_urls": ["https://source.example.org/filing"]}],
                    "timeline": [{"date_label": "2025", "sort_date": "2025", "title": "Nursery disclosure", "text": "The company reports a nursery operation in 2025.", "source_urls": ["https://source.example.org/filing"], "kind": "announced"}]})
            else:
                text = json.dumps({"sections": [{"heading": "Public finding", "paragraphs": [{"text": "The company reports a nursery operation in 2025.", "source_urls": ["https://source.example.org/filing"]}]}]})
            return {"provider_id": "fixture-provider-" + str(len(starts)), "provider_status": "completed",
                    "citations": [{"url": "https://source.example.org/filing", "title": "Filing", "reference_ids": ["web:1"]}],
                    "text": text}
    monkeypatch.setattr(routes, "client_factory", lambda configuration: ImmediateProvider())
    _cheap_assets(monkeypatch)
    response = workspace.client.post("/companies/company-a/reports/start", data={"token": "immediate-provider-token"}, follow_redirects=False)
    assert response.status_code == 303 and len(starts) == 5
    job = next(iter(research.load(workspace.inbox)["jobs"].values()))
    assert job["status"] == "ready"
    catalog = workspace.inbox / "finished_reports/library.json"
    assert catalog.exists(), "A completed background submission must also reach Saved Reports."
    assert json.loads(catalog.read_text())["reports"][0]["id"] == job["id"]


def test_corrupt_history_is_a_visible_read_conflict_and_remains_unchanged(workspace):
    workspace.inbox.mkdir()
    state = workspace.inbox / research.FILENAME
    state.write_text('{"version":1,"jobs":[]}', encoding="utf8")
    before = state.read_bytes()
    response = workspace.client.get("/companies/company-a/reports")
    assert response.status_code == 409 and state.read_bytes() == before


def test_anonymous_remote_request_is_intercepted_by_existing_session_middleware(workspace, monkeypatch):
    monkeypatch.setenv("BIOS_REMOTE_INTERACTIVE", "true")
    monkeypatch.setenv("BIOS_REVIEW_USERNAME", "company-report-test")
    monkeypatch.setenv("BIOS_REVIEW_PASSWORD", "test-not-a-real-password")
    monkeypatch.setenv("BIOS_SESSION_SECRET", "company-report-test-session-secret-of-sufficient-length")
    full_client = TestClient(main.app)
    page = full_client.get("/companies/company-a/reports", follow_redirects=False)
    assert page.status_code == 302 and page.headers["location"].startswith("/login?next=")
    post = full_client.post("/companies/company-a/reports/start", data={"token": "request-token-000001"}, follow_redirects=False)
    assert post.status_code in {302, 401, 403}
    assert not workspace.inbox.exists()
