"""Source parsing reuse preserves fresh bytes, errors, ownership and CRUD."""
from copy import deepcopy
import json
import os
from pathlib import Path

import pytest

from app.repositories.base import StorageError
from app.repositories.json.sources import JsonSourceRepository


def write(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rows, ensure_ascii=False) + "\n", encoding="utf-8")


def test_every_call_reads_current_bytes_but_unchanged_large_source_data_parses_once(tmp_path, monkeypatch):
    repo = JsonSourceRepository(tmp_path)
    rows = [{"id": "source-one", "label": "Orchard Journal", "body": "x" * 300_000,
             "linked_competitor_ids": ["company-one"]}]
    write(repo._path, rows)
    read_bytes, loads = Path.read_bytes, json.loads
    calls = {"read": 0, "parse": 0}
    def read(path):
        if path == repo._path:
            calls["read"] += 1
        return read_bytes(path)
    def parse(*args, **kwargs):
        calls["parse"] += 1
        return loads(*args, **kwargs)
    monkeypatch.setattr(Path, "read_bytes", read)
    monkeypatch.setattr(json, "loads", parse)
    first = repo.list()
    first[0]["linked_competitor_ids"].append("caller-mutation")
    first.clear()
    assert repo.list() == rows
    selected = repo.get("source-one")
    selected["linked_competitor_ids"].clear()
    assert repo.list(label="Orchard Journal") == rows
    assert calls == {"read": 4, "parse": 1}


def test_same_size_same_mtime_external_edit_and_atomic_replacement_are_immediate(tmp_path):
    repo = JsonSourceRepository(tmp_path)
    before = [{"id": "source-one", "label": "Before"}]
    changed = [{"id": "source-one", "label": "After!"}]
    write(repo._path, before)
    original = repo._path.stat()
    assert repo.list() == before
    write(repo._path, changed)
    assert repo._path.stat().st_size == original.st_size
    os.utime(repo._path, ns=(original.st_atime_ns, original.st_mtime_ns))
    assert repo.list() == changed
    replacement = repo._path.with_suffix(".replacement")
    write(replacement, before)
    os.utime(replacement, ns=(original.st_atime_ns, original.st_mtime_ns))
    os.replace(replacement, repo._path)
    assert repo.list() == before


@pytest.mark.parametrize("raw", [b"not JSON", b"\xef\xbb\xbf[]", b'["line\rbreak"]', b'["line\r\nbreak"]'])
def test_invalid_json_and_bom_preserve_old_errors_instead_of_cached_valid_rows(tmp_path, raw):
    repo = JsonSourceRepository(tmp_path)
    rows = [{"id": "source-one"}]
    write(repo._path, rows)
    assert repo.list() == rows
    repo._path.write_bytes(raw)
    with pytest.raises(json.JSONDecodeError) as original:
        json.loads(repo._path.read_text(encoding="utf-8"))
    with pytest.raises(StorageError) as current:
        repo.list()
    assert isinstance(current.value.__cause__, json.JSONDecodeError)
    assert str(current.value.__cause__) == str(original.value)
    assert current.value.__cause__.doc == original.value.doc
    write(repo._path, rows)
    assert repo.list() == rows


@pytest.mark.parametrize("raw", [b"\xff", '[]'.encode('utf-16')])
def test_invalid_utf8_keeps_the_original_unicode_error(tmp_path, raw):
    repo = JsonSourceRepository(tmp_path)
    write(repo._path, [{"id": "source-one"}])
    repo.list()
    repo._path.write_bytes(raw)
    with pytest.raises(UnicodeDecodeError) as original:
        repo._path.read_text(encoding="utf-8")
    with pytest.raises(UnicodeDecodeError) as current:
        repo.list()
    assert str(current.value) == str(original.value)


def test_read_errors_do_not_fall_back_to_cached_data(tmp_path, monkeypatch):
    repo = JsonSourceRepository(tmp_path)
    write(repo._path, [{"id": "source-one"}])
    repo.list()
    read_bytes = Path.read_bytes
    def denied(path):
        if path == repo._path:
            raise PermissionError("fixture denied")
        return read_bytes(path)
    monkeypatch.setattr(Path, "read_bytes", denied)
    with pytest.raises(StorageError) as error:
        repo.list()
    assert isinstance(error.value.__cause__, PermissionError)
    assert "fixture denied" in str(error.value)


def test_delete_reappear_newlines_and_two_entry_memory_bound(tmp_path):
    repo = JsonSourceRepository(tmp_path)
    for index in range(4):
        rows = [{"id": "source-one", "label": str(index)}]
        write(repo._path, rows)
        assert repo.list() == rows
    assert len(repo._parsed.rows) == 2
    assert repo._parsed.bytes <= 16_000_000
    repo._path.unlink()
    assert repo.list() == []
    assert repo.get("source-one") is None
    rows = [{"id": "source-new", "label": "Fresh source"}]
    encoded = json.dumps(rows, indent=2).encode("utf-8")
    for raw in [encoded.replace(b"\n", b"\r\n"), encoded.replace(b"\n", b"\r")]:
        repo._path.write_bytes(raw)
        assert repo.list() == rows


def test_cached_reads_preserve_crud_and_file_contents(tmp_path):
    repo = JsonSourceRepository(tmp_path)
    first = {"id": "source-one", "nested": {"values": [1]}}
    repo.create(first)
    assert repo.list() == [first]
    owned = repo.get("source-one")
    owned["nested"]["values"].append(2)
    assert repo.get("source-one") == first
    second = {"id": "source-two", "label": "Second"}
    repo.create(second)
    updated = {**second, "label": "Updated"}
    repo.update("source-two", updated)
    repo.delete("source-one")
    more = [{"id": "source-three"}, {"id": "source-four"}]
    repo.create_many(more)
    expected = [updated, *more]
    assert repo.list() == expected
    assert json.loads(repo._path.read_text(encoding="utf-8")) == expected
    assert not list(repo._path.parent.glob("*.tmp"))
    snapshot = deepcopy(expected)
    repo.list()[0]["label"] = "caller mutation"
    assert repo.list() == snapshot
