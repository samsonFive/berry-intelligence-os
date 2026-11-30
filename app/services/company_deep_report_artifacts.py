"""Private, immutable company reports in the existing finished-report library."""
from datetime import date
from contextlib import contextmanager
from hashlib import sha256
from html import escape
from io import BytesIO
import json
import os
from pathlib import Path
import re

from app.services.analyst_state_io import atomic_json, serialized_write
from app.services.map_regions import public_source_url


@contextmanager
def catalog_lock(root):
    """Share the operator installer's lock across processes and app workers."""
    path = root / ".finished-report-install.lock"
    try:
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600)
    except FileExistsError as exc:
        raise ValueError("Another report is being saved. Try saving this completed run again shortly.") from exc
    owned = os.fstat(descriptor)
    try:
        os.write(descriptor, (str(os.getpid()) + "\n").encode("ascii"))
        os.fsync(descriptor)
        yield
    finally:
        os.close(descriptor)
        current = path.lstat()
        if (current.st_dev, current.st_ino) == (owned.st_dev, owned.st_ino):
            path.unlink()


def content(job):
    """Render only individually cited findings, never raw provider HTML."""
    sources = {}
    for source in job.get("citations", []):
        url = public_source_url(source.get("url"))
        if url:
            sources.setdefault(url, {"url": url, "title": str(source.get("title") or url)[:500]})
    sections = []
    used = {}
    for section in job.get("report_sections", []):
        paragraphs = []
        for row in section.get("paragraphs", []):
            urls = list(dict.fromkeys(row.get("source_urls") or []))
            text = row.get("text")
            if not isinstance(text, str) or not text.strip() or not urls or any(u not in sources for u in urls):
                continue
            for url in urls:
                used.setdefault(url, {**sources[url], "number": len(used) + 1})
            paragraphs.append({"text": text, "source_urls": urls})
        if paragraphs:
            sections.append({"heading": str(section.get("heading") or "Findings")[:220], "paragraphs": paragraphs})
    if not sections:
        raise ValueError("This run has no individually cited findings to save. Check its research results first.")
    return sections, used


def render(job):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import LETTER
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, CondPageBreak, PageBreak
    from pypdf import PdfReader
    from app.services.landscape_explorer_pdf import _register_fonts, _text

    sections, sources = content(job)
    _register_fonts()
    title = str(job["company"]["name"]) + " | Company research report"
    stamp = str(job.get("created_at") or "")[:10]
    status = "AI-assisted public research · Unreviewed" + (" · Partial research run" if job.get("status") != "ready" else "")
    styles = {
        "title": ParagraphStyle("CompanyDeepTitle", fontName="BINotoBold", fontSize=26, leading=32, textColor=colors.HexColor("#20382d"), spaceAfter=16),
        "heading": ParagraphStyle("CompanyDeepHeading", fontName="BINotoBold", fontSize=15, leading=20, textColor=colors.HexColor("#294f43"), spaceBefore=18, spaceAfter=10, keepWithNext=True),
        "body": ParagraphStyle("CompanyDeepBody", fontName="BINoto", fontSize=10, leading=15, leftIndent=12, spaceAfter=11),
        "meta": ParagraphStyle("CompanyDeepMeta", fontName="BINoto", fontSize=8, leading=12, textColor=colors.HexColor("#52635e"), spaceAfter=12),
        "source": ParagraphStyle("CompanyDeepSource", fontName="BINoto", fontSize=8, leading=12, spaceAfter=10, splitLongWords=True),
    }
    p = lambda txt, style: Paragraph(_text(txt), styles[style])
    story = [p("COMPANY RESEARCH", "meta"), p(title, "title"), p(stamp + " · " + status, "meta")]
    chunks = []
    for index, section in enumerate(sections, 1):
        story += [CondPageBreak(110), p(f"{index:02d}  {section['heading']}", "heading")]
        paragraphs = []
        for row in section["paragraphs"]:
            refs = " ".join(f'<a href="{escape(url, quote=True)}" color="#23596d">[{sources[url]["number"]}]</a>' for url in row["source_urls"])
            story.append(Paragraph(_text(row["text"]) + " " + refs, styles["body"]))
            paragraphs.append("<p>" + escape(row["text"]) + " " + re.sub(r' color="[^"]*"', "", refs) + "</p>")
        chunks.append(f'<section><span class="number">{index:02d}</span><h2>{escape(section["heading"])}</h2>' + "".join(paragraphs) + "</section>")
    story += [PageBreak(), p("Source references", "heading")]
    source_html = []
    for url, source in sources.items():
        label = f'[{source["number"]}] {source["title"]}'
        story.append(Paragraph(_text(label) + '<br/><a href="' + escape(url, quote=True) + '" color="#23596d">' + _text(url) + '</a>', styles["source"]))
        source_html.append('<li value="' + str(source["number"]) + '"><a href="' + escape(url, quote=True) + '">' + escape(source["title"]) + '</a><small>' + escape(url) + '</small></li>')
    output = BytesIO()
    def footer(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#bdcec5"))
        canvas.line(48, 34, LETTER[0]-48, 34)
        canvas.setFont("BINoto", 7)
        canvas.drawString(48, 22, "Company research | " + stamp)
        canvas.drawRightString(LETTER[0]-48, 22, str(doc.page))
        canvas.restoreState()
    SimpleDocTemplate(output, pagesize=LETTER, leftMargin=48, rightMargin=48, topMargin=45, bottomMargin=49, title=title, author="Berry Intelligence", invariant=1).build(story, onFirstPage=footer, onLaterPages=footer)
    pdf = output.getvalue()
    html = ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>' + escape(title) + '</title><style>'
            'body{max-width:900px;margin:45px auto;padding:0 24px;color:#20382d;font:16px/1.65 system-ui,sans-serif}h1{font-size:38px;line-height:1.2}h2{font-size:24px;margin-top:5px}section{margin:38px 0}section p{margin-left:18px}.number{color:#437466;font-weight:700;font-size:13px}a{color:#23596d}small{display:block;color:#52635e;overflow-wrap:anywhere}.meta{color:#52635e;font-size:13px}li{margin:14px 0}@media print{body{margin:0}section{break-inside:auto}h2{break-after:avoid}}'
            '</style><body><header><p class="number">COMPANY RESEARCH</p><h1>' + escape(title) + '</h1><p class="meta">' + escape(stamp + " · " + status) + '</p></header>' + ''.join(chunks) + '<section><h2>Source references</h2><ol>' + ''.join(source_html) + '</ol></section></body></html>')
    return {"html": html.encode(), "pdf": pdf, "page_count": len(PdfReader(BytesIO(pdf)).pages), "title": title}


