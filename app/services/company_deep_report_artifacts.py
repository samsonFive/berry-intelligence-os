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
            clean = {"text": text, "source_urls": urls}
            if row.get("role") in {"finding", "qualification"}:
                clean["role"] = row["role"]
            note = row.get("qualification")
            if isinstance(note, str) and note.strip() and len(note) <= 800:
                clean["qualification"] = note.strip()
            paragraphs.append(clean)
        if paragraphs:
            sections.append({"heading": str(section.get("heading") or "Findings")[:220], "paragraphs": paragraphs})
    if not sections:
        raise ValueError("This run has no individually cited findings to save. Check its research results first.")
    return sections, used


def render(job):
    from app.services.company_report_layout import render as render_editorial_report
    return render_editorial_report(job)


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
        "summary": "Executive summary, visual timeline and detailed company findings with clickable contents and individual source references.",
        "published_date": published, "berry_id": "global", "page_count": assets["page_count"], "company_ids": [job["company"]["id"]],
        "files": {ext: key + "/report." + ext for ext in ("html", "pdf")}})
    if catalog_path.is_symlink() or (catalog_path.read_bytes() if catalog_path.exists() else None) != before:
        raise ValueError("The report catalog changed while saving. Try saving this completed run again.")
    atomic_json(catalog_path, catalog)
    return key
