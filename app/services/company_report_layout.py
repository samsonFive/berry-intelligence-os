"""Reference-inspired editorial layout with real PDF and HTML navigation."""
import base64
from datetime import date
from html import escape
from io import BytesIO
from pathlib import Path
from threading import RLock

from app.services.company_report_editorial import canonical_timeline_date, card_parts, normalize_prose

_FONTS = Path(__file__).resolve().parents[1] / "assets/pdf-fonts/company-reports"
_LOCK = RLock()
TEAL, BERRY, CREAM, INK = "#0093B4", "#D54C7F", "#FFF1E0", "#231F20"


def _text(value):
    """Escape literal report text and select existing CJK fonts, without rewriting punctuation."""
    runs, current, font = [], [], None
    for character in str("" if value is None else value):
        code = ord(character)
        target = ("HeiseiMin-W3" if 0x3040 <= code <= 0x30FF else "HYSMyeongJo-Medium" if 0xAC00 <= code <= 0xD7AF else
                  "STSong-Light" if 0x3400 <= code <= 0x9FFF else None)
        if target != font and current:
            text = escape("".join(current))
            runs.append(text if font is None else f'<font name="{font}">{text}</font>')
            current = []
        current.append(character); font = target
    if current:
        text = escape("".join(current))
        runs.append(text if font is None else f'<font name="{font}">{text}</font>')
    return "".join(runs)


def us_date(value):
    """Visible U.S. date; storage and chronology sort keys remain ISO."""
    try:
        parsed = date.fromisoformat(str(value or "")[:10])
    except ValueError:
        return str(value or "")
    months = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
    return f"{months[parsed.month-1]} {parsed.day}, {parsed.year}"


def us_timeline_label(row):
    label = str(row.get("date_label") or "")
    return canonical_timeline_date(label, row.get("sort_date")) or label


def register_fonts():
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from app.services.landscape_explorer_pdf import _register_fonts
    _register_fonts()
    with _LOCK:
        if "CompanyDisplay" not in pdfmetrics.getRegisteredFontNames():
            for name, filename in (("CompanyDisplay", "Montserrat-Bold.ttf"), ("CompanyBody", "OpenSans-Regular.ttf"), ("CompanyBold", "OpenSans-Bold.ttf"), ("CompanyItalic", "OpenSans-Italic.ttf")):
                pdfmetrics.registerFont(TTFont(name, str(_FONTS / filename)))
            pdfmetrics.registerFontFamily("CompanyBody", normal="CompanyBody", bold="CompanyBold", italic="CompanyItalic", boldItalic="CompanyBold")


def front_matter(job, sources, sections):
    def supported(row):
        return (isinstance(row, dict) and isinstance(row.get("text"), str) and row["text"].strip()
                and isinstance(row.get("source_urls"), list) and row["source_urls"]
                and all(isinstance(url, str) and url in sources for url in row["source_urls"]))
    summary = [row for row in job.get("executive_summary", [])[:10] if supported(row)]
    # Older/partial saved runs retain their actual cited findings. No new
    # conclusion or chronology is invented to fill missing editorial fields.
    if not summary:
        summary = [p for section in sections for p in section["paragraphs"] if p.get("role") != "qualification"][:5]
    timeline = [row for row in job.get("timeline", [])[:16] if supported(row)
                and isinstance(row.get("date_label"), str) and isinstance(row.get("title"), str)
                and row.get("kind") in {"observed", "announced", "planned", "allegation"}]
    timeline = [{**row, "date_label": us_timeline_label(row)} for row in timeline]
    return summary, sorted(timeline, key=lambda row: str(row.get("sort_date") or ""))


