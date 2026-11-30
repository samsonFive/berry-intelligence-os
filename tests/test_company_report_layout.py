from io import BytesIO
from lxml import html
from pypdf import PdfReader

from app.services import company_report_layout as layout


def test_report_font_faces_remain_distinct_for_real_bold_and_italic_hierarchy():
    from reportlab.pdfbase import pdfmetrics
    layout.register_fonts()
    faces = [pdfmetrics.getFont(name).face.name for name in ("CompanyDisplay", "CompanyBody", "CompanyBold", "CompanyItalic")]
    assert len(set(faces)) == 4
    assert b"Bold" in faces[2] and b"Italic" in faces[3]


def test_private_document_policy_allows_embedded_fonts_without_external_or_script_access(tmp_path, monkeypatch):
    from app import main
    path = tmp_path / "report.html"
    path.write_text("<h1>Private report</h1>", encoding="utf8")
    monkeypatch.setattr(main, "_finished_report_or_404", lambda key: {"files": {"html": path}})
    response = main.finished_report_document("company-report-fixture")
    policy = response.headers["content-security-policy"]
    assert "font-src data:" in policy and "default-src 'none'" in policy
    assert "https:" not in policy and "script-src 'unsafe-inline'" not in policy


def test_summary_timeline_contents_pdf_bookmarks_and_source_links_are_consistent():
    url = "https://registry.example.org/record"
    past = {"text": "The registry issued the nursery certificate in 2019.", "source_urls": [url]}
    planned = {"text": "The company expects its new harvest in 2027.", "source_urls": [url]}
    job = {"id": "company-report-layout", "status": "ready", "company": {"id": "company-layout", "name": "Example Nursery"},
           "created_at": "2026-11-30T12:00:00Z", "citations": [{"url": url, "title": "Dated nursery disclosures"}],
           "report_sections": [{"heading": "Nursery history", "paragraphs": [past, planned]}],
           "executive_summary": [past, planned], "timeline": [
               {**past, "title": "Certificate issued", "date_label": "2019", "sort_date": "2019", "kind": "observed"},
               {**planned, "title": "Expected harvest", "date_label": "2027", "sort_date": "2027", "kind": "planned"}]}
    result = layout.render(job)
    reader = PdfReader(BytesIO(result["pdf"]))
    assert tuple(float(value) for value in reader.pages[0].mediabox[2:]) == (612.0, 792.0)
    pages = [page.extract_text() for page in reader.pages]
    assert "Executive summary" in pages[0] and past["text"] in pages[0]
    assert "November 30, 2026" in pages[0] and "2026-11-30" not in pages[0]
    assert "Contents" in pages[1] and "Nursery history" in pages[1]
    assert "Visual timeline" in pages[2] and "FUTURE EXPECTATION" in pages[2]
    assert "2019" in pages[2] and "2027" in pages[2]
    outlines = [row.title for row in reader.outline if not isinstance(row, list)]
    assert outlines == ["Executive summary", "Contents", "Visual timeline", "01  Nursery history", "Source references"]
    assert all(0 <= reader.get_destination_page_number(row) < len(pages) for row in reader.outline)
    links = [annotation.get_object() for page in reader.pages for annotation in page.get("/Annots", [])]
    assert sum("/Dest" in link for link in links) >= len(pages) + 4
    assert any(link.get("/A", {}).get("/URI") == url for link in links)
    document = html.fromstring(result["html"].decode())
    assert document.xpath('//nav[@aria-label="Contents"]//a[@href="#visual-timeline"]')
    assert document.get_element_by_id("visual-timeline").xpath('.//li[@class="planned"]')
    for key in ("executive-summary", "visual-timeline", "chapter-1", "source-references"):
        assert document.get_element_by_id(key) is not None
    assert result["page_count"] == len(pages)


def test_visible_us_date_preserves_internal_iso_values():
    original = "2026-11-30T12:34:56Z"
    assert layout.us_date(original) == "November 30, 2026"
    assert original == "2026-11-30T12:34:56Z"
    assert layout.us_timeline_label({"sort_date": "2025-11-13", "date_label": "13 November 2025"}) == "November 13, 2025"
    assert layout.us_timeline_label({"sort_date": "2025-11", "date_label": "Nov 2025"}) == "November 2025"
    assert layout.us_timeline_label({"sort_date": "2014", "date_label": "Autumn 2014"}) == "Fall 2014"


def test_unsupported_editorial_entries_do_not_enter_front_matter():
    source = "https://registry.example.org/record"
    row = {"text": "A cited company finding.", "source_urls": [source]}
    sections = [{"heading": "Findings", "paragraphs": [row]}]
    job = {"executive_summary": [{"text": "UNSUPPORTED", "source_urls": ["https://invented.example/"]}],
           "timeline": [{"text": "UNSUPPORTED", "source_urls": [], "date_label": "2025", "title": "Unknown", "kind": "observed"}]}
    summary, timeline = layout.front_matter(job, {source: {}}, sections)
    assert summary == [row] and timeline == []


