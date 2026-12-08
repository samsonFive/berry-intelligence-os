"""Read-only projections of explicit company identity decisions.

These helpers never infer sameness and never save account state. Keep the raw
files and their history; use a projection only for presentation and matching.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime
from typing import Any, Iterable

from app.services.entity_identity import canonical_entity_id, merged_into_id


def _index(entities):
    return entities if isinstance(entities, dict) else {
        str(row["id"]): row for row in (entities or []) if row.get("id")
    }


def explicit_mapping(entities=None, redirects=None) -> dict[str, str]:
    """Validate explicit decisions, refusing conflicting targets and cycles."""
    mapping: dict[str, str] = {}
    rows = ({"retired_id": old, "surviving_id": new} for old, new in redirects.items()) if isinstance(redirects, dict) else (redirects or [])
    decisions = [(str(row.get("retired_id") or ""), str(row.get("surviving_id") or "")) for row in rows]
    decisions += [(str(key), merged_into_id(row)) for key, row in _index(entities).items() if merged_into_id(row)]
    for old, new in decisions:
        if not old or not new:
            continue
        if old == new:
            raise ValueError("An identity cannot redirect to itself")
        if old in mapping and mapping[old] != new:
            raise ValueError(f"Conflicting identity decisions for {old}")
        mapping[old] = new
    for start in mapping:
        seen = set()
        current = start
        while current in mapping:
            if current in seen:
                raise ValueError("Identity redirects contain a cycle")
            seen.add(current)
            current = mapping[current]
    return mapping


def canonical_ids(values: Iterable[Any], *, entities=None, redirects=None) -> list[str]:
    """Resolve explicit aliases, preserving first canonical occurrence order."""
    index = _index(entities)
    mapping = explicit_mapping(index, redirects)
    return list(dict.fromkeys(
        resolved for value in values
        if (resolved := canonical_entity_id(str(value or ""), entities=index, redirects=mapping))
    ))


def alias_groups(entities=None, redirects=None) -> dict[str, tuple[str, ...]]:
    """Return canonical ID -> canonical and retired IDs, from explicit data only."""
    index = _index(entities)
    mapping = explicit_mapping(index, redirects)
    groups: dict[str, set[str]] = {}
    for value in set(index) | set(mapping) | set(mapping.values()):
        canonical = canonical_entity_id(value, entities=index, redirects=mapping)
        groups.setdefault(canonical, {canonical}).add(value)
    return {key: (key, *sorted(values - {key})) for key, values in groups.items()}


def project_state(state: dict[str, Any], *, entities=None, redirects=None) -> dict[str, Any]:
    """Canonical display/matching state without modifying any original value.

    Latest explicit personal actions apply across retired IDs. Without such an
    action, preserve favorites/list membership and hold conflicting tier values.
    The original per-ID values remain in the raw file and conflict metadata.
    """
    index = _index(entities)
    mapping = explicit_mapping(index, redirects)
    resolve = lambda value: canonical_entity_id(str(value or ""), entities=index, redirects=mapping)
    projected = deepcopy(state)
    conflicts = deepcopy(state.get("identity_conflicts") or [])
    histories = state.get("entity_mark_history") or []
    latest: dict[tuple[str, str, str], dict[str, Any]] = {}
    for action in histories:
        if not isinstance(action, dict) or not action.get("entity_id"):
            continue
        kind = str(action.get("action") or "")
        key = (resolve(action["entity_id"]), "membership" if kind in {"join", "leave"} else kind,
               str(action.get("value") or "") if kind in {"join", "leave"} else "")
        latest[key] = action

    def unresolved(conflict):
        kind = {"entity_tiers": "tier", "entity_favorites": "favorite"}.get(conflict.get("field"))
        action = latest.get((resolve(conflict.get("entity_id")), kind, ""))
        if not action:
            return True
        return action.get("value") not in {"0", "1"} if kind == "favorite" else not bool(action.get("value"))

    # A second read projection may follow a new explicit choice in this request.
    # Do not keep showing an already resolved conflict from an earlier projection.
    conflicts = [conflict for conflict in conflicts if unresolved(conflict)]

    for field in ("entity_favorites", "entity_tiers"):
        groups: dict[str, dict[str, Any]] = {}
        for old, value in (state.get(field) or {}).items():
            groups.setdefault(resolve(old), {})[old] = value
        # Clearing a tier removes its dictionary entry but leaves an action.
        action_kind = "favorite" if field == "entity_favorites" else "tier"
        for canonical, kind, _ in latest:
            if kind == action_kind:
                groups.setdefault(canonical, {})
        result = {}
        for canonical, values in groups.items():
            action = latest.get((canonical, action_kind, ""))
            unique = list(dict.fromkeys(values.values()))
            explicit_choice = action and (
                action.get("value") in {"0", "1"} if field == "entity_favorites" else bool(action.get("value"))
            )
            if len(unique) > 1 and not explicit_choice:
                conflict = {"entity_id": canonical, "field": field, "values_by_id": deepcopy(values)}
                if conflict not in conflicts:
                    conflicts.append(conflict)
            if field == "entity_favorites":
                result[canonical] = action["value"] == "1" if action and action.get("value") in {"0", "1"} else any(values.values())
            elif action and action.get("value"):
                result[canonical] = action["value"]
            elif len(unique) == 1:
                result[canonical] = unique[0]
            elif unique:
                # Do not choose an old alias's tier by iteration order.
                result[canonical] = "untiered"
        projected[field] = result

    for list_id, group in (projected.get("company_lists") or {}).items():
        if not isinstance(group, dict):
            continue
        members = canonical_ids(group.get("company_ids") or [], entities=index, redirects=mapping)
        for (canonical, kind, target), action in latest.items():
            if kind != "membership" or target != str(list_id):
                continue
            # A later edit of the whole saved list is authoritative too. Do
            # not replay an old Join/Leave over a newer list-editor revision.
            try:
                if group.get("updated_at") and action.get("at") and datetime.fromisoformat(group["updated_at"]) > datetime.fromisoformat(action["at"]):
                    continue
            except (ValueError, TypeError):
                # Without comparable timestamps, current list membership wins.
                continue
            if action.get("action") == "leave":
                members = [value for value in members if value != canonical]
        group["company_ids"] = members
    projected["identity_conflicts"] = conflicts
    return projected
