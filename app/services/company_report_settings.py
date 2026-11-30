"""Scoped operator allowance; never changes the platform's credit-free policy."""
import json
from pathlib import Path

FILENAME = "company_report_settings.json"


def credits_allowed(inbox_dir):
    path = Path(inbox_dir) / FILENAME
    if path.is_symlink():
        return False
    if not path.exists():
        return False
    try:
        if path.stat().st_size > 4000:
            return False
        settings = json.loads(path.read_text(encoding="utf-8"))
        return isinstance(settings, dict) and settings.get("version") == 1 and settings.get("allow_research_credits") is True
    except (OSError, ValueError):
        return False
