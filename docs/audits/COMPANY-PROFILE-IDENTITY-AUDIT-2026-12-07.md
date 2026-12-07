# Company profiles and directory identity audit

Observed December 7, 2026, Pacific time. Status: audit complete; repairs and production reconciliation remain open.

## Finding

The directory has an identity-resolution problem and a profile-consolidation problem. Different IDs can represent the same organization, related companies/brands/programs appear as peers without enough context, and some research records are incorrectly classified as organizations. Multiple profile generations expose different subsets of the same company's information. Renaming rows or hiding an older page alone would leave the underlying problem in place.

The target is one canonical identity and one primary profile per company, with searchable trading/legal/previous names and explicit relationships to distinct subsidiaries, brands and breeding programs. This does not mean one record for an entire corporate family.

## Evidence and limits

Two scopes were audited separately:

| Scope | Result | Limit |
|---|---|---|
| Authenticated live directory, all organization kinds and berries | 346 organization rows | Not a count of companies or duplicates; the full runtime corpus was not exported. |
| Retained canonical source at `2d5779283d99b2dc7572404dbbb5fe7762d1b8d8` (November 30) | 160 living company/brand/program entities; 151 raw seed rows; 193 projected roster rows with 193 unique IDs; 274 directory rows, including 114 seed-only rows | Cached canonical source, not proof of the exact deployed revision. |
| Existing read-only canonical identity audit on that source | 109 living companies; 504 varieties; no exact-name or alias collisions among living companies; one explicit Planasa redirect | Excludes seed directory projections and cross-type brand/program collisions, so a clean result does not establish a clean directory. |

Source counts were reproduced from `living_entities()`, `seed_roster.build_roster()` and `company_directory.catalog()`. `python scripts/audit_entity_identity.py` completed successfully. Local output receipts are outside the repository in `output/company-profile-audit-20261207/` under the shared workspace.

Live observations below establish presentation defects. The origin and full reference footprint of runtime-only `company-plantas-de-navarra` are not established. No runtime entity, personal setting or source record was changed in this audit.

## Live user-facing defects

### Same organization, several entry points

