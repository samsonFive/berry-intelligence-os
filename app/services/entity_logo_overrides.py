"""Analyst-managed company logo presentation overrides.

Overrides live in ``inbox/`` and never rewrite trusted entity or seed data.
Only public http(s) URLs or validated local raster images are accepted.
"""

from __future__ import annotations

import hashlib
import ipaddress
import json
import re
from copy import deepcopy
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


from app.services.analyst_state_io import atomic_json, serialized_write

SUBDIR = "entity_logos"
INDEX_NAME = "overrides.json"
MAX_LOGO_BYTES = 2 * 1024 * 1024
_SAFE_ID = re.compile(r"^[A-Za-z0-9._:-]+$")
_BLOCKED_HOSTS = {"localhost", "127.0.0.1", "0.0.0.0", "::1", "metadata.google.internal"}


class LogoOverrideError(ValueError):
    pass


def safe_entity_id(entity_id: str) -> str:
    value = str(entity_id or "").strip()
    if not value or not _SAFE_ID.fullmatch(value):
        raise LogoOverrideError("invalid entity id")
    return value


def _root(inbox_dir: Path) -> Path:
    return Path(inbox_dir) / SUBDIR


def _index_path(inbox_dir: Path) -> Path:
    return _root(inbox_dir) / INDEX_NAME


def _load_index(inbox_dir: Path, *, strict=False) -> dict[str, Any]:
    path = _index_path(inbox_dir)
    if not path.exists():
        return {}
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        if strict:
            raise LogoOverrideError("Logo history cannot be read; restore it before editing") from exc
        return {}
    if not isinstance(payload, dict):
        if strict:
            raise LogoOverrideError("Logo history cannot be read; restore it before editing")
        return {}
    return payload


def load_logo_choices(inbox_dir: Path) -> dict[str, dict[str, Any]]:
    """All current choices, including explicit Clear tombstones and history."""
    return {
        str(key): dict(value)
        for key, value in _load_index(inbox_dir).items()
        if isinstance(value, dict) and (value.get("url") or value.get("cleared"))
    }


def load_logo_overrides(inbox_dir: Path) -> dict[str, dict[str, Any]]:
    """Active URL rows only; old callers do not expose Clear tombstones."""
    return {key: value for key, value in load_logo_choices(inbox_dir).items()
            if value.get("url") and not value.get("cleared")}


def project_logo_overrides(choices, *, entities=None, redirects=None):
    """Resolve explicit aliases without discarding conflicting saved choices.

    A new canonical edit/clear resolves older alias choices. Historical
    ``updated_at`` alone does not claim an identity reconciliation decision.
    """
    from app.services.company_identity import alias_groups

    choices = choices or {}
    groups = alias_groups(entities, redirects)
    known = {member for members in groups.values() for member in members}
    groups.update({key: (key,) for key in choices if key not in known})
    result = {}

    def stamp(row):
        try:
            value = datetime.fromisoformat(str(row.get("updated_at") or ""))
            return value.timestamp() if value.tzinfo else float("-inf")
        except (TypeError, ValueError, OverflowError):
            return float("-inf")

    for canonical, members in groups.items():
        variants = {key: row for key in members if isinstance((row := choices.get(key)), dict)
                    and (row.get("url") or row.get("cleared") or row.get("identity_conflicts"))}
        if not variants:
            continue
        current = variants.get(canonical) or {}
        if len(variants) == 1 and current.get("identity_conflicts"):
            result[canonical] = deepcopy(current)
            continue
        explicit = bool(current.get("identity_resolution"))
        newer_alias = any(row.get("identity_resolution") and stamp(row) > stamp(current)
                          for key, row in variants.items() if key != canonical)
        urls = {key: "" if row.get("cleared") else str(row.get("url") or "") for key, row in variants.items()}
        if explicit and not newer_alias:
            result[canonical] = {**deepcopy(current), "identity_conflicts": {}}
        elif len(set(urls.values())) == 1:
            # All saved choices agree. Preserve the canonical row when present.
            selected = current or variants[sorted(variants)[0]]
            result[canonical] = {**deepcopy(selected), "identity_conflicts": {}}
        else:
            result[canonical] = {"url": "", "cleared": False, "identity_conflicts": urls}
    return result


def _record_choice(payload, entity_id, choice):
    previous = payload.get(entity_id)
    if previous is not None and not isinstance(previous, dict):
        raise LogoOverrideError("Logo history cannot be read; restore it before editing")
    previous = previous or {}
    history = previous.get("history") or []
    if not isinstance(history, list):
        raise LogoOverrideError("Logo history cannot be read; restore it before editing")
    history = deepcopy(history)
    if previous:
        history.append({key: deepcopy(value) for key, value in previous.items() if key != "history"})
    try:
        revision = int(previous.get("revision") or 0) + 1
    except (TypeError, ValueError) as exc:
        raise LogoOverrideError("Logo history cannot be read; restore it before editing") from exc
    row = {**choice, "updated_at": datetime.now(UTC).isoformat(timespec="microseconds"),
           "revision": revision, "identity_resolution": True, "history": history}
    payload[entity_id] = row
    return row


