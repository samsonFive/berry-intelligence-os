"""Stakeholder presentation layer — shell, search rank, and demo surfaces."""

from __future__ import annotations

from fastapi.testclient import TestClient
from app import main

from app.main import app
from app.services.global_search import SearchPools, search_global
from app.services.stakeholder_ui import compose_stakeholder_front, humanize_label


def test_humanize_role_and_identity_slugs() -> None:
    assert humanize_label("genetics_licensor") == "Genetics licensor"
    assert humanize_label("no_canonical_identity_match") == "Needs a human name decision"
    assert humanize_label("") == ""
    assert humanize_label("no_supported_source") == "No monitoring source"
    assert humanize_label("source_configured_never_run") == "Awaiting first check"


def test_compose_front_uses_trusted_when_top_stories_empty() -> None:
    trusted = {"id": "ev-1", "title": "Trusted item", "trust_label": "REVIEWED EVIDENCE"}
    composed = compose_stakeholder_front(
        {
            "top_stories": [],
            "sections": [{"key": "trusted_intelligence", "rows": [trusted]}],
            "worth_revisiting": [],
        }
    )
    assert composed["lead"]["id"] == "ev-1"
    assert composed["using_fallback"] is True
    assert composed["freshness_note"]


def test_today_uses_the_product_visual_system_briefing_shell() -> None:
    page = TestClient(app).get("/today?view=briefing")
    assert page.status_code == 200
    html = page.text
    assert 'class="glass-header"' in html
    assert 'class="v2-sidebar"' not in html
    for path, label in (("/app/landscape", "Landscape"), ("/app/briefing", "Briefing"), ("/workspaces", "Workspaces"), ("/app/learn", "Learn")):
        assert f'href="{path}"' in html and f'>{label}</a>' in html
    assert '<a href="/news"><b>News</b>' in html
    assert '<a href="/entities/company"><b>Companies</b>' in html
    assert 'href="/briefings"' in html
    assert ">Reports & Briefings</b>" in html
    assert 'href="/monitor"' in html
    assert "daily_briefing.css" in html
    assert 'data-pvs-slice="1"' in html
    assert "Coverage Pulse" in html
    assert "elapsed_ms" not in html
    assert "All berries" in html
    assert "Blueberry" in html
    assert "Raspberry" in html


def test_search_planasa_company_is_first_and_hides_latency() -> None:
    page = TestClient(app).get("/search", params={"q": "Planasa"})
    assert page.status_code == 200
    html = page.text
    assert " ms" not in html.split("result")[0]
    assert "elapsed_ms" not in html
    companies = html.split('data-search-group="companies"')[1].split("data-search-group=")[0]
    first_title = companies.split('sh-search-title')[1]
    assert "Planasa" in first_title or "Plantas de Navarra" in first_title


def test_search_newest_undated_entities_keep_exact_match_first() -> None:
    pools = SearchPools(
        entities=[
            {
                "id": "company-abb",
                "record_type": "entity",
                "entity_type": "company",
                "name": "ABB",
                "status": "active",
                "aliases": [],
                "description": "Investor note mentioning Planasa",
            },
            {
                "id": "company-planasa",
                "record_type": "entity",
                "entity_type": "company",
                "name": "Planasa",
                "status": "active",
                "aliases": ["Plantas de Navarra"],
                "description": "",
            },
        ]
    )
    payload = search_global("Planasa", pools, include_private=False, sort="newest")
    group = next(g for g in payload["groups"] if g["id"] == "companies")
    titles = [row["title"] for row in group["in_context"]]
    assert titles[0] == "Planasa"


def test_company_page_humanizes_roles() -> None:
    page = TestClient(app).get("/entities/company/company-planasa?view=legacy")
    assert page.status_code == 200
    html = page.text
    assert "genetics_licensor" not in html
    assert "Intelligence timeline" in html
    assert 'data-company-profile' in html
    assert 'data-company-intelligence' in html


def test_reports_empty_has_primary_build_action(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr(main, "INBOX_DIR", tmp_path)
    page = TestClient(app).get("/reports")
    assert page.status_code == 200
    assert "Build a report" in page.text
    assert "Blueberry genetics in Europe" in page.text
    builder = TestClient(app).get("/reports/new")
    assert builder.status_code == 200
    assert "What do you want to understand?" in builder.text
    assert "Interpret request" not in builder.text


def test_reports_new_prefills_manual_scope_from_morning_edition_handoff() -> None:
    """front_page.py's brief_handoff_query_string() links here with
    company_ids/geography_ids/variety_ids/berry -- GET must actually
    consume them (as hidden fields on the manual-scope form the existing
    "Preview scope" button submits), not silently ignore them."""
    page = TestClient(app).get(
        "/reports/new?company_ids=company-driscolls&geography_ids=geography-peru&variety_ids=variety-legacy&berry=blueberry"
    )
    assert page.status_code == 200
    html = page.text
    assert 'name="company_ids" value="company-driscolls"' in html
    assert 'name="geography_ids" value="geography-peru"' in html
    assert 'name="variety_ids" value="variety-legacy"' in html
    assert '<option value="berry-blueberry" selected>' in html
    assert "Prefilled from Today" in html


def test_reports_new_without_handoff_params_shows_no_prefill_note() -> None:
    page = TestClient(app).get("/reports/new")
    assert page.status_code == 200
    assert "Prefilled from Today" not in page.text


def test_analyst_shell_retains_specialist_work_destinations() -> None:
    page = TestClient(app).get("/brief")
    assert page.status_code == 200
    assert 'class="glass-header"' in page.text
    assert 'href="/operations"' in page.text
    assert 'href="/intake"' in page.text
    assert 'href="/queues/testing"' in page.text
    assert 'href="/review-ops/publications"' in page.text
