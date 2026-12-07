"""Load explicit runtime identity decisions without caching account state."""
from functools import lru_cache
from pathlib import Path

from app.runtime_config import resolve_data_dir
from app.services.entity_identity import REDIRECTS_RELATIVE, load_identity_redirects


@lru_cache(maxsize=16)
def _load(data_dir: str, signature: tuple):
    return load_identity_redirects(Path(data_dir))


def configured_redirects(redirects=None):
    """Injected decisions win, including an explicitly empty decision set.

    Only the configuration file is cached, keyed by its current signature.
    User state, source contents and review decisions are never cached here.
    """
    if redirects is not None:
        return redirects
    data_dir = resolve_data_dir()
    path = data_dir / REDIRECTS_RELATIVE
    try:
        stat = path.stat()
        signature = (stat.st_mtime_ns, stat.st_size)
    except FileNotFoundError:
        signature = ()
    return _load(str(data_dir), signature)


def presentation_context(entities, state, redirects=None):
    """Prepare a request-local resolver and personal marks once for its cards."""
    from app.services.company_identity import explicit_mapping, project_state
    mapping = explicit_mapping(entities, configured_redirects(redirects))
    marks = {key: state.get(key) or {} for key in ("entity_favorites", "entity_tiers")}
    marks["entity_mark_history"] = state.get("entity_mark_history") or []
    marks["identity_conflicts"] = state.get("identity_conflicts") or []
    return {"redirects": mapping, "marks": project_state(marks, entities=entities, redirects=mapping)}


def tier_matches(entity_id, state, tier):
    """Held tier conflicts remain discoverable under each retained tier."""
    if ((state.get("entity_tiers") or {}).get(entity_id) or "untiered") == tier:
        return True
    return any(row.get("entity_id") == entity_id and row.get("field") == "entity_tiers"
               and tier in (row.get("values_by_id") or {}).values()
               for row in state.get("identity_conflicts") or [])
