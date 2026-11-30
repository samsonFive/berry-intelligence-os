from copy import deepcopy
from io import BytesIO

from lxml import html
from pypdf import PdfReader
import pytest

from app.services.company_report_editorial import (
    EDITORIAL_RULES, EDITORIAL_STANDARD_VERSION, canonical_timeline_date, card_parts, normalize_prose,
)
from app.services import company_report_layout as layout


@pytest.mark.parametrize("label,key,expected", [
    ("13 November 2025", "2025-11-13", "November 13, 2025"),
    ("2025-11-13", "2025-11-13", "November 13, 2025"),
    ("11/13/2025", "2025-11-13", "November 13, 2025"),
    ("04/05/2026", "2026-04-05", "April 5, 2026"),
    ("Nov. 2025", "2025-11", "November 2025"),
    ("Autumn 2014", "2014", "Fall 2014"),
    ("2014 onward", "2014", "2014 onward"),
    ("2017–2018", "2017", "2017–2018"),
    ("May 25–26, 2022", "2022-05-25", "May 25–26, 2022"),
    ("25-26 May 2022", "2022-05-25", "May 25–26, 2022"),
    ("June–August 2026", "2026-06", "June–August 2026"),
    ("30 September–2 October 2025", "2025-09-30", "September 30–October 2, 2025"),
    ("December 30, 2025–January 2, 2026", "2025-12-30", "December 30, 2025–January 2, 2026"),
    ("November 2025–February 2026", "2025-11", "November 2025–February 2026"),
    ("2024-02-29 – 2024-03-02", "2024-02-29", "February 29–March 2, 2024"),
])
def test_date_labels_preserve_real_precision_ranges_and_first_bound(label, key, expected):
    assert canonical_timeline_date(label, key) == expected


@pytest.mark.parametrize("label,key", [
    ("2025", "2025-01-01"), ("May 2022", "2022"),
    ("May 25–26, 2022", "2022-05-26"), ("May 25–26, 2022", "2022-05"),
    ("June–August 2026", "2026-07"), ("2017–2018", "2018"),
    ("February 29, 2025", "2025-02-29"), ("May 26–25, 2022", "2022-05-26"),
    ("November 2026–February 2026", "2026-11"), ("June 2026", "2026-13"),
    ("04/05/2026", "2026-05-04"), ("Autumnus 2014", "2014"),
    ("2025-00", "2025-00"), ("2025-01-00", "2025-01-00"),
])
def test_invalid_ambiguous_or_mismatched_dates_are_not_rewritten(label, key):
    assert canonical_timeline_date(label, key) is None
    assert layout.us_timeline_label({"date_label": label, "sort_date": key}) == label


def test_author_prose_uses_conservative_us_words_named_dates_and_iso_dates():
    original = "The programme catalogue lists colour at the centre in autumn 2024. Issued 13 November 2025; revised 2025-11-14."
    assert normalize_prose(original) == "The program catalog lists color at the center in fall 2024. Issued November 13, 2025; revised November 14, 2025."
    assert normalize_prose("Trials: 25–26 May 2022 and June–August 2026.") == "Trials: May 25–26, 2022 and June–August 2026."
    assert normalize_prose("Autumn 2014; Autumn Crisp; Autumnus 2014; Centre-Val de Loire.") == "Fall 2014; Autumn Crisp; Autumnus 2014; Centre-Val de Loire."
    assert normalize_prose("(autumn 2014; reviewed 13 November 2025)") == "(fall 2014; reviewed November 13, 2025)"
    assert normalize_prose("Reference [2025-11-13], reviewed (2025-11-14).") == "Reference [2025-11-13], reviewed (November 14, 2025)."


def test_quotes_protected_names_legal_names_urls_numbers_and_ids_remain_literal():
    original = ('Colour Centre Ltd lists the programme. “colour programme; 13 November 2025” '
                "and 'autumn catalogue' remain quotes. The grower's catalogue is labelled. "
                'https://example.org/catalogue/2025-11-13 ID 2025-11-13 application 2025-11-14 '
                '2025-11-13/A ZAR-012-220526 953e/QĐ-TTTV-QLG -$475,731 04/05/2026.')
    changed = normalize_prose(original)
    for literal in ['Colour Centre Ltd', '“colour programme; 13 November 2025”', "'autumn catalogue'", "grower's", 'https://example.org/catalogue/2025-11-13', 'ID 2025-11-13', 'application 2025-11-14', '2025-11-13/A', 'ZAR-012-220526', '953e/QĐ-TTTV-QLG', '-$475,731', '04/05/2026']:
        assert literal in changed
    assert "lists the program" in changed and "catalog is labeled" in changed
    assert normalize_prose("The colour programme.", ("colour programme",)) == "The colour programme."
    assert normalize_prose("colour centre ltd runs the programme.", ("Colour Centre Ltd",)) == "colour centre ltd runs the program."