def _save(inbox_dir: Path, payload: dict[str, dict[str, Any]]) -> None:
    root = _root(inbox_dir)
    root.mkdir(parents=True, exist_ok=True)
    path = _index_path(inbox_dir)
    if path.exists():
        previous = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(previous, dict):
            raise LogoOverrideError("Logo history cannot be read; restore it before editing")
    atomic_json(path, payload)


def validate_logo_url(raw: str) -> str:
    value = str(raw or "").strip()
    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username or parsed.password:
        raise LogoOverrideError("logo URL must be a public http(s) URL")
    host = parsed.hostname.casefold()
    if host in _BLOCKED_HOSTS or host.endswith((".local", ".internal", ".localhost")):
        raise LogoOverrideError("logo URL host is not public")
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        return value
    if not address.is_global:
        raise LogoOverrideError("logo URL host is not public")
    return value


def _image_type(data: bytes) -> tuple[str, str]:
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png", "image/png"
    if data.startswith(b"\xff\xd8\xff"):
        return ".jpg", "image/jpeg"
    if data.startswith((b"GIF87a", b"GIF89a")):
        return ".gif", "image/gif"
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return ".webp", "image/webp"
    raise LogoOverrideError("logo must be PNG, JPEG, GIF, or WebP")


@serialized_write
def set_logo_url(inbox_dir: Path, entity_id: str, url: str) -> dict[str, Any]:
    entity_id = safe_entity_id(entity_id)
    url = validate_logo_url(url)
    payload = _load_index(inbox_dir, strict=True)
    row = _record_choice(payload, entity_id, {
        "url": url,
        "kind": "url",
    })
    _save(inbox_dir, payload)
    return row


@serialized_write
def set_logo_upload(inbox_dir: Path, entity_id: str, data: bytes) -> dict[str, Any]:
    entity_id = safe_entity_id(entity_id)
    if not data:
        raise LogoOverrideError("choose an image to upload")
    if len(data) > MAX_LOGO_BYTES:
        raise LogoOverrideError("logo image must be 2 MB or smaller")
    extension, media_type = _image_type(data)
    payload = _load_index(inbox_dir, strict=True)
    digest = hashlib.sha256(data).hexdigest()[:16]
    entity_dir = _root(inbox_dir) / entity_id
    entity_dir.mkdir(parents=True, exist_ok=True)
    filename = f"logo-{digest}{extension}"
    target = entity_dir / filename
    if target.exists():
        if target.read_bytes() != data:
            raise LogoOverrideError("Stored logo content differs; preserve it before uploading again")
    else:
        target.write_bytes(data)
    row = _record_choice(payload, entity_id, {
        "url": f"/entity-logos/{entity_id}/{filename}",
        "kind": "upload",
        "filename": filename,
        "media_type": media_type,
    })
    _save(inbox_dir, payload)
    return row


@serialized_write
def clear_logo_override(inbox_dir: Path, entity_id: str) -> None:
    entity_id = safe_entity_id(entity_id)
    payload = _load_index(inbox_dir, strict=True)
    _record_choice(payload, entity_id, {"url": "", "kind": "cleared", "cleared": True})
    _save(inbox_dir, payload)
    # Preserve previous uploads for recovery; only the current presentation mark is cleared.


def logo_override_url(inbox_dir: Path, entity_id: str) -> str:
    try:
        entity_id = safe_entity_id(entity_id)
    except LogoOverrideError:
        return ""
    return str((load_logo_overrides(inbox_dir).get(entity_id) or {}).get("url") or "")


def logo_file(inbox_dir: Path, entity_id: str, filename: str) -> tuple[Path, str]:
    entity_id = safe_entity_id(entity_id)
    if not re.fullmatch(r"logo-[a-f0-9]{16}\.(?:png|jpg|gif|webp)", str(filename or "")):
        raise LogoOverrideError("invalid logo filename")
    entity_dir = (_root(inbox_dir) / entity_id).resolve()
    target = (entity_dir / filename).resolve()
    if target.parent != entity_dir or not target.is_file():
        raise LogoOverrideError("logo not found")
    # Retained upload URLs are recovery/source references even after another
    # image is selected or Clear is used. Validate the content-addressed asset
    # itself, including old files saved before override history was introduced.
    if target.stat().st_size > MAX_LOGO_BYTES:
        raise LogoOverrideError("logo not found")
    data = target.read_bytes()
    try:
        extension, media_type = _image_type(data)
    except LogoOverrideError as exc:
        raise LogoOverrideError("logo not found") from exc
    if len(data) > MAX_LOGO_BYTES or filename != f"logo-{hashlib.sha256(data).hexdigest()[:16]}{extension}":
        raise LogoOverrideError("logo not found")
    return target, media_type