def test_long_saved_timeline_entry_paginates_without_losing_its_text():
    url = "https://registry.example.org/long-record"
    text = "W" * 4000
    row = {"text": text, "source_urls": [url]}
    job = {"company": {"name": "Example Nursery"}, "status": "partial", "created_at": "2026-11-30",
           "citations": [{"url": url, "title": "Long public entry"}],
           "report_sections": [{"heading": "Long finding", "paragraphs": [row]}],
           "executive_summary": [{"text": "A source-linked nursery disclosure.", "source_urls": [url]}],
           "timeline": [{**row, "date_label": "2025", "sort_date": "2025", "title": "Long dated event", "kind": "observed"}]}
    result = layout.render(job)
    reader = PdfReader(BytesIO(result["pdf"]))
    all_text = "".join(p.extract_text() for p in reader.pages)
    assert "Long dated event (continued)" in all_text
    assert all_text.count("W") >= 8000


def test_findings_and_qualifications_have_distinct_preserved_reading_layers():
    url = "https://registry.example.org/record"
    main = {"text": "The registry lists the company as applicant.", "source_urls": [url], "role": "finding",
            "qualification": "An application is distinct from a granted right."}
    secondary = {"text": "The record does not state a planting area.", "source_urls": [url], "role": "qualification"}
    job = {"company": {"name": "Example Nursery"}, "status": "partial", "created_at": "2026-11-30",
           "citations": [{"url": url, "title": "Registry entry"}], "report_sections": [{"heading": "Variety application", "paragraphs": [main, secondary]}]}
    result = layout.render(job)
    document = html.fromstring(result["html"].decode())
    chapter = document.get_element_by_id("chapter-1")
    assert chapter.xpath('.//ul[@class="findings"]/li')
    notes = chapter.xpath('.//p[@class="qualification"]')
    assert [note.text_content() for note in notes] == [main["qualification"], secondary["text"] + " [1]"]
    reader = PdfReader(BytesIO(result["pdf"]))
    text = " ".join(page.extract_text() for page in reader.pages)
    assert main["text"] in text and main["qualification"] in text and secondary["text"] in text
    fonts = [str(font.get_object().get("/BaseFont", "")) for page in reader.pages for font in page.get("/Resources", {}).get("/Font", {}).get_object().values()]
    assert any("Italic" in name for name in fonts)


def test_compact_comparable_findings_use_cards_without_losing_any_statement():
    url = "https://registry.example.org/record"
    rows = [{"text": label + ": " + fact, "source_urls": [url]} for label, fact in (
        ("Ownership", "The registry lists a 50% direct interest."),
        ("Portfolio", "Two protected varieties appear in the record."),
        ("Planting", "The company announced an Oregon trial."),
        ("Supplier", "A nursery publicly listed the plant name."))]
    job = {"company": {"name": "Example Nursery"}, "status": "partial", "created_at": "2026-11-30",
           "citations": [{"url": url, "title": "Company records"}], "executive_summary": [rows[0], *rows],
           "report_sections": [{"heading": "Recorded company facts", "paragraphs": rows}]}
    result = layout.render(job)
    document = html.fromstring(result["html"].decode())
    chapter = document.get_element_by_id("chapter-1")
    assert len(chapter.xpath('.//article[@class="finding-card"]')) == 4
    assert len(document.get_element_by_id("executive-summary").xpath('.//article[@class="finding-card"]')) == 4
    reader = PdfReader(BytesIO(result["pdf"]))
    text = " ".join(page.extract_text() for page in reader.pages)
    for row in rows:
        label, fact = row["text"].split(": ", 1)
        assert label in text and fact in text and row["text"] in chapter.text_content()


def test_parallel_card_facts_use_bullets_and_preserve_negative_values():
    url = "https://registry.example.org/record"
    rows = [
        {"text": "Ownership: Parent: 50%\nAssociate: 50%\nOperating subsidiary: 100%", "source_urls": [url]},
        {"text": "Transactions: Loan payment: -$475,731\nSeparate loan: $54,105", "source_urls": [url]},
    ]
    job = {"company": {"name": "Example Nursery"}, "status": "partial", "created_at": "2026-11-30",
           "citations": [{"url": url, "title": "Company records"}], "report_sections": [{"heading": "Recorded values", "paragraphs": rows}]}
    result = layout.render(job)
    document = html.fromstring(result["html"].decode())
    points = document.get_element_by_id("chapter-1").xpath('.//ul[@class="card-points"]/li')
    assert [point.text_content() for point in points] == ["Parent: 50%", "Associate: 50%", "Operating subsidiary: 100%", "Loan payment: -$475,731", "Separate loan: $54,105"]
    reader = PdfReader(BytesIO(result["pdf"]))
    text = " ".join(page.extract_text() for page in reader.pages)
    assert "-$475,731" in text and "$54,105" in text and "100%" in text
