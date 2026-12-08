# The previous News workspace remains at /today?view=legacy; core defaults are covered in test_news_workspace.py.
"""Feed-first golden-path regressions across the Berry OS shell."""

from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app


ROUTES = (
    ("/today?view=legacy", "data-feed-first-today"),
    ("/following", "data-feed-first-following"),
    ("/people", "data-feed-first-people"),
    ("/saved", "data-personal-digest"),
    ("/digest", "data-personal-digest"),
    ("/statements", "data-feed-first-statements"),
    ("/week?view=feed", "data-feed-first-week"),
    ("/landscapes?view=feed", "data-feed-first-landscapes"),
    ("/research-ops", "data-feed-first-ops"),
    ("/settings", "data-feed-first-settings"),
    ("/entities/company/company-fall-creek-farm-and-nursery?tab=intelligence", "data-company-profile"),
)


def test_golden_path_routes_render_berry_os_shell():
    client = TestClient(app)
    for path, marker in ROUTES:
        page = client.get(path)
        assert page.status_code == 200, path
        assert marker in page.text, path
        if path in {"/saved", "/digest"}:
            assert "Personal Digest · Berry Intelligence" in page.text
            assert "/static/personal_digest.css" in page.text
        elif path == "/statements":
            assert "Statements — Berry Intelligence" in page.text
            assert "/static/personal_digest.css" in page.text
            assert "/static/intelligence_workspace.css" in page.text
            assert "statement-workspace" in page.text
        elif path.startswith("/entities/company/"):
            assert 'class="glass-header"' in page.text
            assert 'aria-label="Company sections"' in page.text
            assert 'data-company-intelligence' in page.text
            assert '/static/company_workspace.css' in page.text
        else:
            assert "Berry Intelligence OS" in page.text
            assert "data-feed-first" in page.text


def test_today_filter_query_restores_selected_controls():
    page = TestClient(app).get("/today?view=legacy&tier=tier1&crop=blueberry&state=unread&window=30d")
    assert page.status_code == 200
    assert "data-feed-first-today" in page.text
    assert 'value="tier1" selected' in page.text
    assert 'value="blueberry" selected' in page.text
    assert 'value="unread" selected' in page.text
    assert 'value="30d" selected' in page.text
    assert "data-facet-counts" in page.text
    assert "data-filter-chips" in page.text
    assert 'name="sort"' in page.text
    assert 'name="geography"' in page.text
    assert 'href="/settings"' in page.text
    assert "data-clear-filter" in page.text


def test_settings_describes_current_news_and_digest_controls():
    client = TestClient(app)
    settings = client.get("/settings")
    assert settings.status_code == 200
    assert "data-feed-first-settings" in settings.text
    assert 'class="glass-header"' in settings.text
    assert "newest publication first" in settings.text
    assert "Past 7 days" in settings.text
    assert "Year to date" in settings.text
    assert 'href="/digest"' in settings.text
    assert 'href="/operations"' in settings.text
    assert 'href="/guide"' in settings.text
    assert "Sort: rank" not in settings.text
    assert "Only thumbs-up extracts" not in settings.text
    guide = client.get("/guide")
    assert guide.status_code == 200
    assert "data-feed-first-settings" not in guide.text


def test_research_ops_health_has_no_secret_values():
    page = TestClient(app).get("/research-ops")
    assert page.status_code == 200
    assert "data-watch-coverage" in page.text
    assert "data-cluster-stats" in page.text
    assert "data-lane-errors" in page.text
    assert "One story once" in page.text
    assert "Watch coverage" in page.text
    assert "Today noise dropped" in page.text
    lowered = page.text.casefold()
    assert "bearer " not in lowered
    assert "sk-" not in page.text
    assert "api_key=" not in lowered
    assert "catchall_api_key" not in lowered


