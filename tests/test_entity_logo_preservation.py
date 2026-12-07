"""Logo identity choices retain history and content-addressed recovery URLs."""
import base64
from copy import deepcopy
import hashlib
import json

import pytest

from app.services.entity_logo_overrides import (
    LogoOverrideError, clear_logo_override, load_logo_choices, load_logo_overrides,
    logo_file, project_logo_overrides, set_logo_upload, set_logo_url,
)


PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=")
REDIRECTS = {"company-old": "company-current"}


def _index(tmp_path, rows):
    path = tmp_path / "entity_logos/overrides.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rows), encoding="utf-8")
    return path


def test_alias_conflict_is_held_until_explicit_canonical_edit_or_clear(tmp_path):
    legacy = {"company-old": {"url": "https://example.com/old.png", "updated_at": "2026-12-01T00:00:00+00:00"},
              "company-current": {"url": "https://example.com/current.png", "updated_at": "2026-12-02T00:00:00+00:00"}}
    _index(tmp_path, legacy)
    held = project_logo_overrides(load_logo_choices(tmp_path), redirects=REDIRECTS)["company-current"]
    assert held["url"] == ""
    assert held["identity_conflicts"] == {key: row["url"] for key, row in legacy.items()}
    assert project_logo_overrides({"company-current": held}, redirects=REDIRECTS) == {"company-current": held}
    selected = set_logo_url(tmp_path, "company-current", "https://example.com/new.png")
    projected = project_logo_overrides(load_logo_choices(tmp_path), redirects=REDIRECTS)["company-current"]
    assert projected["url"] == selected["url"] and projected["identity_conflicts"] == {}
    clear_logo_override(tmp_path, "company-current")
    choices = load_logo_choices(tmp_path)
    assert "company-current" not in load_logo_overrides(tmp_path)
    assert load_logo_overrides(tmp_path)["company-old"] == legacy["company-old"]
    projected = project_logo_overrides(choices, redirects=REDIRECTS)["company-current"]
    assert projected["cleared"] is True and projected["url"] == "" and projected["identity_conflicts"] == {}
    assert project_logo_overrides({"company-current": projected}, redirects=REDIRECTS) == {"company-current": projected}
    assert choices["company-current"]["history"] == [legacy["company-current"], {key: value for key, value in selected.items() if key != "history"}]


def test_clear_with_no_canonical_override_prevents_old_alias_resurrection(tmp_path):
    set_logo_url(tmp_path, "company-old", "https://example.com/old.png")
    clear_logo_override(tmp_path, "company-current")
    raw = load_logo_choices(tmp_path)
    before = deepcopy(raw)
    projected = project_logo_overrides(raw, redirects=REDIRECTS)
    assert raw == before
    assert projected["company-current"]["url"] == ""
    assert projected["company-current"]["cleared"] is True
    assert "company-current" not in load_logo_overrides(tmp_path)
    assert "company-old" in load_logo_overrides(tmp_path)


def test_retained_upload_urls_remain_readable_after_replacement_and_clear(tmp_path):
    upload = set_logo_upload(tmp_path, "company-test", PNG)
    set_logo_url(tmp_path, "company-test", "https://example.com/replacement.png")
    path, media_type = logo_file(tmp_path, "company-test", upload["filename"])
    assert path.read_bytes() == PNG and media_type == "image/png"
    clear_logo_override(tmp_path, "company-test")
    path, media_type = logo_file(tmp_path, "company-test", upload["filename"])
    assert path.read_bytes() == PNG and media_type == "image/png"
    choices = load_logo_choices(tmp_path)
    assert choices["company-test"]["history"][0]["url"] == upload["url"]
    assert choices["company-test"]["history"][1]["url"] == "https://example.com/replacement.png"


def test_pre_history_retained_uploads_are_verified_by_content_not_active_choice(tmp_path):
    filename = f"logo-{hashlib.sha256(PNG).hexdigest()[:16]}.png"
    directory = tmp_path / "entity_logos/company-test"
    directory.mkdir(parents=True)
    (directory / filename).write_bytes(PNG)
    _index(tmp_path, {"company-test": {"url": "https://example.com/later.png", "kind": "url"}})
    assert logo_file(tmp_path, "company-test", filename)[0].read_bytes() == PNG
    (directory / filename).write_bytes(b"not an image")
    with pytest.raises(LogoOverrideError):
        logo_file(tmp_path, "company-test", filename)


def test_newer_explicit_alias_edit_is_not_silently_overwritten_by_older_resolution(tmp_path):
    set_logo_url(tmp_path, "company-current", "https://example.com/canonical.png")
    set_logo_url(tmp_path, "company-old", "https://example.com/later-alias.png")
    projected = project_logo_overrides(load_logo_choices(tmp_path), redirects=REDIRECTS)["company-current"]
    assert projected["url"] == "" and projected["identity_conflicts"]
    set_logo_url(tmp_path, "company-current", "https://example.com/resolved.png")
    projected = project_logo_overrides(load_logo_choices(tmp_path), redirects=REDIRECTS)["company-current"]
    assert projected["url"] == "https://example.com/resolved.png" and not projected["identity_conflicts"]


@pytest.mark.parametrize("action", ["url", "clear", "upload"])
def test_corrupt_logo_index_is_not_replaced_by_an_edit(tmp_path, action):
    path = _index(tmp_path, {})
    original = b'{"company-old":'
    path.write_bytes(original)
    with pytest.raises(LogoOverrideError, match="history"):
        if action == "url":
            set_logo_url(tmp_path, "company-current", "https://example.com/new.png")
        elif action == "clear":
            clear_logo_override(tmp_path, "company-current")
        else:
            set_logo_upload(tmp_path, "company-current", PNG)
    assert path.read_bytes() == original
