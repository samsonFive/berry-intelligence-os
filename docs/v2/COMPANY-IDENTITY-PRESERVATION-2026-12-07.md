# Company identity preservation

December 7, 2026. Source implementation contract; not a production migration receipt.

## Read projections

`app/services/company_identity.py` resolves only explicit redirect decisions and recorded `merged_into` pointers. `canonical_ids()` deduplicates after resolution; `alias_groups()` includes retired and seed IDs even if their entity file is absent. Same names, domains or parent relationships do not create a mapping. Conflicting explicit decisions and cycles fail closed.

`project_state()` returns a deep copy for display and matching. Original files, account boundaries, history IDs, reading decisions and subscriptions are unchanged. Favorites and list membership survive canonicalization. A later explicit Unfavorite, Leave or Tier action governs the whole identity, so old alias entries do not resurrect earlier choices. A later edit of the entire saved list takes precedence over older membership history. Conflicting tiers remain `untiered` with `identity_conflicts` metadata until an explicit choice; filters can inspect the retained variants. This metadata is a derived conflict indicator, not an account-state schema change.

Do not persist the projected dictionary wholesale. Authors load raw account state and preserve per-ID history while applying an explicit action across the relevant alias group. Profile/contact merging and revision checks remain in the existing profile authoring boundary.

## Relationship preservation

`merge_canonical_entities()` remains an in-memory primitive with explicit survivor selection. It now retains every relationship record and ID after resolving endpoints. The same subject/predicate/object triple can have different evidence, status, dates, territory and qualifications; it is not a safe deduplication key. Coincident triples are disclosed in `coincident_relationships_preserved`. No evidence body or review status is rewritten. This helper alone is not a complete runtime migration.

## Private dry-run manifest

`scripts/audit_company_identity_reconciliation.py` prints a non-mutating preservation inventory:

```text
python scripts/audit_company_identity_reconciliation.py --data-dir <runtime-data-copy> --inbox-dir <runtime-inbox-copy>
```

Use `--redirects <reviewed-decisions.json>` to inspect an explicit proposed mapping. The default is the named data root's redirect configuration. There is no apply, delete, move or rewrite option. Keep the resulting manifest in private release storage; it can identify account paths and reference locations even though it excludes source bodies and profile/contact values.

The manifest includes SHA-256 hashes of every inventoried JSON file, exact nested string and dictionary-key reference locations, held conflicting sibling-map values as hashes, missing survivor/type errors and unreadable/changed/malformed files. It scans nested per-account state without combining accounts. Non-JSON files and symlinks are explicitly uninspected; SQLite and external stores require a separate inventory before a persisted migration.

`compare_preservation()` reports changed/missing/added JSON files and fails full preservation when an inventory has errors or uninspected stores. A matching inventory is evidence about the named roots and bytes only. It is not proof of source completeness, identity correctness, database integrity, transaction safety or production deployment.

The implemented cleanup can use explicit redirects and read projections without a broad persisted rewrite. Any later physical reconciliation still requires a reviewed manifest, complete store inventory, fresh backup, concurrent-edit protection, explicit conflict handling, idempotence and rollback through the release owner.

Validation: `tests/test_company_identity_preservation.py` covers relationship evidence/status preservation, explicit redirect chains/cycle rejection, favorites/list/history retention, tier conflict handling, later list revisions, account-separated nested reference discovery, private-value omission, read-only/idempotent manifests and changed-byte detection.
