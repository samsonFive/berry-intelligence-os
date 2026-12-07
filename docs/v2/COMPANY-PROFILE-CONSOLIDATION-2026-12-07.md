# Company identity and profile consolidation

Implemented candidate for the December 7 company-directory audit. Production status and exact-head validation belong in the release receipt.

## Result

Companies have one primary tabbed profile. Older dossier/catalog links converge on Intelligence, with existing analysis, typed facts/claims, source inventory, history and pending review work still reachable. The previous directory converges on the current directory. Detailed Portfolio remains a scoped task linked from Varieties; Compare, moves and reports keep their existing functions.

Confirmed identity decisions apply before directory composition, news chips, company scope, personal Digest, saved-report discovery and new publication associations. The seed identities for Mountain Blue Orchards, Global Plant Genetics, CIV and FNM explicitly resolve to their established canonical companies. Exact original names and roster aliases remain searchable. Ambiguous names and shared websites remain review candidates rather than first-match joins.

Companies, brands and breeding programs retain distinct identities. Directory/profile relationship labels show direction, recorded status and their stated basis/source. The UF strawberry seed program and BerryWorld Plus are presented as programs with explicit related-organization context. Three research/cultivar classification holds remain searchable as research references rather than organization cards. No source/import entity file was deleted or rewritten to accomplish this.

The profile uses the familiar trading name where explicitly configured; legal names and aliases remain available in Profile & links. The header prioritizes news and reports, with tracking controls under Follow & organize. Intelligence uses section navigation and source-linked reading rows instead of competing profile versions.

The retained-source directory projection has 269 visible organizations and three retained research-only references after these decisions. This is not the live runtime census. Legacy section bookmarks select equivalent current tabs/anchors while preserving query context. Company History includes eligible unreviewed sources with their original types, review/confidence metadata and shared Reader destinations; review flags do not gate this default history.

## Preservation contract

- Identity resolution is an explicit redirect/read projection. Historical sources, account-private raw IDs and source text remain intact.
- Original favorites, tiers, list membership, subscriptions and history remain stored. Later explicit personal actions govern the canonical identity. Conflicting saved tiers/links/logos are held visibly; older values are not silently overwritten or revived after a reset.
- Alias profile contacts and private revisions remain available. Writes check the projected source revisions and append to existing history. Completed research jobs and saved reports retain their original IDs and contents while remaining reachable through the canonical company.
- Company-associated workspace notes in SQLite remain discoverable through explicit aliases without rewriting the stored notes.
- Existing Signal candidates retain their original opaque IDs, statuses and review destinations. No candidate is generated or approved by viewing a profile.
- Every relationship record survives in-memory merge preparation, including coincident triples with different evidence, status, date, territory or qualifications.
- Uploaded logo assets and previous choices remain recoverable after replacement/reset. Clear is an explicit choice that does not revive an older alias logo.
- Public/static export continues to exclude private research, contacts, notes and runtime history. Existing confidence/review metadata is preserved; no identity cleanup promotes a claim.

See [preservation tools](COMPANY-IDENTITY-PRESERVATION-2026-12-07.md) and [the audit](../audits/COMPANY-PROFILE-IDENTITY-AUDIT-2026-12-07.md).

## Release integration

The code uses two explicit configuration files:

1. `data/configuration/entity-identity-redirects.json`: reviewed identity mappings. Preserve every existing runtime decision; add only the candidate's nonconflicting decisions. A conflict is a release hold, not permission to replace the runtime registry.
2. `data/configuration/organization-directory.json`: display names, recorded organization context and research-only classification holds. These are presentation settings, not approved market claims.

The release owner must reconcile these settings onto the live runtime, preserving existing entries and all data/inbox mounts. A code image by itself does not prove that runtime configuration advanced. Back up and compare protected data/account/database state; retain current and previous recovery sets. Do not copy local test/preview inboxes to production.

The additional live `company-plantas-de-navarra` identity is outside the retained source corpus. After a server-side reference inventory, the operator explicitly confirmed on December 7 that it is the same company as Planasa and directed use of Planasa. The explicit redirect now resolves that identity to `company-planasa`. Keep all original entity/source/private records in place; physical merging is unnecessary. Raw profiles/lists/contact data stay on the server, with body-free technical receipts for release coordination.

## Verification

Focused tests cover explicit/ambiguous seed matching; retained aliases; raw-source and account-state preservation; negative association corrections across aliases; actual publication without duplicate creation; profile content and legacy-link parity; stored relationship evidence/status; contact/revision conflicts; logo reset/history/asset recovery; saved reports and workspace notes under former IDs. Repository validation and required current-head CI remain release gates.

For Windows local route checks, the test client needs loopback access. A restricted process can stall in Python's socket-pair initialization before reaching application code; direct handler checks alone are not a substitute for the complete page suite.
