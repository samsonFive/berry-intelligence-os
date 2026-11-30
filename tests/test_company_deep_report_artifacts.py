"""Company exports preserve the report library and keep findings cited and inert."""
from copy import deepcopy
from html import unescape
from io import BytesIO
import json
from pathlib import Path
import re

import pytest
from pypdf import PdfReader

from app.services import company_deep_report_artifacts as artifacts


@pytest.fixture
def job():
    return {
        "id": "company-report-fixture", "status": "ready",
        "created_at": "2026-11-30T10:00:00+00:00", "updated_at": "2026-11-30T12:00:00+00:00",
        "company": {"id": "company-fixture", "name": "Example Berry & Nursery"},
        "citations": [{"url": "https://source.example.org/filing", "title": "Registry filing"}],
        "report_sections": [{"heading": "Company identity", "paragraphs": [
            {"text": "The registry identifies Example Berry as the applicant.", "source_urls": ["https://source.example.org/filing"]}
        ]}],
    }


@pytest.fixture
def cheap_render(monkeypatch):
    calls = []
    def render(value):
        calls.append(deepcopy(value))
        return {"html": b"<html>cited report</html>", "pdf": b"%PDF-fixture", "title": "Example report", "page_count": 2}
    monkeypatch.setattr(artifacts, "render", render)
    return calls


@pytest.mark.parametrize("unsafe", ["javascript:alert(1)", "file:///private.txt", "https://user:secret@source.example.org/x", "http://127.0.0.1/x", "http://10.0.0.1/x"])
def test_unsafe_and_unlisted_sources_cannot_support_a_saved_finding(job, unsafe):
    job["citations"].append({"url": unsafe, "title": "Unsafe"})
    job["report_sections"][0]["paragraphs"] += [
        {"text": "Unsafe claim must not appear.", "source_urls": [unsafe]},
        {"text": "Invented source must not appear.", "source_urls": ["https://invented.example.org/"]},
        {"text": "Uncited claim must not appear.", "source_urls": []},
    ]
    original = deepcopy(job)
    sections, sources = artifacts.content(job)
    assert job == original
    assert list(sources) == ["https://source.example.org/filing"]
    assert len(sections[0]["paragraphs"]) == 1


def test_rendered_html_and_pdf_contain_the_same_accepted_findings_and_source_links(job):
    job["company"]["name"] = 'Berry <script>alert("name")</script>'
    job["citations"][0]["title"] = '<img src=x onerror="alert(1)"> Registry & title'
    job["report_sections"][0]["heading"] = '<script>heading</script>'
    accepted = [f"Finding {i:02d}: José Rodríguez reports a nursery planting; the statement remains a company claim." for i in range(26)]
    accepted.append('Literal <script>alert("body")</script> & text remains inert.')
    job["report_sections"][0]["paragraphs"] = [
        {"text": text, "source_urls": ["https://source.example.org/filing"]} for text in accepted
    ] + [{"text": "UNSUPPORTED_SENTINEL", "source_urls": ["https://unknown.example.org/"]}]
    original = deepcopy(job)
    result = artifacts.render(job)
    document = result["html"].decode()
    reader = PdfReader(BytesIO(result["pdf"]))
    pdf_text = re.sub(r"\s+", " ", " ".join(p.extract_text() for p in reader.pages))
    from lxml import html
    visible_html = " ".join(html.fromstring(document).itertext())
    words = lambda value: re.sub(r"\W+", " ", value).strip()
    assert job == original and result["page_count"] == len(reader.pages) >= 2
    for text in accepted:
        assert words(text) in words(visible_html)
        assert words(text) in words(pdf_text)
    assert "UNSUPPORTED_SENTINEL" not in document + pdf_text
    assert '<script>' not in document and '<img src=x' not in document
    assert '&lt;script&gt;' in document and '&lt;img' in document
    chapter = html.fromstring(document).get_element_by_id("chapter-1")
    assert len(chapter.xpath('.//a[@href="https://source.example.org/filing"]')) == len(accepted)
    uri_links = [annotation.get_object().get("/A", {}).get("/URI") for page in reader.pages for annotation in page.get("/Annots", [])]
    assert "https://source.example.org/filing" in uri_links


def test_report_without_any_valid_source_supported_findings_cannot_render(job):
    job["citations"] = []
    with pytest.raises(ValueError, match="cited findings"):
        artifacts.render(job)


def test_existing_operator_lock_is_preserved_and_no_assets_are_written(tmp_path, job, cheap_render):
    root = tmp_path / "finished_reports"
    root.mkdir()
    lock = root / ".finished-report-install.lock"
    lock.write_bytes(b"operator-owned\n")
    with pytest.raises(ValueError, match="Another report"):
        artifacts.publish(tmp_path, job)
    assert lock.read_bytes() == b"operator-owned\n"
    assert not (root / job["id"]).exists() and not cheap_render


