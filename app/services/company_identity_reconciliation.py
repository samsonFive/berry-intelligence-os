"""Non-mutating reconciliation inventory for an explicitly reviewed ID map.

The manifest contains hashes and JSON-pointer locations, not source bodies or
private profile values. It is a preservation receipt, never an apply operation.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from app.services.company_identity import explicit_mapping
from app.services.entity_identity import canonical_entity_id, load_identity_redirects


def _sha256(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _value_hash(value: Any) -> str:
    return _sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))


def _pointer(parts) -> str:
    return "/" + "/".join(str(part).replace("~", "~0").replace("/", "~1") for part in parts)


def _locations(value, mapping, path=()):
    if isinstance(value, dict):
        for key, child in value.items():
            if key in mapping:
                yield {"pointer": _pointer((*path, key)), "kind": "mapping_key", "retired_id": key,
                       "surviving_id": canonical_entity_id(key, redirects=mapping)}
            yield from _locations(child, mapping, (*path, key))
    elif isinstance(value, list):
        for position, child in enumerate(value):
            yield from _locations(child, mapping, (*path, position))
    elif isinstance(value, str) and value in mapping:
        yield {"pointer": _pointer(path), "kind": "exact_value", "retired_id": value,
               "surviving_id": canonical_entity_id(value, redirects=mapping)}


def _conflicts(value, mapping, path=()):
    if isinstance(value, dict):
        families = {}
        for key, child in value.items():
            canonical = canonical_entity_id(key, redirects=mapping)
            families.setdefault(canonical, {})[key] = _value_hash(child)
        for canonical, variants in families.items():
            if len(variants) > 1 and len(set(variants.values())) > 1:
                yield {"pointer": _pointer(path), "entity_id": canonical, "value_hashes_by_id": variants,
                       "disposition": "hold_for_review"}
        for key, child in value.items():
            yield from _conflicts(child, mapping, (*path, key))
    elif isinstance(value, list):
        for position, child in enumerate(value):
            yield from _conflicts(child, mapping, (*path, position))


def build_reconciliation_manifest(*, data_dir: Path, inbox_dir: Path,
                                  redirects: list[dict[str, Any]] | dict[str, str] | None = None) -> dict[str, Any]:
    """Inventory all JSON files in the named roots without writing any file.

    Nested IDs, map keys, profile history and per-account files are included.
    Non-JSON stores are explicitly listed as uninspected; this is not proof
    that arbitrary SQLite or external stores have no entity references.
    """
    data_dir, inbox_dir = Path(data_dir), Path(inbox_dir)
    decisions = load_identity_redirects(data_dir) if redirects is None else redirects
    if not isinstance(decisions, dict):
        for decision in decisions:
            if decision.get("state") not in {None, "", "confirmed_duplicate"}:
                raise ValueError("Reconciliation requires explicit confirmed-duplicate decisions")
    mapping = explicit_mapping(redirects=decisions)
    files, references, conflicts, errors, uninspected = [], [], [], [], []
    entities = {}
    for scope, root in (("data", data_dir), ("inbox", inbox_dir)):
        if not root.is_dir():
            errors.append({"scope": scope, "code": "missing_root"})
            continue
        resolved_root = root.resolve()
        for path in sorted(root.rglob("*")):
            relative = path.relative_to(root).as_posix()
            location = {"scope": scope, "path": relative}
            if path.is_symlink():
                uninspected.append({**location, "reason": "symlink_not_followed"})
                continue
            if not path.is_file():
                continue
            if not path.resolve().is_relative_to(resolved_root):
                uninspected.append({**location, "reason": "outside_named_root"})
                continue
            if path.suffix.lower() != ".json":
                uninspected.append({**location, "reason": "non_json_store"})
                continue
            try:
                before = path.stat()
                raw = path.read_bytes()
                after = path.stat()
            except OSError:
                errors.append({**location, "code": "unreadable_file"})
                continue
            files.append({**location, "sha256": _sha256(raw), "size_bytes": len(raw)})
            if before.st_size != after.st_size or before.st_mtime_ns != after.st_mtime_ns:
                errors.append({**location, "code": "changed_during_inventory"})
                continue
            try:
                payload = json.loads(raw.decode("utf-8-sig"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                errors.append({**location, "code": "invalid_json"})
                continue
            if scope == "data" and relative.startswith("entities/") and isinstance(payload, dict) and payload.get("id"):
                entities[str(payload["id"])] = payload
            references.extend({**location, **reference} for reference in _locations(payload, mapping))
            conflicts.extend({**location, **conflict} for conflict in _conflicts(payload, mapping))
    for old in mapping:
        survivor_id = canonical_entity_id(old, redirects=mapping)
        survivor, retired = entities.get(survivor_id), entities.get(old)
        if not survivor:
            errors.append({"retired_id": old, "surviving_id": survivor_id, "code": "missing_survivor"})
        elif retired and retired.get("entity_type") != survivor.get("entity_type"):
            errors.append({"retired_id": old, "surviving_id": survivor_id, "code": "different_entity_types"})
    # Hashes permit before/after comparisons without retaining source contents.
    return {"version": 1, "mode": "dry_run", "writes": False,
            "decisions": [{"retired_id": old, "surviving_id": canonical_entity_id(old, redirects=mapping)} for old in sorted(mapping)],
            "files": files, "references": references, "conflicts": conflicts,
            "errors": errors, "uninspected_files": uninspected,
            "requires_review": bool(conflicts or errors or uninspected),
            "summary": {"json_files": len(files), "exact_references": len(references),
                        "held_conflicts": len(conflicts), "errors": len(errors), "uninspected_files": len(uninspected)},
            "notes": ["No merge, rewrite or deletion was performed.",
                      "Hashes and exact reference locations do not authorize a merge.",
                      "External stores and non-JSON files require separate inventory before persisted reconciliation."]}


def compare_preservation(before: dict[str, Any], after: dict[str, Any]) -> dict[str, Any]:
    """Compare all inventoried JSON bytes, failing closed on incomplete reads."""
    left = {(row["scope"], row["path"]): row["sha256"] for row in before.get("files") or []}
    right = {(row["scope"], row["path"]): row["sha256"] for row in after.get("files") or []}
    changed = [{"scope": key[0], "path": key[1]} for key in sorted(left.keys() & right.keys()) if left[key] != right[key]]
    missing = [{"scope": key[0], "path": key[1]} for key in sorted(left.keys() - right.keys())]
    added = [{"scope": key[0], "path": key[1]} for key in sorted(right.keys() - left.keys())]
    json_preserved = not changed and not missing and not before.get("errors") and not after.get("errors")
    unverified = bool(before.get("uninspected_files") or after.get("uninspected_files"))
    return {"preserved": json_preserved and not unverified, "json_files_preserved": json_preserved,
            "changed": changed, "missing": missing, "added": added,
            "complete_json_inventory": not before.get("errors") and not after.get("errors"),
            "non_json_stores_unverified": unverified}