The [live directory](https://intel.johnnyaceii.com/entities/company) shows both:

- `company-plantas-de-navarra`: **Plantas de Navarra**.
- `company-planasa`: **Plantas de Navarra, S.A.**, carrying the Planasa trading name.

This is a strong additional reconciliation candidate, requiring the runtime records and references to be checked before a merge. The already retired `company-planasa-2` is separately and explicitly confirmed as a duplicate in `data/configuration/entity-identity-redirects.json`.

Several Planasa news cards display both a **Planasa** chip pointing at `company-planasa-2?view=feed` and a **Plantas de Navarra, S.A.** chip pointing at `company-planasa?view=feed`. Following the former correctly redirects to the latter. Navigation resolution therefore works for that retired ID, while the card still represents the organization twice. The retired ID was observed in chips, not as a separate directory row.

### Competing profile presentations

The supported navigation currently exposes:

| Presentation | Route | Consequence |
|---|---|---|
| Current directory | `/entities/company` | Default organization list. |
| Previous directory | `/entities/company?view=legacy` | Still linked from the current directory. |
| Current tabbed profile | `/entities/company/{id}` | Overview, News, Intelligence, Varieties, Regions, People, Profile & links. |
| Previous detailed dossier | `/entities/company/{id}?view=dossier` | Linked from the current Intelligence tab. |
| Older catalog profile | `/entities/company/{id}?view=legacy` | Also linked from the current Intelligence tab; contains otherwise useful detail. |
| Standalone portfolio | `/entities/company/{id}/portfolio` | Another company-specific presentation and a separate ID lookup path. |

On the live Planasa profile, the default Overview reports 17 captured stories, two recorded locations and three linked varieties. The older catalog's reporting panel reports three captured articles. The different scopes/criteria are not clear enough to reconcile those numbers while navigating. They should not be presented as a count of missing records.

The current Intelligence tab reports **No confirmed scale statement yet** and **No approved competitive assessment**, while the older catalog exposes sourced scale material and an existing reviewer-attributed capital-ownership Assessment. Some research questions also report missing identity information already accessible in the catalog/profile. These objects must retain their original type, attribution, date, scope and review/confidence metadata; the issue is incomplete aggregation and overly broad absence language, not permission to approve claims.

The newer code already has `build_company_backbone()` to reuse catalog relationships, varieties, evidence and facts. The current default profile is not empty. An earlier check of an older checkout understated that integration; this audit supersedes it.

Company Compare and Portfolio also generate `#intelligence-timeline` links to the default profile, but that anchor exists only in the older catalog presentation. A user reaches a company page without the promised timeline.

### Organizations and research artifacts mixed together

The live directory includes **Fall Creek Collection** twice, once as `brand-fall-creek-collection` and once as `program-gene-fall-creek`. This is a classification/identity review, not a license to merge different entity types.

It also includes `program-gene-fall-creek-paper-affiliation`, **Strawberry MYB10-1B paper: Fall Creek author affiliation**, as a breeding program. The record itself says **research affiliation only** and **corporate program unestablished**. An affiliation observation should remain discoverable through its research/evidence relationships rather than appear as another breeding organization.

## Reconciliation shortlist

| Cluster | IDs | Disposition |
|---|---|---|
| Planasa trading/legal name | `company-planasa`, retired `company-planasa-2` | Existing confirmed redirect: apply it consistently to reads and new links. |
| Additional Planasa legal-name row | `company-plantas-de-navarra`, `company-planasa` | Strong runtime reconciliation candidate; inspect identity evidence, references and personal state first. Creation history unknown. |
| Mountain Blue Orchards | `seed-org-0005`, `company-mountain-blue-orchards` | Strong same-identity candidate: plain name versus Pty Ltd. Review explicit seed-to-canonical mapping. |
| Global Plant Genetics | `seed-org-0011`, `company-global-plant-genetics` | Strong same-identity candidate: plain name versus appended (GPG). Review explicit mapping. |
| CIV | `seed-org-0020`, `company-civ-italy` | Strong same-identity candidate: expanded name/acronym order differs. Review explicit mapping. |
| Fall Creek Collection | `brand-fall-creek-collection`, `program-gene-fall-creek` | Same display name across types; determine whether a distinct program is actually established. |
| Marionnet / CRIV | `seed-org-0026`, `company-marionnet` | Unresolved compound identity; preserve distinctions and uncertainty. |
| MBG / Berry Blue | `seed-org-0008`, `company-michigan-blueberry-growers`, `company-berry-blue-llc`, `breeding_program-berry-blue` | Import label spans distinct cooperative/company/program identities; split mappings rather than merge the counterparts. |
| BerryWorld | `company-berryworld`, `seed-org-0031` (BerryWorld Plus), `brand-berryworld-varietal-brands` | Related remits, not established duplicates. Show explicit relationships where supported. |
| University of Florida | `company-university-of-florida`, `seed-org-0065` (strawberry program), blueberry program | Institution and crop programs remain distinct. Correct seed program classification and show hierarchy. |
| Agrovision / Fruitist | `company-agrovision`, `brand-fruitist` | Company and consumer brand remain distinct; a shared label/domain is insufficient to merge. |
| Rociera | `seed-org-0028`, `variety-rociera-fnm-c1d5c735` | Cultivar-versus-organization classification review; do not merge a variety into a company. |

These are examples and a review queue, not a complete production duplicate census. Only the explicit Planasa retired-ID pair already has a confirmed reconciliation decision.

## Root causes in current source

| Area | Evidence | Effect |
|---|---|---|
| Directory assembly | `app/services/company_directory.py:36-59` joins canonical and roster rows only by returned ID | An unmatched seed identity becomes another row for an existing organization. |
| Seed normalization | `app/services/seed_roster.py:75-82` uses a different name normalizer from publication matching | Pty/SA/BV and parenthetical acronym variations can miss matches. |
| Ambiguous seed matches | `seed_roster.py:347-383` retains the first ID for each name/domain | Input order can choose a company or its brand. Actual Agrovision/Fruitist records reproduce this with the input Fruitist. This proves the logic defect, not an observed production misassociation. |
| Seed classification | `seed_roster.py:192` maps non-registry seed rows to company | University programs and other imported kinds lose their meaning. |
| Search aliases | `company_directory.catalog()` does not union roster-added aliases into an existing canonical row | Berryneo fails to find `brand-berryum`; an imported Fresas Nuevos Materiales (FNM) label also disappears. |
| News chips | `app/services/feed_first.py:488-516`; passed through `news_workspace.py:322,348` and `_news_cards.html:16` | Raw IDs produce duplicate chips even when their destination redirects correctly. |
| Company scope | `app/services/company_source_scope.py:36-49` | Raw IDs can fragment company/favorite/list matching. Exclusions and explicit correction history must still be honored when resolving IDs. |
| New publication associations | `app/services/review_publish.py:194-212` accepts selected existing IDs unchanged and matches names against all entities | Retired IDs can be retained in new links. The current name matcher already strips legal suffixes and refuses ambiguous matches; it does not establish how the extra live Planasa record arose. |
| Audit population | `app/services/entity_identity.py:287` limits company duplicate checks to company records | Brand/program collisions, seed projections and unsuitable organization kinds are outside its coverage. |
| Profile aggregation | `app/services/entity_dossier.py:247`; `_company_dossier_sections.html:27,208` | Statement-only assessment lookup and unconditional absence language can hide existing catalog intelligence. |
| Route parity | `app/main.py:3905-3949,3990,4199`; `feed_first_company.html:31` | Multiple presentations and inconsistent use of canonical IDs. |
| Timeline links | `company_workspace.py:263,519`; `company_portfolio.html`, `company_compare.html`; old `_company_profile.html:196` | Legacy-only anchor is linked from the current default route. |

Existing `canonical_entity_id()`, explicit redirect data, living-entity projections and conservative publication matching provide a foundation. Reuse those semantics; do not introduce a second identity registry or fuzzy auto-merge system.

## Merge helper preservation gap

`app/services/entity_identity_merge.py` is an in-memory primitive, not an installed end-to-end production reconciliation workflow. Its inputs cover entities, relationships, evidence, facts, signals and assessments, but not account-private favorites/tiers/lists, watches, contacts, profile overrides or every report/history store.

Its relationship deduplication currently keys only on subject/predicate/object. A read-only reproduction with two such relationships carrying different evidence and statuses keeps the first and drops the second. It does not preserve the dropped relationship's evidence/status history. It also rewrites explicit top-level ID fields, not arbitrary nested references.

Do not use the helper unchanged for production cleanup. Build and verify a migration manifest that inventories every affected store, preserves relationship provenance and conflicting states, discloses field conflicts and supports rollback. Canonical resolution for display can be repaired first without rewriting historical source bodies.

## Repair order

1. **Stop visible duplication from confirmed redirects.** Resolve explicit retired IDs before chips, company filters, search results, report selections and new association writes are constructed; deduplicate after resolution. Keep source text, review decisions and original historical references intact. Honor negative association corrections against both the original and resolved identities.
2. **Audit the full runtime directory population.** With the release owner, take a read-only inventory of canonical entities, seed projections, redirects and all referenced private state. Produce a reviewed decision manifest: same identity, related but distinct, ambiguous, or misclassified. Start with the shortlist above. Do not treat a shared domain or normalized name alone as a production merge decision.
3. **Reconcile reviewed identities safely.** Add explicit seed mappings, preserve useful aliases and apply approved survivor/retired decisions through a strengthened migration workflow. Reconcile favorites/list membership and flag conflicting tiers/links/contacts instead of overwriting them. Preserve prior evidence, relationship states, attribution, history and old URLs. Validate a repeat run makes no further changes.
4. **Make the directory express the organization structure.** Use the familiar trading name as the primary label, with legal/previous names searchable and available in profile details. Present supported programs, brands and subsidiaries under or alongside the parent with explicit type/relationship context. Keep an All organizations option and direct program/brand search. Unsupported parent relationships remain unknown. Research affiliations/topics belong in research results, with links back to the company when justified.
5. **Consolidate company profiles.** Keep the current canonical route and tabbed shell. Bring timeline, stored Signals/Assessments and source detail into it before retiring visible links to earlier presentations. Use the same inventory, berry scope and count definitions across tabs. Replace broad absence claims with accurate scoped statements. Put Portfolio under Varieties; keep Compare and reports as distinct tasks. Redirect old query URLs and bookmarks to equivalent tabs/anchors, preserving filters and static-export compatibility.
6. **Prevent recurrence at intake.** Resolve to a candidate set using canonical names, aliases, legal names, explicit mappings and entity type/scope. A shared website is evidence to review, not proof of identity. Refuse ambiguous first-hit matches, canonicalize selected IDs at write boundaries, preserve roster aliases and extend the audit to every identity shown in the directory, including runtime and cross-type classification checks.

## Acceptance criteria

- Planasa's old and current IDs produce one news chip, one company selection and consistent company-scoped results. Retired URLs land on the same canonical identity and preserve the selected tab/context.
- Mountain Blue Orchards, GPG and CIV each have one directory identity after their mapping decisions are reviewed; all known labels remain searchable.
- Fruitist shared-name/domain ambiguity never depends on iteration order. Parent/subsidiary and university/crop-program pairs remain distinct.
- Every visible row represents an organization of its declared kind. Paper affiliations remain discoverable without becoming breeding organizations; the Rociera case is explicitly resolved or held for review.
- Favorites, list membership, tier conflicts, watches, contacts, profile overrides and report selections are accounted for before/after reconciliation, across affected accounts. Evidence bodies and review/confidence decisions are unchanged.
- Relationship reconciliation preserves all evidence and conflicting historical/current states. No source disappears because two relationship triples coincide.
- All company entry points (directory, chips, search, Compare, Portfolio, reports and saved links) use the same canonical resolution rules.
- Current tabs expose existing catalog facts, claims, Signals and Assessments with their attribution and uncertainty. No tab claims company-wide absence merely because one statement lane is empty.
- Timeline links open a real timeline; legacy links redirect only after content parity is demonstrated. Counts disclose consistent scope and units.
- A dry run, preservation comparison, rollback rehearsal and idempotent repeat succeed before production reconciliation. Source changes receive focused regression checks, required current-head CI and live acceptance through the release owner.

The older TD-ENT-004 correctly recognizes that a company and its program can be separate entities. This audit adds observed usability, identity, classification and migration-preservation defects; it does not overturn that distinction.