@pytest.mark.parametrize("label", ["Original caption", "Original Spanish caption", "French caption", "Spanish excerpt", "Source caption"])
def test_explicit_original_caption_lines_are_literal_even_without_quotation_marks(label):
    original = label + ": colour programme; 13 November 2025"
    assert normalize_prose(original + "\nEnglish translation: The colour programme.") == original + "\nEnglish translation: The color program."
    assert normalize_prose(original + " English translation: The colour programme.") == original + " English translation: The color program."


@pytest.mark.parametrize("text,label,points", [
    ("Patent history: Cross in 2013; germination that fall.", "Patent history", ["Cross in 2013; germination that fall."]),
    ('“Colour: programme; trial” is the caption.', "", ['“Colour: programme; trial” is the caption.']),
    ('Post: Spanish: “fruta madura; lista para cosecha”.', "Post", ['Spanish: “fruta madura; lista para cosecha”.']),
    ('Facts: One fact.\nSecond fact; its clause stays attached.', "Facts", ['One fact.', 'Second fact; its clause stays attached.']),
    ('Facts: “first line\nsecond line”\n[code:\n123]\nPayment: -$475,731', "Facts", ['“first line\nsecond line”', '[code:\n123]', 'Payment: -$475,731']),
    ('Holder: Acme S. de R.L. de C.V.; its programme began in 2019.', "Holder", ['Acme S. de R.L. de C.V.; its programme began in 2019.']),
    ("Facts: Growers' records were filed.\nPayment: -$475,731", "Facts", ["Growers' records were filed.", "Payment: -$475,731"]),
    ("Transactions: -$475,731\n- $475,731\n- 5%", "Transactions", ["-$475,731", "- $475,731", "- 5%"]),
    ('Facts: "An escaped \\"quote\\"; unchanged"\nPayment: 50%', "Facts", ['"An escaped \\"quote\\"; unchanged"', 'Payment: 50%']),
])
def test_card_boundaries_follow_explicit_lines_not_punctuation(text, label, points):
    assert card_parts({"text": text}) == (label, points)


def test_shared_rules_are_general_and_require_coherent_items():
    assert EDITORIAL_STANDARD_VERSION
    assert "American English" in EDITORIAL_RULES and "JSON-escaped newlines" in EDITORIAL_RULES
    assert "Semicolons are punctuation" in EDITORIAL_RULES


def test_pdf_and_html_share_normalization_without_mutating_research_or_source_identity():
    url = "https://registry.example.org/catalogue/2025-11-13"
    source_title = "Colour programme — 13 November 2025"
    rows = [
        {"text": "Programme: The programme began 13 November 2025; its catalogue followed.", "source_urls": [url], "qualification": "The colour claim is labelled preliminary."},
        {"text": 'Caption: “colour programme; 13 November 2025”', "source_urls": [url]},
        {"text": "Values: Parent: 50%\nPayment: -$475,731", "source_urls": [url]},
    ]
    job = {"company": {"name": "Colour Centre Ltd", "aliases": ["colour programme"]}, "status": "ready", "created_at": "2026-11-30",
           "citations": [{"url": url, "title": source_title}], "report_sections": [{"heading": "Breeding programme", "paragraphs": rows}],
           "executive_summary": [rows[0], *rows], "timeline": [{**rows[0], "title": "The programme begins", "date_label": "13 November 2025", "sort_date": "2025-11-13", "kind": "observed"}]}
    before = deepcopy(job)
    result = layout.render(job)
    assert job == before
    document = html.fromstring(result["html"].decode())
    visible = " ".join(document.itertext())
    pdf = " ".join(page.extract_text() for page in PdfReader(BytesIO(result["pdf"])).pages)
    for text in ["Colour Centre Ltd", "Breeding program", "November 13, 2025", "its catalog followed", "The color claim is labeled preliminary.", source_title, "-$475,731"]:
        assert text in visible and text in pdf
    assert url in result["html"].decode()
    chapter = document.get_element_by_id("chapter-1")
    assert [point.text_content() for point in chapter.xpath('.//ul[@class="card-points"]/li')] == ["Parent: 50%", "Payment: -$475,731"]
    assert 'grid-column:1/-1' in result["html"].decode()