@serialized_write
def publish(inbox_dir, job):
    """Add one immutable report; preserve every existing catalog entry/asset."""
    if job.get("status") not in {"ready", "partial"}:
        raise ValueError("Finish the research run before saving its report.")
    key = str(job.get("id") or "")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", key):
        raise ValueError("Invalid company report reference")
    root = Path(inbox_dir).resolve() / "finished_reports"
    root.mkdir(parents=True, exist_ok=True)
    if root.is_symlink() or root.resolve().parent != Path(inbox_dir).resolve():
        raise ValueError("Report storage is unavailable")
    with catalog_lock(root):
        return _publish_locked(root, job, key)


def _publish_locked(root, job, key):
    catalog_path = root / "library.json"
    if catalog_path.is_symlink():
        raise ValueError("Report catalog is unavailable")
    before = catalog_path.read_bytes() if catalog_path.exists() else None
    catalog = json.loads(before.decode("utf-8-sig")) if before is not None else {"reports": []}
    if (not isinstance(catalog, dict) or not isinstance(catalog.get("reports"), list)
            or any(not isinstance(row, dict) or not isinstance(row.get("id"), str) for row in catalog["reports"])
            or len({row["id"] for row in catalog["reports"]}) != len(catalog["reports"])):
        raise ValueError("Restore the existing report catalog before saving a new report")
    if any(r.get("id") == key for r in catalog["reports"]):
        return key
    assets = render(job)
    asset_dir = root / key
    asset_dir.mkdir(exist_ok=True)
    if asset_dir.is_symlink() or asset_dir.resolve().parent != root:
        raise ValueError("Report asset storage is unavailable")
    for ext in ("html", "pdf"):
        path = asset_dir / ("report." + ext)
        if path.is_symlink():
            raise ValueError("Report asset storage is unavailable")
        if path.exists():
            if sha256(path.read_bytes()).digest() != sha256(assets[ext]).digest():
                raise ValueError("A saved report asset differs; preserve it and start a new run")
        else:
            with path.open("xb") as stream:
                stream.write(assets[ext])
    published = str(job.get("updated_at") or job.get("created_at") or date.today().isoformat())[:10]
    date.fromisoformat(published)
    catalog["reports"].append({"id": key, "title": assets["title"], "subtitle": "AI-assisted public research · Unreviewed" + (" · Partial run" if job["status"] != "ready" else ""),
        "summary": "Company structures, people, varieties, rights, plantings and public developments with individual source references.",
        "published_date": published, "berry_id": "global", "page_count": assets["page_count"], "company_ids": [job["company"]["id"]],
        "files": {ext: key + "/report." + ext for ext in ("html", "pdf")}})
    if catalog_path.is_symlink() or (catalog_path.read_bytes() if catalog_path.exists() else None) != before:
        raise ValueError("The report catalog changed while saving. Try saving this completed run again.")
    atomic_json(catalog_path, catalog)
    return key
