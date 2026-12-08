from pathlib import Path
import shutil
import subprocess

import pytest


def test_company_bookmarks_execute_production_controller():
    node = shutil.which("node")
    if not node:
        pytest.skip("Node is required for the company bookmark controller check")
    root = Path(__file__).resolve().parents[1]
    result = subprocess.run([node, str(root / "tests/company_profile_bookmark_checks.js")],
                            cwd=root, capture_output=True, text=True, timeout=20)
    assert result.returncode == 0, result.stdout + result.stderr


def test_bookmark_controller_is_scoped_to_consolidated_profile_template():
    root = Path(__file__).resolve().parents[1]
    assert '/static/company_profile.js?v=1' in (root / "app/templates/feed_first_company.html").read_text(encoding="utf-8")
    for name in ("_company_profile.html", "feed_first_company_legacy.html"):
        assert 'company_profile.js' not in (root / "app/templates" / name).read_text(encoding="utf-8")