def render(job):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import LETTER
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, PageBreak, CondPageBreak, Flowable, Table, TableStyle
    from reportlab.platypus.tableofcontents import TableOfContents
    from pypdf import PdfReader
    from app.services.company_deep_report_artifacts import content

    register_fonts()
    sections, sources = content(job)
    company = job["company"]
    protected = [company.get("name"), company.get("legal_name"), *company.get("aliases", []),
                 *(source["title"] for source in sources.values())]
    def editorial_row(row):
        clean = {**row, "text": normalize_prose(row["text"], protected)}
        if row.get("qualification"):
            clean["qualification"] = normalize_prose(row["qualification"], protected)
        if "title" in row:
            clean["title"] = normalize_prose(row["title"], protected)
        return clean
    sections = [{**section, "heading": normalize_prose(section["heading"], protected),
                 "paragraphs": [editorial_row(row) for row in section["paragraphs"]]} for section in sections]
    summary, timeline = front_matter(job, sources, sections)
    summary, timeline = [editorial_row(row) for row in summary], [editorial_row(row) for row in timeline]
    name = str(job["company"]["name"])
    title = name + " | Company research report"
    stamp = us_date(job.get("created_at"))
    status = "AI-assisted public research · Unreviewed" + (" · Partial run" if job.get("status") != "ready" else "")
    teal, berry, cream, ink = [colors.HexColor(x) for x in (TEAL, BERRY, CREAM, INK)]
    styles = {
        "title": ParagraphStyle("CompanyTitle", fontName="CompanyDisplay", fontSize=30, leading=35, textColor=ink, spaceAfter=13),
        "heading": ParagraphStyle("CompanyHeading", fontName="CompanyDisplay", fontSize=18, leading=23, textColor=teal, spaceBefore=15, spaceAfter=10, keepWithNext=True),
        "subhead": ParagraphStyle("CompanySubhead", fontName="CompanyBold", fontSize=10.5, leading=14, spaceAfter=6, textColor=ink, keepWithNext=True),
        "lead": ParagraphStyle("CompanyLead", fontName="CompanyBody", fontSize=12, leading=18, spaceAfter=13, textColor=ink),
        "body": ParagraphStyle("CompanyBody", fontName="CompanyBody", fontSize=10, leading=14.5, spaceAfter=9, textColor=ink),
        "finding": ParagraphStyle("CompanyFinding", fontName="CompanyBody", fontSize=10.2, leading=15, spaceAfter=10, textColor=ink, leftIndent=14, bulletIndent=0, bulletFontName="CompanyBody", bulletFontSize=8),
        "summary": ParagraphStyle("CompanySummary", fontName="CompanyBody", fontSize=10.2, leading=15, spaceAfter=11, textColor=ink, leftIndent=29, bulletIndent=0, bulletFontName="CompanyDisplay", bulletFontSize=12, bulletColor=berry),
        "qualification": ParagraphStyle("CompanyQualification", fontName="CompanyItalic", fontSize=8.6, leading=12, leftIndent=25, rightIndent=7, spaceBefore=1, spaceAfter=11, textColor=colors.HexColor("#6B6367"), backColor=colors.HexColor("#F8F4EF"), borderPadding=(5, 7, 5, 8)),
        "meta": ParagraphStyle("CompanyMeta", fontName="CompanyItalic", fontSize=7.8, leading=11, spaceAfter=9, textColor=colors.HexColor("#777075")),
        "source": ParagraphStyle("CompanySource", fontName="CompanyBody", fontSize=8, leading=11.5, spaceAfter=9, splitLongWords=True),
        "number": ParagraphStyle("CompanyNumber", fontName="CompanyDisplay", fontSize=14, leading=18, textColor=berry),
        "card": ParagraphStyle("CompanyCard", fontName="CompanyBody", fontSize=9.8, leading=14, spaceAfter=5, textColor=ink),
        "card_point": ParagraphStyle("CompanyCardPoint", fontName="CompanyBody", fontSize=9.8, leading=14, spaceAfter=4, textColor=ink, leftIndent=10, bulletIndent=0, bulletFontSize=7.5),
        "card_note": ParagraphStyle("CompanyCardNote", fontName="CompanyItalic", fontSize=8.4, leading=11.5, spaceBefore=5, spaceAfter=0, textColor=colors.HexColor("#6B6367")),
    }
    p = lambda text, style="body": Paragraph(_text(text), styles[style])
    def refs(urls, pdf=True):
        return " ".join('<a href="' + escape(url, quote=True) + ('" color="' + TEAL if pdf else '') + '">[' + str(sources[url]["number"]) + ']</a>' for url in dict.fromkeys(urls))
    def finding(row, style="body", bullet=None, inline_note=False):
        markup = _text(row["text"]) + " " + refs(row["source_urls"])
        if inline_note and row.get("qualification"):
            markup += '<br/><font name="CompanyItalic" size="8.6" color="#6B6367">' + _text(row["qualification"]) + '</font>'
        return Paragraph(markup, styles[style], bulletText=bullet)
    def note(row):
        return [p(row["qualification"], "qualification")] if row.get("qualification") else []
    def html_finding(row, tag="p"):
        content = '<' + tag + '>' + escape(row["text"]) + ' ' + refs(row["source_urls"], False)
        suffix = ''
        if row.get("qualification"):
            suffix = '<p class="qualification">' + escape(row["qualification"]) + '</p>'
        return content + (suffix if tag == "li" else '') + '</' + tag + '>' + (suffix if tag != "li" else '')
    def card_blocks(row):
        label, points = card_parts(row)
        blocks = [Paragraph('<b>' + _text(label) + ':</b>', styles["card"])] if label else []
        if len(points) > 1:
            blocks.extend(Paragraph(_text(point), styles["card_point"], bulletText="•") for point in points)
            blocks.append(Paragraph(refs(row["source_urls"]), styles["meta"]))
        else:
            blocks.append(Paragraph(_text(points[0]) + " " + refs(row["source_urls"]), styles["card"]))
        if row.get("qualification"):
            blocks.append(p(row["qualification"], "card_note"))
        return blocks
    def card_grid(rows):
        data = []
        for index in range(0, len(rows), 2):
            cells = []
            for row in rows[index:index+2]:
                cells.append(card_blocks(row))
            data.append([cells[0], "", cells[1] if len(cells) > 1 else ""])
        table = Table(data, colWidths=[(doc.width-12)/2, 12, (doc.width-12)/2], hAlign="LEFT", spaceAfter=12)
        commands = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10), ("TOPPADDING", (0, 0), (-1, -1), 9), ("BOTTOMPADDING", (0, 0), (-1, -1), 9)]
        for index in range(len(data)):
            if index == len(data)-1 and len(rows) % 2:
                commands.extend([("SPAN", (0, index), (2, index)),
                                 ("BACKGROUND", (0, index), (2, index), colors.HexColor("#FFF7ED")),
                                 ("LINEABOVE", (0, index), (2, index), 1.5, teal),
                                 ("LINEBELOW", (0, index), (2, index), 6, colors.white)])
                continue
            for column in (0, 2):
                if data[index][column]:
                    commands.extend([("BACKGROUND", (column, index), (column, index), colors.HexColor("#FFF7ED")), ("LINEABOVE", (column, index), (column, index), 1.5, teal), ("LINEBELOW", (column, index), (column, index), 6, colors.white)])
        table.setStyle(TableStyle(commands))
        return table
    def html_card(row):
        label, points = card_parts(row)
        text = '<strong>' + escape(label) + ':</strong> ' if label else ''
        if len(points) > 1:
            text += '<ul class="card-points">' + ''.join('<li>' + escape(point) + '</li>' for point in points) + '</ul><p class="card-refs">' + refs(row["source_urls"], False) + '</p>'
        else:
            text += '<p>' + escape(points[0]) + ' ' + refs(row["source_urls"], False) + '</p>'
        if row.get("qualification"):
            text += '<p class="qualification">' + escape(row["qualification"]) + '</p>'
        return '<article class="finding-card">' + text + '</article>'
    def heading(label, key):
        para = p(label, "heading")
        para.nav_key, para.nav_label = key, label
        return para

    output = BytesIO()
    class Document(BaseDocTemplate):
        def afterFlowable(self, flowable):
            key = getattr(flowable, "nav_key", "")
            if key:
                self.canv.bookmarkPage(key)
                self.canv.addOutlineEntry(flowable.nav_label, key, level=0, closed=False)
                if key != "contents":
                    self.notify("TOCEntry", (0, escape(flowable.nav_label), self.page, key))
    doc = Document(output, pagesize=LETTER, leftMargin=43, rightMargin=43, topMargin=46, bottomMargin=45,
                   title=title, author="Berry Intelligence", pageCompression=1, invariant=1)
    def page_chrome(canvas, document):
        width, height = LETTER
        canvas.saveState()
        canvas.setFillColor(cream)
        canvas.rect(0, height-29, width, 29, fill=1, stroke=0)
        canvas.setFillColor(teal)
        canvas.rect(0, height-29, 8, 29, fill=1, stroke=0)
        canvas.setFont("CompanyBold", 7)
        canvas.setFillColor(ink)
        canvas.drawString(43, height-18, (name[:70] + " / COMPANY RESEARCH").upper())
        canvas.setFont("CompanyBody", 7)
        canvas.drawRightString(width-43, height-18, stamp)
        canvas.setStrokeColor(berry)
        canvas.setLineWidth(1.1)
        canvas.line(43, 32, width-43, 32)
        canvas.setFillColor(teal)
        canvas.drawString(43, 20, "Contents")
        canvas.linkRect("", "contents", (43, 16, 84, 28), relative=0, thickness=0)
        canvas.setFillColor(ink)
        canvas.drawRightString(width-43, 20, str(document.page))
        canvas.restoreState()
    doc.addPageTemplates(PageTemplate(id="company", frames=[Frame(43, 45, doc.width, doc.height, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)], onPage=page_chrome))
    story = [p("COMPANY BRIEF / " + stamp, "meta"), p(name, "title"), p(status, "meta"), heading("Executive summary", "executive-summary")]
    compact_summary = len(summary) > 2 and all(len(row["text"]) <= 500 and len(row.get("qualification") or "") <= 260 for row in summary[1:])
    for index, row in enumerate(summary):
        if index == 0:
            story.append(finding(row, "lead"))
            story.extend(note(row))
        elif not compact_summary:
            story.append(finding(row, "summary", bullet=f"{index:02d}"))
            story.extend(note(row))
    if compact_summary:
        story.append(card_grid(summary[1:]))
    story += [PageBreak(), heading("Contents", "contents"), p("Read the executive summary and timeline for the main findings. Follow the chapter links for detail and individual source references.", "body")]
    toc = TableOfContents()
    toc.levelStyles = [ParagraphStyle("CompanyContents", fontName="CompanyBody", fontSize=10.5, leading=17, textColor=ink, spaceBefore=7, leftIndent=0, rightIndent=15)]
    story += [toc, PageBreak(), heading("Visual timeline", "visual-timeline")]
    kind_labels = {"observed": "RECORDED EVENT", "announced": "COMPANY ANNOUNCEMENT", "planned": "FUTURE EXPECTATION", "allegation": "ALLEGATION / FILING"}

    class TimelineEvent(Flowable):
        def __init__(self, row, body=None, continued=False):
            super().__init__()
            self.row = row
            self.body_override, self.continued = body, continued
        def wrap(self, width, height):
            self.width = width
            self.date = p(self.row["date_label"], "subhead")
            title = self.row["title"] + (" (continued)" if self.continued else "")
            self.title = Paragraph(_text(title) + " " + refs(self.row["source_urls"]), styles["subhead"])
            self.label = p(kind_labels[self.row["kind"]], "meta")
            self.body = self.body_override if self.body_override is not None else finding(self.row, inline_note=True)
            self.dh = self.date.wrap(76, height)[1]
            self.th = self.title.wrap(width-124, height)[1]
            self.lh = self.label.wrap(width-124, height)[1]
            self.bh = self.body.wrap(width-124, height)[1]
            self.height = max(self.dh+28, self.th+self.lh+self.bh+30)
            return width, self.height
        def split(self, width, height):
            self.wrap(width, height)
            room = height - self.th - self.lh - 30
            if room < styles["body"].leading * 2:
                return []
            parts = self.body.split(width-124, room)
            if len(parts) < 2:
                return []
            return [TimelineEvent(self.row, parts[0], self.continued), TimelineEvent(self.row, parts[1], True)]
        def draw(self):
            canvas = self.canv
            canvas.saveState()
            canvas.setFillColor(colors.HexColor("#EEE9E4"))
            canvas.roundRect(102, 5, self.width-102, self.height-10, 4, fill=1, stroke=0)
            canvas.setFillColor(colors.HexColor("#FFF7ED"))
            canvas.roundRect(100, 7, self.width-102, self.height-10, 4, fill=1, stroke=0)
            canvas.setStrokeColor(teal)
            canvas.setLineWidth(2)
            if self.row["kind"] == "planned":
                canvas.setDash(3, 3)
            canvas.line(88, 0, 88, self.height)
            canvas.setDash()
            canvas.setFillColor(berry if self.row["kind"] in {"planned", "allegation"} else teal)
            canvas.circle(88, self.height-17, 4.4, fill=1, stroke=0)
            self.date.drawOn(canvas, 0, self.height-self.dh-10)
            y = self.height-10
            for part, ph in ((self.title, self.th), (self.label, self.lh), (self.body, self.bh)):
                y -= ph
                part.drawOn(canvas, 108, y)
                y -= 3
            canvas.restoreState()
    if timeline:
        story.append(p("Recorded history, source-described development and dated commercial announcements. Planned events remain expectations; court allegations remain attributed claims.", "meta"))
        story.extend(TimelineEvent(row) for row in timeline)
    else:
        story.append(p("This saved run does not contain a completed chronology.", "meta"))
    story.append(PageBreak())
    navigation = [("executive-summary", "Executive summary"), ("visual-timeline", "Visual timeline")]
    html_details = []
    for index, section in enumerate(sections, 1):
        key = "chapter-" + str(index)
        navigation.append((key, section["heading"]))
        story += [CondPageBreak(105), heading(f"{index:02d}  {section['heading']}", key)]
        body_html = []
        pending_cards = []
        def flush_cards():
            if len(pending_cards) >= 2:
                story.append(card_grid(pending_cards))
                body_html.append('<div class="finding-grid">' + ''.join(html_card(row) for row in pending_cards) + '</div>')
            elif pending_cards:
                row = pending_cards[0]
                story.append(finding(row, "finding", bullet="•"))
                story.extend(note(row))
                body_html.append('<ul class="findings">' + html_finding(row, "li") + '</ul>')
            pending_cards.clear()
        for row in section["paragraphs"]:
            secondary = row.get("role") == "qualification"
            if not secondary and len(row["text"]) <= 360 and len(row.get("qualification") or "") <= 260:
                pending_cards.append(row)
                continue
            flush_cards()
            story.append(finding(row, "qualification" if secondary else "finding", bullet=None if secondary else "•"))
            story.extend(note(row))
            if secondary:
                body_html.append('<p class="qualification">' + escape(row["text"]) + ' ' + refs(row["source_urls"], False) + '</p>')
            else:
                body_html.append('<ul class="findings">' + html_finding(row, "li") + '</ul>')
        flush_cards()
        html_details.append('<section id="' + key + '"><span class="section-number">' + f"{index:02d}" + '</span><h2>' + escape(section["heading"]) + '</h2>' + ''.join(body_html) + '</section>')
    story += [PageBreak(), heading("Source references", "source-references")]
    navigation.append(("source-references", "Source references"))
    source_html = []
    for url, source in sources.items():
        label = f'[{source["number"]}] {source["title"]}'
        story.append(Paragraph(_text(label) + '<br/><a href="' + escape(url, quote=True) + '" color="' + TEAL + '">' + _text(url) + '</a>', styles["source"]))
        source_html.append('<li value="' + str(source["number"]) + '"><a href="' + escape(url, quote=True) + '">' + escape(source["title"]) + '</a><small>' + escape(url) + '</small></li>')
    doc.multiBuild(story)
    pdf = output.getvalue()
    fonts = ''.join('@font-face{font-family:' + family + ';font-weight:' + weight + ';font-style:' + font_style + ';src:url(data:font/ttf;base64,' + base64.b64encode((_FONTS / filename).read_bytes()).decode() + ')}' for family, weight, font_style, filename in (("ReportDisplay", "700", "normal", "Montserrat-Bold.ttf"), ("ReportBody", "400", "normal", "OpenSans-Regular.ttf"), ("ReportBody", "700", "normal", "OpenSans-Bold.ttf"), ("ReportBody", "400", "italic", "OpenSans-Italic.ttf")))
    css = fonts + '''
      :root{--teal:#0093b4;--berry:#d54c7f;--cream:#fff1e0;--ink:#231f20}*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;color:var(--ink);font:16px/1.6 ReportBody,system-ui,sans-serif}a{color:#007d98}header{background:var(--cream);border-top:8px solid var(--teal);padding:35px max(24px,calc((100% - 1000px)/2))}h1,h2{font-family:ReportDisplay,system-ui,sans-serif;font-weight:700;line-height:1.2}h1{font-size:42px;margin:5px 0 15px}h2{font-size:26px;color:var(--teal);margin:7px 0 20px}.meta,small{font-size:12px;color:#5e5a5c}small{display:block;overflow-wrap:anywhere}.report{display:grid;grid-template-columns:220px minmax(0,780px);max-width:1060px;margin:0 auto;gap:30px;padding:25px 20px}nav{position:sticky;top:20px;align-self:start;max-height:90vh;overflow:auto;font-size:13px}nav a{display:block;padding:5px 0}nav summary{font-weight:700;color:var(--ink)}section{scroll-margin-top:20px;margin-bottom:45px}.section-number{color:var(--berry);font-family:ReportDisplay;font-size:13px}#executive-summary > p:first-of-type{font-size:20px;line-height:1.5}#executive-summary ol{padding-left:26px}#executive-summary li{padding:7px 0}.timeline{list-style:none;padding:0}.timeline li{display:grid;grid-template-columns:95px 1fr;gap:20px;padding-bottom:23px;position:relative}.timeline .event{border-left:2px solid var(--teal);padding-left:22px;position:relative}.timeline .event:before{content:"";position:absolute;left:-5px;top:7px;width:8px;height:8px;border-radius:50%;background:var(--berry)}.timeline .planned .event{border-left-style:dashed}.timeline time{font-weight:700;font-size:13px}.timeline h3{margin:0 0 4px;font-size:17px}.timeline p{margin:7px 0 0}.timeline small{font-size:10px;letter-spacing:.06em}#source-references li{padding:6px 0}footer{font-size:12px;border-top:1px solid var(--berry);padding-top:15px}@media(max-width:760px){.report{display:block;padding:20px}nav{position:static;max-height:240px;background:var(--cream);padding:12px;margin-bottom:28px}h1{font-size:32px}.timeline li{grid-template-columns:74px 1fr;gap:10px}.timeline .event{padding-left:15px}}@media print{nav{display:none}.report{display:block}header{padding:0;background:white}h2{break-after:avoid}a{text-decoration:none}section{margin-bottom:25px}}
    '''
    css += '.meta{font-style:italic;color:#777075}.findings{padding-left:24px;margin:10px 0 16px}.findings li{padding-left:5px}.findings li::marker{color:var(--teal)}.qualification{font-size:13px;font-style:italic;line-height:1.5;color:#6b6367;background:#f8f4ef;margin:5px 4px 16px 24px;padding:8px 12px;box-shadow:1px 2px 4px #ded8d333}.timeline{position:relative}.timeline:before{content:"";position:absolute;left:105px;top:0;bottom:23px;width:2px;background:var(--teal)}.timeline .event{border:0;background:#fff7ed;padding:12px 17px;box-shadow:2px 3px 5px #ded8d355}.timeline .event:before{left:-14px;top:18px}.timeline .planned .event{border:1px dashed var(--berry)}.timeline small{font-style:italic}.timeline .qualification{margin:8px 0 0}@media(max-width:760px){.timeline:before{left:74px}.timeline .event{padding:10px 12px}.timeline .event:before{left:-14px}}'
    css += '.finding-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin:14px 0 22px}.finding-card{background:#fff7ed;border-top:2px solid var(--teal);padding:14px 16px;box-shadow:1px 2px 4px #ded8d333}.finding-card strong{font-family:ReportDisplay;font-size:15px}.finding-card p{margin:7px 0;font-size:15px}.finding-card .qualification{font-size:12px;margin:8px 0 0;padding:0;background:none;box-shadow:none}@media(max-width:600px){.finding-grid{grid-template-columns:1fr}}'
    css += '.card-points{padding-left:17px;margin:9px 0}.card-points li{margin:5px 0}.card-points li::marker{color:var(--teal)}.finding-card .card-refs{font-size:11px;margin-top:7px}'
    css += '.finding-grid>.finding-card:last-child:nth-child(odd){grid-column:1/-1}'
    summary_html = (html_finding(summary[0]) + ('<div class="finding-grid">' + ''.join(html_card(row) for row in summary[1:]) + '</div>' if compact_summary else '<ol>' + ''.join(html_finding(row, "li") for row in summary[1:]) + '</ol>')) if summary else ""
    timeline_html = ''.join('<li class="' + row["kind"] + '"><time>' + escape(row["date_label"]) + '</time><div class="event"><h3>' + escape(row["title"]) + '</h3><small>' + kind_labels[row["kind"]] + '</small>' + html_finding(row) + '</div></li>' for row in timeline)
    html = ('<!doctype html><html lang="en-US"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>' + escape(title) + '</title><style>' + css + '</style><body><header><p class="section-number">COMPANY BRIEF / ' + escape(stamp) + '</p><h1>' + escape(name) + '</h1><p class="meta">' + escape(status) + '</p></header><div class="report"><nav aria-label="Contents"><details open><summary>Contents</summary>' + ''.join('<a href="#' + key + '">' + escape(label) + '</a>' for key, label in navigation) + '</details></nav><main><section id="executive-summary"><span class="section-number">START HERE</span><h2>Executive summary</h2>' + summary_html + '</section><section id="visual-timeline"><h2>Visual timeline</h2><ol class="timeline">' + timeline_html + '</ol></section>' + ''.join(html_details) + '<section id="source-references"><h2>Source references</h2><ol>' + ''.join(source_html) + '</ol></section><footer><a href="#executive-summary">Back to executive summary</a></footer></main></div></body></html>')
    return {"html": html.encode(), "pdf": pdf, "page_count": len(PdfReader(BytesIO(pdf)).pages), "title": title}
