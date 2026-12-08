"""Print a private, body-free, non-mutating company reconciliation manifest."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.services.company_identity_reconciliation import build_reconciliation_manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--inbox-dir", type=Path, required=True)
    parser.add_argument("--redirects", type=Path, help="Explicit reviewed redirect JSON; defaults to data configuration")
    args = parser.parse_args()
    redirects = None
    if args.redirects:
        payload = json.loads(args.redirects.read_text(encoding="utf-8"))
        redirects = payload.get("redirects") if isinstance(payload, dict) else payload
    print(json.dumps(build_reconciliation_manifest(data_dir=args.data_dir, inbox_dir=args.inbox_dir,
                                                  redirects=redirects), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