def test_default_company_and_old_dossiers_share_one_tabbed_profile():
    from lxml import html

    client = TestClient(app)
    base = "/entities/company/company-fall-creek-farm-and-nursery"
    default = client.get(base)
    assert default.status_code == 200
    assert "data-company-profile" in default.text
    assert "/static/company_workspace.css" in default.text
    assert html.fromstring(default.text).xpath('//nav[@class="company-tabs"]/a[@aria-current="page"]')[0].text_content().strip() == "Overview"
    assert 'href="/app/learn"' in default.text
    for view in ("dossier", "legacy"):
        redirected = client.get(f"{base}?view={view}&berry=blueberry", follow_redirects=False)
        assert redirected.status_code == 303
        assert redirected.headers["location"] == f"{base}?berry=blueberry&tab=intelligence"
        page = client.get(redirected.headers["location"])
        tree = html.fromstring(page.text)
        assert page.status_code == 200 and tree.xpath('//*[@data-company-profile]')
        assert tree.xpath('//nav[@class="company-tabs"]/a[@aria-current="page"]')[0].text_content().strip() == "Intelligence"
        assert tree.xpath('//*[@id="company-sources"]') and tree.xpath('//*[@id="intelligence-timeline"]')
        learning = tree.get_element_by_id("growing-profile").text_content()
        assert "Educational context" in learning and "not a competitive score" in learning
        assert '?view=dossier' not in page.text and '?view=legacy' not in page.text


def test_feed_nav_restores_full_landscape_and_learner_entry_points():
    client = TestClient(app)
    today = client.get("/today?view=legacy")
    assert 'href="/landscapes"' in today.text
    assert 'href="/app/landscape"' in today.text
    assert 'href="/app/learn"' in today.text
    assert '<a href="/news"><b>News</b>' in today.text
    assert 'href="/landscapes?view=feed"' not in today.text

    full = client.get("/landscapes")
    assert full.status_code == 200
    assert "Include sections" in full.text
    assert "Latest sources" in full.text
    legacy = client.get("/landscapes?view=legacy")
    assert legacy.status_code == 200
    assert "Executive readout" in legacy.text
    assert "Actors to watch" in legacy.text
    assert 'href="/landscapes?view=feed"' in full.text

    briefs = client.get("/landscapes?view=feed")
    assert "data-feed-first-landscapes" in briefs.text
    assert "Open full competitive landscape" in briefs.text


def test_restored_surfaces_use_berry_os_shell_and_dense_collections():
    client = TestClient(app)
    learn = client.get("/learn")
    assert "data-learn-workspace" in learn.text
    assert "data-personal-digest" in learn.text
    assert "learn-card-grid" in learn.text

    concept = client.get("/learn/firmness")
    assert "data-learn-workspace" in concept.text
    assert "learn-lesson-grid" in concept.text
    assert "When you see this in intelligence" in concept.text

    landscape = client.get("/landscapes")
    assert "data-landscape-workspace" in landscape.text
    assert "data-personal-digest" in landscape.text
    assert "landscape-table-wrap" in landscape.text
    assert "/static/landscape_workspace.css" in landscape.text
    blueberry = client.get("/landscapes/berries/blueberry")
    assert "data-berry-os-landscape" in blueberry.text
    assert "landscape-quick-nav" in blueberry.text

    for template in (
        "feed_first_week.html",
        "feed_first_landscapes.html",
    ):
        source = Path("app/templates", template).read_text(encoding="utf-8")
        assert "bos-dense-grid" in source

    statements = Path("app/templates/feed_first_statements.html").read_text(encoding="utf-8")
    assert "extends 'intelligence_workspace_base.html'" in statements
    assert "data-feed-first-statements" in statements
    assert "statement-grid" in statements
    assert "bos-shell" not in statements
    assert ".statement-grid" in client.get("/static/intelligence_workspace.css").text

    css = client.get("/static/berry_os.css").text
    assert ".bos-dense-grid" in css
    assert ".berry-os .bos-legacy-surface" in css
    assert "repeat(auto-fill, minmax(260px, 1fr))" in css
    assert "grid-template-columns: repeat(12, minmax(0, 1fr))" in css
    assert ".bos-canvas > section" in css
    assert ".bos-canvas > section > ul:not(.bos-dense-grid)" in css
    assert ".berry-os .bos-legacy-surface .entity-links" in css

    ops = client.get("/research-ops")
    assert ops.text.count("<section") >= 8
    settings = client.get("/settings")
    assert settings.text.count("<section") >= 3


def test_people_and_week_keep_honest_coverage_copy():
    client = TestClient(app)
    people = client.get("/people")
    assert "provider-unavailable" in people.text
    assert "discovery-only" in people.text
    week = client.get("/week")
    assert "data-feed-first-week" in week.text
    assert "Ask Berry OS" in week.text
    statements = client.get("/statements")
    assert "data-feed-first-statements" in statements.text