def test_noncooperating_catalog_change_is_preserved_without_lost_updates(tmp_path, job, monkeypatch):
    root = tmp_path / "finished_reports"
    root.mkdir()
    path = root / "library.json"
    path.write_text('{"reports":[]}', encoding="utf8")
    changed = '{"reports":[{"id":"concurrent-report","title":"Keep me"}]}'
    def render(value):
        path.write_text(changed, encoding="utf8")
        return {"html": b"<html>finding</html>", "pdf": b"%PDF-fixture", "title": "Report", "page_count": 1}
    monkeypatch.setattr(artifacts, "render", render)
    with pytest.raises(ValueError, match="catalog changed"):
        artifacts.publish(tmp_path, job)
    assert path.read_text() == changed
    assert not (root / ".finished-report-install.lock").exists()


def test_pdf_assets_are_deterministic_for_safe_recovery_after_interruption(job):
    first, second = artifacts.render(job), artifacts.render(job)
    assert first["pdf"] == second["pdf"] and first["html"] == second["html"]


def test_publish_appends_without_changing_existing_reports_assets_or_metadata(tmp_path, job, cheap_render):
    root = tmp_path / "finished_reports"
    root.mkdir()
    old = {"id": "older-report", "title": "Prior finding", "custom": {"keep": True}, "files": {"html": "older.html", "pdf": "older.pdf"}}
    (root / "older.html").write_bytes(b"old immutable html")
    (root / "older.pdf").write_bytes(b"old immutable pdf")
    (root / "library.json").write_text(json.dumps({"reports": [old], "edition": "preserve-me"}), encoding="utf8")
    before = {name: (root / name).read_bytes() for name in ("older.html", "older.pdf")}
    assert artifacts.publish(tmp_path, job) == job["id"]
    catalog = json.loads((root / "library.json").read_text())
    assert catalog["reports"][0] == old and catalog["edition"] == "preserve-me"
    assert len(catalog["reports"]) == 2
    assert catalog["reports"][1]["company_ids"] == [job["company"]["id"]]
    assert {name: (root / name).read_bytes() for name in before} == before
    saved = {path: path.read_bytes() for path in root.rglob("*") if path.is_file()}
    assert artifacts.publish(tmp_path, job) == job["id"]
    assert len(cheap_render) == 1
    assert {path: path.read_bytes() for path in root.rglob("*") if path.is_file()} == saved


@pytest.mark.parametrize("payload", ['{"reports":', '[]', '{"reports":{}}', '{"reports":[null]}'])
def test_damaged_catalog_fails_visibly_without_replacing_it(tmp_path, job, cheap_render, payload):
    root = tmp_path / "finished_reports"
    root.mkdir()
    catalog = root / "library.json"
    catalog.write_text(payload, encoding="utf8")
    with pytest.raises(ValueError):
        artifacts.publish(tmp_path, job)
    assert catalog.read_text() == payload
    assert not (root / job["id"]).exists()
    assert not cheap_render


@pytest.mark.parametrize("key", ["../outside", "../../escape", "/absolute", "a/b", "a\\b", "C:escape", "..", "UPPERCASE", ""])
def test_report_id_cannot_escape_private_asset_directory(tmp_path, job, cheap_render, key):
    job["id"] = key
    with pytest.raises(ValueError, match="reference"):
        artifacts.publish(tmp_path, job)
    assert not (tmp_path / "finished_reports").exists() and not cheap_render


@pytest.mark.parametrize("status", ["requested", "running", "failed", "cancelled", "submission_uncertain"])
def test_only_completed_or_partial_findings_can_be_published(tmp_path, job, cheap_render, status):
    job["status"] = status
    with pytest.raises(ValueError, match="Finish"):
        artifacts.publish(tmp_path, job)
    assert not list(tmp_path.iterdir())


def test_existing_different_asset_is_never_overwritten(tmp_path, job, cheap_render):
    asset_dir = tmp_path / "finished_reports" / job["id"]
    asset_dir.mkdir(parents=True)
    html = asset_dir / "report.html"
    html.write_bytes(b"previous authored version")
    with pytest.raises(ValueError, match="differs"):
        artifacts.publish(tmp_path, job)
    assert html.read_bytes() == b"previous authored version"
    assert not (asset_dir.parent / "library.json").exists()


@pytest.mark.parametrize("target", ["root", "catalog", "asset_dir", "asset_file"])
def test_symbolic_links_cannot_redirect_report_writes(tmp_path, job, cheap_render, target):
    outside = tmp_path / "other-runtime"
    outside.mkdir()
    sentinel = outside / "sentinel"
    sentinel.write_bytes(b"preserved")
    inbox = tmp_path / "inbox"
    inbox.mkdir()
    root = inbox / "finished_reports"
    try:
        if target == "root":
            root.symlink_to(outside, target_is_directory=True)
        else:
            root.mkdir()
            if target == "catalog":
                (root / "library.json").symlink_to(sentinel)
            elif target == "asset_dir":
                (root / job["id"]).symlink_to(outside, target_is_directory=True)
            else:
                (root / job["id"]).mkdir()
                (root / job["id"] / "report.html").symlink_to(sentinel)
    except OSError as exc:
        pytest.skip(f"This Windows account cannot create test symlinks: {exc}")
    with pytest.raises(ValueError, match="storage|catalog"):
        artifacts.publish(inbox, job)
    assert sentinel.read_bytes() == b"preserved"
    assert sorted(p.name for p in outside.iterdir()) == ["sentinel"]
