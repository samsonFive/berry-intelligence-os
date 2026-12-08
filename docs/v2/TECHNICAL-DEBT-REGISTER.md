# Company profiles and directory identity — December 7, 2026

Audit: [Company profiles and directory identity](../audits/COMPANY-PROFILE-IDENTITY-AUDIT-2026-12-07.md), observed against the live site and retained canonical source `2d577928`. No production identity or state changes were made. The 346 live organization rows and 274 source-derived rows are different scopes, not duplicate counts.

Implementation follow-up: [company identity and profile consolidation](COMPANY-PROFILE-CONSOLIDATION-2026-12-07.md) adds explicit seed reconciliation, alias-aware source/private-state reads and writes, one primary profile, linked organization context and relationship/logo preservation. The entries below remain open for current-head CI, fresh runtime configuration/state preservation and live acceptance. Following server-side inventory, the operator confirmed the additional runtime Plantas de Navarra identity as Planasa; its explicit redirect retains all raw records. No raw private snapshot is required to leave the server.

### TD-COMPANY-IDENTITY-001 — inconsistent identity resolution in the combined directory

| Field | Value |
|---|---|
| **Status / severity** | Open / High |
| **Area / owner lane** | Identity, data quality and presentation / platform + data |
| **Evidence** | The live directory has separate Plantas de Navarra and Plantas de Navarra, S.A. records. News cards emit both the retired and canonical Planasa IDs even though the retired URL redirects correctly. Source-derived directory rows also retain strong MBO/GPG/CIV seed-to-canonical reconciliation candidates. Seed matching selects the first name/domain hit; company/program/brand identities and a research-affiliation record share the flat directory. |
| **Impact / compounding risk** | Fragmented search, tracking, company scope and report selections; each new import can add competing identities or select an incorrect shared-domain counterpart. |
| **Resolution** | Reuse explicit canonical redirects consistently before display, scoping and new association writes; preserve negative association corrections. Audit the full runtime + seed population, review explicit identity mappings, retain useful aliases, hold ambiguity and correct classification separately. Keep related organizations distinct with supported relationships. |
| **Fix class** | Bounded read-path repair plus reviewed data reconciliation and intake prevention. |
| **Regression acceptance** | One chip for old/current Planasa IDs; one identity per reviewed seed mapping; order-independent ambiguous matches; retained aliases; university/program and company/brand separation. Existing identity tests do not cover this complete population. |
| **Resolved PR/SHA** | — |

### TD-COMPANY-PROFILE-001 — competing profile views and incomplete information parity

| Field | Value |
|---|---|
| **Status / severity** | Open / High |
| **Area / owner lane** | Company navigation, read models and content / platform + product |
| **Evidence** | Current directory links the previous directory. Current Intelligence links the previous dossier and catalog profile. Live Planasa Intelligence declares scale/assessment gaps while older catalog material includes sourced scale information and an existing reviewer-attributed ownership Assessment. Compare/Portfolio timeline links target an anchor absent from the default profile. Portfolio does not share the detail route's canonical-ID resolution. |
| **Impact / compounding risk** | Users cannot tell which view is complete; existing information looks absent and navigation depends on knowing old routes. New features can deepen the divergence. |
| **Resolution** | Consolidate into the existing canonical tabbed profile, migrate timeline and legacy-only intelligence/source detail with original attribution and review metadata, align scope/count definitions and route resolution, then redirect legacy bookmarks to equivalent tabs. Do not remove useful older content before parity. |
| **Fix class** | Controlled profile consolidation. |
| **Regression acceptance** | Canonical identity on every entry point; accurate absence wording; existing typed intelligence reachable; real timeline destination; old tabs/bookmarks/filters and static exports preserved. |
| **Resolved PR/SHA** | — |

### TD-ENTITY-MERGE-001 — merge primitive lacks complete provenance and state preservation

| Field | Value |
|---|---|
| **Status / severity** | Open / High |
| **Area / owner lane** | Data migration and recovery / platform |
| **Evidence** | Read-only in-memory reproduction of `entity_identity_merge.merge_canonical_entities()` shows that subject/predicate/object deduplication drops a later relationship's different evidence and historical status. The helper accepts no personal-state/profile/contact/watch inputs and rewrites only selected top-level ID fields. It is not an installed complete production migration workflow. |
| **Impact / compounding risk** | Using the helper unchanged for cleanup could lose provenance, strand private state or hide conflicting relationship history. No such production merge was performed in this audit. |
| **Resolution** | Extend preservation and reference inventory before migration use. Require explicit survivor decisions, a dry-run manifest, conflict handling, per-account state boundaries, serialized/atomic writes, concurrent-edit protection, rollback and idempotence. Preserve immutable source bodies and every relationship qualification/evidence/status. |
| **Fix class** | Migration hardening; prerequisite for persisted identity cleanup. |
| **Regression acceptance** | Preserve differing relationship evidence/status and all affected favorites/lists/tiers/watches/contacts/profile histories; no orphan references; repeat and rollback comparisons. Existing basic merge tests do not establish these properties. |
| **Resolved PR/SHA** | — |

# Company deep report coverage — November 30, 2026

The company directory gains a bounded, resumable four-stage public research workflow, a final editorial summary/timeline stage, and navigable private HTML/PDF artifacts. Native citation membership is enforced, but source truth, complete registry coverage, inaccessible social posts and paid procurement records still require analyst assessment. See [the feature contract](COMPANY-DEEP-REPORTS-2026-11-30.md). No claim is promoted into reviewed intelligence.

The November 30 editorial follow-up addresses presentation defects found while proofreading the authored report: punctuation no longer splits card points; common author-prose spelling and unambiguous dates follow U.S. conventions; real timeline ranges retain source precision. Quotes, names, identifiers, source titles and source references stay intact. The deterministic checks exercise PDF/HTML parity and unchanged saved research. These corrections do not resolve the acquisition and source-truth limits above.

# HTML-only viewer publishing checkpoint — November 23, 2026

Package 3 removes browser JavaScript/storage and adds native CSS directory filters, corporate-only tiers/projects and explicit report selection. SharePoint acceptance is still open: verify inline CSS, :has selector support, relative folder links/downloads and retirement of deselected report files. A new empty corporate staging directory is required. Shared project status editing remains a source/publish workflow rather than a browser save feature.

# Static viewer hosting adapter — November 23, 2026

The weekly research export and corporate-only flavor supplement are implemented in the viewer feature checkout. Actual SharePoint delivery remains unverified pending the corporate site's hosting route and feature availability. Keep that adapter separate from public-content normalization. Do not claim document-library upload or local-browser validation proves tenant compatibility. Current self-contained asset limits produce explicit omissions; larger asset sets need the agreed hosting adapter. Final-head CI and deployment acceptance remain open.

# Private Strategy inputs — November 11, 2026

The Strategy input candidate closes the missing private capability-input workflow
behind company SWOT/TOWS and VRIO. Inputs use the existing versioned analyst store,
explicit approval and withdrawal, scoped evidence references, and frozen revision
links. Editing an approved input requires a new approval. Changed inputs make
associated saved reviews stale, including changes concurrent with generation or
review. Private input contents are excluded from public model packets.

Inputs currently describe organization, crop and macroregion. Role-specific and
milestone-specific reviews require evidence with those documented scopes. The
current release excludes capability inputs from those narrower reviews. Actual
internal evidence and analyst decisions are still required to populate company
assessments. Exact deployed revisions and live acceptance belong in the release receipt.

# Experience consolidation candidate - November 11, 2026

The supported CopilotKit v2 provider currently brings unused UI rendering modules
into the new private application's initial bundle (approximately 3.8 MB, 1.09 MB
gzip in the first integrated Vite build). Domain hooks use the supported
headless entry, which does not export the provider. Keep the working supported
lifecycle for the presentation; measure startup and investigate a supported lazy
loading or smaller provider entry afterward. No private records or credentials
are embedded in these code assets. The client is excluded from the public static
snapshot. Keep this bundle/startup limitation open after local G1/V1/G2
acceptance; production performance remains unverified.

TD-122 remains open. Two Linux CI heads exceeded the unchanged 500ms warm
Reader budget (522.8ms and 543.5ms). The current Experience candidate adapts
public [PR #535](https://github.com/samsonFive/berry-intelligence-os/pull/535)'s
Reader entity projection to current consumers, copying only
display/attribution fields while retaining repository signature invalidation,
visibility and duplicate-ID behavior. All 49 focused tests pass, including the
unchanged budget and four new regressions; sixteen paired complete HTML outputs
are byte-identical. Local request medians improve from 336.08 to 296.07ms for
Atlantic Blue and 343.73 to 274.66ms for BluGenix. The receipt is
`artifacts/experience-consolidation/reader-projection-paired-current.json`.
Reader-repair checkpoint `26f047e1` passed all required checks in Linux run
`43131077177` (7,445 Python passes / 11 skips, unchanged 500ms assertion and both
container import checks). Broader device percentiles, generally fast cold
catalog/full Reader loading and production performance remain unverified.
The newer canonical #559/brand-adapter head still requires fresh CI and
separately authorized release.

# Global berry news coverage gaps — November 10, 2026

The global News candidate adds route-level discovery evidence. Publisher and
regional searches still share an upstream index. Direct official record
collection, source intake for previously unknown outlets, publication-to-feed
latency, and source-link recall remain open. The candidate also needs prospective
checks in poorly represented languages and districts, independent access controls
for NYT and WSJ, and a production trace for the original SoCal miss.

# Full Reader timeout — November 5, 2026 Pacific

The approved [Reader #522](https://github.com/samsonFive/berry-intelligence-os/pull/522)
merged after a verified backup. A production route check timed out, and the
release controller restored Watchlist #524 and public HTTPS. On an isolated
copy, the full BluGenix Reader took 209 seconds while the slide-over took
0.32 seconds. All four saved Watchlist PDFs passed in the same isolated run.

The follow-up reuses the existing story-matching index to find related older
sources and reads titles and publisher labels when choosing primary subjects.
A synthetic test with 550 starting records and 1,000 older records
returned identical rows and improved from 13.56 to 0.62 seconds. Complete
Reader timing and output comparison on the isolated copy are required before
release. TD-122 remains open.

# Source intelligence continuation candidate — November 4, 2026

[Bounded collection follow-up](SOURCE-INTELLIGENCE-COLLECTION-CONTINUATION-2026-11-04.md) reproduces and fixes capped-runner starvation and a narrow Spanish blueberry-industry relevance gap. The real November 3 Blueberries TV recording passes local feed/Reader checks as description-only; no current-video draft was delivered to production. Full current-head CI and live preservation remain required before deploying this new follow-up. No recurring collection, transcription or provider routing was activated.

# Source intelligence code release — November 4, 2026 Pacific

[Release #501](SOURCE-INTELLIGENCE-RELEASE-501-2026-11-04.md) was deployed and verified at canonical `d785c182` after final-head CI (6,654 passed), bounded offline rehearsal and live preservation. Existing 4,552 data files, 17,670 private JSON files, four databases and 1,268 varieties were preserved with no data/Source additions. Media filters expose actual retained podcasts/videos/blogs; source health distinguishes execution from scoped contribution. Existing timer/settings/mounts are preserved and no new recurring lane or STT was activated. Subsequent explicit approval delivered two original transcript artifacts and one unreviewed video draft after a fresh backup. Live Readers verified 1,212/382 segments, retry was identical, and the trusted podcast was unchanged. Delivery made zero acquisition/STT/model calls. Later concurrent runtime changes were retained; the release receipt is time-scoped as other releases advance production. Word accuracy, fresh video access, Exa allowance, sealed analyst evaluation and wider coverage remain open. Earlier candidate holds below are historical, not a new release-permission request.

# Catalog release reconciliation — November 4 UTC, 2026

## November 4 live-base reconciliation

The healthy interactive app now runs source-intelligence #501 at `d785c182`, retaining editable catalog #492. The private #506 rehearsal on the preceding #492 base preserved 1,259 profiles and all five accounts; that completed evidence does not accept the newer combination. The draft now incorporates #501 and requires fresh current-head checks, browser review and live-data acceptance before exact-head release approval. The dated accounts below retain their original scope and counts.

The user approved release #492. While server headroom was being recovered,
Search/research #411 went live at `34eb23c3`. That release also admitted 442
source-backed variety records. The catalog release is rebased onto it and
retains its search, source-reading, saved table layout, column controls and
recent-date sorting. No earlier image will overwrite the concurrent release.

The current live snapshot contains 507 varieties. Deduplicating the existing
spreadsheet/research import against those records plans **752 additional
unverified workspace varieties**, 73 organizations and private enrichment for
464 existing profiles: **1,259 varieties** overall. There are 540 held source
occurrences, not 540 distinct varieties. The earlier 65→1,232 figures below are
the valid earlier-base proof, not the reconciled release count. Operator release
authorization persists; current-head checks and fresh preservation are renewed.

Disk headroom is above the 10GiB release minimum. A capacity audit found about
55GB of release/review artifacts and 42GB of backups, versus about 0.56GB of live
runtime data. Unused build-cache cleanup retained every image and volume; it
reported zero reclaimed bytes on that run. No data, backup or rollback image
was deleted. Artifact retention remains an operations follow-up, not an automatic
purge or a purchase authorization.

# Catalog authoring and population — November 3, 2026

The operator explicitly continued CAT-01/CAT-02: the spreadsheet-image and
source work must become an editable catalog, including commercial connections,
all profile fields and whole-variety removal. [Current implementation and
acceptance](EDITABLE-VARIETY-CATALOG-2026-11-03.md) separates real persistent
unverified catalog records from independently reviewed claims. The isolated
plan expands 65 varieties to 1,232 without rewriting existing records; it is
not deployed. Final checks and release evidence remain required. Earlier
release counts below are dated preservation records, not expansion completion.

# Current verified releases and remaining mission — November 3, 2026

**Retained dated platform/source account:**

Prepared source-only follow-up: [two historical Well-Pict labels](WELLPICT-HISTORICAL-LABELS-REVIEW.md)
add original printed context without resolving current portfolio, numeric
identity, role, rights, photo or region questions. CAT-01/CAT-02 and TD-116
remain open; the scoped follow-up count rises to 144. The 11 unreadable sections
remain. Live #490 at `3ffe5bad` and separate default-off performance #493 are
unchanged; no new deployment, provider request or human decision is authorized
by this draft. Earlier dated release statements below are historical.

**Retained dated source-intelligence account:**

November 4 historical-transcript continuity: the earlier private worktrees retain real faster-whisper podcast and YouTube caption artifacts. Two original artifacts were hash-checked and reused in an isolated Reader/workspace capture/restart canary; no retranscription, production delivery or trust change occurred. The web image deliberately excludes acquisition/STT dependencies. Explicit parent/source linkage and metadata-only transcript reference visibility now address the display disconnect; word-level quality and new recurring-worker activation remain open. See [the updated review checkpoint](SOURCE-INTELLIGENCE-REVIEW-2026-11-03.md).

November 3 source-intelligence continuation: an undeployed mixed-media/scheduling/Reader candidate is documented in [the review checkpoint](SOURCE-INTELLIGENCE-REVIEW-2026-11-03.md). Real bounded podcast/blog recovery, retained-video visibility, source execution versus feed contribution, explicit source/pipeline allowlists and caption-only job states are under validation. Three sampled YouTube Atom endpoints returned 404; the real caption request hit a platform challenge. Transcript quality, provider allowances, independent analyst evaluation and wider variety coverage remain open. No production schedule, trust decision, account or paid routing was changed.

November 3 scoped release #411: the user explicitly authorized deployment of ready work. Candidate `453097a4` passed fresh CI (6,609 tests; all four checks), merged as `34eb23c3` and is verified live in the interactive app. Fresh backup, bounded offline rehearsal, 3,253 preserved existing data files, four preserved databases, settings/mount comparison and eight authenticated live routes passed; 465 data files / three Source rows were added without replacing existing rows. Paid Perplexity research remains disabled. [Release receipt](SEARCH-RESEARCH-RELEASE-411-2026-11-03.md) distinguishes the running app from the still-running public snapshot rebuild. The mixed-media patch is excluded. The new [mission](SOURCE-INTELLIGENCE-GAP-MISSION.md) and [complete handoff](SOURCE-INTELLIGENCE-GAP-HANDOFF-2026-11-03.md) retain all unresolved work and the failed quality target; earlier hold statements below are historical, not an unresolved release-permission request.

November 3 source/media handoff: [the complete follow-up mission](SOURCE-INTELLIGENCE-GAP-HANDOFF-2026-11-03.md) records a verified main-News format exclusion, not a missing-adapter assumption. Production contains 972 discovered podcasts / 69 videos and 18 podcast / 10 video drafts; default `/today` excludes those formats. Existing Exa credentials are present in production and locally labelled; allowance/auth/routing still need verification. Mixed-media filters, main-feed source health, transcription completion and the no-extension Research Reader remain follow-up work; an untested three-file patch is retained privately and excluded from release #411. Google parity and wider structured variety depth remain unmet. The user's later instruction authorizes deployment of ready work; exact release and preservation outcome belongs in the companion release receipt, not inferred from this note.

[Catalog #488](https://github.com/samsonFive/berry-intelligence-os/pull/488) is
merged and independently verified live at `32eefbd5` (approved `22dcb869`),
retaining News #487, #486 and earlier platform releases. All four final checks
pass: 6,277 tests. Fresh release-time and live checks retain all five accounts
including Chris.H, 65 profiles, 10,539 existing JSON records, four databases and
1,115 research files. One source import is added; no existing data was replaced
or restored. Settings, mounts, proxy, active/enabled News schedule, backup and
rollback are preserved. The #486, #487 and #488 approvals are fulfilled.

The source import recovers three PSG selectors and two related lists: 44
occurrences of 34 printed names/codes, 18 additional review keys and 34 held
photo references. All 1,315 earlier public-source keys remain. The scoped public
corpus is now 539 sections /2,073 occurrences /1,333 review keys, with 11
unreadable sections and 143 follow-ups. These are source observations and review
candidates, not 1,333 approved varieties or proof of worldwide completeness.
Canonical variety identities, company roles, rights, growing footprints and
photo reuse still require their existing human decisions.

News #487 finalizes useful capture as partial when optional tagging fails.
Provider quota is still an operational dependency; no purchase or paid retry is
authorized. The one approved Learn acceptance run completed previously and
remains an editable AI draft. The visual Help explainer and collaborative
Workspaces/private Digest and layout boundaries remain delivered.

Cold catalog visits still take several seconds; TD-122 remains open. The exact
Reader-key implementation in closed, unmerged #489 preserved all eight complete
outputs but gave mixed page/workflow timings. It is excluded from live release;
the stronger prototype figures are not final-code or deployed claims.
[The current investigation](COLD-CATALOG-INVESTIGATION-2026-11-03.md) retains this evidence and earlier
rejected experiments. The independent human expected-name audit, source and
trait/IP/photo depth, held Map selections and broader Learn quality remain in
this mission. Original 31 definitions/order, the governing guide and all human
review gates remain unchanged. Earlier entries below are historical records.

# Crop-word preparation — November 3, 2026

[The crop-word child](CROP-WORD-PERFORMANCE-REVIEW.md) follows separately tested, unapproved #483/#484.
It retains the full global source corpus and original Unicode matcher, skipping
only scans with no necessary crop prefix. The eight-process prototype preserves
complete typed models/HTML and improves the two measured route medians by about
12% and 6%; final-code acceptance remains. Initial 112 focused tests pass.
No cache, grammar, canonical identity, source addition or human decision changes.
TD-122, source/catalog/photo and held Map reviews remain open. Original 31
definitions/order and the governing guide remain unchanged. #477 remains live.

# November 2 dense view correction

[The dense-view repair](COMPETITIVE-DENSE-VIEWS-REVIEW.md) closes the observed People list/form layout and duplicate stylesheet defects. Shared tables cover all six record views; captured-news panels use the same dense archive table. Existing source/identity/evidence-depth gaps remain unchanged, and TD-001..004 remain closed. No paid acquisition or trust action.

# November 2 competitive sheet UI follow-up

[The sheet workspace](COMPETITIVE-EVALUATION-SHEET-UI.md) addresses the oversized picker and tall comparison rows. Full-result filters and exports remain server-side; column visibility/density are page-local. Pagination stays at 24 cells, with no overall score, raw-source inline editing or bulk trust actions. Remaining evidence/identity/source gaps below are unchanged. This does not reopen TD-001..004.

# November 2 competitive source-review debt

The [source review](COMPETITIVE-EVALUATION-SOURCE-REVIEW-2026-11-02.md) resolves the earlier structural queue into 63 corrected rows, 135 retained context rows and four remaining holds. Genetics Uruguay needs unique berry-organization identity evidence; Shunfeng B11-S013 needs its exact original posting URL. Neither unrelated organizations nor an older third-party advert may substitute. Of 395 eligible cells, 380 remain Unknown; nine legacy ineligible scope objects stay held. Original-source inspection is selective (31 URLs), with accessibility failures, stale listings, missing trial methods, period/market normalization and independent corroboration still material. HTTP retrieval and context exclusion do not resolve substantive gaps. No new paid acquisition or monitoring is enabled and TD-001..004 remain closed. The October 31 queue counts below are historical.

# October 31 competitive evaluation follow-up debt

The private review build is implemented; evidence depth remains incomplete. Track 202 unresolved imported rows, Genetics Uruguay identity hold, nine retained legacy ineligible scope mappings, and original-source inspection beyond four explicit rating sources. Of 344 role-eligible cells, 340 remain Unknown; raw destination wording includes rights/trials/targets and is not a normalized fruit-market footprint. Most berry/market/period peer cohorts cannot support a defensible relative ranking. The 197 job observations form 172 posting identity groups, with incomplete ATS/requisition/date coverage; they do not establish employee growth or completed hires. No paid acquisition, recurring monitoring or automatic publication is enabled. These are new bounded research-depth gaps, not reopened TD-001..004. See [acceptance receipt](COMPETITIVE-EVALUATION-ACCEPTANCE.md).

# November 2 — joined catalog/Map acceptance

[The current draft](CATALOG-MAP-CLOSEOUT-2026-11-02.md) consolidates prepared
#449/#467 work on live #470 without changing protected schemas or canonical
identities. TD-116 remains open for independent recall, source/name/role/rights
decisions and worldwide portfolio/trait/region/photo depth. TD-122 remains open
for cold loading; the platform #468 repair has a separate pending approval.
Source units, unselected figures, two UK discrepancies and earlier human edits
remain visible. Combined exact-head validation/preservation and separate
release approval remain required; component evidence is not deployment proof.

# November 2 — bramble source recall follow-up

TD-116 remains open. [Original raspberry/blackberry tables and captions](CANEBERRY-ORIGINAL-EXTENSION-REVIEW.md)
add 30 review keys while preserving all 1,283 earlier keys, crop boundaries,
saved decisions and unknown photo permissions. Six source sections and 77
occurrences are not complete breeder inventories or independent human recall.
No runtime/domain/schema change or inferred commercial growing region. Wider
current/historical portfolios, identity, rights, traits and photo reuse remain.

# November 2 — regional-source recall follow-up

TD-116 remains open. [Maryland Extension source review](MARYLAND-ORIGINAL-CULTIVAR-REVIEW.md)
adds bounded table/caption recall and six credited photo references; the new
source notes keep each cultivar's search context specific. There is no global
completeness, current-rights or reuse-permission claim, and human gates remain.
TD-122 also remains open: this source-only child does not absorb the keyboard
or performance changes in frozen, unapproved platform #462. Catalog/Map #449
and its existing unanswered question remain separate. No protected domain or
schema changes.

# Technical Debt Register

### TD-CULTIVAR-MEASUREMENTS-001 — current cultivar census and identity coverage

The private cultivar-measurement proposal contract, source/version bindings,
individual Fact/Claim review and regional acquisition backlog are implemented.
They do not close missing source data. Complete current CSC district and several
national/state cultivar distributions remain unavailable; Portugal's current
national leader and Pemberton's current local leader are unresolved. Ambiguous
catalog candidates require source-backed individual identity decisions, never
automatic alias merges. Source-owner acquisition and catalog review own those
remaining items. A future source-binding conflict needs an explicit versioned
reconciliation packet, not automatic reassignment of a reviewed proposition.

The new list source reader is metadata-only apart from active measurement Fact
dependencies. The existing `all_facts()` social-deletion eligibility path still
loads full repository records when real deleted-source receipts exist. Preserve
that exclusion behavior; a bounded metadata equivalent is performance follow-up,
not grounds to bypass deletion/trust rules. See
`CULTIVAR-PLANTING-EVIDENCE-INTEGRATION-2026-11-15.md`.

November 2 — [News metadata decision experiment](NEWS-METADATA-DECISION-PERFORMANCE-2026-11-02.md)
shares the existing full qualifier while omitting unused explanation work only
when its Boolean result is already determined. All 137 affected checks and
sixteen complete-model/HTML comparisons pass. The final small public-fixture
sample measures News after company navigation at 2.24 → 1.43 seconds and the
first company request at 4.68 → 3.86 seconds; subsequent views are nearly flat.
Earlier mixed/contended attempts are retained. This is a separate draft needing
exact-head CI, browser/current-live preservation and release review. No data,
trust, model qualification or deployment changes; TD-122 remains open.

November 2 — [Company source-name preparation](COMPANY-SOURCE-PREPARATION-REVIEW.md)
retains complete inputs and match decisions while reusing the existing temporary
identity lookup. All 348 affected checks and 24 complete server-copy context/HTML
comparisons pass. The bounded first Splendor request improves modestly from
9.45 to 8.78 seconds; other company results are flat or slightly slower. TD-122
remains open: this does not establish generally fast cold loads or device
percentiles. Three precise test-fixture repairs remove the traced 36 attempted
external connections, with all 111 affected tests passing offline. Repaired
complete-suite and revised release gates remain required.

November 2 UTC — [Combined platform quality review](PLATFORM-QUALITY-COMBINED-REVIEW.md)
integrates tested #460 and #459 with the independently reproduced/fixed candidate
focus obstruction. All sixteen runtime files retain component bytes; the original
image-precedence failure/assertion and rejected slow lookup experiments remain
documented. No new source, identity or trust decision. Combined current-head,
native and fresh preservation gates still apply. TD-122 and wider content/device
work remain open; no merge, deployment or inherited approval.

November 1 — [Reader publisher-chrome repair](READER-PUBLISHER-CHROME-REVIEW.md)
keeps header flags/menu graphics and site commerce headings out of new article
captures. Existing article headers, source wording, edited text/images and
explicit reload/cache policies remain. Offline publisher replay preserves all
21 non-header passages and selects the article figure; 125 focused checks pass.
The first isolated rehearsal exposed and now guards existing-image precedence;
new-head acceptance remains required, with the failed attempt retained.
This separate draft adds no catalog data or trust decisions and needs its own
current-head/native/fresh preservation acceptance and release approval. Frozen
#458 and #449 each retain their one unanswered question; source #457 remains
separate. Original 31 accepted definitions/order and guide stay verbatim;
broader TD-122/source/media limitations remain open.

November 1 — [News-first startup review](NEWS-ONLY-STARTUP-REVIEW.md) retains
the tested #455 platform changes while removing unrelated variety, briefing and
publication preparation from login/health/News readiness. News inputs, auth,
polling and human gates remain. Initial real-lifespan public-fixture comparison
preserves complete models/HTML and all 2,982 data files; specialist cold work
moves to its first visit. All 89 focused checks and record validation pass.
Confirmation/current-head/native/fresh preservation acceptance remains; no new
release approval or deployment. TD-122 stays open. Frozen #449 (one unanswered
question) and source #457 remain separate. Original 31 definitions/order and
the governing guide remain verbatim. Earlier notes are dated evidence.

November 1 — [Combined platform review](PLATFORM-PERFORMANCE-STATEMENTS-RELEASE-REVIEW.md)
brings tested Coverage performance #452 and statement-navigation/audit #453
together on live #443 (`f76080d0`). All ten runtime files retain their exact
component bytes; data, schemas, the governing guide and original 31 accepted
definitions/order remain. This combination requires its own combined tests,
native/static/current-head checks and fresh isolated preservation before any
new scoped merge/deployment approval. Component proofs do not approve it.
Frozen source/Map #449 retains its already-delivered question; source #454
is an independent historical-name follow-up. Neither catalog scope is bundled.
Earlier candidate notes below are dated component evidence, not a claim that
this new combined release is already live or approved.

November 1 — The [combined performance review](COVERAGE-PERFORMANCE-COMBINED-REVIEW.md)
retains the five runtime files from tested #448 and #451. All 133 affected checks
and 48 actual canonical/photo-only/combined responses preserve full output.
Local Coverage medians improve 3.2850→2.1748s and 3.1480→1.8394s; physical-phone,
cold-load and production performance remain unproven for this combination.
TD-122 stays open. The larger projection-reuse and custom-copy experiments remain
excluded. Exact-head CI, native review, fresh preservation and scoped release
approval still apply to the combined candidate; live #443 is unchanged.

November 1 — The [photo-reference index](COVERAGE-PHOTO-REFERENCE-INDEX.md)
removes repeated unrelated photo matches from the existing Coverage inventory.
All 59 focused checks and 32 alternating canonical/candidate requests preserve
complete output; two full typed Coverage models match. Public-seed warm medians
improve 3.5272→3.2352s and 4.8195→3.5249s in the two affected scopes. These are
local measurements, not production performance claims. Single-variety and
source-detail paths stay unchanged. A custom-copy experiment was rejected after
mixed actual-page timings. TD-122 remains open; current-head CI, native review,
fresh isolated live-data proof and separate release approval remain. Approved
#443 is already live; later drafts do not reopen its completed release gate.

November 1 — [Combined source/Map review](CATALOG-MAP-COMBINED-REVIEW.md)
reconciles the existing manual source paths with the deployed navigation base.
No collector schedule, store, schema or qualification is added. All 181 focused
checks and native/PDF/static review pass; combined-head CI and fresh preservation
remain. TD-122 stays open: a cold Coverage navigation exceeded the browser wait
before completing. Source coverage and human decisions remain independent of
this release candidate, which is not deployed.

November 1 — Explicitly approved navigation #443, head `e88fcd36`, is merged as `f76080d0` and live. A new verified backup and bounded offline rehearsal preserved all five accounts including Chris.H, 65 profiles, 9,856 existing JSON records, 3,228 data files and four databases. The deployed image retains original mounts/settings and rollback; no new catalog or market-reference data was deployed. The separate local catalog #444 + Map #447 review candidate is now being reconciled onto this live base. Its earlier 179 focused checks and component browser/static proofs remain dated evidence; the new combined head still requires its own tests, preservation and actual release approval. Performance #448 remains separate. Earlier pending-navigation statements below are historical; the explicit approval question has been answered and the release is complete.

October31 debt check — [UK official references](MAP-UK-OFFICIAL-REFERENCES.md) reuse manual Map job health, selection/history and PDF paths. Two source area comparisons remain unresolved and visible; source comparability, wider global statistics and source decisions are not closed. Download/expanded-file/grid limits, source-choice isolation and legacy-job preservation are tested. No new scheduler, paid provider, store or domain normalization is added. Existing TD-122/124 work remains open.

October 31 debt check — The [Map reference crop expansion](MAP-THREE-CROP-REFERENCES.md) reuses the existing capture, selection/history, Map and PDF paths. It corrects observed 0n presentation and case-sensitive withholding handling, without a new store, inferred yields, public-seed rewrite or Trade/Weather normalization change. Broader world/crop statistics and source review remain incomplete; existing performance and host-budget debt is not closed by source coverage. All 123 affected tests pass; native/static/exact-head validation remains required.

October 30 — CAT-01/CAT-02/TD-116 source-depth follow-up:
[Gem-Pack interviews](GEMPACK-INTERVIEW-VARIETY-COVERAGE.md) add ten literal
occurrences while preserving every earlier source, canonical record and saved
decision. Gem-Pack gains named-source coverage but retains five incomplete
checks; neighboring-company labels and uncaptioned photos remain excluded.
Two original documents are readable (one ordinary browser page and one public
PDF copy); direct FreshPlaza and Rejoice PDF HTTP attempts return403 and remain
recorded as such. Complete historical/current portfolios, exact identities,
current rights, independent recall and human authoring stay open. No trust
gate or protected domain schema is changed; this source draft is not deployed.

November 1 — [Current ABZ product photographs](ABZ-CURRENT-PRODUCT-PHOTOS-REVIEW.md)
refresh nine original source sections and retain all 21 names and existing review
keys. Twenty-one credited, permission-held photo references are available through
explicit private-session preview; no image or identity is approved. Shared generic
images and the Milan/Elan mismatch are excluded. The old booklet remains a gap;
18 individual infosheet links are retained without claiming their PDF bodies read.
Source-child counts remain 526 sections / 1,883 occurrences / 165 matches / 1,718
review needs, with 1,258 keys and 66/77 named subjects. Source follow-up sections
are 144 because Milan's specific conflict is disclosed. Original31 definitions,
all previous data and the expansion guide remain unchanged. Live remains #443;
#449 retains its existing unanswered approval question, platform #455 is separate,
and tested source #456 remains the parent until this child independently passes.
Earlier dated notes retain their historical scopes. No merge or deployment.

November 1 — [Recovered Rejoice original sheet](REJOICE-ORIGINAL-TECHNICAL-SHEET-REVIEW.md)
replaces the effective blank-viewer check with one literal printed code, retaining
the original failed attempt. BK 17.006-13, BK3-17.006-13, PS-BK3-17.006-13 and
catalog BK 6-13 remain unresolved; no alias, extra proven cultivar, company role,
trait, photo or growing footprint is approved. Current source child: 526 sections,
420 readable/14 unreadable, 1,883 occurrences, 165 matches, 1,718 review needs,
1,258 combined review keys and unchanged 66/77 named subjects. All 31 accepted
definitions/order and the expansion guide remain unchanged. Live is #443;
#449 retains its existing unanswered approval question. Tested platform #455
supersedes #452/#453. Source #454 remains a tested parent; no release is inferred.
Earlier dated sections below retain their historical scopes.

November 1 — [Historical source-depth follow-up](HISTORICAL-SINGROW-SUREXPORT-REVIEW.md)
adds original Singrow/Surexport name observations with explicit chronology,
source accounting and identity conflicts; no platform debt is declared closed.
An old NUS PDF 404 was recovered via the official report index, retaining the
old failure and new URL provenance. The original human recall/source/name/
rights/photo decisions remain. No domain schemas or backend change, no reopened
TD-001..004, and no inference that source count measures intelligence recall.
Performance #452 and statement-link #453 retain their separate tested scopes.

November 1 — [Splendor historical source](SPLENDOR-HISTORICAL-SOURCE-REVIEW.md)
adds names without calling its current portfolio complete. Source spelling,
month-only date, unnamed-crop exclusions, incomplete current checks and human
identity/role gates remain. No application, schema or domain rewrite was needed.
The requirement ledger's old future navigation gate is reconciled to verified
live #443; all31 accepted definitions/order remain. TD-122 broader Coverage
costs and actual human review queues remain open; this source child changes
neither measured platform speed nor trusted decisions.

October 30 — Explicitly approved combined #440, head0f6bd657, was merged1aef8862
and deployed with a fresh verified backup, bounded offline rehearsal, repeat
current-head checks (5,468 passed) and live/native verification. Five accounts,
65 profiles,9,833 existing protected JSON records,3,191 existing data files and
four databases remain; only37 missing approved import files were added. Settings,
mounts, real first-login state and rollback are retained. Draft441 then passes all
four checks /5,471 tests independently. The separate
[source-detail rendering follow-up](COVERAGE-SOURCE-DETAILS-PERFORMANCE.md)
reduces the large public-seed response77.23% while keeping522 visible rows and
all source content accessible. It is not deployed; server-side TD-122 work and
human source/name/photo decisions remain. Older candidate notes below are dated.

October 30 — Competitive evaluation integration gaps are recorded in the [Stage 1 status](COMPETITIVE-LANDSCAPE-EVALUATION-STATUS.md) and [route checklist](../research/competitive-landscape-2026-10-30-v1/feed-route-checklist.md). Code inspection found recent-five company comparison cards, a one-explicit-company external News handoff from Landscape, and separate Explorer/Gene Editing views; these do not yet implement the mission's shared full-archive multi-company/crop/destination feed. Existing `operates_in` relationships also include IP examination/trial context and cannot stand in for a production/destination model. These are open integration requirements, not claims of fixed defects or browser-tested behavior. No existing resolved debt item is reopened. Research and application work remain pending returned manual batches.

October 30 — [Combined catalog, Learn and Map review](CATALOG-LEARN-MAP-RELEASE-REVIEW.md) reconciles tested draft439 with deployed canonical6fe8bdeb, retaining the approved platform and subsequent Tags code. This new combination needs its own current-head checks, native review and fresh isolated live-data preservation; earlier component proofs and approval questions retain their scopes. No canonical merge or deployment. All original 31 accepted definitions/order remain.

October 30 — [Country-scoped market references](MAP-REFERENCE-COUNTRY-COVERAGE.md) address a bounded part of the Map geography gap: research now reuses existing selectable countries/areas, saved ISO references survive scoping and later catalog identities, and France's missing boundary code is corrected through explicit source metadata. The raw boundary geometry, canonical geography and Trade/Weather vocabularies are unchanged. Norway and other unresolved boundary codes, wider country/crop statistics and human source decisions remain open. Native desktop/412px and 136 affected checks pass. Snapshot PDF review also removed internal country terminology and false gaps caused by omitted sections. Its older briefing shell still has fewer primary destinations than the main app; destinations remain in More, and consistent reporting navigation remains a presentation follow-up. This draft is outside deployed platform #433.

October 29 — Explicitly approved platform-only #433 was deployed after fresh backup, bounded rehearsal and live preservation. Its navigation fixes address the tested TD-123 wrapped-header jump; broader host capacity and TD-122 performance coverage remain open. All five accounts, existing runtime records and databases were preserved; the prior image and rollback remain available. Later releases must retain the shared Workspace/personal Digest boundaries and this platform build. Historical candidate notes below describe their dated heads.

October 28 — [Visual explanations across Learn](LEARN-CURRICULUM-VISUAL-REVIEW.md) extend the bounded curriculum from five to 27 lessons with interactive source-linked explanations, five new schematic designs and one additional attributed public-domain photo used in two lessons. Original records and human edits remain; double-cropping wording is clarified only when its two original fields match exactly. All final 130 affected Learn/static checks pass with one existing warning in 19.14 seconds; desktop/412px review verifies selection, actual photo loading, compact controls and header-safe lesson jumps. Exact-head CI remains required and is tracked in the PR review receipt. This does not close wider lesson/media/source depth, approve scientific claims or alter pending release decisions. No merge/deployment.

October 28 — [Visible source-gap summary](PORTFOLIO-GAP-SUMMARY-REVIEW.md). TD-116 presentation follow-up: the partial-only subject count was mislabeled as every incomplete portfolio. A scoped named company showed zero beside eight open source checks. The badge now counts existing filtered has_source_gaps flags; no domain/service/counter or data change. This resolves that display mismatch, not catalog completeness. All 44 focused checks pass with one existing warning in 53.26 seconds. Native desktop/412px review confirms the corrected gap badge and retained company/berry scope; exact-head CI remains required for this child. Prior433/434 release scopes and source435 review scope remain intact. No merge/deployment or inferred approval.

October 28 — [Original company-release variety depth](COMPANY-RELEASE-VARIETY-DEPTH.md). Original company releases and a grower interview reduce two named-source discovery gaps, not portfolio completeness or technical-debt closure. Historical dates, brands, unnamed selections, marketing roles and unconfirmed photo permission remain explicit. An initial route check exposed a missing visible licensing caveat; the candidate context now carries it. Final 61 affected checks pass with one existing warning in 76.42 seconds. Native desktop/412px review confirms attribution, session image loading/hiding, source context, company filters and the visible Autumn 2022 interview period. Exact-head CI remains required for this child. Existing canonical records, guide, 31 accepted definitions and human gates are preserved. No merge/deployment or repeated/inferred release approval.

October 28 — [Catalog/platform compatibility](CATALOG-PLATFORM-COMPATIBILITY-REVIEW.md) reconciles source431 on tested platform433 without changing frozen review heads. Shared photo preparation retains all current catalog output, larger-preview and name/permission holds; all 31 accepted definitions/order remain. Final72 affected checks and full-output parity pass. Public64-profile corpus remains516 sections/1,854 occurrences and field gaps11/13/33/10. Current-head CI/native review and any later release-time live-data proof/approval remain required. Existing actual approval questions are not repeated or reinterpreted.

October 28 — [Combined platform release review](PLATFORM-COMBINED-RELEASE-REVIEW.md) integrates frozen #421 with #432 for one current acceptance check. Shared research/account-private Digest, on-demand profile work, responsive navigation and the visual guide remain; News relevance and phone Reader wrapping are included. Both documentation histories and all 31 accepted definitions/order are preserved. Catalog/source enrichment stays separate. Combined tests, native review, exact-head CI and a fresh isolated live-data preservation check remain required; no merge/deployment or inherited approval.

October 28 — [News company-name relevance](NEWS-COMPANY-NAME-RELEVANCE.md) addresses a live BlackBerry software-licensing false positive through shared fresh/cached/stored News context checks. Fruit and mixed agricultural technology controls remain; original captures and human feedback are retained. Initial 108 affected tests pass; native/exact-head CI remain. This is partial TD-015 progress for current News, not closure of its separate legacy relevance-screen lane or a universal precision claim.
October 27 — coverage profiling: the full page measured 6.461 seconds initially
and 4.036 seconds repeatedly on the isolated 65-profile production copy. Profiling
identified 8,444 repeated source-photo validations; a request-local catalog lookup
now applies the same identity/crop/ambiguity/code-label/reuse gates once per source
photo. All 76 affected checks pass. The [full-output comparison](VARIETY-COVERAGE-PHOTO-PERFORMANCE.md)
retains identical HTML and reduces repeated responses from 3.93 to 2.81–3.01 s.
New current-head CI, committed-head populated-filter/browser and final release
review remain before shipping this extension.
The prior #410 implementation already passed native desktop/phone review and
current-base preservation; older browser-pending notes below are historical.
TD-122 remains partially addressed, including large HTML and other repeated scans.

October 23 — selected-variety continuation: [on-demand name review](VARIETY-PROFILE-DEMAND-LOADING.md)
keeps a catalog-wide audit off the initial profile request. On an isolated
65-profile production copy with normal startup warm-up, alternating second
requests fall from 2.071/1.902 to 0.649/0.679 seconds. Other profile fields and
both name findings match exactly; 9,770 protected JSON files and accounts remain
unchanged. Reader parity covers 3,462 sources. Browser review, current-head full
CI and release approval remain. TD-122 is still partially addressed.

October 27 — [shared Workspaces and personal Digest](SHARED-WORKSPACES-PERSONAL-DIGEST.md):
the user confirms collaborative Workspace content and shared company marks/lists.
Per-account layouts already ship; Digest saves, reading state and subscriptions
now have an account-scoped implementation over the existing JSON stores. The
first 75 affected tests pass. Browser/current-head CI, runtime-preservation and
release review remain; no production migration or private Workspace ownership
is claimed. Existing shared legacy reading history is retained explicitly.

### TD-123 — Wrapped shell hides section headings after a jump

Observed October 27 on a 412-pixel coverage screen: the shared header ends at
133px while the filtered profile section lands at 99.86px (heading at 129.20px).
Fixed per-page offsets do not follow wrapped navigation, font changes or zoom.
Impact: the section kicker and top of its heading can be obscured; source data
and review actions remain available. Severity: low; frontend regression, no
trust or data-loss risk. Status: **in progress** in the shared-navigation draft.

The shared shell now measures its actual header and supplies page-anchor offsets
through a separate final stylesheet. Candidate and living-document quick-nav
offsets, inner table scrolling and Reader offsets remain component-owned.
The script never changes the selected hash, scrolls the page or stores preferences.
It runs before page-specific navigation. Header resize, font readiness and restored
pages update the measurement. Automated script behavior and 59 focused shell/profile/candidate regressions
pass. Actual phone/desktop initial/filter jumps, current-head CI and release
review remain. Regression: `tests/test_workspace_anchor_offsets.py`.

### TD-124 — Unbounded review containers compete with the production VPS

October 28: the prior-boot kernel journal confirms global memory exhaustion
killed production `uvicorn`; the provider console also showed logging failure.
Several old app previews had no memory cap. The user authorized recovery and
an IONOS restart restored the unchanged release and original runtime mounts.
Old app previews remain stopped; four task previews now have explicit limits.
The completed navigation preservation receipt was recovered, not rerun blindly.

[Bounded offline rehearsals](../07-static-deployment/BOUNDED-VPS-REHEARSALS.md)
adds serialization, health/headroom gates, local image pinning, isolated-copy
validation, network isolation, resource/time limits and exact-container cleanup.
This guard coordinates its own jobs only. Persistent browser previews still
require an explicit budget, one-at-a-time operation and cleanup. Broader host
capacity monitoring and a separate review host remain open; the incident is not
resolved by weakening data, CI or human review gates.
October 28 — [National berry-rights records](NATIONAL-BERRY-RIGHTS-REVIEW.md)
add 19 unreviewed scopes / 69 entries across four crops. Two historical bulletins,
a USDA abstract and an Argentine act retain legal stages, literal numbers and
name bridges; an earlier notice is unavailable. Corpus: 516 sections / 1,854
occurrences / 165 matches / 1,689 review needs. Kwanza's newly documented coded/
uncoded bridge holds its existing photo for name review; public-seed photo gaps
become 11, with rights/traits/company gaps unchanged at 13/33/10. Raw photos,
saved user choices and all canonical records remain. Three direct captures
succeeded and two timed out; 15 selected PDF pages were visually checked.
Initial 40 affected checks pass; final metadata/native/current-head verification
is required. This source-only child stays outside frozen release #430. Its
approval question and the separate #421/#426 scopes remain unchanged. All 31
accepted definitions/order, the guide and human gates remain.

October28 — TD-116 [Plablue original figures](PLABLUE-ORIGINAL-FIGURES-REVIEW.md):
two original claims and full-size monochrome figures supply held references for
Blue Manila/Blue Maldiva through existing aliases. Printed 1542/1545 table labels,
Legacy/Biloxi comparator text and 15.07.018/15.09.003 illustration wording stay
literal and separately scoped; no value or alias is silently corrected. Public
photo gaps fall from 12 to 10; other fields remain 13/33/10. Final 34 affected
checks and native review pass; CI/release gates and CAT-01/CAT-02/TD-116 stay open. No
canonical data, schema, current-rights, human identity or permission decision.

October28 — TD-116 [held-photo routing](VARIETY-PHOTO-IDENTITY-REVIEW-ROUTING.md):
an already captured Rutgers D'Light image was correctly identity-held but appeared
as No photo. Directory/profile/editor/coverage now expose the source and name
review action without linking/loading the held image or approving the NJ09-2-1
association. The handoff keeps coded/uncoded leads together; wrong crops, saved
hiding and private/public gates remain. Final47 affected checks pass. Counts and
schemas are unchanged; CAT-01/CAT-02/TD-116 and actual human decisions remain open.

October 28 — TD-116 related-source presentation: current and legacy Rights/IP
views now distinguish reviewed source publications from the exact original
filings above them. Related reports/reprints start collapsed and retain their
existing source dates and reader links. Pending source details remain private;
sixteen focused checks pass, including unchanged hashes for both legacy records.
The two hash-guarded metadata proposals below still require human review.
No canonical dates, source approval, rights status or catalog counts change.
Native active/legacy desktop and412px checks pass. Scoped stacked filing/source
rows correct the legacy phone's compressed horizontal layout, with an updated
stylesheet version so existing browser caches receive the fix.

October 28 — TD-116 source-provenance follow-through: native inspection found
an existing Opi-linked Evidence record whose source URL is a2018blogreprint,
while the new original grant is2013; its publication date must retain the
meaning of that separate document. An existing Eureka-linked source date is
its2012filingdate, while the original grant is2015. Hash-guarded private review
proposals retain both records without rewriting approved metadata. Related
source records below Rights/IP also need clearer context labeling so source
publication approval cannot be read as a focal grant/current-rights decision.
The new direct original claim links and Eureka correction-page note remain
unreviewed references; identity, source and human metadata gates stay intact.

October 28 — TD-116 [three additional profile images](REMAINING-PROFILE-IMAGE-REVIEW.md):
Eureka, Opi and Eterna gain exact-subject held references, with original claims
and the comparison-only correction retained. Public64-profile image gaps15→12;
rights/traits/company gaps13/33/10 stay open. No schema or crop-specific fix is
needed. Baridi132/137, RedSayra403, independent recall/human decisions, current/
historical coverage and the remaining sourced profile fields remain unresolved.
Source release preparation/current65-profile preservation are separate gates;
platform421's actual approval is pending. No deployment occurred.

October 28 — TD-116 [full-size figure follow-up](FULL-IMAGE-PREVIEW-REVIEW.md):
four earlier thumbnail references now have guarded larger previews without
changing source-photo IDs or orphaning user edits/hides/history. Newer captures
and edited source records win. Reuse and identity remain unconfirmed; no public
image leakage or automatic fetch is introduced. This closes the implementation
part of the four-thumbnail follow-up, subject to native/current-head checks;
15 public-seed image-reference gaps, color-photo enrichment, source/identity
review and independent recall remain open. Platform421 is a separate review.

October 28, later TD-116 [filing-figure review](ORIGINAL-FILING-FIGURES-REVIEW.md):
seven existing profiles gain held full-size technical figures and original claim
links; the public seed has fifteen remaining image-reference gaps. Forty-seven
separate context labels preserve later comparisons and source inconsistencies.
Unknown reuse, current rights, identity/canonical authoring and the independent
human worksheet remain open. Monochrome/sideways scans are qualified references,
not substitutes for later sourced color photos. Earlier four ABB image entries
in #418 retain their original low-resolution thumbnails; a future full-figure
variant check must preserve those captures and user edits rather than silently
replace their metadata. No new backend or crop-specific workaround is added.

October 28, later TD-116 [original-photo follow-up](ORIGINAL-VARIETY-PHOTO-FOLLOWUP.md):
eight further existing profiles gain held image references. Nine photo
observations use eight image URLs; named comparison positions remain separate,
flowers are not labeled fruit, and the blueberry Keepsake image stays within
its crop. The public seed has 22 missing photo references, including two declared
examples; rights/trait/company gaps remain 13/33/10. No permissions, identities,
canonical fields or current rights are approved. TD-116 remains open.

October 28 — TD-116 source follow-up: [raspberry original filings](RASPBERRY-ORIGINAL-PATENT-REVIEW.md)
now link four literal ABB denominations to inspected claims and attributed fruit
figures. This closes a bounded missing-reference gap, without approving their
commercial-name associations or Allberry/ABB legal-entity equivalence. Conflicting
Baridi codes and parent spellings remain explicit; full portfolio coverage,
canonical authoring, independent recall, current rights and image reuse stay open.

The same follow-up now closes twelve more named-profile photo-reference gaps,
with a thirteenth university photo still held for code/name review. The public
seed retains 30 missing-reference profiles (including two declared examples);
13 rights, 33 cited-trait and 10 company-link gaps remain. These are field
inventories, not permission or completeness scores. Hash-guarded warning overlays
preserve source corrections and full-source cautions while reducing unrelated
candidate warnings; no operator record or human decision is replaced. TD-116
remains open for source access, identity, complete portfolios and reviewed fields.

### TD-SEARCH-001 — Search/research quality acceptance remains open (2026-10-26)

The [search/research review checkpoint](SEARCH-RESEARCH-QUALITY-V1.md) adds shared
passage/query retrieval, topic reports and bounded public source discovery. It
does not close TD-112 or establish Google parity. The historical failed request
trace is unavailable; the 24-query live pool still needs source-inspected
relevance/event judgments, complete comparable Google depth/date captures,
broader semantic recall and general syndicated-event grouping. Research Desk's progressive enrichment and provider-neutral routing also
remain partial; the broad-topic date scope was repaired on October 28. Google began blocking second-page captures; missing captures
must not be scored as legitimate empty results. Automatic page-load web queries
were rejected by approval review; the explicit described search action remains.
No deployment until the acceptance gaps are resolved and the user reviews the
candidate. Evidence and limitations are in the linked checkpoint and benchmark
metadata; fixture success is not live parity proof. Status: **active**.

October 29 checkpoint: topic source capture now streams provisional matches through the existing explicit action; other providers stream qualified metadata-only candidates while slower checks continue. Narrow related-coverage grouping preserves separate introduction/licensing milestones. Offline citation replay checked 72 quotations across 24 saved queries with no fidelity failures; this does not verify source truth or complete semantic citation support. The updated public relevance status still lacks 448 judgments and ten comparable Google queries. Broader event/multilingual grouping, provider-neutral progressive acquisition and semantic recall remain open. See SEARCH-RESEARCH-QUALITY-V1.md.

October 28 checkpoint: Research Desk broad questions now retain all available dates, with strict explicit publication ranges and exact relative day windows. Compressed-PDF capture now supplies bounded page-located excerpts. Historical keyword backfills can resume from private completed-search checkpoints without new provider searches. Offline scoring reports 495 missing query/URL judgments and ten non-comparable Google queries; aggregate Google parity remains UNVERIFIED. General event grouping, progressive enrichment, provider neutrality, broader semantic recall and comprehensive variety source parity remain open. See the existing search checkpoint for measured limits; no deployment approval is inferred.

October 27 live Floricane check: the actual combined Report Builder path retrieved and cited the checked NC State and GPG primary pages in the top three for all three regression wordings. However, the new recurring monitor added zero unique candidates to the existing broad Blackberry News query in this sample. Its only recent hit described primocane production. Archive-only matches remain zero in the checked-out canonical corpus; the independent 30-day News gate excludes the February/September Ervin milestones. Retrospective acquisition/backfill and direct-topic relevance remain open. See [targeted assessment](FLORICANE-RECALL-ASSESSMENT-2026-10-27.md); this is not mission acceptance.

October 23, 2026 follow-up: [Performance, reader and publisher coverage](PERFORMANCE-READER-PUBLISHER-COVERAGE.md)
records measured reductions in Brief, Live Intelligence, Variety and Monitoring
response times, generic exact-publisher reader recovery, and publisher-first
Packer/Watershed discovery. Bounded listing coverage, publisher outages/access
limits and browser/network latency remain explicit operational limits; no
exhaustive archive recall or automatic trusted publication is claimed.

October 22 — #407 is approved and live at `64099c00`. Both check sets pass
5,153 tests; ten signed-in HTTPS routes, all 9,816 protected files and account/
social rows are verified. Emerald returns in 9.867 seconds after removing the
unrelated pending-attribution scan. Discovery still dominates the remaining
profile wait; TD-122 remains open. Earlier draft/CI statements below are dated
implementation evidence rather than current release status.

October 21 — selected-profile follow-up: [entity attribution measurements](ENTITY-PROFILE-ATTRIBUTION-PERFORMANCE.md)
identify a 1,721-story full-catalog attribution scan as the main Emerald delay.
A selected-entity precheck retains the full matcher for possible matches.
39 affected tests pass; alternating isolated requests fall from about 41.5 to
10.4 seconds with byte-identical HTML and preserved current data/accounts.
Full-context parity also passes with helper functions serialized by stable name.
Browser/release checks and fresh CI remain; ten-second profiles and broader
TD-122 work are not considered resolved.

October 21 — TD-122 continuation: [Reader text analysis](READER-TEXT-ANALYSIS-PERFORMANCE.md)
removes repeated summary cleaning and quadratic block membership without caching
records or changing consent thresholds. All-field parity covers 1,270 retained
local records; 119 focused/existing Reader checks pass. Production-size page
measurements, repeated corpus scans, large HTML and route contention remain open.
Source/name/identity review and qualification gates are not performance shortcuts.

The same follow-up now avoids Reader classification of metadata-only article
inputs after checking recoveries and captures. Another 59 focused/existing tests
and complete 64-profile/1,165-candidate local parity pass. The initial small
Reader-only server change did not show repeatable page latency improvement;
the larger fast path requires a new-head server comparison and full CI.

October 28, 2026 — [Gene Editing source closeout](GENE-EDITING-LANDSCAPE.md):

- **TD-GENE-001 — public-source follow-up completed.** The user-supplied manual
  research fallback and original-source audit cover all eleven seeds. All 30
  prior excerpts were rechecked; 16 additional originals are scoped in a dated
  package. Paid Deep Research responses remain historically truncated and the
  quota blocker is not rewritten as success. No further paid calls were made.
- **TD-GENE-002 — public identity scopes reconciled.** PSI and PSG are separate
  legal counterparties in one retained monitoring dossier. The current PSG
  account corroborates partner roles and reports Simplot investment, without a
  control/parent inference. MARA identifies Qi Suzhou separately from Beijing;
  university-hosted recruitment links Shunfeng to bellagen.cn. Unknown equity,
  contract novation, IP ownership and separate BellaGen incorporation remain
  unasserted facts, not invented identity merges or blocked implementation tasks.
- **TD-GENE-003 — record follow-up completed with bounded access limits.**
  FDA VPM records, Health Canada S4A, Defra confirmation and MARA soybean
  certificates are recovered. None is blanket food approval or proof of sales.
  Rendered PSG/Heritable pages close prior extraction gaps. PubMed bibliographic
  text was recovered through the web tool despite HTTP blocking; full publisher
  text, some official endpoints and actual later trials/sales remain unavailable
  and explicitly unasserted. Monitors do not imply exhaustive recall.
- **TD-GENE-004 — source audit completed; normal human gates retained.** The
  46-candidate review packet is prepared. Publication/Atomic Evidence decisions
  remain human-owned, and runtime decisions supersede snapshots. CSV and
  printable HTML satisfy this slice's export scope. Native saved views and
  geographic SVG/PDF are explicitly deferred optional enhancements. No new
  company universe, model qualification or automatic trusted graph is introduced.

The October 21 feature was merged/deployed with successful current-head checks
and 5,115 passing tests. The October 28 closeout requires its own CI/release
receipt. Production preparation/delivery must run as UID 1000, matching the web
application; root-only alias files caused the initial deployment rollback.

### TD-122 — Candidate review rebuilds names and sends oversized pages

November 5 — The Reader checks whether a sentence discusses an access prompt
only after finding a matching prompt. Ordinary article text also skips the
wall-dominance calculation when no wall blocks exist. In eight fresh isolated
Linux processes, 12 rendered responses and complete page, candidate and article
models matched. Reader results matched for all 3,046 records in each pair.
Cold Company fell from 5.62 to 5.32 seconds and the Company-first workflow from
10.97 to 10.14 seconds. Cold Candidates was effectively flat (4.77 to 4.74
seconds) and its workflow rose from 9.89 to 10.03 seconds. All 333 affected
tests passed. The read-only comparison preserved 26,621 snapshot files and
four databases. Broader cold-load performance remains open.

November 2 UTC — [Candidate keyboard focus](CANDIDATE-KEYBOARD-FOCUS-REVIEW.md)
addresses the reproduced phone Shift+Tab obstruction without changing floating
navigation geometry. The baseline link center hits the bar; the fixed phone
and desktop centers hit the intended link, with measured clearance. All 22
affected candidate/anchor checks pass. Final-head/static/preservation acceptance
remains. This scoped interaction repair does not close the broader cold-load,
graph/copy work or physical-device portions of TD-122.

November 1 — [Coverage identity lookup experiment](COVERAGE-IDENTITY-LOOKUP-REVIEW.md)
targets the measured cold-handler blocker with optional request-local row
selection, retaining the original matcher and human gates. A per-call Python
fingerprint implementation preserved full typed models/HTML but regressed
6.58 to 8.26 seconds, so it was rejected. Complete-record freshness checks
reduced the initial cold sample to 4.15 seconds; repeat samples stay near two
seconds. Final confirmation, current-head/native and fresh preservation remain.
No production improvement or completion claim; this is a separate child of
#458. TD-122 and broader cold-load work stay open.

November 1 — The #448 draft is reconciled onto live #443. A larger guarded
request-projection experiment preserved the complete 10.47 MB / 5.01 MB models
and all 40 rendered responses. It actually exercised reuse, but its fuller
sequential sample made broad Coverage slower (4.16 to 5.91 seconds warm median),
so the experiment is removed from the draft. The simpler source-validation and
source-only field work remains. All 92 current-base focused checks, full-model/24-response parity and
desktop/412px review pass; exact-head CI remains. No overall Coverage or
production latency improvement is claimed. TD-122 stays
open, including repeated graph construction, copying and cold host costs.

October 31 — [Request-local source work](COVERAGE-REQUEST-WORK-PERFORMANCE.md)
shares validated observations for one request and skips unused candidate
provenance in the field inventory. All 90 affected tests pass; full models and
24 rendered responses retain original content. Source/profile samples improve,
but Coverage timings are mixed, including a slightly slower company filter.
Desktop/412px and 1,797-page static review pass. This separate draft requires
exact-head CI and later release review; TD-122 remains partially addressed.

Historical source-review observation below is addressed by the platform keyboard
repair now included in deployed #468. It is retained as the original finding,
not a request to repeat that repair; wider performance/device debt stays open.
November 2 UTC — Native [original-infosheet review](ABZ-ORIGINAL-INFOSHEETS-REVIEW.md)
finds a separate phone keyboard-focus issue: after PageDown/Tab navigation, the
Name reference link can sit at y146-167 beneath the sticky jump bar (around
y127-185) on the 412px emulation. Manual scrolling exposes the link and no page
overflow is present. Source-only work leaves runtime styling unchanged; a
separate platform repair must prove focus/anchor clearance while preserving the
floating alphabet navigation, density and authoring gates. Do not call that
keyboard check passed. Existing performance/physical-device debt remains open.

October 30 — Separate [collection/company lookup follow-up](COVERAGE-COMPARISON-REQUEST-PERFORMANCE.md)
removes repeated exact-name preparation and source/company scope scans within a
request. Alternating public-seed projections and 12 authenticated fixture
requests preserve their complete models and exact HTML. Windows function
timings improve, but route timings are noisy and the 1.76 MB hidden-detail page
remains. Current-head tests/CI are retained in its separate draft receipt; it
does not modify the approved #440 image or close TD-122. No domain or human
review behavior changes.

October28 coverage follow-up: [request-local photo preparation](COVERAGE-PHOTO-REQUEST-PERFORMANCE.md)
removes repeated validation and discrepancy calculations from the64-profile
inventory. Alternating exact-baseline calls return identical40,819-byte results:
before6.606/4.8731s, after0.5857/0.6256s. All69 affected checks pass with one
existing warning; native64-row/filtered/phone/review-handoff checks pass and
exact-head CI remains. The index exists for one
call only; edits, ambiguity, existing holds and hidden-photo choices stay live.
No registry/domain schema or trust behavior changes. This improves one measured
bottleneck; candidate rendering, representative route/runtime timings and wider
contention remain open. Frozen release421/426 decisions remain separate.

October 14: the isolated 1,157-row review page returned about 4.1 MB in 8.066 s;
one alphabet group returned 257 KB in 6.940 s. Profiling recorded 579,425 repeated
literal normalization calls. The [bounded text-cache fix](CATALOG-NORMALIZATION-PERFORMANCE.md)
preserves all matching and review semantics and improves alternating isolated
discovery runs with identical projections. Status: **partially addressed**;
large-page rendering, repeated discovery scans, representative live/mobile
measurements and wider route contention remain open, medium-severity work.
Changes to names, aliases, codes, crops and human decisions must remain visible
immediately. Regression: `tests/test_variety_identity_normalization_cache.py`.

October 14, 2026 sustainability sourcing: [access contract](SUSTAINABILITY-SOURCE-COVERAGE.md).
Open limitations: The Packer rejects direct production-host requests (403), so
indexed discovery cannot guarantee section completeness. The selected-reader
Firecrawl fallback now recovers verified exact-story text where available.
Watershed's sitemap reports modification dates; accurate original-publication
chronology depends on publisher/index metadata. These paths do not establish recall.
Firecrawl deployment pass-through is repaired and the operator's existing key
authenticated successfully against the exact Packer section and recent article.
Bounded selected-story retrieval is implemented; API failures, missing exact
listing matches and uncertain publisher body structure remain explicit limits.
The stopped timer is restored for keyless News through the existing scheduler,
with a scoped service drop-in and an actual News-cache runner. Berries Australia's
transient 507 now has a bounded retry; persistent publisher errors remain visible.
These probes do not establish complete publisher-section coverage or measured recall.

**TD-116 original-paper follow-through — October 13:** The CAS announcement
omitted names present in its original paper. Hawaii-4 and Benihoppe now reach
identity review as research material; CAS release coverage remains partial and
no company role, trait, right, footprint or photo permission is approved.
See CAS-ORIGINAL-PAPER-SOURCE-REVIEW.md. Original-source follow-through and
independent human recall remain required; volume does not establish completeness.

**TD-116 whole reference-gap cohort — October 13:** All 17 starting profiles are
accounted for, including one explicit fictional seed, four unapproved naming
associations and eight bounded unknowns. Four existing profiles gain original
CPVO/US/Ukrainian references; the copied preview's reference gap falls from
17 to 13. Twenty-two other-crop homonyms are excluded. Application, title,
rights-registration and publication dates keep their distinct meanings.
All 332 protected files and 64 stored profiles remain unchanged. See
REFERENCE-GAP-COHORT-REVIEW.md. TD-116/CAT-01/CAT-02 remain open: source codes,
other jurisdictions, current/historical portfolios, source/identity/catalog
review, traits, attributed photos, regions and independent human recall remain.

**TD-116 current source refresh — October 13:** The original current Pairwise
Products page now explicitly names Fontana; its earlier unnamed product page
stays intact. One candidate and two reuse-unconfirmed image references are
retained without inventing identity equivalences, rights, roles or footprints.
The bounded audit has 408 sections /1,608 observations /1,142 derived keys;
64 canonical varieties and existing human decisions remain unchanged. See
FONTANA-SOURCE-COVERAGE-REVIEW.md. Current/historical coverage and human
catalog/recall work remain open; the live platform release is separate.

### TD-121 — Cultivar denominations misclassified as breeding codes

The [original patent follow-up](UF-ORIGINAL-PATENT-REFERENCE-REVIEW.md) reproduces
an erroneous conflict between the filing name Emerald and the existing selection
code FL 95-209a. A denomination repeating its name is neither another breeding
code nor a statement that a code is absent. The correction retains explicit
codes, real conflicting pairs and saved human decisions. Forty-two targeted tests
pass, and all seven original documents reach their existing profile projection
against the complete corpus. Full CI/browser review remain. No canonical identity,
alias, ownership, current-rights or model-qualification decision changes. The
source follow-up remains separate from live release #398; CAT-01/CAT-02 stay open.

### TD-120 — Publisher disclosure lists disappear from captured source text

The [source-disclosure repair](PUBLISHER-DISCLOSURE-SOURCE-REVIEW.md) reproduces
23 cultivar entries omitted from an original public page before detection runs.
The bounded, source-anchored repair retains all 23 on exact-response replay,
while excluding menus/templates and preserving older captures and review gates.
The capture release passes all four required checks at f93aa702 (4,972 tests)
and an isolated host rehearsal. Its repaired text also exposed missing downstream
list-format detection: zero names before, all 23 after the current generic parser
repair. Ten match catalog records; thirteen need review. Twenty-one synthetic
parser/integration tests and desktop/412px review pass; fresh required checks for
that later change remain. Twenty additional source copies are pending, not
authenticity decisions or catalog additions. Independent human recall and broader
TD-116 remain open.

### Repeated register captures — October 13 UTC

The [four-berry recheck](CPVO-REFERENCE-COHORT-REVIEW.md) distinguishes Cargo's
withdrawn application from its later numbered title and exposes source-reported
status. Repeat captures now share one reference display row, with original
links and dated/changed context retained. Different authorities, applications
and grants cannot coalesce. No trust state or canonical identity is changed.
Sixty-five related and 26 final history tests pass; current-head CI and release
package/rehearsal remain required. Broader portfolio/current-rights/recall debt
and all actual human review decisions remain open.

### Original register projection blocker — October 13 UTC

The [reference review](IMPORTED-REGISTER-REFERENCE-REVIEW.md) reproduces and
repairs existing numbered register imports being absent from private profiles
and profile-field inventory. The live CPVO recheck also exposed a denomination
being falsely treated as a second commercial label; only that invented
self-pairing is removed. Cross-source conflicts and human decisions remain
enforced. No domain schema, resolver, CPVO adapter or trusted records change.
Sixty-eight related tests and thirteen final date tests pass; fresh current-head
CI and release rehearsal remain. Broader rights/portfolio/recall/media debt
and all human reviews remain open.

### Release package follow-up — October 13 UTC

The first current-code isolated Docker build reproduced a packaging omission:
canonical Social Listening added `COPY docs/v2/social-source-access.json`, but
the release archive still used the older explicit inputs. The archive now
includes that committed public configuration, with a regression that checks
every local COPY input in the current Dockerfile. Private runtimes remain
excluded. The failed build occurred before a new review container started;
production and existing review containers were untouched. Fresh exact-head CI
and a successful rebuilt host rehearsal are required; no release is inferred.

### TD-119 — Restored backup replays the collection lease

The draft originally used TD-117; canonical now reserves TD-117 for Social
Listening debt and TD-118 for NABC/USHBC identity. The lease defect is TD-119;
its reproduced evidence and repair are unchanged.

| Field | Current evidence |
|---|---|
| Status / owner | active — draft fix; ops/platform |
| Reproduced defect | Backup under `pipeline_lock` includes its own live `inbox/operations/collection.lock`; recovery can block collection for six hours. |
| Draft repair | Exact-path exclusion on new archives; full integrity verification but no lease replay on legacy restore. Existing target owners and same-named history files remain unchanged. |
| Verification | 18 focused tests; record validation and full public build; 79-file actual local inbox recovery with 32 pending copies and successful new lease acquisition. |
| Remaining | Fresh exact-head CI, final code package and complete review-runtime rehearsal; real production backup before approved deployment. No merge/deploy or source/catalog approval. |
| Review | [Recovery review](REVIEW-RUNTIME-RECOVERY-REVIEW.md). Earlier TD-047 proof remains dated history. |

## Current catalog debt — October 12, 2026

The [Cornell photo follow-up](CORNELL-VARIETY-PHOTOS-REVIEW.md) adds four
permission-held references, reducing missing catalog photo references from 53
to 50 of 64 profiles. Rights, traits and organization rows are unchanged. Source
captions do not approve identities or reuse; current portfolios, independently
reviewed recall and actual human catalog decisions remain incomplete. TD-116
remains open and evidence-class maturity counts below are unchanged.

TD-116 remains open. Source-name discovery, original patent links and attributed
photo references improve coverage but do not establish complete portfolios,
current rights, independent human recall or approved catalog growth. See the
[catalog mission](VARIETY-CATALOG-COMPREHENSIVENESS-MISSION.md) and
[latest four-berry original-source evidence](REGISTER-LIST-52-INTAKE-REVIEW.md).
The 388 checked heading observations add 321 candidate keys, while body/parent
recall, per-entry company associations and all human catalog decisions remain open.

The mixed-program source association blocker is addressed by [entry-level
company context](ENTRY-COMPANY-SOURCE-CONTEXT-REVIEW.md), shared by candidate
filters, company tables and coverage counts. The [searchable organization
follow-up](SEARCHABLE-ORIGIN-ORGANIZATIONS-REVIEW.md) retains 160 entries with 168
source associations across 20 existing organizations; 60 further entries have
unresolved organization wording. 228 remain unassigned. Source context never
approves company roles. The breeding-program varieties-tab crash is also fixed;
an absent company dossier no longer hides source discoveries.
TD-116 remains open for complete portfolios, profiles and independent recall.

The [profile-field inventory](VARIETY-PROFILE-FIELD-COVERAGE-REVIEW.md) now
shows actual catalog gaps: 50/64 without photo references, 35/64 without
patent/PVR references, 33/64 without cited traits and 10/64 without linked
organizations after the [active-role correction](VARIETY-PROFILE-ORGANIZATION-REVIEW.md).
Counts are scoped field presence, not current rights, independent
measurement or catalog completeness. Phone visual verification remains.

The active/resolved debt rows and dated proof below remain unchanged.
[Historical progress updates](TECHNICAL-DEBT-REGISTER-HISTORY.md) preserve the
previous introductory updates verbatim. Do not reopen resolved UI-lane items or
change evidence maturity to disguise gaps.

Historical work that is already shipped stays out of ACTIVE unless it still
hurts operators or trust.

**How to update:** every source/domain expansion, V2 surface migration, or
performance finding that remains after the PR should add or close a row here.
Do not invent coverage in `INTELLIGENCE-COVERAGE-MATRIX.md` to hide a gap;
record the gap here if it is operational debt.

Status values: `active` · `limitation` · `resolved` · `monitoring`

Owner lanes: `platform` · `product` · `data` · `ops`

## Collection Runtime + Data Integrity V1 production proof (2026-08-22)

IDs TD-038 through TD-046 are owned by the qualitative-coverage and Global
Search missions. The runtime items therefore
use the next unclaimed IDs; the duplicate draft IDs are not aliases. IDs
TD-055 through TD-057 in this summary table are Production Collection
Operations V1's own (fixed-window scheduling, analyst throughput,
acquisition reliability) -- distinct from the full-entry TD-058 through
TD-061 below, which are Relevance Screen Boundary V1's (2026-08-23),
renumbered up from an initial draft TD-055/056/057/058 after a real,
confirmed collision with these same table rows. Claim Testing V2 originally
drafted TD-055 as well; that ID is reserved for Production Collection
Operations. Claim Testing debt is TD-062 (no first-class Claim object) and
TD-063 (queue warm latency). Review Capacity + Collection Backpressure V1
added TD-064 (no append-only review decision ledger). Unknown-Event
Discovery + Query Coverage V3 (2026-08-23) originally drafted TD-062
through TD-065, then TD-064 through TD-067 after the first real collision
(Claim Testing V2's own TD-062/TD-063 full entries), then renumbered a
second time to TD-065 through TD-068 after discovering Review Capacity +
Collection Backpressure V1 had concurrently landed its own TD-064.

| ID | Area | Finding / resolution | Severity | Status | Regression test |
|---|---|---|---|---|---|
| TD-047 | runtime backup | Deterministic checksummed `data/` + `inbox/` backup/restore is live-proven. Production proof found the first secret-name filter also dropped a legitimate Evidence filename containing the word `secret`; matching is now limited to exact secret-like path components/stems and the real-style filename is a regression case. | High | resolved | `tests/test_runtime_backup.py` |
| TD-048 | idempotency | Patent/CPVO/trade/weather seen state did not account for acquisition/configuration changes. Versioned configuration signatures now invalidate only derived seen indexes. | High | resolved | `tests/test_acquisition_state.py` plus monitor tests |
| TD-049 | runtime logs | Host cron logs defaulted to a worktree-local inbox rather than the deployed runtime bind mount. Default moved under `demo-runtime/inbox/operations`. | Medium | resolved | script inspection; VPS path proof |
| TD-050 | orchestration | One registry-driven dispatcher now gives article/news, spoken media, patent, CPVO, and backup independent cadences and persists `SUCCESS`/`PARTIAL`/`FAILED` outcomes. Useful partial Source runs no longer make systemd wholly red. Trade/weather remain evidence-based manual pilots. | Medium | resolved | `tests/test_pipeline_scheduler.py`; `tests/test_pipeline_health.py`; VPS systemd proof |
| TD-051 | retention | Daily on-host backup rotation now creates and verifies a new archive before retaining 14 valid archives; invalid archives are preserved and retention cannot drop below two. Off-host replication remains unresolved. | Medium | active | `tests/test_runtime_backup.py`; `docs/v2/PRODUCTION-COLLECTION-OPERATIONS-V1.md` |
| TD-052 | locking | Manual non-media monitors did not share the recurring runner lock. Every mutable collector CLI now uses one runtime lease; the deployed UID 1000 app user can write the persistent lock directory. | High | resolved | `tests/test_pipeline_lock.py`; VPS write probe |
| TD-053 | tests | Host-specific `/opt/cursor/artifacts` paths and fixed wall-clock assertions failed on Windows/constrained hosts. Performance artifacts now use `tmp_path`; direct call-path instrumentation guards forbidden expensive work. | Low | resolved | `tests/test_morning_brief.py`; `tests/test_global_search.py`; `tests/test_ui_v2_shell.py` |
| TD-054 | status diagnostics | Root cause was item-by-item orchestration with repeated broad trusted-Evidence/draft scans. Default status now reads persisted run/pipeline state and cheap current counts; the former deep audit is explicit via `--audit-items`. | Medium | resolved | `tests/test_collection_status.py`; VPS timing proof; `docs/v2/PRODUCTION-COLLECTION-OPERATIONS-V1.md` |
| TD-055 | fixed-window quantitative scheduling | Trade (72 fixed Comtrade requests) and weather (fixed historical comparison) do not yet advance a rolling release/window, so both correctly remain manual rather than repeatedly polling static history. | Medium | limitation | `data/configuration/collection_pipelines.json` |
| TD-056 | analyst throughput | Review Capacity + Collection Backpressure V1 now makes backlog growth, age, source/query load, exact duplicate pressure, and safe simulated deferral observable. Automatic throttling stays off because recorded review decisions are insufficient; capacity itself remains unresolved. | High | active (observability improved) | `scripts/review_capacity.py`; operator status review-capacity warning |
| TD-057 | acquisition reliability | Persisted failures are dominated by expected publisher/bot access and stale-or-blocked UK FSA alert URLs (403/410), plus isolated openFDA body extraction failures. Individual failures remain visible and isolated; no Source-specific content workaround was added. | Medium | monitoring | pipeline/source failure state; `docs/v2/PRODUCTION-COLLECTION-OPERATIONS-V1.md` |
| TD-076 | canonical promotion scope | Existing `sources.json` entries and non-JSON imports/reference files have no three-way baseline. Production bootstrap also surfaced 57 differing trusted records with no historical baseline; all correctly remain conflicts pending explicit reconciliation. | Medium | limitation | `tests/test_sync_trusted_data.py`; production dry-run; `docs/v2/CANONICAL-DATA-PROMOTION-RUNTIME-SYNC-V1.md` |
| TD-077 | text-article atomic locator | Atomic Evidence requires `artifact_locator.start_seconds`; no paragraph-index alternative exists for written sources. | Medium | active | `schemas/evidence.schema.json`; Atomic Evidence Gold Set V1 Section 15 |
| TD-078 | trusted transcript coverage | No real trusted spoken-word source currently persists transcript text, so real timestamp extraction cannot yet be qualified. | Medium | active | Atomic Evidence Gold Set V1 Section 10 |
| TD-079 | multilingual extraction coverage | No non-English trusted Evidence text exists from which to build a genuine multilingual qualification case. | Low | active | Atomic Evidence Gold Set V1 Section 2 |
| TD-080 | trusted structured registry coverage | No trusted Evidence record carries the structured `patent_filing` or `cpvo_filing` object. | Low | active | Atomic Evidence Gold Set V1 Section 9 |
| TD-081 | trusted publication dropped `article` | Publish now preserves `article` / `relevance_tier` / `does_not_prove` so Atomic extraction can receive paragraph text, not only the summary. | High | resolved | `tests/test_publication_review_source_fidelity.py` |
| TD-082 | no qualified article Atomic extractor | Web-article trait proposals still wait on a qualified extractor consuming `article.paragraphs`. Review shows a deterministic untrusted preview only. | High | limitation | `app/services/source_body.py::atomic_extraction_source_text` |
| TD-083 | Pending Review full-pool card/thread work | Private restart-safe metadata projection, compact exact classification, indexed Story Thread candidates, and post-slice card hydration keep conservative 1,500-record cold/warm renders at 3.436s/1.839s; 5,000 measured 1.476s/1.248s before host I/O contention. | Medium | resolved | `tests/test_pending_review_query.py`; `docs/v2/PENDING-REVIEW-QUERY-PERFORMANCE-V2.md` |
| TD-084 | qualification cost telemetry | Qualification records provider token telemetry and a nullable cost field, but adapters do not receive provider-authoritative billed cost and the repository has no versioned model-price table. Quality thresholds remain independent of cost. | Low | limitation | `tests/test_model_qualification.py`; `docs/v2/ATOMIC-EXTRACTION-QUALIFICATION-HARNESS-V2.md` |
| TD-091 | local vs production draft inbox | Local acquisition inboxes are not production review. Missing production drafts are delivered with operator-triggered `scripts/deliver_drafts.py`, not by scp of one JSON or by replacing `demo-runtime/inbox`. | High | resolved | `tests/test_draft_delivery.py`; `docs/v2/ACQUISITION-PRODUCTION-DRAFT-DELIVERY-V1.md` |
| TD-093 | trusted extraction source fidelity | PILOT-10 human review affirmed 7/8 staged artifacts and raised readiness 36 -> 43. Fresh PILOT-25 measured 15/25 identity-supported rich plus 6 ambiguous rich artifacts; 21 new private decisions are pending. Blackberry remains zero-ready and the historical corpus remains predominantly thin. | High | active (selective path proven; bulk repair not justified) | `scripts/reacquire_sources.py`; `docs/v2/SOURCE-FIDELITY-OUTCOME-AUDIT-AND-REACQUISITION-PILOT-25-V1.md` |
| TD-098 | production static leak diagnostic | A live-runtime static build stops when a private inbox draft ID/title collides with an already-published trusted page, even when no private Source Fidelity artifact appears in generated output. Canonical CI is green; production proof must distinguish true private-byte leakage from title/ID collision. | Medium | active | production build proof; pilot artifact-ID/hash scan |

ID aliases from the expansion-guide session's withdrawn draft (do not reopen
these as Open UI-lane items):

| Withdrawn ID | This register |
|---|---|
| TD-UI-001 | TD-001 **resolved** (cold ranking closed as KL-011) |
| TD-UI-002 | TD-002 **resolved** (authoring gap closed as TD-012) |
| TD-UI-003 | TD-003 **resolved** |
| TD-UI-004 | TD-004 **resolved** |
| TD-ACQ-001 | TD-006 **resolved** |
| TD-THREAD-001 | **resolved** in PR #51 (`807e059`) |
| TD-THREAD-002 | **resolved** on `feature/td-thread-002-published-coverage-v1` (unmerged; live `/threads` now includes recent trusted published Evidence) |

Unique withdrawn-draft items below keep their original IDs.

---

## ACTIVE DEBT

### TD-005 — D-012 explicit scope not wired to Landscape routes

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | data / landscape |
| **Date discovered** | 2026-08-14 (still current) |
| **Evidence** | `PROJECT-STATUS.md`: Landscape Assessment/Recommendation branch still uses derived entity intersection, not `ScopeQueryService.explicit_scope()`. |
| **Impact** | Multi-berry companies can pull blueberry-scoped assessments onto a strawberry Landscape. Related to TD-002. |
| **Workaround** | Read `market_ids` on the Assessment record itself. |
| **Recommended resolution** | Wire explicit scope when Landscape migrates with Variety / Retail / Registry expansion. Do not migrate Landscape in this batch. |
| **Status** | active |
| **Owner lane** | platform |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `app/queries/scope.py`; Landscape tests when that surface migrates |

### TD-006 — Cross-pipeline article dedup gap (resolved)

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | collection / data |
| **Date discovered** | 2026-08-18 (still current) |
| **Evidence** | Same as withdrawn TD-ACQ-001. `PROJECT-STATUS.md` / `app/services/article_dedup.py`: same story under Google-News redirect vs publisher RSS is different URL + `source_id` (recurring draft `ev-media-cec61845f15d790fd055`). Deterministic URL/title+source+date matching cannot merge them without fuzzy title matching (explicitly refused). **More precise root cause found by the Mainstream News + Regulatory Coverage Recall Benchmark V1 mission (2026-08-21):** `MediaOrchestrationService._cross_pipeline_duplicates()` (`app/services/media_orchestration.py:637-666`) filtered its dedup candidate pool to `evidence_role == "publication_artifact"`, excluding legacy trusted Evidence even on exact canonical-URL matches. Collection Relevance + Duplicate Suppression V1 (2026-08-25) closed the remaining operational cost gap: one shared conservative normalizer now removes only allowlisted tracking parameters, preserves semantic queries, includes resolved final URLs, and prefers direct publisher lineage; stable known articles exit before orchestration. A bounded production repeat across Mexico, Morocco, and UK classified 229/229 items unchanged with zero downstream processing, body acquisition, draft creation, retries, or operator actions. |
| **Impact** | Duplicate trusted or pending rows. Operators dismiss by hand. |
| **Workaround** | Inbox cleanup of known duplicates. |
| **Recommended resolution** | Resolved. Collection Runtime + Data Integrity V1 included legacy source-document-shaped trusted Evidence. Collection Relevance + Duplicate Suppression V1 added conservative tracking/redirect identity and early stable-known suppression without fuzzy syndication collapse. |
| **Status** | resolved |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_article_dedup.py`; `tests/test_media_discovery.py`; `tests/test_collection_runner.py`; `tests/test_media_orchestration.py::test_cross_pipeline_dedup_includes_legacy_trusted_publication_without_role`; resolved by PR #70 (`cd107b9`) and PRs #169-#172 (`d91d9f6`) |

### TD-007 — Production store still JSON; Phase 3 PostgreSQL not started

| Field | Value |
|---|---|
| **Severity** | Medium (strategic) |
| **Area** | persistence |
| **Date discovered** | 2026-08-14 (still current) |
| **Evidence** | `PROJECT-STATUS.md`: PostgreSQL and Phase 3 remain not started. |
| **Impact** | No FK enforcement; `list_drafts()` still filesystem-direct. |
| **Workaround** | JSON repositories + `validate_records.py`. |
| **Recommended resolution** | Phase 3 when authorized. Not this batch. |
| **Status** | active |
| **Owner lane** | platform |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `docs/v2/PHASE-2-REPOSITORY-REQUIREMENTS.md` |

### TD-008 — VPS collection timer installed but unattended runs are not healthy (resolved)

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | ops |
| **Date discovered** | 2026-08-16 (still current) |
| **Evidence** | Production Collection Operations V1 installs one 15-minute registry dispatcher with independent due times. Article/news, spoken, patent, CPVO, and backup are unattended. Useful runs with isolated Source failures persist `PARTIAL` and leave individual failures visible without making systemd report a total failure. |
| **Impact** | Resolved. Genuine zero-useful-work failures still fail the unit; degraded useful work remains observable. |
| **Workaround** | None. Use the fast `collection_status.py` operator view. |
| **Recommended resolution** | Completed in Production Collection Operations V1. |
| **Status** | resolved |
| **Owner lane** | ops |
| **PR/SHA when resolved** | PR #76 / `9b57f10`; see `docs/v2/PRODUCTION-COLLECTION-OPERATIONS-V1.md` |
| **Regression-test reference** | `docs/v2/CONTINUOUS-INTELLIGENCE-REFRESH.md` |

### TD-009 — YouTube acquisition operational limits

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | collection |
| **Date discovered** | 2026-08-16 (still current) |
| **Evidence** | Bot-check (`retryable`); no in-repo cookie session; some publisher classes need a JS runtime; `yt-dlp` pin is maintenance-sensitive; YouTube feed ~15-item ceiling. |
| **Impact** | Tier-3 / some channels fail until re-run or environment change. |
| **Workaround** | Re-run later; captions path when available. |
| **Recommended resolution** | Documented in `RECURRING-COLLECTION-RUNNER.md`. Do not add auth-bypass. |
| **Status** | active |
| **Owner lane** | ops |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `docs/v2/RECURRING-COLLECTION-RUNNER.md` |

### TD-010 — Seed fixtures mixed with live evidence

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | data |
| **Date discovered** | 2026-08-14 (still current) |
| **Evidence** | `SEED_FIXTURE_*` in `app/services/berries/landscape.py`; raspberry “published patent” count includes `ev-sample-patent-published`. |
| **Impact** | Coverage matrix and Landscape can overstate a class unless fixtures are named. |
| **Workaround** | Landscape excludes the three named sample ids. Coverage matrix notes the seed patent. |
| **Recommended resolution** | Structural `seed`/`demo` flag before Postgres seed (R-12). |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `docs/v2/09-RISK-REGISTER.md` R-12 |

### TD-THREAD-002 — Live `/threads` universe is pending + one seed only

| Field | Value |
|---|---|
| **Severity** | Low–Medium |
| **Area** | story threads / routes |
| **Date discovered** | 2026-08-20 |
| **Evidence** | `story_thread_reader()` and `_intelligence_page_context()` previously built `universe` from `list_pending_drafts()` plus at most the currently viewed published record. Trusted-only clusters never threaded in the live UI. |
| **Impact** | Published same-event coverage was not assembled as a thread unless a pending draft was also in the set. Product decision, not a silent matcher bug. |
| **Workaround** | Tests assembled a broader universe by hand. |
| **Recommended resolution** | Include recently published Evidence in the live `/threads` candidate universe using the existing `DATE_PROXIMITY_EXACT_TITLE_DAYS` window. Do not loosen membership rules. |
| **Status** | resolved on `feature/td-thread-002-published-coverage-v1` (unmerged; not based on PR #255) |
| **Owner lane** | product |
| **PR/SHA when resolved** | branch `feature/td-thread-002-published-coverage-v1` (push-only; PR not opened while #255 remains unmerged) |
| **Regression-test reference** | `app/services/story_threads.py` (`live_thread_candidate_universe`); `app/main.py` thread routes; `tests/test_story_threads.py` |

### TD-ACQ-002 — Growing Produce berries feed returns 403

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | collection / source health |
| **Date discovered** | 2026-08-20 |
| **Evidence** | Source Reliability Remediation V1 audited all 26 retained attempts (2026-08-19 through 2026-08-24): every direct berry-feed request returned HTTP 403 with no redirect or parse, while robots permits the path, the publication/archive still exists, and the broad publisher RSS returns 200. Classified `ROBOTS_OR_ACCESS_BLOCKED`. |
| **Impact** | The direct berry Source remains a real coverage gap in production; broad all-produce RSS is not a scope-safe substitute. |
| **Workaround** | Explicit `OPERATOR_ACTION_REQUIRED` lifecycle pauses collection while keeping the Source blocked in the freshness denominator. No scraper, access bypass, Google News fallback, or replacement was introduced. |
| **Recommended resolution** | Re-check only when the publisher or production egress changes; return to `ACTIVE` only with a supported berry-scoped mechanism and genuine successful probe. Retire explicitly if the publication/feed becomes permanently unavailable. |
| **Status** | mitigated / operator action required |
| **Owner lane** | ops |
| **PR/SHA when resolved** | PR #165 / `094e8c760b4a25b82d7aab57f88d447b0d481721` (mitigation; direct access still requires operator/publisher resolution) |
| **Regression-test reference** | `app/services/source_lifecycle.py`; `tests/test_source_lifecycle.py`; `data/configuration/sources.json` |

### TD-ACQ-003 — NARBA raspberry/blackberry RSS is well-formed but empty

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | collection / source health |
| **Date discovered** | 2026-08-20 |
| **Evidence** | `raspberryblackberry.com/feed/` is live RSS 2.0 with zero `<item>` entries as of 2026-08-20. Not onboarded. |
| **Impact** | None currently. Highest-value not-yet-useful source for blackberry depth. |
| **Workaround** | Leave unregistered until items exist. |
| **Recommended resolution** | Re-check before blackberry depth work. |
| **Status** | monitoring |
| **Owner lane** | ops |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | — |

### TD-ACQ-004 — Non-English relevance verified for Spanish/Italian only

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | collection / relevance |
| **Date discovered** | 2026-08-20 |
| **Evidence** | `relevance_screen.py` `berry_identity` now has Spanish/Italian species names. Polish/Dutch/Portuguese titles exist in the corpus and were not given the same explicit test. |
| **Impact** | A Polish- or Dutch-language source may under-recall until those terms are verified. |
| **Workaround** | Do not assume the Spanish/Italian pattern holds for a third language. |
| **Recommended resolution** | Explicit language-term test before onboarding a Polish- or Dutch-language source. |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `app/services/relevance_screen.py` |

### TD-ENT-001 — Domain-pack predicates wider than schema enum

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | domain model |
| **Date discovered** | 2026-08-20 |
| **Evidence** | `relationship-predicates.json` declares 16 predicates; `schemas/relationship.schema.json` enum accepted 10 (now 11). Raspberry V1 could not use `administers_license_for` and fell back to `licenses`. **Variety Intelligence Backbone V1 mission (2026-08-21) closed one of the six**: `markets` was added to the schema enum after finding a real, already-live, explicitly-disclaimed substitution (`rel-berryworld-sells-eureka.json`'s own `notes`: *"Substituted predicate: 'sells' stands in for 'markets', which the schema does not provide"*) -- that record was corrected to the real predicate, and two new real `markets` relationships were added (`rel-driscolls-markets-zara`, `rel-driscolls-markets-victoria`). The remaining five (`exhibits_claimed_trait`, `protects`, `offers`, `administers_license_for`, `subsidiary_of`) are still declared-only/unenforced -- none had a real, live substitution case found this mission, so none were added speculatively (same discipline: schema changes only follow demonstrated need). |
| **Impact** | 5 of 6 documented extensions remain unusable at validation time. |
| **Workaround** | Use one of the enforced 11 predicates. |
| **Recommended resolution** | Add the remaining 5 only if/when a real relationship needs one and has to substitute, mirroring exactly how `markets` was resolved this mission -- do not add speculatively. |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `schemas/relationship.schema.json`; `tests/test_domain_pack.py` |

### TD-ENT-002 — Allberry B.V. vs Advanced Berry Breeding B.V.

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | entity resolution |
| **Date discovered** | 2026-08-20 |
| **Evidence** | Raspberry patent drafts “ABB 135”/“ABB 136” assigned to Allberry B.V., not Advanced Berry Breeding B.V. Shared ABB naming + inventor Niels Arts is circumstantial only. Left unlinked. **Further real corroboration found by the Variety Intelligence Backbone V1 mission (2026-08-21)**: CPVO's public register independently shows real raspberry varieties Shani, Rafiki, and Sarafina (all already tracked as Advanced Berry Breeding varieties) registered with applicant "Allberry B.V.", not "Advanced Berry Breeding B.V." -- the same identity question, now with 3 more real data points, still not resolved to a confirmed link (see `docs/v2/VARIETY-INTELLIGENCE-BACKBONE.md` Part 5/13). |
| **Impact** | Those drafts stay unresolved assignees. |
| **Workaround** | Do not force-alias. |
| **Recommended resolution** | Netherlands KVK (or equivalent) lookup before linking. |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | — |

### TD-ENT-003 — USDA-ARS assignee has no entity

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | entity resolution |
| **Date discovered** | 2026-08-20 |
| **Evidence** | Finnberry raspberry patent assigned to “The United States Of America, As Represented By The Secretary Of Agriculture” with no matching graph entity. |
| **Impact** | USDA-assigned filings stay permanently unresolved. |
| **Workaround** | Leave unresolved rather than invent an entity from a draft. |
| **Recommended resolution** | Add `company-usda-ars` or `breeding_program-usda-ars` with that exact assignee string as an alias. |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | — |

### TD-REVIEW-001 — Variety announcements waiting in untrusted drafts

| Field | Value |
|---|---|
| **Severity** | Low (backlog, not a bug) |
| **Area** | human review |
| **Date discovered** | 2026-08-20 |
| **Evidence** | Review-ready inbox drafts: Elyson and Rossetta (Nova Siri Genetics, strawberry); Pink Hudson (Planasa, raspberry); Demoiselle (Planasa, strawberry). |
| **Impact** | Variety graph lags live discovery until publication review. |
| **Workaround** | Promote through the existing human gate. Do not ground trusted entities on untrusted drafts. |
| **Recommended resolution** | Human publication review. No architecture change. |
| **Status** | active |
| **Owner lane** | product |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | — |

### TD-TEST-001 — Performance tests depend on one host's paths and speed (resolved)

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | tests |
| **Date discovered** | 2026-08-20 |
| **Evidence** | `tests/test_morning_brief.py::test_real_reading_queue_morning_workload_is_smaller_than_unresolved` and the concurrently landed Global Search timing test wrote under `/opt/cursor/artifacts`. Both fail on Windows. The Search test also used a fixed 250ms assertion that failed on a constrained host despite direct instrumentation proving the forbidden expensive paths were not called. |
| **Impact** | Not a product bug. Windows dev machines fail this one test. |
| **Workaround** | Ignore on Windows; path exists in Cloud Agent VMs. |
| **Recommended resolution** | Resolved with pytest `tmp_path`. Search keeps reporting representative timings and validates the timing payload; direct call-path instrumentation, rather than machine wall time, guards the expensive-query regression. |
| **Status** | resolved |
| **Owner lane** | platform |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_morning_brief.py`; `tests/test_global_search.py` |

### TD-018 — Trait-evidence linkage is a JSON convention, not schema-enforced

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | data quality / domain model |
| **Date discovered** | 2026-08-21 |
| **Evidence** | `attributes.traits[]` entries on a Variety carry per-claim `evidence_ids`, but `entity.schema.json`'s `attributes` field is untyped -- a trait claim with an empty or missing `evidence_ids` would still pass schema validation. No `exhibits_claimed_trait` Variety->Trait relationship exists in live data (declared, `live_count: 0`). |
| **Impact** | Nothing currently exploits this gap (every real trait entry sampled does carry evidence), but the platform has no structural guarantee against a future unevidenced trait claim. |
| **Workaround** | Manual review discipline; `app/services/berries/variety.py`'s `variety_trait_profile()` already surfaces `provenance` so a reviewer can judge claim strength. |
| **Recommended resolution** | A lint/validation script checking `attributes.traits[].evidence_ids` is non-empty on every live Variety record; do not add `exhibits_claimed_trait` as a real relationship type until a real case needs Variety->Trait to be a first-class queryable edge rather than an embedded array entry. |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | none yet |

### TD-019 — CPVO public register `species`/`specieId` query params do not filter server-side

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | collection / registry integration |
| **Date discovered** | 2026-08-21 |
| **Evidence** | Live-tested against `online.plantvarieties.eu/api/publicSearch/v3/publicSearch`: `?specieId=FRA01` and `?species=FRA01` both return the same unfiltered default result set as no species filter at all. Only `denomination`(`+denominationSearchType`) and `breedersReference` were confirmed to actually filter. `app/services/cpvo_registry.py` works around this by client-side filtering every result's `speciesName` against `CPVO_SPECIES_TO_BERRY` after the fact. |
| **Impact** | None currently (client-side filtering is correct and tested), but it means CPVO cannot be queried "give me everything in Fragaria x ananassa" directly -- only by denomination/breeder-reference, which is why this integration is query-per-known-variety-name rather than a browsable crawl. |
| **Workaround** | Client-side species filtering (already implemented). |
| **Recommended resolution** | Re-test if CPVO's API changes; the UI's own species dropdown may use a different, undiscovered parameter name this mission's live testing did not find. |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_cpvo_registry.py::test_berry_id_for_species_maps_real_cpvo_species_strings` covers the workaround, not the upstream limitation itself. |

### TD-020 — No confirmed stable per-record CPVO permalink

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | data quality / provenance |
| **Date discovered** | 2026-08-21 |
| **Evidence** | `normalize_cpvo_register_row()` sets `source_url` to the equivalent search query URL (`https://online.plantvarieties.eu/publicSearch?denomination=X&denominationSearchType=equals`), not a per-record deep link -- no stable permalink pattern was confirmed working during this mission's live testing. |
| **Impact** | A reviewer clicking the source_url gets a fresh search for the same denomination, not necessarily the exact single record, if a denomination has multiple real filings (see the real "Cargo"/"Blue Ribbon" two-filings-per-denomination case, `docs/v2/VARIETY-INTELLIGENCE-BACKBONE.md` Part 13). |
| **Workaround** | The draft's `cpvo_filing` object carries the real `application_number`/`grant_number`/`exam_office_name`, sufficient for a human to disambiguate manually. |
| **Recommended resolution** | Investigate whether CPVO's SPA supports an `?applicationNumber=X`-style deep link (not attempted this mission -- time-bounded). |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | none |

### TD-021 — Open Food Facts search endpoint instability

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | collection / UK retail research |
| **Date discovered** | 2026-08-21 |
| **Evidence** | Both `world.openfoodfacts.org/api/v2/search` and the legacy `/cgi/search.pl` endpoint returned HTTP 503 consistently throughout this mission's research window; the individual-product endpoint (`/api/v2/product/{barcode}.json`) worked reliably throughout. |
| **Impact** | The UK retail observation pilot (`docs/v2/VARIETY-INTELLIGENCE-BACKBONE.md` Part 9) had to source real product barcodes via targeted web search rather than a direct category/country search query -- more manual, harder to fully automate. |
| **Workaround** | Web-search-then-individual-fetch, as done this mission. |
| **Recommended resolution** | Re-test the search endpoint before building any recurring/automated UK observation collector; if still unstable, consider a maintained curated barcode list instead of live search. |
| **Status** | monitoring |
| **Owner lane** | ops |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | none (external service issue, not this project's code) |

### TD-022 — UK retail variety-name exposure is genuinely rare

| Field | Value |
|---|---|
| **Severity** | Low (structural, not a bug) |
| **Area** | data availability |
| **Date discovered** | 2026-08-21 |
| **Evidence** | 16 of 18 real UK observations gathered this mission correctly recorded `variety_entity_id: null` -- the retailer listing genuinely did not name a cultivar. Only premium/named lines (Driscoll's Zara, Driscoll's Victoria) exposed a real variety name. |
| **Impact** | Future UK-observation volume will structurally skew toward "brand/origin known, variety unknown" rather than fully variety-identified competitive intelligence, unless a wider set of premium/named product lines is specifically targeted. |
| **Workaround** | None needed -- `commercial_observation.variety_entity_id: null` is an explicitly supported, expected state, not an error. |
| **Recommended resolution** | If UK retail observation continues, prioritize premium/branded lines (Driscoll's, other named-variety marketers) over generic own-label for variety-identification yield. |
| **Status** | accepted (real market characteristic, not something to "fix") |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | none |

### TD-023 — Registry-matched varieties and observed varieties are currently disjoint

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | data coverage |
| **Date discovered** | 2026-08-21 |
| **Evidence** | `varieties_with_ip_activity_and_commercial_observation()` (`app/services/variety_footprint.py`), run against the real dataset, returns an empty list -- the 28 CPVO-matched varieties and the 2 variety-identified UK observations (Zara, Victoria) do not currently overlap. |
| **Impact** | The mission's Section 11 "which varieties have both IP activity and commercial observations" query works correctly but has nothing real to show yet -- an honest current-state gap, not a broken query (`docs/v2/VARIETY-INTELLIGENCE-BACKBONE.md` Part 11/16 report this directly rather than omitting the null result). |
| **Workaround** | None needed; the query is correct and will surface real overlap as soon as either data source grows to include a shared variety. |
| **Recommended resolution** | A future mission expanding either registry coverage or retail-observation breadth should re-run this query and expect (eventually) a real non-empty result. |
| **Status** | accepted |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_variety_footprint.py::test_ip_and_commercial_overlap_requires_both_sides` (fixture-based positive case; the real-data empty result is reported in the mission doc, not asserted in a test, since it is expected to change). |

### TD-ENT-004 — Breeding-program entity and its parent company show identical variety lists

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | entity resolution / presentation |
| **Date discovered** | 2026-08-21 |
| **Evidence** | `competing_varieties_in_berry_market(berry_id="berry-blueberry")`'s real output lists "Fall Creek Blueberry Breeding Program" and "Fall Creek Farm & Nursery, Inc." as two separate rows with identical variety lists -- both entities carry real, independent `develops` relationships to the same varieties. |
| **Impact** | Correct data modeling (a breeding program and its parent company are legitimately distinct real entities), but could read as a duplicate/redundant pair in a future UI without explanatory context. |
| **Workaround** | None needed at the data layer; a future UI should decide whether to visually group a breeding program with its parent company. |
| **Recommended resolution** | Cursor's UI-layer decision, not a backend fix -- flagged here so it is not rediscovered as a "bug" later. |
| **Status** | accepted |
| **Owner lane** | product |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | none |

---

## KNOWN LIMITATION / INTENTIONAL

| ID | Title | Why it is not debt |
|---|---|---|
| KL-001 | Human publication + atomic review gates | Trust model. AI never auto-publishes. |
| KL-002 | Signal candidate confirm ≠ trusted Signal and does not create an Assessment | Object model. Documented in `AGENTS.md`. |
| KL-003 | Story threads are organizational only | No “trust thread” action. |
| KL-004 | Landscape / Sources inventory-config admin / admin unmigrated | Deliberate stop gate. Monitor migrated 2026-08-21. Variety Intelligence UI migrated 2026-08-21 (`/entities/variety`). Global Intelligence Search migrated 2026-08-22 (`/search`, `#v2SearchOffcanvas`). Landscape waits on Trade / Retail / Registry expansion. |
| KL-005 | Static GitHub Pages is a trusted snapshot | No inbox drafts, no review workbench. |
| KL-006 | Haiku enrichment is not extraction-qualified | Non-trusted publication enrichment only. |
| KL-007 | Analyst workflow state lives in gitignored `inbox/analyst_queue_state.json` | Runtime overlay; never mutates trusted `data/evidence`. |
| KL-008 | `market_ids` absent means scope undeclared, not “applies everywhere” | D-012. UI must label unscoped, not invent a berry. |
| KL-009 | ~120 reference sources have no automated discovery | Registry by design until a Source gets a `discovery` block. |

---

## RESOLVED

| ID | Title | Resolved | Notes |
|---|---|---|---|
| TD-THREAD-001 | Company-primary vs variety-primary false separation | 2026-08-20 PR #51 `807e059` | `_cross_subject_event_edge()` in `app/services/story_threads.py`. Tests in `tests/test_story_threads.py`. |
| TD-001b | Overlay Reader paid Morning Brief | 2026-08-21 prototype hardening | `/api/` paths skip nav Brief. Warm overlay ~18–20ms on the then-current runtime. |
| TD-001 | Global HTML nav rebuilt full Morning Brief presentation | 2026-08-21 decision-workflow | Function-level `mode=full` median 2772ms → `mode=nav` 2089ms. Overlay 20ms. Residual cold ranking closed as KL-011. Withdrawn draft ID: TD-UI-001 (was still Open there). |
| TD-002 | Company Bottom Line berry-scope unlabeled | 2026-08-21 decision-workflow | Classify from stored `market_ids` only; label unscoped vs berry-specific; do not hide. Authoring gap closed as TD-012. |
| TD-003 | Compact repeated kind + status marks | 2026-08-21 decision-workflow | Type stays on `.v2-card-line`. Footer marks are Direct / Watch / Pending\|Trusted / Story / Signal. |
| TD-004 | Landscape JS breadcrumb hardcoded Blueberry | 2026-08-21 decision-workflow | Reads `data-berry-label`. Landscape itself remains unmigrated (KL-004). |
| TD-011 | Reading Queue rebuilt full Morning Brief | 2026-08-21 decision-workflow | `/queues/reading` uses `mode="nav"` for its own page buckets. Nav badges no longer call Brief (KL-011). |
| TD-012 | Assessment authoring form cannot declare `market_ids` | 2026-08-21 PR #54 `b4ba0fb` | Root cause: schema already had optional `market_ids`; create form never wrote it, so new records were always unscoped. Solution: optional four-berry checkboxes on create/edit; empty omits the field (unscoped, not “all berries”); no prose inference. Timing: form GET/POST only. Tests: `tests/test_assessment_scope.py` (create one/multi/unscoped, edit round-trip, company labels stored scope). |
| KL-011 | Cold HTML nav ranked reading+pending for badges (~2.1s) | 2026-08-21 PR #54 `b4ba0fb` | Root cause: `_compute_nav_work_counts()` called `build_morning_brief(mode=nav)` on every cold HTML page. Ranked Review-now / top-priority are page concerns. Solution: cheap repository/state counts (open pending, reading_action, emerging candidate statuses, new-since-last-seen) + existing signature cache. Timing (this VM, cold cache-cleared): nav compute 2131ms → 35ms; Assessments 2144ms → 58ms; Company 2710ms → 635ms; Feed 2595ms → 519ms. Pending/Reading still pay their own page ranking (1387ms / 2307ms). Tests: `tests/test_ui_v2_shell.py` (`test_html_nav_does_not_rank_brief_for_unrelated_pages`, `test_cold_unrelated_html_nav_does_not_run_ranked_brief`). |

### TD-013 — Regulatory discovery is US-only

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | collection / geography |
| **Date discovered** | 2026-08-21 |
| **Evidence** | Mainstream News + Regulatory Coverage Recall Benchmark V1 mission added 2 new `government_register_json` sources, both Federal Register (US). No EU (EUR-Lex), UK, Mexican (SENASICA/DOF), Peruvian (SENASA), Chilean (SAG), or Moroccan government source was added, despite all being named `government_regulatory`-type reference (KL-009) entries already. |
| **Impact** | A regulatory action originating outside the US (an EU MRL change, a Mexican phytosanitary rule) has zero automated discovery path even after this mission. |
| **Workaround** | None; registry-only (KL-009) for non-US regulatory sources. |
| **Recommended resolution** | Extend `government_register_json` (or a new adapter, if a target registry's API shape differs) to one non-US jurisdiction as the next regulatory-depth increment. |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | — |

### TD-014 — `news_search_rss` cannot reliably body-fetch borderline items

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | collection / access limitation |
| **Date discovered** | 2026-08-21 |
| **Evidence** | A Google News RSS entry's `<link>` is a `news.google.com/rss/articles/...` wrapper, not the publisher's real URL. `fetch_article()` cannot extract readable content from that wrapper (live-verified empty/SPA chrome; historic repeated-body incident when shared wrapper HTML was treated as an article). Metadata-only fallback only rescued Stage A `TIER_DIRECT` items; a genuinely BORDERLINE `news_search_rss` item stayed `retry_deferred` / `article_acquisition_failed`. Measured originally: 44 of 191 processed items across 5 sources ended unconfirmed. |
| **Impact** | Mainstream discovery via Google News search systematically under-recalled "company name only, no berry word" headlines — the class this source class exists to catch. |
| **Fix** | `app/services/google_news_url.py` locally decodes the RSS article token (base64url payload already on the `<link>`) and returns a publisher article URL when one is present. `fetch_article()` fetches that publisher URL before extraction. HTTP follow-redirects still win when Google actually 302s. Undecodable wrappers, publisher homepages, and Google tracking hosts are not accepted. Wrapper HTML is still never a FULL_ARTICLE artifact. Does **not** call an undocumented Google decode endpoint (TD-059). Discovery `canonical_url` stays the wrapper (stable identity). |
| **Remaining limitation** | A token that does not embed a publisher article URL still cannot be body-fetched; existing `script_rendered` / `interstitial` outcomes remain correct. Direct publisher RSS is still preferable where a publisher has one. Live production yield was not re-measured this pass (tests are mocked). |
| **Status** | resolved |
| **Owner lane** | data |
| **PR/SHA when resolved** | `fix/td-014-google-news-redirect-v1` |
| **Regression-test reference** | `tests/test_google_news_url.py`; `tests/test_article_acquisition.py::test_google_news_encoded_wrapper_fetches_publisher_not_wrapper`; `tests/test_article_refresh.py::test_google_news_encoded_wrapper_acquires_publisher_body_for_borderline_item`; `tests/test_rich_source_acquisition.py::test_google_news_wrapper_is_never_preserved_as_full_article` |

### TD-015 — Generic-species-word ambiguity in broad topic search ("BlackBerry" phone)

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | relevance / precision |
| **Date discovered** | 2026-08-21 |
| **Evidence** | The mission's topic-scoped (not company-scoped) `source-news-search-berry-trade-remedy` real run surfaced "BlackBerry Bold 9780 now available from T-Mobile UK and Orange" (CrackBerry, a phone-industry outlet) as a passing, review-ready draft. `relevance_screen.py`'s `berry_identity` category matches the literal word "blackberry" with no brand/crop disambiguation. |
| **Impact** | Exactly one observed instance so far, in the one query design (broad topic, not company- or case-scoped) most exposed to it. |
| **Workaround** | Prefer company- or case-scoped `news_search_rss` queries over broad topic queries where possible. |
| **Recommended resolution** | A cheap, targeted regression test (`tests/test_relevance_screen.py`: a BlackBerry-phone headline should screen irrelevant) plus, if it recurs, an explicit negative-context check for "BlackBerry" capitalized as a single word (the phone brand) vs. "blackberry"/"blackberries" as the crop. |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | None yet -- a good, cheap addition. |

### TD-016 — Company-name `news_search_rss` query can be dominated by stale historical results

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | collection / discovery-query tuning |
| **Date discovered** | 2026-08-21 |
| **Evidence** | `source-news-search-costa-group`'s real first run returned mostly 2016-2024 articles rather than 2026 news, even though real 2026 Costa Group/BluGenix coverage already exists in trusted Evidence (`ev-producereport-blugenix-2026`). Google News's relevance ranking for a bare company-name query does not reliably surface the newest items first. |
| **Impact** | A newly-registered company-name source may need query tuning (or simply patience/paging) to be useful without a human manually working through 40-100 historical results. |
| **Workaround** | Process a source's full staged item set, not just the first page, before judging it unproductive. |
| **Recommended resolution** | Investigate Google News RSS's recency/sort query parameters for a `news_search_rss` query. |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | — |

### TD-017 — Metadata-only paywall-fallback drafts have no `relevance_tier`

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | data quality |
| **Date discovered** | 2026-08-21 |
| **Evidence** | The normal `process_discovered_article()` path writes `draft["relevance_tier"]` ("direct"/"adjacent") after real body acquisition + enrichment; the mission's new metadata-only access-limitation fallback (`app/services/article_refresh.py`) returns via `orchestrator.process()` directly and never reaches that code. All 75 real drafts created by this mission's 5 new sources show `relevance_tier: null`. |
| **Impact** | Cosmetic/ranking only -- the live Morning Brief's "direct outranks adjacent" ordering can't distinguish these drafts from each other by tier. Trust/correctness is unaffected (Stage A already confirmed relevance before the fallback fires). |
| **Workaround** | None needed; low severity. |
| **Recommended resolution** | Write `winning_tier` onto the draft file in the fallback branch, mirroring the 2-line pattern the normal path already uses. |
| **Status** | active |
| **Owner lane** | platform |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | — |

### TD-THREAD-003 — Story Thread has no multi-month regulatory-case grouping

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | story threads |
| **Date discovered** | 2026-08-21 |
| **Evidence** | `_strong_event_edge()` / `_cross_subject_event_edge()` (TD-THREAD-001, resolved PR #51) both gate on a 7-day date-proximity window, correctly designed for "same real-world moment, multiple outlets." A regulatory proceeding's own sequential documents (institution -> initiation -> determination -> extension) legitimately span months. Reproduced directly: the 5 real Mexico-strawberry-antidumping documents this mission discovered (spanning 2026-01-06 to 2026-08-06, all sharing `primary_subject: geography-mexico` and `berry-strawberry`) form 5 separate single-member "threads" under `group_story_threads()`, not one developing story. Full reproduction: `docs/v2/INTELLIGENCE-RECALL-BENCHMARK.md` Section 6. |
| **Impact** | A tracked regulatory/trade case cannot be presented as one organizational developing story with the current mechanism, even once all its documents are individually discovered and correctly tagged. |
| **Compounding risk** | Grows with every future regulatory/trade case this platform tracks -- each will individually fragment the same way. |
| **Workaround** | None; each document stands alone in the live UI. |
| **Recommended resolution** | A docket/case-number-keyed thread identity, distinct from date-proximity event matching (Federal Register's own metadata already carries the case number, e.g. A-201-869 / 731-TA-1770) -- its own scoped design/mission, not attempted here to avoid a rushed widening of the existing date window that could reintroduce false merges. |
| **Status** | active |
| **Owner lane** | platform |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | None yet -- the finding was produced by an ad hoc reproduction script, not a committed test. |

### TD-024 — HS codes cannot separate raspberry/blackberry, or blueberry/cranberry

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | data quality / trade intelligence |
| **Date discovered** | 2026-08-21 |
| **Evidence** | Live-verified against UN Comtrade's H6 (HS 2022) classification: HS 081020/081120 (fresh/frozen) combine raspberries, blackberries, mulberries, and loganberries into one code; HS 081040 (fresh blueberry) combines blueberries with cranberries and other *Vaccinium* species; HS 081190 (frozen blueberry) is a generic "other fruit, frozen" basket, not blueberry-specific at all at 6 digits. Only the US's own 10-digit HTS extension (0811.90.20) isolates frozen blueberries, and this mission's adapter (UN Comtrade) reports at 6 digits. Full detail: `docs/v2/TRADE-INTELLIGENCE-V1.md` Part 2, `data/configuration/trade_hs_taxonomy.json`. |
| **Impact** | Any raspberry- or blackberry-specific quantity/value claim from this pilot's `081020`/`081120` lane is not defensible without independent corroboration; frozen blueberry figures from `081190` are directional at best. Every affected draft's `trade_observation.berry_code_purity` is set to `multi_berry_combined` and `does_not_prove` states the limitation directly, so this is surfaced on every record, not just in this register. |
| **Workaround** | Use fresh strawberry (081010) and frozen strawberry (081110) with full confidence; treat every other code's figures as directional/combined. |
| **Recommended resolution** | A national 10-digit source (US HTS via Census, once TD-025's key gap is resolved) would separate frozen blueberry; no researched source separates raspberry from blackberry at any digit depth found this mission -- may be a genuine, permanent limit of official HS-based trade statistics for these two crops specifically. |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_trade_intelligence.py::test_build_review_draft_never_auto_trusts_and_flags_combined_hs_code` |

### TD-025 — US Census International Trade API requires a key this session could not self-provision

| Field | Value |
|---|---|
| **Severity** | Low (real, but a credential-provisioning gap, not a research gap) |
| **Area** | collection / access |
| **Date discovered** | 2026-08-21 |
| **Evidence** | Live-tested `api.census.gov/data/timeseries/intltrade/imports/hs`: returns an HTML "Missing Key" page without a registered API key. Census keys are free, self-service, email-registration-based -- but registering one requires a human with an email inbox, which this mission's agent session does not have. |
| **Impact** | This mission used UN Comtrade instead (Part 1/4 of `docs/v2/TRADE-INTELLIGENCE-V1.md`), which is real and sufficient for the pilot's own required test cases, but Census would provide 10-digit HTS granularity (resolving part of TD-024's frozen-blueberry problem) that Comtrade's 6-digit H6 classification cannot. |
| **Workaround** | UN Comtrade for 6-digit-level analysis (current state). |
| **Recommended resolution** | A human operator registers a free Census API key (https://api.census.gov/data/key_signup.html) and provisions it as an environment variable; a Census adapter mirroring `trade_intelligence.py`'s shape would then be a small addition, not a redesign. |
| **Status** | active |
| **Owner lane** | ops |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | — |

### TD-026 — UN Comtrade preview endpoint has an undocumented rate limit

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | collection / reliability |
| **Date discovered** | 2026-08-21 |
| **Evidence** | Real, live-observed HTTP 429 responses during both this mission's manual research testing and the real pilot run (4 of 72 period-requests failed with 429 on the first run; 4 more on a deliberate second idempotency-proof run). No published rate-limit number was found for the keyless preview endpoint. A 1-second delay was added between period requests within one lane (`COMTRADE_REQUEST_DELAY_SECONDS`), but **no delay exists between the last request of one lane and the first request of the next lane** -- a real, un-fixed gap in the current implementation, not yet closed. |
| **Impact** | A handful of periods per pilot run are genuinely missing (not wrong, just absent) -- 3 of 6 lanes in the real pilot have fewer than 12 of their 12 requested periods purely due to this. |
| **Workaround** | Re-run the monitor; already-captured periods are correctly skipped as duplicates (idempotent), so a re-run only needs to backfill genuine gaps. |
| **Recommended resolution** | Apply the same inter-request delay between lanes, not only within a lane; consider exponential backoff on a 429 specifically rather than treating it identically to any other request failure. |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | — |

### TD-027 — No revision/resubmission handling for "final" trade periods

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | data quality |
| **Date discovered** | 2026-08-21 |
| **Evidence** | A reporting country can revise an already-published month's trade figures after the fact (a real, well-known characteristic of official trade statistics generally). `trade_intelligence.py`'s dedup state is keyed on `(lane_id, sorted periods present)` -- once a period is captured and marked `release_status: "final"`, a later re-run will never re-fetch or diff it against a possible revision, even if the source's own figure changed. |
| **Impact** | A trusted-eventually trade observation could silently go stale relative to the source's own later-revised number. Not observed this mission (no real revision was caught in the act), but a real, structural gap. |
| **Workaround** | None; a human reviewer would need to manually re-query a specific period if a revision is suspected. |
| **Recommended resolution** | Periodically re-fetch the most recent 2-3 already-captured periods (revisions are typically issued soon after initial release) and diff against the stored figure, flagging (not silently overwriting) a detected change. |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | — |

### TD-028 — Trade geography lookup covers only 7 countries

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | data coverage |
| **Date discovered** | 2026-08-21 |
| **Evidence** | `COMTRADE_COUNTRY_CODES` in `app/services/trade_intelligence.py` hard-codes 7 UN M49/Comtrade reporter codes (US, Mexico, Peru, Chile, UK, Morocco, South Africa) -- exactly this mission's own required pilot geographies, not a general lookup. A lane request for any other country silently fails with "unknown geography" rather than resolving. |
| **Impact** | Expected and scoped -- this mission was explicitly bounded, not a general customs warehouse. A future mission adding a new country pair needs to extend this dict first. |
| **Workaround** | Add the real UN M49 code for a new geography before building a new lane. |
| **Recommended resolution** | If trade-source breadth becomes the next mission (not this mission's own recommendation -- see `docs/v2/TRADE-INTELLIGENCE-V1.md` Part 15), expand this table alongside it. |
| **Status** | accepted (deliberately scoped, not a bug) |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | — |

### TD-029 — CIF/FOB value basis is carried but not yet surfaced in any derived metric

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | data quality |
| **Date discovered** | 2026-08-21 |
| **Evidence** | `normalize_series_row()` correctly tags each period `value_basis: "CIF"` (imports) or `"FOB"` (exports) -- real, live-confirmed UN Comtrade convention (import value includes cost/insurance/freight, export value does not). `year_over_year_change()`/`partner_flow_changes()` compare quantity and value within the SAME lane (always the same flow direction, so always the same basis) -- safe today -- but neither function checks or asserts this, so a future caller comparing an import lane's value against an export lane's value for "the same" flow would silently mix bases without any guard rejecting it. |
| **Impact** | None observed this mission (no real caller does this yet). A real latent correctness risk for a future derived-metric extension. |
| **Workaround** | Manual reviewer discipline; the `value_basis` field is present on every series entry for exactly this reason. |
| **Recommended resolution** | Add an explicit assertion/guard in any future derived-metric function that compares `trade_value` across two records, requiring matching `value_basis`. |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | none yet |

### TD-030 — Weather observation spatial resolution is a single ~50km grid point, not the full named production region

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | data quality |
| **Date discovered** | 2026-08-21 |
| **Evidence** | NASA POWER's own documented native grid is ~0.5 degrees (~50km). Every production region in `data/configuration/weather_production_regions.json` is queried at one representative centroid, but real named regions (e.g. "Maule Region, Chile") span a much larger area than one grid cell. This is carried on every draft as `spatial_resolution_note`/`coverage_caveat`, not hidden, but is not otherwise mitigated. |
| **Impact** | A real, local weather event (e.g. a frost pocket in one valley) can be entirely missed or diluted by a single coarse point; conversely a point-level anomaly may not reflect the whole region's real production footprint. |
| **Workaround** | `does_not_prove` and `spatial_resolution_note` make this explicit on every record; a human reviewer is expected to treat this as coarse context, not field-level ground truth. |
| **Recommended resolution** | If a future mission needs finer resolution, NASA POWER's `regional` (not `point`) endpoint returns a bounding-box grid rather than one centroid -- a real, not-yet-explored option -- or a higher-resolution reanalysis product (ERA5, credential-gated, see TD-036). |
| **Status** | accepted (deliberately scoped for this pilot) |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | none yet |

### TD-031 — Production-region centroids are a pragmatic mapping choice, not independently verified against grower footprint data

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | data quality |
| **Date discovered** | 2026-08-21 |
| **Evidence** | Each entry in `weather_production_regions.json` cites a real, publicly-known agricultural region (e.g. Maule for Chilean blueberries, La Libertad for Peruvian blueberries) with a `source` note, but the exact centroid coordinate was chosen by this mission's own judgment, not sourced from a grower-density map, USDA FAS GAIN report coordinate, or satellite land-cover product. |
| **Impact** | Two reasonable analysts could pick different representative points for the same named region, producing different anomaly readings for the identical real event. |
| **Workaround** | `source`/`coverage_caveat` fields on every region entry make the basis for the choice auditable and correctable. |
| **Recommended resolution** | If a future mission needs stronger grounding, cross-reference centroids against a real production-density dataset (e.g. USDA FAS GAIN report maps, or a satellite-derived land-cover product -- see the Global Trade / Customs mission's own Workstream G.4 satellite note) rather than analyst judgment alone. |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | none yet |

### TD-032 — Baseline period (2015-2024) is a pilot choice, not a peer-reviewed climate normal

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | data quality |
| **Date discovered** | 2026-08-21 |
| **Evidence** | `weather_pilot_regions.json` uses a fixed 2015-01-01..2024-12-31 (10-year) window as every region's climatological baseline. The World Meteorological Organization's own standard climate normal is a 30-year window; this pilot's shorter window was chosen for a bounded, fast real pilot, not for climatological rigor. |
| **Impact** | Anomaly magnitudes (e.g. "+7.18C above baseline") are somewhat sensitive to which 10-year window is chosen; a different baseline window could shift the computed deviation, though not the underlying raw readings. |
| **Workaround** | `baseline_period` is recorded explicitly on every draft, so the choice is auditable, not hidden. |
| **Recommended resolution** | If anomaly precision becomes load-bearing for a future mission, extend the baseline query to a full 30-year (1994-2023 or similar) window -- a single extra NASA POWER request per region, cheap to do. |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | none yet |

### TD-033 — NASA POWER's upstream model (MERRA2 vs GEOSIT) is recorded per-query, not verified per-day, and can change on reprocessing

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | data quality |
| **Date discovered** | 2026-08-21 |
| **Evidence** | Live-confirmed 2026-08-21: a query for very recent dates (within ~3 weeks of "today") returns `sources: ["GEOSIT", "POWER"]` (a near-real-time product); the same date range queried again once older reports `sources: ["MERRA2", "POWER"]` (NASA's own final reanalysis) -- i.e. NASA reprocesses recent days from GEOSIT into MERRA2 over time. This mission's `source_model` field is set once per HTTP response (the query-level `sources` list), not independently verified per calendar day, so a query spanning the reprocessing boundary reports one model for the whole range even if some of those days have already been revised. |
| **Impact** | A day's exact reading can change slightly between an early (GEOSIT) pull and a later (MERRA2) pull of the same date -- a real, live-observed revision risk, structurally similar to Trade Intelligence V1's TD-027 (no revision/resubmission handling), not yet mitigated here either. |
| **Workaround** | `source_model` is carried on every series entry so the provenance is at least visible, not silently assumed constant. |
| **Recommended resolution** | If revision-sensitivity becomes load-bearing, re-query and diff already-drafted recent-window dates on a delay (e.g. 30+ days later) the same way a future trade-revision fix (TD-027) would. |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | none yet |

### TD-034 — Near-real-time NASA POWER data has a ~2-3 day release latency with no automatic backfill

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | data quality |
| **Date discovered** | 2026-08-21 |
| **Evidence** | Live-confirmed 2026-08-21: a query for the most recent ~3 calendar days returned NASA POWER's own documented fill value (-999.0) for those dates, correctly recorded as `is_provisional: true` with the metric set to `null`, never as a real zero. |
| **Impact** | A weather observation drafted near "today" will always have a small provisional tail; nothing currently re-runs the acquisition once those specific dates are released to backfill them onto the existing draft. |
| **Workaround** | The idempotency signature is keyed on the requested comparison-range window, not on individual dates, so a plain re-run does not create a duplicate draft -- but it also does not update the existing one with the now-available days. |
| **Recommended resolution** | A future recurring-collection integration (mirroring the existing patent/CPVO/trade monitor cadence) would re-fetch and merge newly-released provisional dates into the existing draft rather than leaving them permanently null. |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_weather_intelligence.py::test_data_not_yet_released_is_not_treated_as_a_failure` |

### TD-035 — `unusual_temperature_window()`'s bidirectional consecutive-run check has low real-world specificity at default thresholds

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | data quality / interpretation risk |
| **Date discovered** | 2026-08-21 |
| **Evidence** | Real, live-computed finding: at the function's own default thresholds (3.0C deviation, 3+ consecutive days, either direction), `unusual_temperature_window()` returned `flagged: true` for all 7 of this mission's real trade-anomaly test windows -- including Peru's two real growth cases (BM-M-style +10.3%/+33.1% YoY) and the Mexico strawberry control case that already has a clean regulatory explanation. A run can average a small deviation (e.g. 0.66C) while still satisfying the per-day absolute-value threshold, because the function allows sign to flip within one run. |
| **Impact** | If used uncritically, this specific function would make nearly every real window look "weather-explained," undermining the mission's own explicit instruction not to inflate correlation into causation. This mission's own completion report does not feature `unusual_temperature_window` flags as meaningful evidence for exactly this reason -- `extreme_heat_event` (same-direction runs only) and `precipitation_deficit`/`precipitation_excess` proved far more discriminating (flagged in only 3 of 7 real cases, correctly absent for the Mexico control). |
| **Workaround** | Treat `unusual_temperature_window` as a broad screening signal only, never as standalone corroboration; prefer the unidirectional/magnitude-specific functions for anything proposed as an `evidence_links` entry. |
| **Recommended resolution** | Require same-sign deviation across the whole run (like `extreme_heat_event` already does) before calling `unusual_temperature_window` "flagged," or raise its default threshold/consecutive-day requirement based on a real false-positive-rate study across more historical windows. |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_weather_intelligence.py::test_unusual_temperature_window_is_bidirectional` |

### TD-036 — NOAA Climate Data Online and ERA5/Copernicus CDS both require a self-registered API key this session could not provision

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | data access / ops |
| **Date discovered** | 2026-08-21 |
| **Evidence** | Live web research (not assumed): NOAA CDO requires an email-registered token (5 req/sec, 10,000 req/day limit once issued); ERA5/Copernicus CDS requires a free account plus a personal access token stored in `~/.cdsapirc`. Both are real, credential-gated barriers this mission's agent session could not self-provision, the same pattern as Trade Intelligence V1's TD-025 (US Census). |
| **Impact** | US-specific higher-resolution NOAA station data and ERA5's finer reanalysis grid remain unavailable; NASA POWER's coarser ~50km grid is the only weather source this mission could integrate. |
| **Workaround** | None needed for this pilot's real test cases -- NASA POWER answered all of them. |
| **Recommended resolution** | A real, low-effort follow-up for whoever holds operator credentials: register a NOAA CDO token and/or a CDS account, then add either as a second, higher-resolution regional adapter alongside NASA POWER (not a replacement). |
| **Status** | active |
| **Owner lane** | ops |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | — |

### TD-037 — Weather production-region mapping is config-only, not a first-class sub-national Geography entity

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | data model |
| **Date discovered** | 2026-08-21 |
| **Evidence** | `data/configuration/weather_production_regions.json` associates a production region with a country-level Geography entity id (`geography_id`), but the region itself ("Maule Region, Chile") has no corresponding Entity record -- it exists only as config, the same pattern already used for `trade_hs_taxonomy.json`. This mission deliberately did not create new Geography entities or touch Landscape/Variety UI, per its own explicit scope. |
| **Impact** | A future UI surface wanting to browse/filter by sub-national production region (rather than country) would need real entity-model work this mission did not do. |
| **Workaround** | The config file is the single source of truth for the region->geography mapping; any future consumer can read it directly. |
| **Recommended resolution** | If a future mission needs sub-national geography as a first-class, queryable entity (not just weather-specific config), design it as a generic Geography sub-type, not a weather-specific one -- likely a Landscape/UI-adjacent decision, out of scope for a backend-only pilot. |
| **Status** | accepted (deliberately scoped, not a bug) |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | — |

### TD-038 — Cross-pipeline dedup collapsed distinct records sharing a path but differing only by query string (found and fixed)

| Field | Value |
|---|---|
| **Severity** | High (real, would have silenced almost all FDA recall coverage) |
| **Area** | data quality / bug |
| **Date discovered** | 2026-08-21 |
| **Evidence** | `article_dedup.normalize_canonical_url()` unconditionally stripped the query string from every URL. Every openFDA recall this project acquires shares the identical path (`api.fda.gov/food/enforcement.json`) and differs only by its `?search=recall_number:...` query string, so every distinct real FDA recall collapsed onto whichever one was processed first -- live-reproduced: processing a real E. coli O145:H28 blueberry recall and a real Listeria blueberry recall (two different, real, distinct events) both resolved to the SAME existing draft id instead of creating their own, silently discarding the second. |
| **Impact** | Without the fix, this mission's food-safety coverage mechanism (Section 4) would have captured only the first-processed FDA recall ever, no matter how many real distinct recalls exist -- a load-bearing failure for exactly the acceptance case this mission required. |
| **Workaround (fix applied)** | `normalize_canonical_url()` now preserves the query string (still ignores scheme/www/trailing-slash/fragment) -- strictly more conservative (fewer false-positive duplicate collapses), and no existing test asserted the old stripping behavior. See `tests/test_article_dedup.py::test_normalize_canonical_url_keeps_distinct_query_strings_distinct`. |
| **Recommended resolution** | Done -- fixed in place this mission, not duplicated as a workaround. |
| **Status** | fixed |
| **Owner lane** | data |
| **PR/SHA when resolved** | this mission's PR |
| **Regression-test reference** | `tests/test_article_dedup.py::test_normalize_canonical_url_keeps_distinct_query_strings_distinct`, `tests/test_fda_recall_adapter.py::test_normalize_fda_recall_entry_two_distinct_records_get_distinct_identity` |

### TD-039 — Google News RSS search results are not fully deterministic request-to-request

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | data access / ops |
| **Date discovered** | 2026-08-21 |
| **Evidence** | Live-observed twice this mission: (1) the exact same UK-retailer query URL returned a real, populated result set on one request and a real, valid-but-empty (0 items) response minutes later on an identical repeat request; (2) NuBerry Farms' real investment story (BM-C-08) appeared in an ad hoc manual verification query but did not appear in this mission's actual persisted discovery run of the same query text. Not a bug in this project's own code -- a real characteristic of Google News' own backend result-set variability. |
| **Impact** | A single discovery run against a news_search_rss source is not guaranteed to surface every real, currently-indexed matching article; a recurring/repeated run (not yet scheduled -- TD-008) would very likely catch items missed on any one pass. |
| **Workaround** | None available client-side; simplifying overly complex boolean/quoted queries (this mission's own real fix for the UK-retailer source) reduced but did not eliminate the variability. |
| **Recommended resolution** | No project-side fix possible. Recurring collection (TD-008, owned outside this mission's scope) would naturally mitigate this by re-polling the same query over time. |
| **Status** | active (external, not fixable in this codebase) |
| **Owner lane** | ops |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | — |

### TD-040 — Relevance screening rejects metadata-thin press-release-style items even when discovery succeeds

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | discovery / relevance-screen boundary |
| **Date discovered** | 2026-08-21 |
| **Evidence** | Two real, confirmed cases this mission: 'UNIFRUTTI GROUP ACQUIRES BOMAREA AND AVOAMERICA PERU...' (PR Newswire, BM-C-04) and 'Mexican Workers Advance Trafficking Suit Against Michigan Farm' (Bloomberg Law News, BM-R-10) were both real, generically DISCOVERED (present in `inbox/discovered_media/`) but screened `skip` before any body fetch was attempted -- neither the title nor Google News' own (identical, shallow) description field contains a berry species word, even though the underlying real story is berry-relevant (Bomarea/AvoAmerica are real Peru blueberry companies; the Michigan farm is a real blueberry operation). |
| **Impact** | Discovery reaching an event is necessary but not sufficient for real end-to-end recall -- an unknown number of additional real events in this mission's ~823 still-unprocessed discovered items likely share this same pattern. |
| **Workaround** | Resolved for the direct case, partial for the general one -- see below. |
| **Recommended resolution** | Done, partially: Relevance Screen Boundary V1 (2026-08-23) added query-provenance corroboration (`app/services/relevance_screen.py::_query_corroboration_hit`) -- a Stage A zero-signal title that also names a registered Geography/Company entity plus a corporate-action verb is kept open for Stage B instead of confidently rejected; when the article body is genuinely unverifiable (see TD-059) this now creates an explicitly-labeled `TIER_UNCERTAIN` untrusted draft for human review rather than silently dropping the item. Real, direct proof: BM-C-04 (this debt's own cited Unifrutti/AvoAmerica case) is now `CAPTURED (draft, uncertain)`. The general case remains open (TD-058): a bare press release naming no registered entity is still confidently rejected. |
| **Status** | partially resolved |
| **Owner lane** | collection/runtime |
| **PR/SHA when resolved** | Relevance Screen Boundary V1 (2026-08-23), branch `feature/relevance-screen-boundary-v1` |
| **Regression-test reference** | `tests/test_relevance_screen.py` (query-corroboration cases), `tests/test_article_refresh.py` (TIER_UNCERTAIN fallback cases) |

### TD-041 — CFIA (Canada) recall data audited but not integrated

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | data access |
| **Date discovered** | 2026-08-21 |
| **Evidence** | Live-tested: `healthycanadians.gc.ca/recall-alert-rappel-avis/api/recent/food` is a real, keyless, working JSON endpoint, but only returns a fixed recent-window list (no working keyword/product search endpoint was found within this mission's bounded research time -- a `/api/search/food` guess returned an empty 200). BM-R-09 (Whole Foods organic frozen blackberries recalled, CFIA) remains uncaptured as a direct result. **Re-tested live, Unknown-Event Discovery + Query Coverage V3 (2026-08-23)**: the same "recent" endpoint now returns entries with `date_published: 1635465600` (2021-10-29) as its most recent items -- either stale/cached test data or a genuinely broken "recent" feed, not real current recalls. This is a *worse* finding than the original audit: even the fallback recent-window mechanism cannot be trusted for a "recent" claim, not just "no search capability." |
| **Impact** | Canadian food-safety recalls remain a real, undemonstrated gap; US recalls (openFDA) are covered. Integrating the recent-window endpoint as-is would create untrustworthy "recent" drafts dated years stale. |
| **Workaround** | None -- audited, not implemented, per the mission's own "high-value public sources only if accessible" instruction. Deliberately not integrated this round either, given the stale-data finding. |
| **Recommended resolution** | A future mission could investigate CFIA's real search capability further (its web UI clearly supports search; the underlying API for that UI was not found this mission) and separately re-verify whether the recent-window endpoint's staleness is transient (a bad response at time of testing) or structural before ever using it as a data source. |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | — |

### TD-042 — Query-generation stays one bounded Source per query, not a dynamic runtime layer

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | architecture (deliberate scope boundary) |
| **Date discovered** | 2026-08-21 |
| **Evidence** | The mission's own Section 8 explicitly asked whether `news_search_rss` should evolve into "a controlled query-generation layer" across companies/berries/geographies/risk-concepts. This mission deliberately chose NOT to build a dynamic runtime query generator -- doing so would be a real collector-infrastructure change (new cadence/dedup/health semantics for synthesized queries), squarely inside "Do NOT refactor collector infrastructure unless Codex identifies a shared blocker." Instead, 14 new bounded, individually-reviewable Source entries were added using the existing per-source mechanism, chosen via reusable query PATTERNS (geography+berry, risk-concept, retailer-class) rather than one Source per benchmark URL. |
| **Impact** | Extending coverage to a new geography/company/concept still requires adding a new Source entry by hand (a few minutes of real work), not an automatic runtime expansion. |
| **Workaround** | The pattern is well-documented and quick to repeat (see this mission's own 14 additions as a template). |
| **Recommended resolution** | If a genuine need for dynamic query generation emerges, design it jointly with Codex as a shared collector-infrastructure change, with the bounded-queries/dedup/cadence/source-health/query-provenance guardrails the mission brief itself specified. |
| **Status** | accepted (deliberate architectural decision, not a bug) |
| **Owner lane** | data / collection (joint) |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | — |

### TD-043 — Global Search Story Threads are cheap pending clusters, not the full thread engine

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | product / search |
| **Date discovered** | 2026-08-22 |
| **Evidence** | `app/services/global_search.py` indexes Story Threads only as exact canonical-URL or exact normalized-title clusters of pending drafts. It deliberately does not call `group_story_threads()` on the published feed (TD-THREAD-002 / Morning Brief cost). Cloud runtimes with empty `inbox/` therefore show no Story Thread group. |
| **Impact** | Searching a company/variety will still reach Company Profile, Variety, Intelligence, and Signals. Developing-story cards appear in Search only when live pending drafts share URL/title. |
| **Workaround** | Open `/threads/{id}` from Feed / Brief when a thread already exists. |
| **Recommended resolution** | If Search must list trusted-only threads, persist a cheap thread index at review time rather than regrouping the corpus on each query. Do not add embeddings to close this. |
| **Status** | limitation |
| **Owner lane** | product |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_global_search.py` |

### TD-044 — Global Search index is process-local signature cache

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | platform / search |
| **Date discovered** | 2026-08-22 |
| **Evidence** | `_SEARCH_DOC_CACHE` in `app/main.py` rebuilds from folder signatures inside one process. Multiple uvicorn workers each hold their own index. Same-size same-mtime rewrites remain the known `load_json_files` blind spot. |
| **Impact** | A publish in worker A is visible to worker B on the next request because signatures are recomputed; cold rebuild cost is paid per worker. |
| **Workaround** | Single-process demo/VPS is fine. |
| **Recommended resolution** | Phase 3 Postgres search (existing `SearchQueryService` comment). Not this mission. |
| **Status** | limitation |
| **Owner lane** | platform |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_global_search.py` |

### TD-045 — TD-040's relevance-screen boundary is partially, not reliably, mitigated by alternate-article coverage

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | discovery / relevance-screen boundary |
| **Date discovered** | 2026-08-22 |
| **Evidence** | Global Qualitative Coverage Expansion V2 real-tested TD-040's own two cases directly: BM-R-10 (Bloomberg Law Michigan trafficking case) resolved this mission -- a *different* real article about the identical event (MLive's "Lawsuit accusing West Michigan blueberry farm of trafficking workers ends in settlement", which contains the word "blueberry" in its own title) was independently discovered by the same generic query and correctly passed relevance screening. BM-C-04 (Unifrutti/AvoAmerica Peru) did **not** resolve the same way: a real, better-titled alternate article exists ("Unifrutti buys two Peruvian suppliers to boost blueberry and avocado supply", Fruitnet, live-confirmed by hand) but this mission's generic Peru-investment queries do not reliably surface it -- it only appeared when searching for "Unifrutti" by name, which this mission deliberately does not register as a permanent Source per its own no-headline-hardcoding instruction. |
| **Impact** | TD-040's boundary is real but its actual impact varies per event, not uniform -- some events have a "rescuing" alternate article a generic query can find; others do not. This is not predictable in advance. |
| **Workaround** | Resolved for BM-C-04 specifically, by a different mechanism than the one this entry describes. |
| **Recommended resolution** | Done, via a different route than alternate-article coverage: Relevance Screen Boundary V1 (2026-08-23) resolved this entry's own still-open BM-C-04 case through query-provenance corroboration (TD-040), not through finding a better alternate article -- the original PR Newswire item itself now reaches an untrusted `TIER_UNCERTAIN` draft. The alternate-article-coverage mechanism this entry describes remains real and still unreliable on its own terms (unchanged), but is no longer the only path to resolving a TD-040 case. |
| **Status** | resolved (BM-C-04's own case; alternate-article coverage itself remains unreliable as a general mechanism, unchanged) |
| **Owner lane** | collection/runtime |
| **PR/SHA when resolved** | Relevance Screen Boundary V1 (2026-08-23), branch `feature/relevance-screen-boundary-v1` |
| **Regression-test reference** | `tests/test_relevance_screen.py::test_real_unifrutti_headline_is_kept_open_by_geography_plus_action_verb` |

### TD-046 — Cross-pipeline duplicate rate grows with repeated backlog re-processing at scale (mitigated concurrently by Codex)

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | data quality / dedup |
| **Date discovered** | 2026-08-22 |
| **Evidence** | Global Qualitative Coverage Expansion V1 found 16 real cross-pipeline duplicates (drafts sharing an exact title with an already-trusted record, discovered under a different Source registration) out of ~180 processed items (~9%). Processing a much larger batch this mission (~600+ items, including most of Round 1's remaining backlog) found 57 such duplicates before the exact same fix landed -- confirming the absolute count grows with processing volume, not just a one-off Round 1 anomaly. **Resolved concurrently, independently, by Codex's Collection Runtime + Data Integrity V1 mission** (merged as this repo's PR #70, `cd107b9`, landing mid-way through this mission): `article_dedup.find_duplicate_article()` gained a new `_publisher_identity()` check (exact title + date + explicit origin publisher name/host) that catches precisely the Google-News-redirect-vs-publisher-RSS case this debt describes, without fuzzy title matching. This mission's own 57-item cleanup was performed by hand before Codex's fix was visible on canonical; a re-run of this mission's same batch against the now-current canonical would very likely require less manual cleanup, though this was not re-verified end-to-end given the mission's own scope boundary (do not duplicate or re-litigate Codex's work). |
| **Impact** | Manual duplicate cleanup was real, necessary work for this mission's own real batches; going forward, new batches should see a materially lower duplicate rate. |
| **Workaround** | Not needed going forward for the specific case Codex's fix covers; the general practice of spot-checking a sample after any large batch remains good discipline regardless. |
| **Recommended resolution** | Already done by Codex -- this entry is retained for institutional memory (why 57 duplicates were manually removed in this mission's own real run) rather than as an open action item. |
| **Status** | resolved (by Codex, concurrently, PR #70) |
| **Owner lane** | collection/runtime (Codex) |
| **PR/SHA when resolved** | `cd107b9` (Codex, concurrent) |
| **Regression-test reference** | `tests/test_article_dedup.py` (Codex's own additions) |

### TD-058 — Query-provenance corroboration only rescues a metadata-thin item that also names a registered entity

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | discovery / relevance-screen boundary |
| **Date discovered** | 2026-08-23 |
| **Evidence** | `_query_corroboration_hit()` (`app/services/relevance_screen.py`) requires a registered Geography or Company entity name plus a corporate-action verb in the title. A genuinely bare press-release title with zero recognizable entity name (e.g. a brand-new, not-yet-tracked company, or a place this platform has no Geography entity for) still hits Stage A's plain `score == 0` -> CONFIDENT-irrelevant exit, unchanged. Real measurement against the current `inbox/discovered_media/` backlog: of 309 zero-signal items from `news_search_rss` sources, only 16 (~5%) carried a registered-entity + action-verb corroboration; the rest remain confidently rejected exactly as before this mission. |
| **Impact** | This mission's fix closes the demonstrated case (BM-C-04) and generalizes to any similarly-shaped event, but does not claim to solve metadata-thin discovery in general -- a real, bounded improvement, not the full boundary. |
| **Workaround** | Adding a new company/geography to the entity graph (already required for any real competitive-intelligence use of that entity) automatically widens corroboration coverage for future items naming it -- no code change needed per new entity. |
| **Recommended resolution** | If this remains a real, recurring gap after operator observation, consider widening the action-verb vocabulary (`_CORPORATE_ACTION_RE`) cautiously, one real false-negative case at a time -- never broaden it speculatively, per this project's own no-headline-hardcoding discipline. |
| **Status** | active (accepted boundary, not a bug) |
| **Owner lane** | collection/runtime |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_relevance_screen.py::test_action_verb_alone_without_geography_or_company_does_not_corroborate` |

### TD-059 — Google News RSS redirect URLs are not resolvable to a real article body without an undocumented decode step

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | discovery / article acquisition |
| **Date discovered** | 2026-08-23 |
| **Evidence** | Live-tested against the real BM-C-04 canonical_url: `httpx.get(..., follow_redirects=True)` returns HTTP 200 with a ~580KB Google News SPA shell. No server-rendered publisher link. Community libraries that POST to an undocumented internal Google endpoint were deliberately not integrated. |
| **Impact** | Stage B body verification was structurally unavailable for `news.google.com/rss/articles/...` canonical URLs (100% of 309 zero-signal `news_search_rss` items in that backlog). |
| **Fix** | Google News Publisher URL Resolution V1 locally decodes the article token already present on the RSS `<link>` (`app/services/google_news_url.py`). That is not an extra request to an undocumented Google endpoint. `fetch_article()` then fetches the publisher page. Wrapper SPA HTML is still rejected. Industry Pulse intake now uses the same `preferred_url()` order (decoded article, never a Google `<source>` homepage). See TD-014. |
| **Remaining limitation** | Tokens that do not embed a publisher article URL still cannot be body-verified; those stay `script_rendered` / metadata-only fallback. Direct publisher feeds remain the better source-level path. The undocumented batchexecute-style decoder is still not used. |
| **Status** | resolved (local token decode; undocumented Google endpoint still rejected) |
| **Owner lane** | collection/runtime |
| **PR/SHA when resolved** | `fix/td-014-google-news-redirect-v1` |
| **Regression-test reference** | `tests/test_google_news_url.py`; `tests/test_article_refresh.py::test_query_corroborated_zero_signal_item_becomes_uncertain_draft_when_body_unverifiable` |

### TD-060 — French blackberry species identity ("mûre"/"mûres") remains unrecognized

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | discovery / relevance-screen boundary / non-English |
| **Date discovered** | 2026-08-23 |
| **Evidence** | Relevance Screen Boundary V1 added French "myrtille(s)"/"fraise(s)"/"framboise(s)" (blueberry/strawberry/raspberry) to `berry_identity`, unlocking 42 of 50 real items from `source-news-search-morocco-berry-fr`. French "mûre"/"mûres" (blackberry) was deliberately excluded -- it is also the ordinary French adjective for "ripe" ("une fraise mûre" = a ripe strawberry), an even higher false-positive collision risk than the already-excluded Italian "more", since it is itself common agricultural vocabulary rather than an unrelated common word. |
| **Impact** | French-language blackberry-specific discovery stays a real, undemonstrated gap -- symmetric with the platform's existing general blackberry-depth thinness (this project's own repeatedly-documented "blackberry stays shallow" finding). |
| **Workaround** | None -- the risk of a broad false-positive (matching ordinary ripeness language in any French agriculture article) was judged worse than the gap itself, per this module's own established precedent for Italian "more". |
| **Recommended resolution** | If real French blackberry discovery becomes a priority, a disambiguating pattern (e.g. requiring "mûre"/"mûres" directly adjacent to a fruit-noun rather than a bare adjective match) could be attempted and tested against a real corpus before adding -- not attempted this mission, since no real French blackberry false-negative was observed in this mission's own bounded testing to justify the added complexity. |
| **Status** | active (deliberate exclusion, not an oversight) |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_relevance_screen.py::test_french_mure_deliberately_excluded_stays_generic` |

### TD-061 — Two independently-evolved relevance-screening mechanisms coexist

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | architecture |
| **Date discovered** | 2026-08-23 |
| **Evidence** | `app/services/relevance_screen.py` (two-stage, berry-identity-gated, versioned "relevance-screen-v3", body-aware) and `app/services/relevance_screening.py` (`screen_discovered_item`, single-stage, score-threshold, metadata-only, no body-fetch capability at all) are two real, separately-built modules. Before this mission, `scripts/process_discovered_media.py` and `scripts/run_recent_batch.py` -- the actual documented, real-world operator workflow (`AGENTS.md`'s own "Operating path") -- exclusively used the older `relevance_screening.py` module for `web_article` items; the newer, more carefully anti-false-positive-engineered `relevance_screen.py` module was reachable only via `scripts/run_collection.py` (Codex's recurring pipeline) and `scripts/ingest_articles.py` (a little-used standalone CLI). This mission wired `web_article` items in both real-workflow scripts onto `relevance_screen.py` instead; `relevance_screening.py` remains in use for spoken-media (podcast/video) items in both scripts, where transcript acquisition already serves the "real body" role Stage B plays for articles. |
| **Impact** | Before this fix, every real `web_article` draft created via the documented operator workflow across this project's entire multi-mission history had zero body-verification and used the cruder, substring-matching, no-word-boundary scorer -- a real, previously-undocumented architectural gap now closed for the article path specifically. |
| **Workaround** | Not needed going forward for `web_article` items. `relevance_screening.py` remains appropriate for spoken media (no comparable "cheap metadata vs. real body" split exists there; the transcript itself is the eventual real content). |
| **Recommended resolution** | No further action recommended -- the split is now principled (article vs. spoken-media) rather than accidental (older vs. newer module reachable by different scripts for the same media type). Full consolidation into one module was judged out of this mission's own "do not rewrite runtime orchestration" boundary and not needed now that both paths are used for the media type they suit. |
| **Status** | monitoring |
| **Owner lane** | platform |
| **PR/SHA when resolved** | Relevance Screen Boundary V1 (2026-08-23), branch `feature/relevance-screen-boundary-v1` |
| **Regression-test reference** | `tests/test_article_refresh.py`, `tests/test_relevance_screen.py` |

### TD-062 — Claim Testing has no first-class Claim object

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | product / claim testing |
| **Date discovered** | 2026-08-22 |
| **Evidence** | Canonical Claim Testing is published Evidence with `priority.testing.level != none` plus `inbox/analyst_queue_state.json` dispositions (`needs_testing` / `pass` / `fail` / `defer`). There is no Claim schema, no supporting/contradicting counts unless `evidence_links` already stores `corroborates` / `contradicts`, and Pass does not publish a Fact. V2 UI surfaces that limitation instead of inventing a science product. Originally drafted as TD-055; renumbered because Production Collection Operations V1 already owns TD-055. |
| **Impact** | Analysts can adjudicate tagged source claims, but cannot record a structured evidence chain unless those links already exist on the Evidence record. |
| **Workaround** | Use stored `evidence_links` and existing Fact publication when a Fact is actually warranted. |
| **Recommended resolution** | Only if product later authorizes a first-class Claim object. Do not treat this UI migration as that authorization. |
| **Status** | limitation |
| **Owner lane** | product |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_testing_workspace.py` |

### TD-063 — Claim Testing queue warm path lists the full published Evidence corpus

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | product / performance |
| **Date discovered** | 2026-08-22 |
| **Evidence** | Warm `GET /queues/testing` measured ~2.9s locally. The route uses `queue_items("testing")` → `published_evidence()` (one list of published JSON), then enriches only the tagged subset (~65 records) via `related_indexes`. It does not call Morning Brief, Story Threads, Global Search indexing, `variety_footprint`, or relevance screening. No quadratic per-item corpus rescan was found. |
| **Impact** | Analyst wait is noticeable but bounded to corpus size, not an orchestration replay. |
| **Workaround** | None required for landing. |
| **Recommended resolution** | If this becomes operator-painful, cache published Evidence for the request or filter testing tags without a full sort of unpublished-excluded records. Do not rewrite the testing product to get that. |
| **Status** | limitation |
| **Owner lane** | product |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_testing_workspace.py::test_testing_queue_does_not_run_forbidden_work` |

### TD-064 — Publication review lacked an append-only decision-event ledger

| Field | Value |
|---|---|
| **Severity** | High |
| **Area** | analyst operations / measurement |
| **Date discovered** | 2026-08-22 |
| **Evidence** | Review Outcome Instrumentation V1 writes compact append-only events for publication, triage, reading, Claim Testing, Signal Candidate, Signal alert, and recommendation-proposal actions under private `inbox/review_events/`. Analytics no longer infer historical events from current state. Verified runtime backup/restore coverage is regression-tested. |
| **Impact** | New decisions and latency are measurable from deployment forward. Pre-ledger history remains unknowable; Publication Save still conflates editing with possible Keep intent, and reason categories are not available on every dismiss/defer form. |
| **Workaround** | Counts are reported immediately, but rates remain `null` until 30 applicable decisions across at least two days (and 30 per Source/query cohort). Automatic throttling remains off. |
| **Recommended resolution** | Add a distinct explicit Publication Keep control if keep-rate is required, and bounded reason categories where they improve operations. Do not backfill inferred events. |
| **Status** | substantially resolved; explicit Keep/reason taxonomy limitation remains |
| **Owner lane** | platform / analyst operations |
| **PR/SHA when resolved** | PR #86; implementation `9bdc584`; deployed merge `4bf2cfa` |
| **Regression-test reference** | `tests/test_review_events.py`, `tests/test_review_capacity.py::test_unreviewed_backlog_never_becomes_fabricated_yield`, `tests/test_review_capacity.py::test_only_real_recorded_actions_are_observed` |

### TD-065 — A real, well-matched source can sit fully configured and never be run

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | collection / operational |
| **Date discovered** | 2026-08-23 |
| **Evidence** | `source-20260819-international-blueberry-organization` (a real, live-verified article_rss feed) was onboarded 2026-08-19, its own `why_it_matters` text explicitly names "import-duty policy across Chile/Peru/Morocco" -- directly matching BM-T-06 ("Chile/Peru/Morocco growers respond to US import duties"). `last_checked_at` was `null`. Unknown-Event Discovery + Query Coverage V3 (2026-08-23) ran `discover_media.py` against it for the first time, four days after onboarding, and found 10 items including the exact real BM-T-06 article ("Faced with steep US import duties, growers in Chile, Peru and Morocco prepare a response," 2026-08-14), which correctly became a `direct` draft on the very first real run. |
| **Impact** | A source can be correctly researched, correctly configured, and still contribute zero real recall until something actually invokes discovery against it -- onboarding is necessary but not sufficient. An unknown number of the platform's other configured-but-`last_checked_at: null` sources may carry similar unrealized recall. |
| **Workaround** | None systemic. This mission's own real fix was simply running `discover_media.py` against the one source it happened to inspect. |
| **Recommended resolution** | A cheap, generic operator report (`scripts/collection_status.py` or a new flag) listing sources with `last_checked_at: null` alongside their age since `created_at` would surface this class of gap without a new collector/scheduling mechanism -- explicitly out of this mission's own "do not refactor collection orchestration" scope, left for Codex's review-capacity/operational-backpressure lane to consider. |
| **Status** | active |
| **Owner lane** | collection/runtime |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | — |

### TD-066 — SEC EDGAR filing documents are not extractable, so relevance rests entirely on human review

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | discovery / article acquisition |
| **Date discovered** | 2026-08-23 |
| **Evidence** | SEC filing exhibits are served as raw SGML-wrapped documents (`<DOCUMENT><TYPE>...<TEXT>`), not a normal web page shape -- live-verified `fetch_article()` returns `empty_body` for every real Mission Produce 8-K exhibit tried. `always_body_check` + the `TIER_UNCERTAIN` fallback (TD-058/059) correctly create an untrusted, explicitly-labeled draft rather than dropping the item, but Stage B can never confirm relevance for this source class -- every SEC-sourced draft stays `uncertain` until a human opens the real, working `canonical_url` by hand. This mission manually confirmed one real match (BM-C-07: the 2026-03-12 filing's own text discusses "pre-production land development and blueberry plant cultivation in Peru" as a real capital-expenditure line item) by reading the raw document directly -- the system itself cannot make this confirmation algorithmically. |
| **Impact** | Real, valuable, primary-source signal (Corporate-class investment/expansion disclosure) that structurally cannot self-verify -- entirely dependent on human review economics (TD-056) to realize its value. A one-time historical backfill created 32 `uncertain` drafts (7+ years of quarterly filings for one company); ongoing cadence (weekly) will add only ~4-6 new filings per year per tracked company. |
| **Workaround** | None for automated verification. The constructed `canonical_url` (`sec.gov/Archives/edgar/data/{cik}/{accession}/{filename}`) is always real and directly openable by a human reviewer. |
| **Recommended resolution** | If SEC EDGAR coverage expands to more tracked companies, consider a dedicated lightweight SGML-to-text extractor scoped to this one document shape (not a general trafilatura fix) before adding more CIKs, to avoid growing the `uncertain` backlog faster than review capacity absorbs it. |
| **Status** | active |
| **Owner lane** | collection/runtime |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_sec_edgar_adapter.py`; `tests/test_article_refresh.py::test_always_body_check_source_zero_signal_item_becomes_uncertain_draft_when_body_unverifiable` |

### TD-067 — A newly-onboarded live RSS feed cannot retroactively reach a historical benchmark event

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | discovery / architecture (structural limitation, not a bug) |
| **Date discovered** | 2026-08-23 |
| **Evidence** | FreshPlaza's and Fruitnet's real, live-verified RSS feeds (`source-freshplaza-global`, `source-fruitnet-produce-plus`) return only their own current, recent item window at the moment of first poll (all 69 real FreshPlaza items discovered this mission share one single publication date, 2026-08-21) -- unlike Google News search (which has real historical reach) or SEC EDGAR's full-text search (which returns years of history), a plain publisher RSS feed is not an archive. Two real, confirmed benchmark events (BM-C-09 "The Summer Berry Company begins year-round British strawberry production," BM-G-02 "Plant Sciences Genetics expands global berry breeding with new raspberry varieties") were found by hand to have Fruitnet as their real, live, working publisher URL -- but neither is reachable through the newly-onboarded Fruitnet source, since both predate this mission's first poll and Fruitnet's feed does not expose them. |
| **Impact** | Onboarding a source-first, authoritative publisher feed (per this mission's own Section 5 guidance) is real and valuable for *future* unknown-event discovery, but must not be assumed to retroactively close a historical benchmark gap merely because the publisher is now monitored. Reported honestly: BM-C-09 and BM-G-02 remain MISSED this mission despite their real source now being live-monitored. |
| **Workaround** | None generic. A one-off `news_search_rss` query could reach either specific historical article, but adding one per already-known headline is exactly the "19 headline queries" anti-pattern this mission's own Section 2 instruction rules out. |
| **Recommended resolution** | None needed -- this is the correct, honest behavior of a live feed, not a defect. Worth remembering when evaluating a future mission's own "did recall improve" claims: a live source's real contribution is measured going forward, not by re-checking old benchmark misses against it. |
| **Status** | limitation (structural, not a bug) |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | — |

### TD-068 — Real cross-publisher syndication produces a duplicate this project's dedup discipline correctly does not collapse

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | data quality / dedup |
| **Date discovered** | 2026-08-23 |
| **Evidence** | The identical real story ("USHBC President on Mexico's role in the North American blueberry industry...", 2026-08-04) was independently, legitimately published on both Fresh Fruit Portal (`freshfruitportal.com`, an already-onboarded source) and syndicated/re-published on IBO's own site (`internationalblueberry.org`, newly onboarded this mission) -- two real, different canonical URLs, two real, different explicit publisher identities. Codex's `_publisher_identity()` dedup check (TD-046) deliberately requires matching publisher name/host and does not, and should not, collapse two genuinely different real publishers' independent (even if textually identical) coverage -- this is not the Google-News-redirect-vs-direct-feed case that check targets. |
| **Impact** | A human reviewer sees two real drafts for the same underlying event from two real sources -- correct, conservative behavior (never fuzzy-merge across different real publishers per this project's own "deterministic identity only" rule), but adds one extra item to the review queue for this specific case. |
| **Workaround** | A reviewer approves one and rejects/dismisses the other -- ordinary duplicate-coverage handling, no different from any other real multi-source story. |
| **Recommended resolution** | None -- correct behavior, not a defect. Retained here for institutional memory the next time a real IBO/Fresh-Fruit-Portal (or similar trade-press syndication relationship) collision is found, so it isn't mistaken for a new dedup bug. |
| **Status** | limitation (correct behavior, not a bug) |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | — |

### TD-069 — Major UK (and likely global) retailers are not registered as Company entities, disabling corroboration for the entire retailer-commercial event class

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | knowledge graph / entity coverage |
| **Date discovered** | 2026-08-22 |
| **Evidence** | Regional Coverage V4's UK Live Recall Set tested a real, current headline -- "Sainsbury's signs five-year contracts with 62 UK berry farms" -- and found Stage A scored it only 1 (generic "berry" match, BORDERLINE, no corroboration eligible). `ls data/entities/companies/ \| grep -iE "sainsbury\|tesco\|asda\|co-?op\|marks"` returns empty: **no major UK grocery retailer is a registered Company entity at all**, confirmed by reading three real existing entity files (`company-costa-group-holdings.json`, `company-african-blue.json`, `company-agrovision.json`) to verify every current entity requires real, trusted `evidence_ids`/`fact_ids` backing before it exists. |
| **Impact** | `geography_corroboration_matchers()` / `matchers_from_entities()` (built Mission 2, `app/services/relevance_screen.py`, `app/services/deterministic_tagging.py`) can only corroborate a borderline item against a *registered* entity -- an entire class of real competitive events (retailer sourcing commitments, private-label moves, retailer sustainability/local-sourcing announcements) structurally cannot benefit from corroboration no matter how well-configured the source is, because the counterparty side of the relationship was never modeled. This is not UK-specific in principle -- it is untested for Costco, Walmart, Kroger, Aldi, Carrefour, etc., and likely has the same gap. |
| **Workaround** | None systemic. A human reviewer can still manually publish a captured item once discovered; this only affects the automated corroboration path, not final human trust review. |
| **Recommended resolution** | Do **not** create entities ad hoc from a single uncorroborated headline (would violate the established evidence-grounding discipline this mission deliberately upheld). Instead, a future mission should identify major retailers with *already-existing* trusted Evidence/Fact coverage in the corpus (there may already be enough real published retailer-relationship evidence to ground 3-5 initial UK retailer entities properly) and register only those, rather than force-creating ungrounded entities to close this one Sainsbury's gap. |
| **Status** | active |
| **Owner lane** | data / entities |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | — |

### TD-070 — `article_rss` sources do not run Stage A relevance screening at discovery time, unlike `news_search_rss`

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | collection / operational |
| **Date discovered** | 2026-08-22 |
| **Evidence** | Regional Coverage V4 compared `relevance_screening` presence across all currently-discovered items for the three global trade-press sources. `news_search_rss` sources (e.g. `source-news-search-chile-blueberry-es`) carry a populated `relevance_screening` block (`score`, `decision`, `likely_berry_ids`, `matched_terms`) immediately after `discover_media.py` runs, before any `process_discovered_media.py` call. `article_rss` sources do not: of FreshPlaza's 69 currently-discovered items, only the 3 already run through `process_discovered_media.py` in a prior mission carry a `relevance_screening` value; the other 66 -- untouched since discovery -- have no screening field at all. IBO shows `process` on all 10 only because all 10 happen to already be fully processed, not because discovery itself screened them. |
| **Impact** | An operator scanning `article_rss` backlog cannot cheaply see which items are berry-relevant without either reading titles by hand (as this mission did for FreshPlaza, finding 4/69 real hits) or running the full, more expensive `process_discovered_media.py` pipeline on every item. For a low-precision firehose source like FreshPlaza (94% non-berry in the current window), this makes backlog triage manual rather than queryable. |
| **Workaround** | Manual title-scan (used successfully this mission) -- cheap for a 69-item window, would not scale to a much larger `article_rss` backlog. |
| **Recommended resolution** | Extend the same cheap, deterministic Stage A screener (`deterministic-relevance-v1`) that `news_search_rss` already runs at discovery time to the `article_rss` adapter path, so every discovered item gets a `process`/`skip` triage signal immediately, independent of whether/when a human later runs the full relevance-gate pipeline on it. Scoped, mechanical change; not attempted this mission (collection-orchestration changes are out of this mission's own stated scope). |
| **Status** | active |
| **Owner lane** | collection/runtime |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | — |

### TD-071 — ~45% of trusted Evidence carries no `berry_ids`, hiding real content (including real raspberry/blackberry stories) from every berry-scoped measurement

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | data quality / measurement integrity |
| **Date discovered** | 2026-08-22 |
| **Evidence** | Blackberry/Raspberry Vertical V1 found 574 of 1,266 trusted `data/evidence/*.json` records (45.3%) carry an empty/missing `berry_ids`. Checking those 574 records' own titles/summaries for species keywords found 27 mentioning a raspberry term and 21 mentioning a blackberry term. Two concrete, named, real instances were caught directly: `ev-20260806173853-c7ff-spanish-malaika-raspberry-plantings-expa` (a real, 2-source-corroborated Onubafruit Malaika raspberry story) and `ev-20260806173544-f46d-boosting-blackberries-nc-state-s-gina-fe` (a real NC State blackberry variety release) both have `berry_ids: []` despite being unambiguously about one named species in their own titles. This 574-untagged figure itself is not new (already noted in `docs/v2/INTELLIGENCE-COVERAGE-MATRIX.md`'s Geography section as "574 untagged... real trusted Evidence, real volume") but had never been registered as a Technical Debt limitation with a concrete negative consequence before. |
| **Impact** | Every `berry_ids`-filtered count on the platform -- this mission's own canonical baseline audit, Regional Live Recall Set V1's berry-distribution tally, any future Coverage Matrix per-berry row, any berry-scoped UI filter -- silently undercounts real evidence for whichever berry the untagged record actually concerns. The undercounting is proportionally similar across all four berries (blueberry-mentioning untagged records number 187, the largest absolute count), so it does not reverse the overall blueberry-dominance finding, but it means every per-berry percentage reported anywhere in the platform should be read as a floor, not an exact figure. |
| **Workaround** | None systemic. A human reviewer publishing a new item can add `berry_ids` manually; the gap is in already-published historical records. |
| **Recommended resolution** | A bounded, additive backfill pass: run the existing `deterministic_tagging.BERRY_TERMS` matcher (already used for new-draft auto-tagging) against the title/summary of the 574 untagged trusted records and propose `berry_ids` for human confirmation -- do not auto-write trusted-record changes without review, since these are already-published records, not drafts. Out of scope for this mission (a dedicated data-quality pass, not a side effect of vertical-specific discovery work). |
| **Status** | **substantially resolved** (Evidence Berry Tagging Backfill V1, 2026-08-22) — the specific 574-record legacy batch this entry documented is now 299, all correctly untagged per manual sample verification (company/category-only mentions, off-topic scraping noise, no missed vocabulary term found). Traced to a single historical bulk-seed batch (`captured_date: 2026-08-06`), confirmed **not** an ongoing pipeline leak (0 of 3 trusted records captured since are untagged). Left `active`-adjacent rather than fully `resolved`: the *general* risk this entry names (a future bulk import could reintroduce untagged trusted records) is structural and permanent, not eliminated by backfilling one historical batch. See `docs/v2/EVIDENCE-BERRY-TAGGING-BACKFILL-V1.md` for the full mission report. |
| **Owner lane** | data |
| **PR/SHA when resolved** | feature/evidence-berry-tagging-backfill-v1 |
| **Regression-test reference** | `scripts/backfill_berry_tags.py` (dry-run/apply, idempotence proven twice) |

### TD-072 — `deterministic_tagging.py`'s berry auto-tagging vocabulary has zero French terms for any berry

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | discovery / tagging vocabulary |
| **Date discovered** | 2026-08-22 |
| **Evidence** | Blackberry/Raspberry Vertical V1's terminology audit found `app/services/relevance_screen.py`'s `berry_identity` gate correctly recognizes French `myrtille(s)`/`fraise(s)`/`framboise(s)` (added in Relevance Screen Boundary V1) for the *relevance* decision, but `app/services/deterministic_tagging.py`'s `BERRY_TERMS` (a separate code path, used for auto-tagging `berry_ids` onto publication drafts/articles via `main.py`, `draft_attribution.py`, `publication_enrichment.py`) has **no French vocabulary at all, for any of the four berries** -- confirmed via direct grep, zero matches for `framboise`, `myrtille`, or `fraise` in that file. |
| **Impact** | A real French-language article can correctly pass the relevance screen (score high enough to become a draft) and then still fail to get auto-tagged with the correct `berry_ids`, leaving it in the same untagged-and-invisible state TD-071 describes, specifically for the platform's French-language sources (`source-news-search-morocco-berry-fr` and any future French source). This is symmetric across all four berries, not caneberry-specific, but was only surfaced while auditing caneberry terminology. |
| **Workaround** | None. Manual `berry_ids` correction during human publication review remains available. |
| **Recommended resolution** | Add the same French species vocabulary already proven in `relevance_screen.py` (`myrtille(s)`, `fraise(s)`, `framboise(s)`) to `deterministic_tagging.py`'s `BERRY_TERMS`, mirroring the pattern this mission used to add `zarzamora`/`caneberry`. French `mûre`/`mûres` (blackberry) should remain excluded here too, for the same "ripe" collision reason as TD-060. Small, additive, low-risk fix -- not done this mission to keep scope to the caneberry-specific gaps this mission set out to prove. |
| **Status** | **resolved** (Evidence Berry Tagging Backfill V1, 2026-08-22) — French `myrtille(s)`/`fraise(s)`/`framboise(s)` added for blueberry/strawberry/raspberry exactly as recommended; Italian `mirtillo`/`mirtilli`, `fragola`/`fragole`, `lampone`/`lamponi` added too (found the same gap existed for Italian, not scoped to French alone, while reconciling this file against `relevance_screen.py`). Blackberry's French `mûre`/`mûres` and Italian `more` remain deliberately excluded, per this entry's own recommendation. A real, separate, previously-undocumented bug was found and fixed in the same pass: `infer_berry_ids_from_text()` used plain substring matching, not word-boundary matching, causing "mora" to false-positive inside words like "morado"/"enamorado" -- fixed with the same `_word_present()` pattern `relevance_screen.py` already used. `tests/test_deterministic_tagging.py` added (this module had zero prior direct test coverage). |
| **Owner lane** | collection/runtime |
| **PR/SHA when resolved** | feature/evidence-berry-tagging-backfill-v1 |
| **Regression-test reference** | `tests/test_deterministic_tagging.py` |

### TD-073 — A future draft re-tagging pass would be poisoned by AI enrichment's own negation language

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | collection / tagging vocabulary (latent, not active) |
| **Date discovered** | 2026-08-22 |
| **Evidence** | Evidence Berry Tagging Backfill V1 found 126 of 854 `inbox/evidence/*.json` draft records (14.8%) currently untagged. Re-running `deterministic_tagging.infer_berry_ids_from_text()` against those drafts' *current* summary text found 11 that would newly match -- every one a false positive from the AI enrichment step's own negative framing, e.g. a real summary reading "This article does not appear directly relevant to competitive intelligence on core berry crops (blueberry, strawberry, raspberry, blackberry)." naively text-matches as if the article named all four species. The real production path (`app/services/publication_enrichment.py::apply_deterministic_tags`, called from `enrich_publication_draft`) is safe today only because it runs *before* `apply_ai_payload` overwrites `summary` with AI-generated text later in the same function -- not because the matcher itself understands negation. Confirmed zero contamination in the trusted corpus this mission backfilled (all pre-AI-enrichment content). |
| **Impact** | None currently -- the live pipeline's call order avoids this. The risk is purely latent: any future tool (including a hypothetical draft-side sibling of this mission's own `scripts/backfill_berry_tags.py`) that naively re-runs deterministic tagging against a draft's *current*, already-AI-enriched summary would inject false multi-berry tags on genuinely irrelevant articles. |
| **Workaround** | None needed while the current call order holds. Any future draft re-tagging tool must use the original discovered-item title/description (or `publisher_description`), never the AI-generated `summary`/`ai_enrichment.concise_summary` fields, as its matching text. |
| **Recommended resolution** | If a draft-side backfill or re-tagging pass is ever built, source its matching text from `publisher_description`/the original discovered-item fields only. No fix needed to the current, already-safe production call order. |
| **Status** | active (latent risk, not a current bug) |
| **Owner lane** | collection/runtime |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | — |

### TD-074 — Commercial Positions V2 is tagged Evidence, not a Position object store

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | product / domain model |
| **Date discovered** | 2026-08-22 |
| **Evidence** | `/queues/commercial_position` still selects published Evidence with `priority.commercial_position.level != none`. Company grouping and linked Facts/Signals/Assessments are a view. There is no first-class Position record, no competitive score, and tag priority is not truth confidence. |
| **Impact** | Analysts can scan commercial-position thinking without a durable Position identity, merge, or lifecycle. Future Landscape “who we think we are vs them” work still cannot hang off this inventory as if it were a Position schema. |
| **Workaround** | Treat the page as tagged Evidence plus Recommendation proposals. Do not infer rankings from tag priority. |
| **Recommended resolution** | A later, explicitly scoped Position-object mission. Do not add a schema in a UI-only change. |
| **Status** | limitation |
| **Owner lane** | product |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_commercial_positions.py` |

### TD-075 — Commercial Positions V2 warm route is ~2.7s / ~354 KB locally

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | product / performance |
| **Date discovered** | 2026-08-22 |
| **Evidence** | Warm `GET /queues/commercial_position` measured **2.701s / 354051 bytes**, then **1.733s / 354051 bytes** on a later warm hit. This is a latency/payload characteristic of the tagged-evidence workspace, not a trust or correctness defect. |
| **Impact** | Analyst wait is noticeable on a full local corpus. |
| **Workaround** | None required for landing. |
| **Recommended resolution** | If this becomes operator-painful, a later performance mission. Do not rewrite this surface in the same change. |
| **Status** | limitation |
| **Owner lane** | product |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_commercial_positions.py::test_commercial_positions_does_not_run_forbidden_work` |

### TD-076 — Existing Source entries and non-JSON seed files have no three-way promotion baseline

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | platform reliability / data ownership |
| **Date discovered** | 2026-08-22 |
| **Evidence** | Canonical Data Promotion / Runtime Sync V1 found that trusted one-record JSON stores have stable relative paths and can safely use per-record baseline hashes. `configuration/sources.json` is a shared array whose existing IDs may contain runtime operator edits, while historical imports/reference artifacts include Markdown, CSV, and Python files without a common record identity contract. The first production bootstrap additionally found 57 already-differing promotable trusted records with no historical last-promoted baseline and 18 differing non-promotable import/reference files. The deployment preserved every byte and classified rather than overwrote them. |
| **Impact** | New Source IDs and new seed files continue to deploy automatically, but a legitimate canonical change to an existing Source entry or existing non-JSON reference file is intentionally not promoted. The 57 legacy trusted-record pairs also cannot become safe-update candidates until their ancestry is reconciled; guessing a baseline would erase the distinction between canonical repair and operator change. |
| **Workaround** | Reconcile each specific item explicitly after inspecting canonical, runtime, and available backup/Git history; only then establish a baseline. Do not repurpose trusted-record promotion to force an overwrite. The pipeline registry remains separately authoritative operational configuration. |
| **Recommended resolution** | Reconcile the 57 production conflicts as a bounded, separately reviewed data-ownership task. Add a per-ID baseline only if existing Source-entry migrations become a demonstrated operational need. Define explicit ownership per non-JSON class before adding update behavior; do not generalize one-record JSON policy blindly. |
| **Status** | limitation |
| **Owner lane** | platform / ops |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_sync_trusted_data.py`; production dry-run at `878dd8e`; `docs/v2/CANONICAL-DATA-PROMOTION-RUNTIME-SYNC-V1.md` |

### TD-077 — No schema path for a text-article atomic Evidence locator

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | data model / atomic extraction |
| **Date discovered** | 2026-08-23 |
| **Evidence** | Atomic Evidence Gold Set V1 mission. `evidence.schema.json`'s `allOf` conditional requires `artifact_locator.start_seconds` on every `evidence_role: "atomic_evidence"` record. `article.paragraphs[].index` is already documented in the same schema file as "the article's locator, the written-text equivalent of a transcript's segment index... a future qualified extraction step cites paragraph indexes, never an invented timestamp" — but no field in `artifact_locator` accepts a paragraph index, and `start_seconds` stays required regardless. |
| **Impact** | A future text-article (web_article/company newsroom/trade press) atomic Evidence proposal cannot validate against `evidence.schema.json` without either fabricating a `start_seconds` value it does not have, or the schema being extended first. |
| **Workaround** | None; text-article atomic extraction is correctly not attempted until this is resolved. |
| **Recommended resolution** | Extend `artifact_locator` with an optional `paragraph_index` alternative to `start_seconds` (mirroring how `article.paragraphs` already anticipates this), or make `start_seconds` conditionally required only when the parent's `media_format` implies timed media. Not attempted in this mission — documenting the gap, not building the fix, per this mission's own scope. |
| **Status** | active |
| **Owner lane** | platform |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `schemas/evidence.schema.json`; `docs/v2/ATOMIC-EVIDENCE-GOLD-SET-V1.md` Section 15 |

### TD-078 — Zero real trusted spoken-word source has persisted transcript text

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | collection / atomic extraction |
| **Date discovered** | 2026-08-23 |
| **Evidence** | Atomic Evidence Gold Set V1 mission. `ev-lucentlands-scaling-blueberry-industry-2025` is the only trusted `evidence_role: "publication_artifact"` / `media_format: "podcast"` record in the corpus; its `transcript.status` is `"not_available"`. A full-corpus scan found zero trusted records with `transcript.status: "available"` and populated `transcript.text`. |
| **Impact** | The real `atomic-ci-v1` extraction/qualification pipeline (`scripts/qualify_extraction_model.py`, `docs/v2/ATOMIC-CI-EVALUATION.md`) has only ever been evaluated against the synthetic `benchmarks/atomic-ci-v1.json` fixture -- no real-transcript qualification run is currently possible against trusted data. |
| **Workaround** | Continue using the synthetic benchmark for structural/behavioral evaluation, as already documented; do not treat a synthetic-only pass as equivalent to real-transcript qualification. |
| **Recommended resolution** | A future mission specifically targeting spoken-media transcript acquisition (captions, publisher-provided transcripts, or a transcription pipeline) against a real trusted podcast/video episode. Not attempted here -- out of this mission's scope. |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `docs/v2/ATOMIC-EVIDENCE-GOLD-SET-V1.md` Section 10 |

### TD-079 — Zero non-English trusted Evidence text exists

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | data coverage / atomic extraction |
| **Date discovered** | 2026-08-23 |
| **Evidence** | Atomic Evidence Gold Set V1 mission. A full-corpus scan of `data/evidence/` for Spanish/French/Italian vocabulary found only English-language articles containing Spanish/Portuguese proper nouns (e.g. "Proarándanos," "El Niño") -- no record's `summary`/`why_it_matters`/body text is itself in a non-English language, despite live French/Spanish/Italian discovery and relevance-screening vocabulary already in production (TD-072, TD-ACQ-004). |
| **Impact** | No genuine multilingual atomic-extraction test case can be built from trusted data until a non-English source is actually captured and published; a benchmark claiming Spanish/French coverage today would have to fabricate it. |
| **Workaround** | None; Atomic Evidence Gold Set V1 reports this limitation rather than fabricating a non-English case. |
| **Recommended resolution** | No action required specifically for this debt; it will close naturally once any future mission publishes a real non-English trusted record, at which point it should be added to the gold set. |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `docs/v2/ATOMIC-EVIDENCE-GOLD-SET-V1.md` Section 2 |

### TD-080 — No trusted Evidence carries the structured `patent_filing`/`cpvo_filing` object

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | data quality / registry intelligence |
| **Date discovered** | 2026-08-23 |
| **Evidence** | Atomic Evidence Gold Set V1 mission. A full-corpus grep of `data/evidence/*.json` for `"patent_filing"` and `"cpvo_filing"` returned zero matches; every record with either object populated is a pending draft in `inbox/evidence/`. The 22 trusted `patent_record` and 8 trusted `plant_breeders_rights_record` files carry the same bibliographic facts (application/grant numbers, dates, assignee, parentage) only as prose inside `summary`/`why_it_matters`. |
| **Impact** | A registry-focused extraction test against trusted data must parse prose, not a structured object; `app/services/intelligence_feed.py`'s generic `patent_filing`/`does_not_prove` rendering has never been exercised against a real trusted record. |
| **Workaround** | None needed for this mission -- Section 9 of the gold set annotates the two richest trusted registry records from their prose directly. |
| **Recommended resolution** | When any pending `patent_filing`/`cpvo_filing`-bearing draft clears human publication review, confirm the structured object survives promotion intact and update this entry. |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `docs/v2/ATOMIC-EVIDENCE-GOLD-SET-V1.md` Section 9 |

### TD-081 — Trusted publish dropped article body (resolved)

| Field | Value |
|---|---|
| **Severity** | High |
| **Area** | publication review / extraction contract |
| **Date discovered** | 2026-08-22 |
| **Evidence** | Planasa draft `ev-media-069f07925d20b2d93743` stored full trafilatura paragraphs. `review_publish.py` did not copy `article`. |
| **Impact** | Analysts saw RSS/enrichment summary; Atomic extraction would not receive variety-level sentences after trust. |
| **Workaround** | None; body was on the draft only. |
| **Recommended resolution** | Preserve `article`, `relevance_tier`, `does_not_prove` on publish. |
| **Status** | resolved |
| **Owner lane** | platform |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_publication_review_source_fidelity.py` |

### TD-082 — Qualified article Atomic extractor is not built

| Field | Value |
|---|---|
| **Severity** | High |
| **Area** | extraction |
| **Date discovered** | 2026-08-22 |
| **Evidence** | Collection extraction is transcript-oriented. `atomic_extraction_source_text()` now prefers `article.paragraphs`. No qualified article extractor writes Atomic Evidence. |
| **Impact** | Trait-level proposals remain a review aid until the extractor mission lands. |
| **Workaround** | Human reads the persisted body on `/review/{id}`. |
| **Recommended resolution** | Other agents' qualified extractor must consume preserved article text, not `summary`. Complements TD-077 (locator schema). |
| **Status** | limitation |
| **Owner lane** | platform |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `app/services/source_body.py` |

### TD-083 — Pending Review first screen full-pool work

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | pending review / performance |
| **Date discovered** | 2026-08-22 |
| **Evidence** | V2 profiles separated inventory, filters, trusted/watch context, compact score/bucket classification, Story Threads, hydration, actions, and Jinja. A private incremental metadata projection removes article/transcript deserialization from list requests; exact counts use compact records; indexed candidate edges replace all-pairs threads; rich hydration occurs only after the 20/bucket slice. Conservative final cold restart/warm after heavy host I/O: 3.436s/1.839s at 1,500. The 5,000-record stress run measured 1.476s/1.248s before that contention. |
| **Impact** | Resolved for the JSON runtime at current and stress volumes without changing rank or trust semantics. |
| **Workaround** | None required. Prebuild the disposable index before traffic on first deployment. |
| **Recommended resolution** | Completed. A future storage backend should implement the same `PendingDraftSnapshotProvider` seam with native indexed counts/windows. |
| **Status** | resolved |
| **Owner lane** | product |
| **PR/SHA when resolved** | Pending Review Query Performance V2 feature PR (2026-08-23) |
| **Regression-test reference** | `tests/test_pending_review_query.py`; `tests/test_story_threads.py`; `tests/test_pending_triage.py` |

### TD-084 — Extraction qualification lacks provider-authoritative cost telemetry

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | platform / model operations |
| **Date discovered** | 2026-08-23 |
| **Evidence** | Atomic Extraction Qualification Harness V2 persists per-source wall time, proposition count, failure rate, and input/output/total tokens when an adapter reports them. Neither the OpenAI-compatible nor Perplexity extraction response currently carries a provider-authoritative billed dollar amount, and maintaining an unversioned price guess inside the scorer would make historical comparisons non-reproducible. The artifact therefore records `estimated_cost_usd: null` rather than fabricating a cost. |
| **Impact** | Candidate quality and latency can be compared immediately; exact monetary cost must be calculated externally from the provider invoice or a separately versioned price table. This does not weaken qualification because cost never offsets a quality failure. |
| **Workaround** | Use recorded token counts with the provider's price sheet applicable at run time, and retain that external calculation with the operator review notes. |
| **Recommended resolution** | Prefer provider-returned billed-cost metadata if a supported endpoint adds it. Otherwise add an explicitly dated/versioned price catalog and record its version in the immutable evaluation artifact; never silently apply current prices to historical runs. |
| **Status** | limitation |
| **Owner lane** | platform / ops |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_model_qualification.py`; `app/services/atomic_qualification.py` |

### TD-085 — Trait-to-group mapping for Variety Intelligence is a small closed lookup, not schema-derived

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | data model / presentation |
| **Date discovered** | 2026-08-23 |
| **Evidence** | Variety Profile Intelligence V2 mission. `data/entities/traits/*.json` (13 real trait entities) has no `category` field distinguishing "product/sensory" from "postharvest/quality" from "production/agronomic" -- `TRAIT_TO_GROUP` in `app/services/variety_workspace.py` is a small, explicit, code-level mapping over the 13 known trait ids, chosen because the mission's own instruction forbids inventing brittle NLP-based grouping when no structured tag exists. |
| **Impact** | A future 14th trait entity is not silently mis-grouped -- it falls into "Other observations" -- but it also does not automatically join Product/sensory, Postharvest/quality, or Production/agronomic until someone deliberately extends `TRAIT_TO_GROUP`. |
| **Workaround** | None needed; "Other observations" is an accepted, honest fallback per the mission's own Section 10 instruction. |
| **Recommended resolution** | If trait entities grow meaningfully past ~13-15, consider adding a real `category` field to `trait.entity_type` records (a schema/data change, not a presentation one) rather than growing the code-level lookup indefinitely. Not attempted this mission -- no demonstrated need yet. |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_variety_workspace.py::test_present_variety_intelligence_groups_by_real_trait_entity` |

### TD-086 — Product/performance trusted observations are 100% blueberry today

| Field | Value |
|---|---|
| **Severity** | Low (structural, not a bug) |
| **Area** | data coverage |
| **Date discovered** | 2026-08-23 |
| **Evidence** | Variety Profile Intelligence V2 mission. Direct corpus measurement: 25 of 41 blueberry varieties have at least one trait-tagged Fact (a Fact whose `entity_ids` include both a Variety and a `trait-*` entity); 0 of 12 raspberry, 0 of 6 strawberry, and 0 of 5 blackberry varieties do. This is the same "blueberry public pilot" research batch (`research-agent/blueberry-public-pilot-2026-08-03`) already known to dominate the trusted Fact corpus (see Atomic Evidence Gold Set V1's Section 2 finding of the same skew at the Evidence level). |
| **Impact** | The new Variety Intelligence section will correctly show the honest empty state ("No trusted variety-level product or performance observations have been captured yet.") for every non-blueberry variety today. This is expected, truthful behavior per the mission's own "sparse truthful UI > fabricated density" instruction, not a defect in this feature. |
| **Workaround** | None needed. |
| **Recommended resolution** | A future data-depth mission (not this one) extending trait-tagged Fact coverage to raspberry/strawberry/blackberry, mirroring how the blueberry public pilot was built, would close this gap. Do not force it by loosening `present_variety_intelligence()`'s real trait-co-occurrence requirement. |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_variety_workspace.py::test_detail_route_shows_honest_empty_state_when_no_trait_facts` |

### TD-087 — No structured attribution-role field distinguishes retailer/marketer/company-self-report feedback

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | data model / attribution |
| **Date discovered** | 2026-08-23 |
| **Evidence** | Variety Profile Intelligence V2 mission. `Evidence.source_type` (e.g. `company_press_release`, `trade_press`, `plant_breeders_rights_record`) is the only structured field available for attribution display (`SOURCE_TYPE_LABEL` in `variety_workspace.py` humanizes it); it does not distinguish "retailer feedback relayed by the breeder" from "marketer feedback" from "the company's own claim about itself" -- exactly the distinction the Planasa "arise the interest of major European retailers" pending source (Atomic Evidence Gold Set V1 Section 1a) shows matters for correct trust interpretation. |
| **Impact** | Today's Variety intelligence cards correctly show source name and humanized source_type, but cannot yet show a finer "retailer feedback" vs. "marketer feedback" attribution tag even where a human reader could tell the difference from the article text -- because no structured field carries that distinction and this mission does not infer it from free text (would be exactly the "brittle NLP classification" the mission instructs against). |
| **Workaround** | None needed; `source_type` plus the Fact's own `statement` text (which retains natural qualifiers like "reported," "claims," "according to") is the current honest ceiling. |
| **Recommended resolution** | If a future mission finds real cases needing this distinction at scale, add a structured field (e.g. `attribution_role` on Evidence or a per-claim annotation on Fact) rather than inferring it from text. Not attempted here -- no schema change made this mission. |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | none yet |

### TD-088 — Signal has no populated date field on any real record

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | data quality / temporal coverage |
| **Date discovered** | 2026-08-23 |
| **Evidence** | Source / Entity Intelligence Timeline V1 mission. `schemas/signal.schema.json` has exactly two date-shaped fields (`first_seen`, `last_updated`, both optional). Checked all 6 real files in `data/signals/`: **0 of 6** have either populated. Every real Signal today falls back to its earliest linked Evidence's `published_date` for timeline placement (or `UNDATED / DATE NOT ESTABLISHED` if that Evidence isn't itself dated), never its own genuine "when was this pattern first detected/confirmed" date. |
| **Impact** | A Signal's real detection/confirmation history is not recoverable from current data. The Intelligence Timeline (and any future consumer needing a real Signal date) can only ever show the evidence-fallback date, flagged `is_fallback_date=True`, never a true Signal-authored date. |
| **Workaround** | `entity_intelligence_timeline()` and its `_signal_row()` helper (`app/queries/timeline.py`) already fall back to the earliest linked Evidence's `published_date` and mark the row as a fallback rather than silently presenting it as a genuine Signal date. |
| **Recommended resolution** | Populate `first_seen` at the point a Signal is first proposed/confirmed in the Signal-authoring workflow, going forward. Not attempted here -- Signal authoring/review is out of this mission's scope. |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_entity_intelligence_timeline.py::test_signal_uses_first_seen_then_last_updated_then_evidence_fallback` |

### TD-089 — Fact.event_date and Relationship.effective_date are populated in a minority of real records

| Field | Value |
|---|---|
| **Severity** | Low (structural, already partially known) |
| **Area** | data quality / temporal coverage |
| **Date discovered** | 2026-08-23 |
| **Evidence** | Source / Entity Intelligence Timeline V1 mission, full-corpus measurement: `Fact.event_date` populated in 45 of 186 real Facts (~24%); `Relationship.effective_date` populated in 27 of 234 real Relationships (~11.5%). The remaining majority fall back to `created_at` (Fact) or the earliest linked Evidence's `published_date` (both types), each explicitly flagged `is_fallback_date=True` by the new timeline layer rather than presented as an unqualified real-world date. |
| **Impact** | Most Fact/Relationship rows in any chronological view are dated by when they were recorded or reported, not necessarily when the underlying development actually happened -- an honest, already-disclosed approximation, not silently wrong, but a real coverage gap worth tracking. |
| **Workaround** | None needed; the fallback + explicit flag is the correct behavior per this mission's own Section 5 instruction, not a bug to fix. |
| **Recommended resolution** | Backfilling `event_date`/`effective_date` on existing real records (where the source text actually states a real-world date) would be a bounded, valuable future data-quality mission -- not attempted here since this mission is presentation/querying only. |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_entity_intelligence_timeline.py::test_fact_prefers_event_date_over_created_at_and_flags_fallback`, `::test_relationship_uses_effective_date_then_evidence_fallback` |

### TD-090 — Alias-text recall can attribute an unrelated entity's Evidence via a place-name collision

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | data quality / entity linkage |
| **Date discovered** | 2026-08-23 |
| **Evidence** | Entity Linking Precision V1 reproduced the exact match: canonical alias `Victoria` matched `summary` text `Geelong, Victoria` in unrelated blueberry `ev-costa-ownership-2024`. The same full-corpus audit found 54 additional likely false fallback pairs across substring, ordinary-word, person-name, longer-Variety, and incidental-comparison classes. The shared matcher now requires bounded, identity-class-specific deterministic grounding and preserves explicit IDs first. Victoria's real HortWeek blackberry Evidence remains; both Costa place-name records are absent. |
| **Impact** | Resolved for the shared live Company/Variety linkage path and every consumer of that linked set. The reviewed 38-pair sample improved from 65.79% to 100% estimated precision with 100% recall retained. |
| **Workaround** | None. Do not restore raw substring occurrence as grounding. |
| **Recommended resolution** | Complete. Keep `benchmarks/entity-linking-precision-v1.json` and the canonical-only audit in CI regression coverage. |
| **Status** | resolved 2026-08-23 |
| **Owner lane** | data |
| **PR/SHA when resolved** | Entity Linking Precision V1, PR #111, implementation `b43f8f0` |
| **Regression-test reference** | `tests/test_entity_alias_recall.py`; `tests/test_entity_intelligence_timeline.py::test_victoria_profile_retains_real_blackberry_evidence_without_costa_geography_collision`; `tests/test_audit_entity_linking.py` |

### TD-091 — Conservative text fallback intentionally omits body-only and unmodeled place-name recall

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | data quality / entity linkage recall |
| **Date discovered** | 2026-08-23 |
| **Evidence** | Entity Linking Precision V1 traced the live fallback fields to title/headline/summary/excerpt/why-it-matters; publisher article bodies are not scanned. Canonical Geography has 19 broad records and does not model every state, province, city, or market name. The conservative matcher uses those real Geography identities plus syntax, berry compatibility, and Variety context; it deliberately returns no link rather than treating an ungrounded body occurrence as identity. |
| **Impact** | A legitimate Entity mention present only in a retained publisher body, or an unusually phrased unmodeled subnational place collision, may be missed. This is bounded recall debt; it does not create false trusted links. |
| **Workaround** | Explicit reviewed `entity_ids` remain authoritative. A human can add the structured link through normal trusted-data review when the Evidence truly grounds the Entity. |
| **Recommended resolution** | Expand only with a reviewed benchmark and deterministic evidence. Do not introduce a generic body scan, gazetteer guess, or AI entity classifier merely to increase recall. |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `benchmarks/entity-linking-precision-v1.json`; `scripts/audit_entity_linking.py` |

### TD-092 — Local acquisition inbox is not the production review inbox

| Field | Value |
|---|---|
| **Severity** | High |
| **Area** | collection runtime / draft delivery |
| **Date discovered** | 2026-08-23 |
| **Evidence** | Local acquisition clone created `ev-media-c8cdb7133db1cae0bf66`; production `/review/` 404. Intended operational collection writes VPS `demo-runtime/inbox` via systemd → `collection_cron.sh` → `run_due_pipelines.py`. `scripts/deliver_drafts.py` is the explicit operator path for exceptional promotion of off-runtime drafts. |
| **Impact** | Analysts cannot review locally collected operational drafts until they exist on the production inbox. |
| **Workaround** | Operator-triggered additive delivery; never replace `demo-runtime/inbox`. |
| **Recommended resolution** | Completed. Keep production collection on the VPS as the default path. Do not auto-sync local inboxes. |
| **Status** | resolved |
| **Owner lane** | product |
| **PR/SHA when resolved** | Acquisition → Production Draft Delivery V1 |
| **Regression-test reference** | `tests/test_draft_delivery.py` |

### TD-093 — Most trusted Evidence predates retained extraction source bodies

| Field | Value |
|---|---|
| **Severity** | High |
| **Area** | data quality / extraction readiness |
| **Date discovered** | 2026-08-23 |
| **Evidence** | Atomic Extraction Backlog Readiness V1 found 36 ready registry records and 1,227 thin descriptions. PILOT-10 produced seven identity-supported rich artifacts, one ambiguous rich artifact, and two technical failures. Human review then affirmed seven, marked SEKOYA needs-investigation, and rejected none, raising real readiness 36 -> 43. A fresh, non-overlapping PILOT-25 produced 15 identity-supported rich artifacts, six ambiguous rich artifacts, one access block, and three thin PDF paths; all 21 captures remain private/pending. Combined technical yield is 22/35 (62.9% useful) and 29/35 (82.9% raw rich). |
| **Impact** | Seven affirmed overlays add five Blueberry, one Raspberry, and one Strawberry full-article source; Blackberry remains zero-ready. PILOT-25 adds 21 human decisions but no readiness until review. The results justify selective high-priority repair, not a bulk legacy crawl, and the remaining historical corpus is still predominantly thin. |
| **Workaround** | Keep every artifact private and extraction-ineligible until explicit Source Fidelity Review. Use exact-manifest or explicit-ID bounded execution under the shared collection lock. Never substitute pending artifacts for trusted source content, overwrite conflicts, or count ambiguous bodies as useful yield. |
| **Recommended resolution** | Human-review the 21 new PILOT-25 artifacts before any further historical batch. Continue historical repair only in small explainably prioritized cohorts; keep browser automation out and preserve failure/ambiguity classifications. Put primary engineering effort into rich forward acquisition and analyst review throughput. |
| **Status** | active (selective path proven; 21 decisions pending; historical corpus remains thin) |
| **Owner lane** | data / ops |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_source_fidelity_recovery.py`; `tests/test_source_reacquisition.py`; `tests/test_rich_source_acquisition.py`; `tests/test_extraction_backlog.py`; `tests/test_publication_review_source_fidelity.py` |

### TD-094 — Landscape V2's cold-cache request is still several seconds

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | performance |
| **Date discovered** | 2026-08-23 |
| **Evidence** | Landscape V2 mission. Uncached, `landscape_context()` measured 1.9-3.7s per single-berry request and `landscape_context_all_berries()` measured 4-9s for the cross-berry ALL view, against real production-scale data (O(companies × evidence) + O(varieties × evidence) per berry, inside `app/services/berries/landscape.py`). A folder-signature-keyed cache (`_cached_landscape_context()`/`_cached_landscape_context_all()`, `app/main.py`, mirroring the existing `_NAV_WORK_CACHE` pattern) brings *warm* requests down to ~350-650ms, meeting the mission's ≤2s target -- but the *first* request after any data change (publish, promotion, Signal/Assessment change) still pays the full uncached cost. |
| **Impact** | The very first analyst (or the manager demo) to open a given Landscape view after a data change experiences a multi-second wait; every subsequent viewer until the next data change is fast. Not a correctness issue, purely a first-hit latency issue. |
| **Workaround** | None needed for the demo -- warm the cache with one request immediately after deployment/data changes if a specific view must be fast on first real view. |
| **Recommended resolution** | If this becomes a real problem, optimize the underlying O(companies × evidence) walk in `landscape_competitive_field()`/`landscape_variety_rollup()` (e.g. precompute an evidence-by-entity index once per request instead of calling `entity_regions()` per company/variety), or move cache population to a background warm-up on data-change rather than lazily on first request. Out of this mission's scope -- the existing single-berry aggregation logic was reused, not rewritten, per its own "do not redesign" precedent. |
| **Status** | active |
| **Owner lane** | performance |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_landscape_v2.py::test_landscape_warm_request_is_fast` (asserts only the warm path; does not assert a cold-path bound) |

### TD-095 — Landscape's Variety Compare deep-link is not static-safe

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | static/public safety (cosmetic) |
| **Date discovered** | 2026-08-23 |
| **Evidence** | Landscape V2 mission. `landscape.html` has a load-bearing, tested architectural invariant (`tests/test_synthesis_views.py::test_landscape_static_and_live_rendering_share_one_context_pipeline`) that the template must never contain the literal string `static_build`, guaranteeing live and static rendering never diverge. The new "Compare this berry's most-covered varieties" deep-link into Variety Compare V1 (which is itself deliberately live-only, not wired into `build_static.py`) therefore had to render unconditionally rather than being hidden on the static build the way every other live-only-feature link in this codebase (Company/Variety Compare entry points elsewhere, Learner Mode's Explain-this in some cases) is hidden via `{% if not static_build %}`. |
| **Impact** | On the public static GitHub Pages mirror, this one link points to a page that does not exist there (404 if clicked). No data, trust, or privacy impact -- purely a dead link on an optional convenience feature. |
| **Workaround** | None needed -- the link still works correctly on the live app, which is where analysts actually use Compare. |
| **Recommended resolution** | Either statically pre-render Variety Compare for a bounded, curated set of ids (a larger architectural change, not attempted here), or thread a non-`static_build`-named flag (e.g. reusing/adding a distinctly-named context variable) through the static build path specifically for this one link without touching the protected invariant. Out of this mission's scope. |
| **Status** | active |
| **Owner lane** | product/UI |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_landscape_v2.py::test_landscape_per_berry_template_never_diverges_static_from_live` |

### TD-096 — Executive Readout's "What changed" has no independent Fact row-kind

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | presentation / trust-class completeness |
| **Date discovered** | 2026-08-23 |
| **Evidence** | Executive Intelligence Readout V1 mission. `what_changed()` (`app/services/executive_readout.py`) surfaces Evidence/Signal/Assessment rows dated within a 14-day window, but not Fact as its own dated row-kind. This was a deliberate choice, not an oversight: TD-088/TD-089 (this session, Timeline V1) already measured `Fact.event_date` populated in only ~24% of real records, with `created_at` the only reliable fallback -- a "recently changed" feed built on that would mostly reflect ingestion timing, not real fact-emergence timing, for the majority of Facts. Facts remain traceable through the Assessment section's `supporting_fact_count` and through their parent Evidence's own What Changed row -- never hidden, just not an independently-dated feed item. |
| **Impact** | A Fact created/discovered outside any dated Evidence or Assessment window will not appear in "What changed" even if it is itself new -- an edge case, not the common path, since most Facts are directly evidence-linked. |
| **Workaround** | None needed -- Facts stay visible via Assessments and Evidence, just not double-counted as a third feed-item kind with an unreliable date. |
| **Recommended resolution** | If Fact-level "what changed" visibility becomes a real analyst need, revisit once TD-088/TD-089's underlying `Fact.event_date` population improves, rather than building a feed row on `created_at` alone. |
| **Status** | active |
| **Owner lane** | product/UI |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_executive_readout.py::test_what_changed_preserves_distinct_kinds` (proves the three kinds that do exist stay distinct; does not assert Fact absence directly) |

### TD-097 — Manager Brief Pack V1 has no server-side persistence

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | product/UI — deliberate scope cut |
| **Date discovered** | 2026-08-23 |
| **Evidence** | Manager Brief Pack V1 mission. The mission brief itself explicitly permitted this cut ("If persistence introduces unnecessary scope: a URL-state V1 is acceptable, but document the tradeoff"). `/brief-pack`'s entire composition state (title, context note, berry, time window, selected company/variety/signal/assessment ids, Learner concept slugs) lives in the query string only -- there is no `data/brief_packs/` or `inbox/brief_packs/` record, no id, no `created_at`/`updated_at`. A pack is still fully deep-linkable today (the URL already encodes everything and resolves live against current trusted data), but there is no named, browsable list of "packs I've made," no way to rename/update a pack in place without constructing a new URL, and a very long selection (5 companies + 5 varieties + 5 signals + 5 assessments + 5 concepts, each a real canonical id) produces a correspondingly long URL. |
| **Impact** | An operator must keep/share the URL itself to reopen a specific brief; there is no "My Brief Packs" list. Geography-based selection and a "copyable plain-text/Markdown outline" export (both mentioned as optional in the mission brief) were also deferred in this V1 for the same reason -- scope, not difficulty. |
| **Workaround** | Bookmark or share the URL directly; it is already the complete, reproducible pack state. |
| **Recommended resolution** | If saved/named packs become a real analyst need, add a small `data/brief_packs/*.json` (or `inbox/`, if kept private/operator-scoped) record storing exactly the same fields already in the query string today (never full source bodies -- referenced ids only, resolved live) plus `id`/`created_at`/`updated_at`, and a `/brief-pack/{id}` route that loads those ids into the same existing `compose_brief_pack()` pipeline. The composition logic itself would not need to change. |
| **Status** | active |
| **Owner lane** | product/UI |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_brief_pack.py::test_brief_pack_deep_link_reload_stable` (proves the URL-state model works; does not test persistence, since none exists) |

### TD-098 — Production static leak check conflates published collisions with private leakage

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | static-public safety / production diagnostics |
| **Date discovered** | 2026-08-23 |
| **Evidence** | Bounded Historical Reacquisition Pilot V1 production proof. Canonical Static Public Safety passed. A separate build inside the live container, intentionally pointed at the mounted production runtime, stopped because `generated/` contained trusted published IDs/titles that also exist among 1,556 retained inbox Evidence files. The checker reports any such lexical overlap as an unpublished-draft leak without first asking whether the generated row came from the published repository. The build exited nonzero and deployed nothing. A targeted scan of the same generated tree found zero matches for all eight private Source Fidelity artifact IDs, a private body hash, or any Source Fidelity runtime path. |
| **Impact** | Operators cannot use the current all-inbox title/ID scan as a decisive production-runtime leak proof when retained draft/history files overlap trusted published records. It fails safe, so there is no public exposure, but the diagnostic mixes true leakage with cross-pipeline duplicate/history collisions and prevents an otherwise useful live-runtime static verification. |
| **Workaround** | Keep canonical CI Static Public Safety mandatory. For production proofs, allow the build to fail closed, deploy nothing, and separately scan generated output for private artifact IDs/hashes/paths. Never dismiss a match without resolving it to the generated page's trusted record identity. |
| **Recommended resolution** | Make the checker identity-aware: exclude an inbox item from the forbidden set only when the same canonical Evidence ID is already published with an identity/hash contract proving the generated page is the trusted record. Keep different-ID exact-title collisions visible as warnings or failures until their lineage is resolved. Add a fixture for same-ID published history versus a genuinely unpublished body. |
| **Status** | active |
| **Owner lane** | platform |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | production build proof in `docs/v2/BOUNDED-HISTORICAL-REACQUISITION-PILOT-V1.md`; regression not yet implemented |

### TD-099 — Company profile's own "Varieties / genetics" section only shows the breeder (`develops`) role

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | presentation / relationship-role completeness |
| **Date discovered** | 2026-08-23 |
| **Evidence** | Company Compare V1 mission, found while auditing existing Company infrastructure before building `app/services/company_workspace.py`. `company_profile_context()` in `app/main.py` filters `grouped_relationships` to `predicate == "develops"` only when building its `company_varieties` key, and `_company_profile.html`'s "Varieties / genetics" section hardcodes the word "develops" in its row copy (`<strong>{{ entity.name }}</strong> develops <a>...`). A company that is only a licensee, marketer, owner/rights-holder, grower, or distributor of a variety -- never its breeder -- shows no rows in this section on its own single Company profile page, even though the relationship is real and trusted. Company Compare V1's new `_company_portfolio_roles()` (`app/services/company_workspace.py`) deliberately does not reuse this hardcoded filter and instead walks all `ROLE_BUCKETS` roles, so the same company can now show a fuller, role-distinct portfolio in Compare than on its own profile page -- a real inconsistency between the two views of identical underlying data. |
| **Impact** | Cosmetic/completeness only, not a trust or data-integrity issue: the underlying Relationship records are unaffected and still surface correctly everywhere else (e.g. the profile's generic relationships list, if rendered elsewhere). A company whose only real variety relationships are e.g. licensee or marketer roles will look variety-less on its own profile page. |
| **Workaround** | None needed for this mission -- Company Compare was built to read all roles directly rather than propagate the single profile's narrower filter, so Compare itself does not inherit this gap. |
| **Recommended resolution** | Extend `company_profile_context()`'s `company_varieties` (and the profile template's row copy) to cover all `ROLE_BUCKETS` roles, matching the discipline already proven in `_company_portfolio_roles()`. Out of this mission's stated scope (Compare is additive/derived; the single Company profile page itself was not to be redesigned). |
| **Status** | active |
| **Owner lane** | product/UI |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | none yet |

### TD-100 — Company berry portfolio is an authored field, not derived from trusted Relationships

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | data quality / berry-portfolio completeness |
| **Date discovered** | 2026-08-23 |
| **Evidence** | Company Compare V1 mission. Both the existing single Company profile (`company_berry_portfolio()` in `app/main.py`) and the new Company Compare V1 (`app/services/company_workspace.py::present_company_compare()`, for consistency with the single profile) read a Company entity's berry chips directly from its own authored `berry_ids` attribute rather than deriving them from the berries of the varieties it holds a trusted Relationship to. If `berry_ids` is stale, incomplete, or never authored for a company that nonetheless has trusted breeder/marketer/etc. relationships to varieties of a given berry, that berry will not appear in either view. |
| **Impact** | A company's displayed berry portfolio can under-represent (or, less likely, over-represent) its real trusted-relationship footprint if `berry_ids` drifts from the relationship data. Not observed as an active discrepancy in the accepted Planasa/Costa Group/Fall Creek/SanLucar test set during this mission, but the two data sources are not reconciled by any validator. |
| **Workaround** | None needed for this mission -- reusing the same authored field as the existing single Company profile keeps both views consistent with each other, even though neither is derived from Relationships. |
| **Recommended resolution** | Either derive berry portfolio from trusted Relationship-to-Variety berry_ids as a cross-check, or add a validator that flags a Company's authored `berry_ids` diverging from its trusted varieties' berries. Out of this mission's scope (Compare reuses existing presentation conventions, does not redesign them). |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | none yet |

### TD-101 — Source Universe is not a census of the public web

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | coverage assurance / known-publisher registry |
| **Date discovered** | 2026-09-01 |
| **Evidence** | Public Intelligence Coverage Assurance V1. `data/configuration/source_universe.json` is a body-free registry of strategically relevant publishers plus a runtime overlay of onboarded Source hosts. It is not, and must never be presented as, a complete list of berry-relevant public publishers. Independent research can still find a SOURCE UNKNOWN host. Italian Berry is seeded because it was already cited in trusted Evidence while uncollected; other cited-but-not-collected hosts are discovered at runtime from Evidence `source_url` and may remain UNKNOWN SOURCE IDENTITY until an operator adds a universe row. |
| **Impact** | Operators can now see cited-but-not-collected hosts (the Italian Berry class of failure). They cannot treat Known sources as "we have the market covered." |
| **Workaround** | Use Coverage Assurance raw counts and miss classes. Run independent recall benchmarks. Do not convert those counts into a completeness percentage. |
| **Recommended resolution** | Keep adding universe rows only with provenance. Never auto-onboard from benchmarks or Evidence hosts. |
| **Status** | limitation |
| **Owner lane** | product |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_coverage_assurance.py` |

### TD-102 — Coverage Assurance technical-health rows are mostly MANUAL locally, pending real discovery-state coverage

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | coverage assurance / technical health |
| **Date discovered** | 2026-09-01 |
| **Evidence** | `yield_status.technical_health_of()` falls back to `TECHNICAL_MANUAL` whenever `classify_source_freshness()` returns no state, which happens whenever `media_discovery.read_source_discovery_state()` finds no per-Source discovery-state file for that Source in `inbox/`. Against the real local corpus this produced `healthy: 0` despite 54 actively-collected Sources -- not a Coverage Assurance bug, but a reflection that this local dev environment's `inbox/` lacks the operational discovery-state history a live production deployment accumulates over time. |
| **Impact** | The Technical health vs Yield distinction is real and correctly wired, but its practical value is only visible where discovery-state history actually exists (production, or a seeded test fixture). |
| **Workaround** | None needed -- this is expected given local dev's thin operational history, not a defect. |
| **Recommended resolution** | Re-check this split against production's real discovery-state history after deploy; no code change anticipated. |
| **Status** | observed |
| **Owner lane** | ops |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_coverage_assurance.py::test_technical_healthy_good_yield` (fixture-level proof the split works) |

### TD-103 — Cited publishers without collectors, and feed-path filters, hide new genetics items

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | collection / variety recall |
| **Date discovered** | 2026-08-31 |
| **Evidence** | Independent Missed Intelligence Recall Audit V1 (`docs/v2/INDEPENDENT-MISSED-INTELLIGENCE-RECALL-AUDIT-V1.md`). Italian Berry, CFIA (`inspection.gc.ca`), and NDA (`nda.gov.za`) already appear on trusted Evidence while none is a collection-eligible Source — new named-cultivar items from those hosts miss (Clara/Kalika/Loch Katrine coverage, Skye raspberry PBR, Collection blueberries on the SA export list). Collection-eligible feeds still miss off-path pages (Hutton `/scientific-services/`, GPG `/crop/raspberries/`, Fall Creek `/commercial-fruit-growers/`, HortiDaily Everlast, FreshPlaza Loch Katrine, Fruitnet MegaEarly). Apex was captured via Google News without a Variety entity or `geography_ids`. `variety-fc11-164` lacks the commercial name Everlast. CPVO still queries only already-tracked Variety names, so Malling Centenary never enters. |
| **Impact** | Variety/genetics recall is weaker than Source counts and existing Evidence citations imply. Positive controls (SEKOYA Nova, RedSayra) show the corpus can represent a cultivar when both item and entity exist; they are not a completeness score. |
| **Workaround** | Use the recall-audit benchmark as an operator checklist. Coverage Assurance loads `data/imports/*/benchmark.json` automatically. Do not auto-onboard Italian Berry or treat benchmark rows as Evidence. |
| **Recommended resolution** | Operator-governed collectors for cited-but-uncollected variety-dense publishers; widen bounded include paths only where first-party genetics pages are in scope; entity-link Apex/Collection cultivars and Everlast via existing review, not this audit. |
| **Status** | partially resolved (2026-09-01) |
| **Owner lane** | collection / data |
| **PR/SHA when resolved** | Source Coverage Gap Closure V1 closed the Italian Berry portion only (real `news_search_rss` Source, `source-news-search-italian-berry`) -- CFIA (`inspection.gc.ca`), NDA (`nda.gov.za`), the off-path-page misses, and the Apex/Everlast entity-link gaps remain open. |
| **Regression-test reference** | `tests/test_independent_missed_intelligence_recall_audit_v1.py`, `tests/test_source_coverage_gap_closure_v1.py` |

### TD-104 — hortifrut.com claimed by two different Source records

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | source inventory / data quality |
| **Date discovered** | 2026-09-01 |
| **Evidence** | Source Coverage Gap Closure V1's own duplicate-host test (`tests/test_source_coverage_gap_closure_v1.py::test_no_duplicate_source_ids`, scoped only to this mission's new additions after this was found) surfaced that `source-20260806173428-071f-hortifrut-genetica-pmg-2` and `source-20260806173428-5266-hortifrut-s-a-27` both resolve to the publisher host `hortifrut.com` -- a pre-existing condition, not introduced by this mission. |
| **Impact** | `Coverage Assurance`'s per-host reconciliation (`app/services/coverage_assurance/reconcile.py::_source_by_publisher_host`) silently picks one of the two when building its host index; the other's own lifecycle/eligibility state is invisible to Coverage Assurance's rollup, though `CollectionRunner` itself still runs both independently. Not observed to cause any incorrect trust behavior -- purely a Coverage Assurance modeling blind spot. |
| **Workaround** | None needed today; `CollectionRunner` is unaffected (it dispatches per Source id, not per host). |
| **Recommended resolution** | Confirm intent (two genuinely distinct discovery paths for the same publisher, e.g. a genetics-specific feed vs. a general one) and either merge into one Source with multiple `feed_urls`, or document the intentional split. Out of this mission's bounded scope (onboarding new Sources, not auditing all 200+ existing ones). |
| **Status** | active |
| **Owner lane** | data |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_source_coverage_gap_closure_v1.py::test_new_sources_do_not_duplicate_any_existing_publisher_host` |

### TD-104 — Collection-eligible items can still miss when the live feed/path window never saw them

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | collection / variety recall |
| **Date discovered** | 2026-09-01 |
| **Evidence** | Collector Recall + Entity Extraction Gap Closure V1. FreshPlaza/Fruitnet/HortiDaily RSS items (Loch Katrine, GPG raspberries show, MegaEarly, Everlast) and first-party pages outside the configured channel (Hutton `/scientific-services/`, GPG `/crop/raspberries/`) remain SOURCE_COLLECTED_ITEM_MISSED until historical reacquisition + review publishes them. Fall Creek `/commercial-fruit-growers/` was a path-filter miss (now included with a per-pattern window). Apex/FFP is a different URL from the Fruitnet GNews wrapper. |
| **Impact** | Tomorrow's similar item is collectable if it is still in the paginated feed, an included sitemap path, or the bounded historical planner; already-aged items need operator reacquisition, not a benchmark-URL hardcode. |
| **Workaround** | `plan_uncollected_eligible_urls` over committed `data/imports/*/benchmark.json` URLs. Do not treat wrapper captures as the publisher URL. |
| **Recommended resolution** | Operator-run bounded historical reacquisition of collection-eligible missed URLs; optional additional catalog/sitemap paths on existing Sources where a second channel is verified. |
| **Status** | active |
| **Owner lane** | collection / ops |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_collector_recall_entity_extraction_v1.py` |

### TD-105 — Google News RSS catch-net is not a regional census

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | discovery / freshness |
| **Date discovered** | 2026-09-01 |
| **Evidence** | Industry Pulse Discovery + News Recall V1 live run. Trusted Evidence newest `published_date` is 2026-08-06. The 32-query matrix queries Americas/Europe/Africa/APAC × four berries, but Google News RSS 7d query yield was global 109 vs regional 1/1/1/1, with APAC/Africa qualifying 0. 24h unique hits were 23, of which 22 were correctly non-qualifying consumer/device noise; 1 qualifying unknown-Source item (Pairwise seedless blackberry). `east-fruit.com` Ukraine blueberry variety strategy is SOURCE_KNOWN_NOT_COLLECTED. Retrieval Provider Bake-Off V1 (2026-09-01): Google News `when:` did not change the 18-slice result set; Perplexity Search live (18 calls, $0.09) added 104 URL-unique / 81 host-unique results with 0 URL-identity overlap and 5 shared hosts. Exa/Firecrawl/Bright Data credentials remain absent. Industry Pulse Qualification + Editorial Relevance V1 (2026-09-01): V0 qualifier precision on the frozen 34-row qualification benchmark was 0.720 (7 FPs: cannabis, jobs, livestock, unrelated produce). V1 layered qualifier is 1.000 on that frozen set with 0 recall losses among expected-qualify rows. Live precision still depends on Google News RSS mix (TD-039). |
| **Impact** | A human Google search can still surface a current berry-industry development faster than trusted Evidence. Known-Source collectors (Italian Berry, BlueberryBreeding) can be fresh; the catch-net beyond those hosts is still thin and geographically skewed on the free RSS provider. Qualification is no longer the primary precision bottleneck on the frozen bake-off false-positive classes; residual live FPs are metaphor/ambiguity, not cannabis/jobs/livestock. |
| **Workaround** | Operator `scripts/industry_pulse.py` / POST `/industry-pulse/run`. Optional `scripts/retrieval_bakeoff.py`. Do not auto-onboard pulse hosts. Do not use `captured_date` as publication. Do not silently replace production pulse with a paid provider. |
| **Recommended resolution** | Keep Google News RSS as the production default. Consume the shared `qualify_hit` / `QualificationIndex` for any later Perplexity catch-net activation. Live-test Exa/Firecrawl when keys exist. |
| **Status** | active |
| **Owner lane** | collection / discovery |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_industry_pulse_discovery_v1.py`; `tests/test_industry_pulse_qualification_v1.py` |

### TD-106 — Front Page story deduplication only clusters on shared source URL or explicit evidence_ids links

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | front page / editorial presentation |
| **Date discovered** | 2026-09-01 |
| **Evidence** | Intelligence Front Page V1, `app/services/front_page.py::_dedupe()`. Two independently-sourced Publications covering the same real-world development (different publisher, different URL, no Signal/Assessment yet linking them) will both appear as separate Top Stories cards rather than being merged into one story. |
| **Impact** | Cosmetic duplication risk on the front page for a story two Sources both covered before any Signal/Assessment/Evidence-level cross-link exists. Never a trust or correctness issue — each card still shows its own honest trust label and source. |
| **Workaround** | None needed; once a Signal or Assessment forms and cites both underlying Evidence records (or once one Publication is reviewed and the other is recognized as a duplicate at that point), the existing evidence_ids-link clustering already used here starts merging them. |
| **Recommended resolution** | If cross-source pre-review clustering becomes a real analyst complaint, add deterministic entity-overlap clustering (shared entity_ids set above a fixed threshold) as an additional, explicit, non-speculative signal — explicitly deferred out of V1 per the mission's own instruction that "no speculative semantic clustering [is] required in V1." |
| **Status** | active |
| **Owner lane** | product/editorial |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_intelligence_front_page_v1.py::test_dedup_folds_evidence_into_citing_assessment` |

### TD-107 — The Packer has no active article/news collector, only its podcast

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | collection / source coverage |
| **Date discovered** | 2026-09-01 |
| **Evidence** | Continuous Newsroom Intake V1 production-acceptance audit, explicitly requested. `source-20260806173428-47f6-the-packer-72` ("The Packer", `data/configuration/sources.json`) carries `discovery: None` -- a reference-only entry with no `discovery.adapter`, so it is not `is_collection_eligible()` and is never scheduled. The only actively collected The Packer Source is `source-the-packer-podcast` (podcast_rss), which covers their podcast episodes, not their main news/article output. Fruitnet (`source-fruitnet-produce-plus`) and FreshPlaza (`source-freshplaza-global` / see TD-108) both have real, live-verified `article_rss` feeds and are actively collected. |
| **Impact** | The Packer is a major specialist fresh-produce trade outlet with no article-level discovery today -- its news coverage can only reach this corpus via Industry Pulse's Google News catch-net (as an unknown/novel-domain hit) or manual ad hoc capture, never a standing feed. |
| **Workaround** | None needed for correctness; Industry Pulse's catch-net can still surface individual The Packer articles as novel-domain discovery hits, which the intake bridge (`app/services/industry_pulse/intake.py`) can turn into Publication drafts even without a registered Source of thepacker.com's article content specifically. |
| **Recommended resolution** | Verify whether thepacker.com publishes a real, live article RSS/Atom feed (their homepage returns HTTP 403 to non-browser fetches per `source-the-packer-podcast`'s own discovery notes, the same obstacle that made podcast discovery require the iTunes Lookup API workaround) and onboard it as a proper `article_rss` Source if one exists, following the exact live-verification discipline Source Coverage Gap Closure V1 and the Fruitnet/FreshPlaza-V3 mission already established. Out of this mission's bounded scope (building the intake bridge, not auditing/expanding individual Sources). |
| **Status** | active |
| **Owner lane** | data / collection |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | none -- a coverage-gap finding, not a code defect |

### TD-108 — RESOLVED: FreshPlaza is registered as two separate Source records pointing at the same feed

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | source inventory / data quality |
| **Date discovered** | 2026-09-01 |
| **Evidence** | Continuous Newsroom Intake V1 production-acceptance audit. `source-20260806173428-a004-fresh-plaza-74` ("Fresh Plaza") and `source-freshplaza-global` ("FreshPlaza global fresh produce news") both configure `discovery.adapter: "article_rss"` against the identical feed URL `https://www.freshplaza.com/rss.xml`. Same pattern as the pre-existing TD-104 hortifrut.com duplicate. |
| **Impact** | Both Sources are independently polled by `CollectionRunner`, doubling request volume against the same feed and splitting any per-Source duplicate-suppression memory across two identities for what is really one publisher relationship -- not a trust or correctness issue (both are legitimately the real publisher), just wasted collection effort and split provenance bookkeeping. |
| **Workaround** | None needed; `article_dedup.find_duplicate_article`'s canonical-URL/title matching still correctly collapses any article both Sources happen to discover into one Evidence/Publication record downstream. |
| **Recommended resolution** | Retire the older duplicate `source-20260806173428-a004-fresh-plaza-74` via `lifecycle.state=RETIRED` with `replacement_source_id=source-freshplaza-global`. Keep the later, daily, specialist-feed-linked Source as the sole collection-eligible identity for `https://www.freshplaza.com/rss.xml`. |
| **Status** | resolved |
| **Owner lane** | data |
| **PR/SHA when resolved** | `fix/td-108-109-learner-ipm-v1` (not yet merged) |
| **Regression-test reference** | `tests/test_td_108_109_hygiene.py` |

### TD-109 — RESOLVED: Hortifrut's entity `aliases` list includes a Chilean tax-ID string, not a name variant

| Field | Value |
|---|---|
| **Severity** | Low |
| **Area** | entity data quality |
| **Date discovered** | 2026-09-01 |
| **Evidence** | Competitor Pulse V1 production-acceptance run against `company-hortifrut`. `data/entities/companies/company-hortifrut.json`'s `aliases` array includes `"RUT 96.896.990-0"` (a Chilean company registration number) alongside real name variants ("Hortifrut", "Hortifrut S.A."). Competitor Pulse's `company_query_terms()` uses `aliases` verbatim (deliberately, per its "never invent a term" discipline), so this string is included in the live search query text and the qualification name-regex, harmlessly (no article text will ever literally contain that RUT string) but incorrectly categorized as a name alias. |
| **Impact** | None observed -- it never matched a real article in acceptance testing, so it is pure noise in the query string, not a false positive source. Flagged because a RUT/registration-number field being stored under `aliases` rather than a dedicated identifier field is a modeling gap other consumers of `aliases` (e.g. future Company search) could trip on. |
| **Workaround** | None needed. |
| **Recommended resolution** | Move Chile RUT-style identifiers to `attributes.registration_ids` (jurisdiction/kind/value), out of `aliases`, so `company_query_terms()` and other alias consumers never treat a tax ID as a name variant. |
| **Status** | resolved |
| **Owner lane** | data |
| **PR/SHA when resolved** | `fix/td-108-109-learner-ipm-v1` (not yet merged) |
| **Regression-test reference** | `tests/test_td_108_109_hygiene.py` |

### TD-110 — RESOLVED: structured registry filings (PVR/patent) were silently bucketed into `older_backlog` by `/pending`'s calendar_age test

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | review workflow / triage correctness |
| **Date discovered** | 2026-09-02 |
| **Evidence** | Trusted Freshness Recovery + Review Triage V1's production backlog audit. All 48 structured registry-filing drafts (28 CPVO PVR + 20 patent, `intake_type in {pvr_filing, patent_filing}`, `source_tier: tier_1_primary`, `priority.monitoring.level: high`) were confirmed absent from every `review_now`/`review_soon`/`adjacent`/`likely_ignore` preview and accounted for entirely inside `older_backlog`'s 1,476 items -- `assign_pending_triage()`'s `calendar_age <= 45` recency test judged them by their filing/grant date (frequently years old), which reflects the underlying legal event, not how current the review decision is. |
| **Impact** | 48 authoritative, near-mechanical, high-confidence records were operationally invisible to an analyst working `/pending` top-down, indistinguishable from 1,400+ genuinely stale news articles. |
| **Fix** | `app/services/morning_brief.py::assign_pending_triage()` now routes any `intake_type in STRUCTURED_REGISTRY_INTAKE_TYPES` into a new, dedicated `structured_registry` triage bucket before the calendar_age-based news logic runs -- bypassing that test entirely rather than trying to force a registry-appropriate recency threshold onto a signal built for news. New bucket rendered on `/pending` with its own explanatory copy. |
| **Status** | resolved |
| **Owner lane** | product |
| **PR/SHA when resolved** | see `docs/v2/TRUSTED-FRESHNESS-RECOVERY-AND-REVIEW-TRIAGE-V1.md` |
| **Regression-test reference** | `tests/test_pending_triage.py::test_structured_registry_filings_bypass_calendar_age_into_own_bucket` |

### TD-111 — RESOLVED: `/pending`'s per-item action buttons lacked the `data-*` attributes the app's existing keyboard shortcuts require

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | review workflow / UX |
| **Date discovered** | 2026-09-02 |
| **Evidence** | `app/static/v2.js`'s existing global keydown handler binds `a`/`s`/`r` to `submitAction("promote"/"save"/"reject")`, which looks up `[data-promote]`/`[data-save]`/`[data-reject]` inside the current `[data-intel-card]`. `app/templates/_pending_decision_actions.html` (the action bar used by `/pending`'s Review now / Review soon rows) rendered plain `<button>` elements with none of these attributes -- the app-wide keyboard shortcuts silently did nothing on the one page whose entire purpose is fast triage. |
| **Impact** | An analyst using j/k to scan the queue could not actually act on an item without reaching for the mouse -- directly undercuts a 15-30-minute daily triage target. |
| **Fix** | Added `data-promote`/`data-save`/`data-reject` to the existing buttons, plus new `data-duplicate` (reject with the existing `rejection_category=duplicate`, previously only reachable via the advanced form) and `data-defer` (relabels the existing "Dismiss" action, semantics unchanged: keeps the file, hides from today's triage). Bound `d` and `x` alongside the existing `a`/`s`/`r` in `v2.js`. |
| **Status** | resolved |
| **Owner lane** | product |
| **PR/SHA when resolved** | see `docs/v2/TRUSTED-FRESHNESS-RECOVERY-AND-REVIEW-TRIAGE-V1.md` |
| **Regression-test reference** | manual verification (browser DOM inspection); no dedicated JS test harness exists in this repo for keyboard interaction |

Do not dump older Phase 2B attachment/UoW fixes here; they are already shipped.

### TD-113 — Company news coverage and source-body fidelity fail a current-company acceptance test

| Field | Value |
|---|---|
| **Severity** | High |
| **Area** | Company coverage / acquisition / stakeholder reporting |
| **Date discovered** | 2026-09-11 |
| **Evidence** | Local published snapshot: 20 Cal Giant mentions, nine access-screen captures, zero published items in June 14–September 11. Official newsroom lists current events absent here. Direct feed/article requests returned HTTP 403. Production counts reported by the user differ and were not reconciled to this local snapshot. |
| **Implemented mitigation** | Canonical Cal Giant identity and alias recall; strict publication-date company window; read-time access-screen masking in news, readers and timelines; uncapped report inventory separating pending and undated records; honest working-report PDF marker; source reference links repaired without falsely enabling discovery. |
| **Remaining work** | Establish reliable supported forward discovery/acquisition using existing adapters; stage usable recent sources privately; verify review-to-company/report propagation against actual production runtime before claiming freshness recovery. No automatic source-fidelity, publication, or atomic approval. |
| **Status** | active — identity/presentation mitigated locally, acquisition unresolved |
| **Owner lane** | acquisition / product |
| **Regression-test reference** | `tests/test_company_news_coverage.py`, `tests/test_astra_news_reader.py`, `tests/test_entity_intelligence_timeline.py`; reproducible audit `scripts/audit_company_coverage.py`; checkpoint `artifacts/astra-repair/REPAIR-CHECKPOINT.md` |

### TD-114 — Discovery success does not persist downstream article-acquisition failure

| Field | Value |
|---|---|
| **Severity** | High |
| **Area** | Collection operations / source fidelity |
| **Date discovered** | 2026-09-12 |
| **Evidence** | The local Source execution audit shows Blue Book Services as successfully run because feed discovery completed, while the bounded ingestion run found all five selected article-body acquisitions blocked. Items that fail acquisition and produce no draft do not leave a durable per-Source outcome that Source Health can aggregate. |
| **Impact** | Operators can see that discovery ran but cannot tell whether it produced readable evidence. A healthy-looking Source can therefore add no usable intelligence, the exact gap exposed by the Cal Giant stakeholder test. |
| **Implemented mitigation** | Article-body attempts now write immutable, redacted operational outcome records even when no draft is created. Source Health separately presents discovery execution, acquisition attempts, readable bodies, blocked/unusable outcomes, and retryable outcomes. The recurring runner includes the same counters. A five-source canary produced four readable outcomes and one honest Blue Book `bot_wall` outcome without publishing anything. Reproducible audits: `scripts/audit_source_execution.py` and `scripts/audit_competitor_source_coverage.py`. |
| **Recommended resolution** | Carry the outcome contract into production-runtime scheduling and alerting after review. Add a compliant, explicitly linked California Giant discovery route; the official site remains HTTP 403 to the approved Python client and was not bypassed. |
| **Status** | mitigated locally — persistence and operator visibility complete; production scheduling and Cal Giant coverage remain open |
| **Owner lane** | acquisition / collection operations |
| **Regression-test reference** | `tests/test_article_acquisition_outcomes.py`, `tests/test_article_refresh.py`, `tests/test_collection_runner.py`, `tests/test_monitor_workspace.py`; canary `artifacts/astra-repair/acquisition-canary-results.json` |

### TD-112 — Research Desk live recall remains provider- and index-dependent

| Field | Value |
|---|---|
| **Severity** | Medium |
| **Area** | Research Desk / live discovery |
| **Date discovered** | 2026-09-01 |
| **Evidence** | Ask Berry OS V1's required manual-web challenge found two current specialist results that its configured Google News + Perplexity pass did not return: the 2026-08-10 Plablue 15122 variety-rights listing for Planasa and the 2026-08-27 Camposol Chao packing-capacity expansion. The providers did return other relevant current genetics and Peru-expansion results, and the canonical packet added company, variety, relationship, and rights context, but these two material developments were absent. Hortifrut also produced some same-name retail/company-directory noise before qualification. |
| **Impact** | A current answer can be materially useful without being exhaustive. Users must continue to see explicit coverage gaps and source lists; absence from a Research Desk answer must not be read as proof that no development exists. |
| **Workaround** | The UI labels live material `LIVE / UNREVIEWED`, exposes providers and gaps, and combines it with the deeper canonical graph. Analysts can use the source trace and ordinary manual research for decisions requiring exhaustive current recall. |
| **Recommended resolution** | Build a frozen Research Desk recall/precision challenge set from these acceptance misses, then improve bounded query variants and specialist-source routing through the existing provider abstraction. Do not add provider-specific branches to Research Desk or weaken entity/geography qualification to inflate recall. |
| **Status** | active |
| **Owner lane** | discovery / product |
| **PR/SHA when resolved** | — |
| **Regression-test reference** | `tests/test_research_desk.py::test_live_research_is_provider_neutral_and_keeps_live_separate`; manual challenge in `docs/v2/ASK-BERRY-OS-V1.md` |

### TD-113 — Global Explorer coverage and overlays depend on canonical geography tags

| Field | Value |
|---|---|
| Severity | Medium |
| Area | Global Explorer / geographic coverage |
| Date discovered | 2026-09-29 |
| Evidence | Explorer uses stored country ISO metadata and explicit Evidence geography/berry tags. Some boundaries use empty ISO selectors because they lack canonical entities; unsupported production/growing-region/seasonality overlays remain unavailable. |
| Impact | Map coverage and record counts are not production scale or exhaustive recall; untagged relevant Evidence can be absent from a scoped query. |
| Workaround | Explicit unavailable previews, evidence/source links, global scope, and visible coverage caveats. Never infer country from company HQ or a title. |
| Recommended resolution | Extend canonical public-data geography/tagging coverage and add provenance-bearing GeographicLayer providers through the shared IntelligenceQuery. |
| Status | limitation |
| Owner lane | data / product |
| Regression-test reference | tests/test_global_explorer.py; scripts/verify_global_explorer_browser.py |

**2026-09-30 design checkpoint, TD-113 follow-up:** The isolated design study demonstrates sourced annual statistics and editable variety/company region layers, using 45 existing operates_in relationships and browser-local corrections. Production GeographicLayer providers, shared persistence, reviewed growing-location associations, subnational coverage and statistic refresh remain unresolved. This does not close TD-113 or change domain schemas. See `IMMERSIVE-DESIGN-MISSION.md` for acceptance requirements.


### Design section audit follow-up — navigation and canonical statement links

September 30, 2026. `APP-SECTION-AUDIT.md` documents fragmentation across feed-first, V2 and stakeholder navigation; overlapping News/Monitor/Reports homes; informational-only Settings; and state mappings required before consolidation. No abandonment claim is inferred from sparse private data or the user's limited usage. These issues remain open production/product work, not fixed by the prototype.

Concrete navigation defect: `/facts/fact-agrovision-peru-scale` returned 404 in the isolated render audit, and no Fact-detail GET handler exists in the inspected application. `app/queries/timeline.py` and `app/services/commercial_positions.py` emit this URL family. The design preview's statement-source links were repaired to supporting publication pages; production consumers still require a canonical destination/compatibility decision and regression checks. Preserve Fact vs feed-statement identity and provenance. Owner: product/navigation. Evidence: `artifacts/design-sprint/section-render-audit.json`.

**November 1 repair candidate:** the fresh offline audit reproduced this same
404 with an existing canonical record. A read-only `/facts/{id}` destination
and public static counterpart now preserve literal statements, claim/fact and
history labels, all eligible references and distinct dates. Only selected
sources hydrate; draft/unvalidated/excluded metadata stays hidden. Seventy-two
focused regressions, desktop/412px Reader/publisher/return checks and a full
static scan of 820 existing statement links pass (186 existing statement pages;
1,983 pages total). Current-head CI and release review remain before closing
this production defect. No new trust action, canonical record or schema change;
this updates the existing open item, not resolved TD-001..004. See
[statement-link review](REVIEWED-STATEMENT-LINKS-REVIEW.md).



**2026-09-30 section-review follow-up:** The accepted Learn expansion requires a persistent research-job/lesson lifecycle, explicit Perplexity deep-research integration, source/media provenance, duplicate-topic handling and user-edit protection. Existing Search/Agent research seams do not establish this workflow. Personal Digest needs saved-versus-reading-state migration; configurable Landscape needs per-panel scope parity; Meeting Prep must retain notes and old links. These are open requirements, not defects declared fixed. See APP-SECTION-AUDIT.md and feature-requests/LEARNER-MODE.md.

**2026-09-30 Mission 1 follow-up:** Digest's saved/opened/reading/priority/subscription mapping is implemented and tested on a stacked feature branch. This closes that slice's previously unverified mapping, not the broader News consolidation or deployment. Older news cache retention and atomic private JSON replacement fix saved-page continuity; new personal writes, queue actions and primary News decision writes serialize in one local worker. Existing dossier research/feedback/brief metadata writers and multiple workers still require a shared transactional strategy before concurrent multi-user deployment; account-specific personal-state isolation is not added here. Company list controls outside Digest and prototype-local mark/list import remain migration work. No canonical coverage counts or source maturity changed.

**2026-09-30 Mission 2 checkpoint:** Manual competitor packets now require fresh capture, source-review filtering, validated JSON and immutable receipts. Bounded public RSS discovery, exhaustive recall/body capture and durable multi-worker jobs remain limitations. Receiving-system import/upsert/Landscape approval is a documented contract. Photo seeds remain private candidates with unresolved spelling/roles; canonical promotion and 32 unclear cells require human review. See [MISSION-02-COMPETITOR-NEWS-PACKETS.md](MISSION-02-COMPETITOR-NEWS-PACKETS.md).


**2026-10-01 Mission 3 checkpoint:** Core News and the shared Digest Reader now use the approved Glasshouse layout, pure GETs, publication-date sorting, multi-scope selection and explicit public-only refresh with a shared lease/health ledger. Trusted requires active canonical Fact support plus independent source review; feedback is personal only. Retained raw daily/packet news is reachable on the map, while snapshots remain trusted-only. Full date/company/list/tier map parity, sourced growing/operating region providers, favorites/tier migration outside the prototype, image coverage for RSS-only metadata and durable distributed collection jobs remain open. Prior News/edition/briefing URLs remain available. See [MISSION-03-NEWS-READER.md](MISSION-03-NEWS-READER.md).


**2026-10-01 Mission 4 checkpoint:** Map news filters now reuse the News selector; shared private Company/Variety region annotations have atomic history, revision checks, source/statement support and no trust promotion. Six canonical country ISO selector gaps were corrected. Market context starts with manually verified USDA figures for three berries and reads existing reviewed Trade observations without changing schemas. Remaining debt: favorites/prototype mark migration and cross-surface list controls; source-assisted region suggestion/reconciliation; broader FAOSTAT/national providers, annual Trade ingestion, refresh/revision jobs and reviewed snapshot integration; subnational boundaries; per-account/multi-worker transactions. The vendored boundary selector still has missing/nonstandard ISO metadata for France, Norway and Taiwan, with unavailable states rather than inferred links. See [MISSION-04-MAP-EXPLORER.md](MISSION-04-MAP-EXPLORER.md). No collector maturity or recall claim changes.


**2026-10-01 Mission 5 checkpoint:** Core Directory/profile, News, Map and Digest share favorites, explicit Tier 1/2/3/Untiered and existing list membership/subscriptions. Manual profile links, highlighted company contacts and logo editing have protected private storage; absent tiers no longer inherit seed monitoring classifications. Previous dossiers/catalogs remain reachable. Remaining debt: safe prototype migration, per-account/multi-worker state, sourced AI enrichment proposals protecting manual edits, logo recovery UI and migration of retained specialist screens. No trust/domain-schema changes. See [MISSION-05-COMPANIES.md](MISSION-05-COMPANIES.md).


**2026-10-01 Mission 6 checkpoint:** Varieties gains compact Directory/profile/identity review, actual-role company marks and the shared growing-region projection. Read-only Varieties exclude private candidates/pending publications/region overrides; directory paths avoid legacy full-pending navigation work. Open debt: human photo identity/role reconciliation; additional growing-source providers and subnational boundaries; company-mark scope across retained competition/retail lenses; Compare/Coverage styling; per-account isolation and article image/body coverage. Domain/backbone and trust schemas remain unchanged. See [MISSION-06-VARIETIES.md](MISSION-06-VARIETIES.md).

**Mission 7 in-progress follow-up:** Reporting-family navigation and named scope controls are implemented locally. Scoped GETs no longer initialize AI, repeated Meeting Prep selections survive, and edited reports remain visible. PDF review found flattened lists, leaked internal prefixes and loss of deliberately blank edits; fixes preserve stored references and analyst text while improving display hierarchy. Sources are numbered with original URLs rather than exposed record slugs. No provider or production deployment acceptance is claimed. Final report head a3f9a1e passed all four required gates (3,454 passed / 11 skipped), and shared-source Reader drill-through passed. Remaining work includes integrated presentation/print, live-provider readiness, account/multi-worker state, and integrated release review. See MISSION-07-REPORTS-BRIEFINGS.md and REDESIGN-REQUIREMENTS-CHECKLIST.md.


**Mission 8 saved-selection layer:** Configurable Landscape reuses existing cached per-berry aggregation and canonical role/geography relationships. Selector-only private views use atomic serialized writes, revision checks and history; damaged data and stale identities fail without overwrite. Existing cold aggregation latency, workspace-wide private-state account isolation and multi-worker concurrency remain release concerns. No new source/claim trust or coverage metric is inferred. Report reading/editing are separated in the UI; original export/storage semantics remain.


**Mission 9 Learn expansion:** Private educational research now has durable reservations, source aliases, revision/history preservation, explicit retrieval/cancellation/recovery and separate updated drafts. Process-local locks and a workspace-wide store still require per-account/multi-worker assessment. An accepted provider run interrupted before its ID is stored cannot be safely resubmitted; explicit recovery is available. Broader verified visual coverage and static Learn/legacy-media rights presentation remain. No resolved UI debt is reopened; no canonical trust objects are changed. See MISSION-09-VISUAL-LEARN.md.

**Mission 10 monitoring preservation:** Existing watch and notification files now reject malformed state instead of replacing it with empty data; local serialized atomic writes retain metadata and notification history. Typed berry/move navigation and monitoring-plan scoped returns are repaired. One shared private runtime still needs account isolation and inter-process transactions before concurrent deployment. Alert triggers may produce several notifications for one event; no identities or user decisions were merged. Consolidated homes do not complete deeper Radar/identity/source/research styling or real collection/retry acceptance; a browser timeout left some responsive checks unverified. No trust or collector-maturity changes. See MISSION-10-MONITOR-OPERATIONS.md.

**Mission 11 investigation/guide slice:** Removed implicit stale/empty Radar research, misleading in-progress freshness copy, hidden ungrouped cached developments and unsafe rendered source links while keeping the original cache unchanged. Coverage selectors now use names and reject unsupported/empty scope rather than silently broadening it; existing CSV bookmarks and report handoffs remain. Native Guide is visual and public/private-link aware. Remaining investigation groups, event-notification duplication, cross-family filter semantics, account/inter-process state, real-source availability and final canonical/release acceptance stay open. No domain schema or human approval gate changed.

**2026-10-02 Mission 12 statement review:** Statements now use statement-first Glasshouse cards and the shared article Reader. Wording/priority triage remains separate from individual canonical confirmation, which requires prior publication review. All exact passages, original text and history remain. Private/public and same-origin guards, invalid-state-before-write and no bulk confirmation are verified. The public Guide uses its existing Signals destination. Remaining judgment/research pages and integrated release remain open; see MISSION-12-STATEMENT-TRIAGE-READER.md.

**Mission 14 bounded reading fixes:** Read-only Signal/Recommendation detail no longer loads private analyst decisions. Assessment counterevidence now resolves its already-supported Fact and published Evidence identities in live/static output; Questions labels captured-only dates instead of presenting them as publication dates. Authored rationale/qualifications stay visible, review/scope inventories are minimized and public output retains source links without private actions. Remaining debt includes candidate/form/Research presentation, global static shell, account/inter-process state, source availability and integrated canonical/release acceptance. No domain schema or human trust gate changed.

**Mission 15 bounded Research fixes:** Removed implicit web/model work from saved Research reading; fresh requests require authoring/same-origin checks before private/provider access and report honest telemetry outcomes. Read-only answers omit private move/development caches. Fact-schema claims no longer display as facts; literal wording and canonical records are unchanged. Numbered citations, named relationship labels and closed comparison/preparation details reduce identifier noise without removing source references or qualifications. Real provider recall/chronology/body acceptance, candidate/forms/static consistency, account/inter-process persistence and combined release reconciliation remain open. No new trust object, provider integration or domain schema.

**Mission 16 bounded review fixes:** Candidate queue/detail refuse read-only access before private reads; decisions reject cross-origin/cross-site before access or persistence. Archived decisions/IDs and all individual action semantics remain unchanged. Safe source links, shared Reader, visible rationale/limitations and compact empty groups improve existing review without auto-publishing Signals. Forms/global static/deeper specialist presentation, actual source/quality availability, account/inter-process state and combined canonical/release acceptance remain open.

**Mission 17 named authoring:** Existing comma-separated reference fields now have metadata-only named search, bounded visible options, explicit multi-selection and an unchanged direct-ID fallback. Unknown selections and literal edit text remain; classification is preserved. Save/update guards reject cross-site before canonical access/write. There is no new trust store/schema/provider or automatic save. Larger-corpus catalog loading/duplicate labels, private account/inter-process state, deeper static/specialist consistency, actual provider/source readiness and combined canonical/release remain open.

**Mission 18 company acceptance:** Tier assignment controls offer the four approved choices while retaining only each organization's existing legacy value. Legacy filters and personal-state/history contracts remain. Manual logo URL/reset is browser verified; multipart uploads are route-tested through new Directory/Profile and leave canonical file bytes unchanged. Browser file upload remains unverified after a stalled picker. Recovery UI/logo history, protected source-assisted profile/contact enrichment, account/multi-worker persistence and final production acceptance remain open; no coverage or trust maturity change.

**Mission 19 teaching presentation:** Original, source-linked interactive schematics cover representative lessons in all five Learn pillars; public Learn shares the live Glasshouse templates and suppresses unverified image embedding/private actions. Canonical lesson records remain unchanged. Wider media/content and plain-language curriculum work, static navigation, account/multi-worker persistence and release integration remain open. This does not change intelligence coverage or trust maturity.

**Mission 20 public/search follow-up:** Shared public Glasshouse navigation targets generated files and explains private-workspace features. Search/Help/public intelligence share the approved shell. Search's false confirmation label is corrected to the stored Signal status; reviewed candidate cards keep their separate boundary. No decision, record eligibility or coverage maturity changes. Older static base/stakeholder navigation, canonical/public eligibility audit, cross-family and final release acceptance remain open.


**Mission 21 public-library parity:** Generated legacy template families now share the public-only Glasshouse shell without changing live inheritance or record eligibility. Source summaries lead; literal context and metadata remain in closed disclosures. Public snapshot freshness wording and missing grid display are corrected. Canonical/public status eligibility and inherited trusted captions, deeper specialist content, source/body/media quality, market/region/enrichment/account persistence and canonical release integration remain open. No canonical guide, schema or human gate changed. See MISSION-21-PUBLIC-LIBRARY-SHELL.md.


**Mission 22 release-parity correction:** Pending metadata reuse now includes a bounded streaming content digest and version 6 invalidation, retaining source bodies outside the projection and preserving all decisions/source files. Same-size edits with preserved timestamps no longer reuse a stale row. Synthetic cache timings are local evidence only. Multi-process writes and broader open-PR/source/production/release acceptance remain unresolved. Canonical guide and trust gates unchanged. See MISSION-22-RELEASE-PARITY-AUDIT.md.
**Mission 23 region/profile follow-up:** Linked stored articles and active statements now prepare unsaved Growing/Operating region entries with literal summaries, actual source/date and the shared Reader. Geography/activity/effective date remain explicit human inputs; no co-mention is promoted into a footprint. Company link/contact history recovery preserves unrelated edits, collected fallback, intentional blanks and immutable prior snapshots. Broader AI profile/contact proposals, logo history, new source/metric providers, subnational boundaries, per-account and distributed-worker persistence, source body/image quality and combined release acceptance remain open. No domain-schema or trust maturity change. See MISSION-23-SOURCE-ASSISTED-REGIONS-AND-RECOVERY.md.

**Mission 24 executive clarity:** Blanket trusted/recent claims are removed from the mixed Executive View and derived actor-activity caption. Actual proposed/legacy Signal states and schema-compatible Assessment AI/reviewed labels remain visible; dates identify their actual field basis. Mobile Assessment columns scroll within the page, and patterns read as separate status/title/support items. Canonical corpus eligibility, broader source/market/profile/production requirements and combined release remain open. This does not change records, publication, qualification, identity or statement decisions. See MISSION-24-EXECUTIVE-REVIEW-STATE-CLARITY.md.


**Mission 25 reference capture:** Initial Map context now has eight official European strawberry production/area figures plus the six existing USDA figures. Original public response, units, sparse gaps and flags are preserved. Manual recapture is append-only and does not replace reviewed records or operator edits. Individual figures can be included in Snapshot/PDF with their provenance. This does not complete broad FAOSTAT/national/Trade collection, app-assisted refresh/reconciliation, location suggestions/subnational boundaries, account/worker persistence or canonical release integration. No existing Market Reality/Trade/Variety schema or trust maturity changes.


**Mission 26 company research:** Protected private website/LinkedIn/social/contact proposals now use explicit bounded background public-identity research, native citations, durable reservations, uncertain-submission recovery, stale-revision checks and atomic profile replay/history. A live public-identity result remained unreviewed and unapplied. Technical provider markers are absent from the reading projection while original output stays available. Remaining: account/inter-process production persistence, source verification and ambiguity decisions, automatic logo acquisition/rights and browser upload/history, source-assisted locations, article bodies/media, older-PR parity and canonical release integration. No trust or domain-schema changes. See MISSION-26-COMPANY-DETAIL-SUGGESTIONS.md.

**Report design follow-up:** Generated technical reference display, finding/takeaway hierarchy, stable cross-export source numbering and publication/capture labels are corrected without rewriting saved prose or review state. The saved sample's analyst-edited source list remains alongside the generated appendix; silently deleting authored content is not an acceptable deduplication. Wider report scope/source eligibility, editorial acceptance and combined canonical release remain open. Location research remains separate in-progress work. No new schema or trust shortcut. See REPORT-READING-DESIGN-FOLLOWUP.md.


**Mission 27 location workflow:** Exact-source, native-cited private proposals, country/subregion comparison, human correction and protected annotation history/replay are delivered. Uncertain submission/recovery, invalid store preservation and long date/source qualifications are covered. This closes the location-proposal implementation gap without claiming verified footprints. Distributed/account worker persistence, subnational boundary/snapshot composition, source/body/media coverage and combined release remain. No trust or domain-schema change. See MISSION-27-SOURCE-LOCATION-SUGGESTIONS.md.


**Mission 28 snapshot composition:** Explicit selected location annotations now export with activity/status, effective versus source dates, full saved qualifications and original URLs; confidential unreviewed labels and public/private isolation are retained. Map script scope loss and long-note phone column expansion are corrected. Remaining snapshot debt: trusted news sections still use country/berry rather than News date/company/list scope (disclosed), and Trade composition remains absent. Broader source/market/account/worker and combined release acceptance stay open. See MISSION-28-SELECTED-LOCATION-SNAPSHOTS.md.


**Mission 29 snapshot parity:** Trusted news sections now reuse the shared News selector with all company/list/mark/search/date filters and true timestamp ordering; read-only routes do not hydrate private tracking state. Annual statistics and selected locations retain independent dates. Native control activation no longer triggers feed shortcuts. This closes the disclosed news-scope mismatch from Mission 28; Trade composition, wider public-source/refresh and real body/media availability, account/worker persistence and combined release remain open. See MISSION-29-SNAPSHOT-NEWS-SCOPE.md.


**Mission 30 source quality:** Newly captured exact-source preview images now reach News/Digest/Map through private bounded metadata, without body hydration on cards, canonical mutation or public leakage. Explicit failed capture retries and neutral transport wording are corrected. One real article proves the reading path; wider availability and extraction accuracy remain source-dependent. Older capture metadata migration, direct HTTP redirect/response bound hardening, phone filter density and combined release acceptance remain open. See MISSION-30-READER-PREVIEW-CONTINUITY.md.


**Mission 31 Reader bounds/density:** Explicit public capture now preflights every redirect before its request, streams only bounded article/preview content, limits redirect count and checks the existing deadline. Restricted/error HTML and PDF responses stay unavailable; numeric/private/malformed destinations fail safely. This does not add DNS/peer pinning or universal publisher extraction. Phone filters collapse without losing any scope; explicit timezone survives Apply. 180 focused tests passed; browser density/keyboard containment checked. Market refresh, older preview migration and combined release remain. See MISSION-31-COMPACT-NEWS-AND-CAPTURE-BOUNDS.md.


**Mission 32 official-reference workflow:** The manual-only Eurostat reference refresh now has an explicit native capture/compare/select/save path. Original captures, older overlay values and saved history are retained; stale/older review, failed acquisition and corrupt state cannot replace current references silently. Source trust/canonical records and public output remain separate. Four-country strawberry coverage is explicit; wider population and distributed runtime remain open. See MISSION-32-OFFICIAL-STATISTICS-REFRESH-REVIEW.md.


**Mission 33 runtime paths:** Repository-only reference reads would fail in the deployed seed/persistent-data layout. Map/snapshot and review now share the configured runtime reference loader, with no seed/runtime writes, no missing-data fabrication and no overwrite on malformed data. Existing startup sync is unchanged. 107 focused checks passed; actual container/combined release acceptance remains. Legacy specialist chrome and route parity remain. See MISSION-33-RUNTIME-REFERENCE-PARITY.md.

**Mission 33 final CI:** PR #307 head `bb7389a70513e2cadb02582fe57c355e0c5e9e43` passed Change scope, Repository integrity, Static public safety and Python tests in run 37240230927: 3,831 passed / 11 skipped / two warnings / 344.05 seconds. This closes the runtime-reference correction slice; actual combined container/release acceptance remains.

**Mission 34 source authenticity:** Both verified recovered-source screens now use Glasshouse / Operations with clearer comparison hierarchy, readable expanded source text and collapsed diagnostics. Individual confirmation/reviewer gates, private events, filters and review-session returns are preserved; broken review-and-next, overwritten berry context and phone checkbox overflow are corrected. Capture and review dates stay separate. Global search retains its functionality with readable instructions/counts. 127 focused tests passed, then 25 final source/date tests; record validation passed. Actual isolated browser proof includes checkbox refusal, explicit one-source acceptance/advance, retained All history, 390-pixel containment, native keyboard disclosures and search. See MISSION-34-SOURCE-AUTHENTICITY-WORKSPACE.md. Other retained specialists, broader market population, old-PR parity and combined release/rollback remain; nothing merged/deployed.

**Mission 34 final CI:** PR #308 head `e948e75ee9f8addb9e9f8d0e887f0f1ae90c8989` passed Change scope, Repository integrity, Static public safety and Python tests in run 37243251516: 3,836 passed / 11 skipped / two warnings / 353.24 seconds.

**Mission 35 retained workflow shell:** Shared Glasshouse replaces the remaining base/sidebar generations while preserving context, search, Reader, session controls, Pagefind and native forms. Specialist links are grouped without deleting compatibility routes; directory/queue counts remain accessible. Comparisons, claim wording and publication history have clearer hierarchy; stale Reader settings and unbuilt-Learn copy are corrected. 193 focused tests passed (one warning, 58.91s); record validation passed. Actual native review covered comparison selection, shared Reader/search, isolated intake and publication-history fixtures, contained 390-pixel screens and menu/table overflow. See MISSION-35-RETAINED-WORKSPACE-SHELL.md. Wider market population, old-PR parity and combined guide/release/backup/rollback remain. Nothing merged/deployed.

**Mission 36 market research:** Explicit national country/berry proposals, native-cited original sources and protected figure review now address the wider-population workflow gap. Source units, estimate labels and period qualifications remain visible; absent or unusable figures stay unknown. A completed public probe remains unreviewed. Single-worker/shared-user persistence limitations, genuine source/identity review, sparse geographic coverage and combined release/backup/rollback acceptance remain. No domain schema, qualification or trust maturity change. See MISSION-36-MARKET-REFERENCE-RESEARCH.md.

**Mission 37 source-scope parity:** Shared company/list/mark News filters and subscribed Digest lists now retain canonical conservative recall for older reviewed company mentions without rewriting IDs or inferring provisional identities. Mentions are labeled separately from reviewed links; saved live/automatic-unvalidated sources no longer appear reviewed in Digest. Ten historical PR inventories were assessed, including the full 868-path #253 response; no historical PR was merged/closed. Primary requirements were reconciled. Final combined native Map/guide, authenticated persistence/backup/rollback and release acceptance remain; the native upload chooser is still unverified. See MISSION-37-CONSOLIDATION-RELEASE-AUDIT.md.

**Mission 38 release rehearsal:** Exact committed Linux package, authenticated twelve-route Docker smoke, persistent company marks/list/edit, verified 2,798-file empty restore and isolated previous-image rollback passed. Live container identity/start/image/mounts stayed unchanged. Windows Git archive EOL conversion is explicitly disabled and committed blob/executable modes are verified by the release packager. Native guide desktop/390px and chooser/upload/save/reset now passed; the earlier chooser limitation is resolved for this preview. Combined Map/snapshot, fresh packet/receipt, final requirements and final-head CI remain. No production backup, merge or deployment is claimed. See MISSION-38-RELEASE-REHEARSAL.md.

**Final release acceptance (October 5):** M38 native Map/snapshot phone/PDF and real public-RSS packet All/Reviewed generation/download/receipt/restart checks are complete; the failed restricted-network capture remains failed. All 28 accepted requirements are reconciled in RELEASE-REVIEW.md. Packet columns reserve source/review reading space with contained phone scroll. Final exact-head CI and human release review remain gates; actual production backup must precede approved deployment. No new trust, account-isolation, distributed-worker or subnational-polygon claim.


### TD-115 — Landscape genetics-location and historical provenance coverage

| Field | Value |
|---|---|
| Status | limitation |
| Owner | data / product |
| Severity | Medium |
| Evidence | Landscape Explorer blueberry audit on canonical `7962ac04dd05855985f51596f3f8070f19990a75`: Chile/China/Peru selected scope has 82 durable relationships, 10 company-location edges and zero direct Variety/BreedingProgram → Geography edges. Four variety identities remain provisional. Legacy `operates_in` includes explicit intent, test-station, office and rights-enforcement meanings; no source co-mention establishes a growing footprint. Only 16 selected relationships have effective dates; source capture is not a relationship creation ledger. Verbatim excerpts and extraction versions are frequently absent. |
| Mitigation | Read-only adapter preserves predicates, identities, disputes and source gates; labels company context separately, makes caveats and unknown dates explicit, identifies missing locators, and does not promote private annotations. No fabricated cross-country genetics path or historical ending. Generic supported geography paths are covered by test-only fixtures. |
| Still required | Human-reviewed, explicit genetics geography associations and richer dated provenance via existing acquisition/review workflows; each remaining berry needs its own sufficiency audit after the blueberry gate. No schema rewrite authorized by this debt entry. |
| Proof | `tests/test_landscape_explorer.py`; `docs/v2/LANDSCAPE-EXPLORER-MISSION.md`; review packet. |
# TD-117 — Social live access, published removal and multilingual validation

Bake-off addendum2026-10-07:93unique actual news titles and two saved Bluesky stream connections without blueberry matches are isolated tests, not consumer-monitor proof. Vendor free-account/billing/build verification, independent reference/field review, comment images, China capabilities and redisplay permissions remain blocked. Apify launch/poll/dataset normalization and vendor history/deletion remain unfinished. See `SOCIAL-MONITORING-BAKEOFF.md`; these measurements do not close the debt below.

Status: open; severity: High; owner: acquisition/product. Blueberry pilot has no live records (Bluesky403, missing YouTube key). Private tombstones invalidate derived observations/media/pending drafts, but published summaries and dependent trusted records require audited retraction. Automatic provider deletion polling, OCR/vision, translation and independent language evaluation are absent. Collectors remain disabled. Five synthetic negation errors are reported, not hidden. Proof and ordered remediation: `SOCIAL-BLUEBERRY-REVIEW.md`, `tests/test_social_intelligence.py`, `tests/test_social_routes.py`, dated access matrix.


### TD-118 — NABC/USHBC registry aliases conflate organization identity

Status: open; owner: canonical entity authoring. `company-ushbc` currently includes “North American Blueberry Council” and “NABC” aliases. [NABC](https://nabc.blueberry.org/about/) and [USHBC](https://ushbc.blueberry.org/about-ushbc/mission-vision-strategic-plan/) primary pages inspected October8 distinguish their missions and governance. A real social caption exposed two incorrect identity proposals through those aliases. Social literal version5 holds only the conflicting USHBC alias matches for review (text and packaging), preserving original spans and direct USHBC links. This mitigation does not rewrite canonical records, invent a relationship or fix other domain matchers. Existing privately stored proposals need controlled reanalysis; reviewer decisions must be preserved. Next: reviewed registry reconciliation, impact audit across shared entity consumers, then remove any obsolete mitigation only after identity tests. See SOCIAL-ACCEPTANCE-AUDIT.md and test_social_alias_identity_holds.py.

### TD-116 — Variety catalog recall is not portfolio-complete

October 8 selected-article discovery repair: the app recovered 18 original
Hortifrut paragraphs with 24 named varieties, but the quick check initially
found only two. Quoted positive declarations and paragraph-local crop scope
now return all 24 with correct berries and no extras. Existing records remain
unchanged; this repairs automation rather than counting manual coverage again.
A negated-list false positive exposed by new tests is corrected. 103 affected
tests pass (73.88s, one existing warning); records validate. Native selected
preview shows 24 names / 23 candidates plus the existing Keepsake catalog link;
Raspberry filtering retains article context and returns five Pacific names.
No real review decision or candidate write. The unchanged summary diagnostic
still has 23/24 cases and 60/64 names; no global recall claim or fixture shortcut.
Default audit remains 255 sections / 972 occurrences / 707 proposed keys /
64 mixed-status catalog records, 23 registry enumeration gaps and 58 follow-ups.
Parent #355 has all four green checks (4,341 tests); this repair needs its own
exact-head checks. See VARIETY-ARTICLE-QUOTED-LISTS-REVIEW.md. CAT-01/CAT-02 /
TD-116, acquisition, independent recall, rights/photos, human catalog and release
remain open. No merge/deploy or other-berry Landscape rollout.

October 8 original company-source gaps: eleven bounded checks cover Singrow,
Biogea, The Berry Collective, Fruitist and Grupo HerEs. Ten readable partial
pages and one native DNS failure remain explicit gaps. Brands, input products,
trial producers and generic Sekoya context are excluded from cultivar identity;
original crop/date/company scope stays intact. No candidates or photos added.
Actual audit: 255 sections / 972 occurrences / 62 text matches / 910 review needs;
707 proposal keys / 64 mixed-status catalog records. 54/77 registry entries have
some names checked; 23 enumeration gaps remain, with 58 source follow-ups.
63 affected tests pass (68.23s, one existing warning); records validate; all
2,771 baseline JSON files and the expansion guide remain unchanged. Native
private coverage shows exclusions and incomplete source plans without writes.
Parent #354 is green (4,336 tests); draft #355 also passes all four checks
(4,341 tests / 11 skipped / two warnings, 441.39s).
See REGISTRY-ORIGINAL-SOURCE-GAPS-REVIEW.md. CAT-01/CAT-02/TD-116, acquisition,
independent recall, rights/photos, human catalog and combined release remain
open. No merge/deploy or other-berry Landscape rollout.

October 8 variety search correction: native review reproduced Merida failing to
find Mérida. Candidate navigation now ignores accents only during search,
retaining literal stored spellings, code punctuation, non-Latin letters, IDs,
user aliases/decisions and company/crop/source/status filters. 55 focused tests
pass (102.43s, one existing warning); the updated browser returns the correct
scoped entry with its original name and unresolved identity intact. No data,
schema or rights/reuse changes. Parent draft #353 passes all four required checks
(4,331 tests); search draft #354 also passes all four checks (4,336 tests). See
VARIETY-ACCENT-SEARCH-REVIEW.md. CAT-01/CAT-02/TD-116 and combined release remain
open. No merge/deploy or other-berry Landscape rollout.

October 8 Berries del Oeste originals: seven named strawberries now appear in
the company source table, with exact review links and 21 attributed photo
references. All seven original profiles, the family context and five brochures
(29 pages, including two distinct Áurea versions) were read and visually checked.
Marketing families are excluded from cultivar counts; original spellings and
claims stay provisional. No identity, alias, company role, traits, geography or
current-rights approval. Photos remain hidden, unknown reuse and private to the
session preview choice; no public image publication.
Real audit: 244 sections / 972 occurrences / 62 catalog text matches / 910 review
needs; 707 proposed keys (63 stored / 644 primary). Catalog remains 64 mixed-status.
54/77 registry entries partly checked; 23 named-enumeration gaps and 47 source
follow-ups remain. 68 affected tests pass (63.90s, one existing warning); original
2,771 JSON files and expansion guide preserved. Native company search, exact
Áurea handoff, both brochure URLs and photo reveal/refresh/hide verified. Phone
acceptance remains unverified. Parent #352 has all four green checks (4,327 tests);
this child requires its own exact-head full checks. See
BERRIESOESTE-ORIGINAL-VARIETIES-REVIEW.md. CAT-01/CAT-02/TD-116, independent recall,
rights depth and human catalog authoring remain open. No merge/deploy or
other-berry Landscape rollout.

October 8 Black Venture Farm original portfolio continuation: the complete
low-chill and pipeline panels add 21 literal names/codes across four crops.
The company table labels 11 pipeline selections separately from ten offerings,
supports code search and exact review handoff. Nine original named cutout photos
retain attribution, hidden default, unknown reuse and session-only preview.
A compact keyboard-accessible zoom control makes padded source images usable
without altering source assets, persisting permission or approving identity.
No company role, release date, trait, region or rights decision is inferred.
Real audit: 231 sections / 953 occurrences / 62 text matches / 891 review needs /
700 proposed keys (63 stored / 637 primary); catalog remains 64 mixed-status.
53/77 registry entries partly checked, 24 enumeration gaps, 47 source follow-ups.
85 focused tests pass (79.43s, one existing warning); records validate; all 2,771
original JSON files and expansion guide unchanged. Native table/code search,
actual Urani handoff, photo reveal/refresh/hide and zoom checked. Parent #351 has
all four green checks (4,323 tests); this child needs exact-head full checks.
See BLACKVENTURE-ORIGINAL-VARIETIES-REVIEW.md. CAT-01/CAT-02/TD-116 remain open:
source/code/rights depth, remaining photos, independent recall and human catalog
authoring. No completeness claim, merge/deploy or other-berry Landscape rollout.

October 8 EU Plants original YANA continuation: all ten pages of original
USPP34772P3 were read and visually checked, including its single cultivar claim
and seven drawing plates. The existing company Varieties table links one named
raspberry proposal to exact identity review and original patent/claim references.
Nine comparator/reference labels stay outside the company offering enumeration.
Figure 1 has literal attribution and a visually checked original photo, unknown
reuse, hidden default and private session-only Ignore permission / Hide photo.
Printed applicant/assignee, priority and publication dates are historical source
fields, not current legal status, approved company roles or trait/region records.
Real audit: 229 sections / 932 occurrences / 62 text matches / 870 review needs /
679 proposed keys (63 stored / 616 primary); catalog remains 64 mixed-status.
52/77 registry entries partly checked, 25 enumeration gaps, 47 source follow-ups.
81 focused tests pass (45.71s, one existing warning); records validate; all 2,771
original JSON files and expansion guide are unchanged. Native company handoff,
original references and photo reveal/refresh/hide verified. Parent #350 has all
four green checks (4,319 tests); this child needs its own exact-head full checks.
See EUPLANTS-YANA-ORIGINAL-PATENT-REVIEW.md. CAT-01/CAT-02/TD-116, current-rights
verification, embedded technical-sheet photos, independent recall and human
catalog authoring remain open. No merge/deploy or other-berry Landscape rollout.

October 8 IQ Berries source/photo continuation: the complete original homepage
and all seven cultivar detail pages provide fourteen occurrences for seven
blueberry offerings, with original source links and contextual code search.
Each has a visually checked named fruit photograph, source attribution, unknown
reuse, hidden default and session-only Ignore permission / Hide photo. No
permission, company role, rights, trait, region or commercial-name alias approved.
Seasonal diagrams stay available at the original source; generic hero/logos are
not variety photos. Original labels/code pairings remain verbatim; no dates are
guessed from image paths, selection wording or an incomplete trial-yield sentence.
Real audit: 228 sections / 931 occurrences / 62 text matches / 869 review needs /
678 proposed keys (63 stored / 615 primary); catalog remains 64 mixed-status.
51/77 registry entries partly checked, 26 enumeration gaps, 47 source follow-ups.
90 focused tests pass (43.40s, one existing warning); records validate; all 2,771
original JSON files and the expansion guide are unchanged. Native company table,
T11-319 search, exact MEGAEARLY handoff and photo loading/refresh/hide verified.
Parent #349 has all four green checks (4,315 tests). This draft requires its own
exact-head full checks. See IQBERRIES-ORIGINAL-VARIETIES-REVIEW.md. CAT-01/CAT-02/
TD-116, embedded PDF photos, current-rights depth, independent recall and human
catalog authoring remain open. No merge/deploy or other-berry Landscape rollout.

October 8 original rights-source continuation: three complete original PDFs
(12 pages, text and every page visually checked) add five name occurrences for
Enrosadira, ALEL045 and ALEL111. Existing Enrosadira identity/anchor is retained;
the two official code proposals stay separate from EasyStar/EasyRock until human
identity review. Dated printed register details are not verified current rights,
company roles or trait approvals. One attributed Enrosadira patent photo has
unknown reuse: hidden by default, session-only Ignore permission / Hide photo.
Native reveal, refresh, hide and both original register links pass desktop review.
Real audit: 220 sections / 917 occurrences / 62 text matches / 855 review needs /
671 proposed keys (63 stored / 608 primary); catalog remains 64 mixed-status.
50/77 registry entries partly checked, 27 enumeration gaps, 47 source follow-ups.
The only backend change fixes original national-register source classification
using the existing tier; it does not approve the source or current legal status.
86 focused tests pass (44.06s, one existing warning); records validate; all 2,771
original JSON files and the expansion guide are unchanged. Parent #348 has four
green checks (4,310 tests). This draft requires its own exact-head full checks.
See ORIGINAL-RIGHTS-SOURCE-LINKS-REVIEW.md. Embedded technical-sheet photos,
independent recall and human catalog authoring remain open under CAT-01/CAT-02/
TD-116. No merge/deploy or other-berry Landscape rollout.

October 8 G-Berries original-source recovery: the earlier failed homepage
capture is superseded by an original native-browser read, preserving its
historical version. Three explicit crop selectors, GIL page and six complete
original PDFs (18 pages, all visually checked) provide fifteen named occurrences
for eight offering labels. Company code search finds ALEL045/EasyStar and
ALEL111/EasyRock without approving denomination or aliases. Program/club labels,
nurseries and legacy comparison-table varieties are not extra company offerings.
PDF Tafí and website Tafì spellings remain source-specific; no human identity
approval. Original sheet links expose brochure details; patent wording is not
an official register finding. Named PDF photos remain source leads requiring
private embedded-document image support/reuse review, with no new assets.
Real audit: 217 sections / 912 occurrences / 62 text matches / 850 review needs /
669 proposed keys (63 stored / 606 primary); catalog remains 64 mixed-status.
50/77 registry entries partly checked; 27 need enumeration; 47 source follow-ups,
including G-Berries' unnamed blackberry program. All prior anchors and 1,992
original JSON files, user decisions/notes/registration and expansion guide remain
unchanged. 60 focused tests pass (34.07s; one existing warning); native code search
and exact EasyStar handoff pass. This draft needs its own pushed-head checks.
Parent draft #347 is green: 4,304 passed / 11 skipped / 2 warnings.
See GBERRIES-ORIGINAL-VARIETIES-REVIEW.md. CAT-01/CAT-02/TD-116 remain open;
no global completeness claim, merge, deployment or other-berry Landscape rollout.

October 8 Mattivi source/photo continuation: twelve original portfolio and
detail pages provide sixteen named occurrences for eight offering labels
across all four berries. Six displayed name/code pairs remain contextual and
searchable in the company table, without approving aliases or PBR claims.
Codes are not counted as extra cultivars; Duke is a maturity comparator.
Four named raspberry-card photos are credited to Mattivi with original links,
unknown reuse, hidden defaults and session-only preview. No permission saves.
Real audit: 207 sections / 897 occurrences / 62 text matches / 835 review needs /
663 candidate keys (63 stored / 600 primary proposals); catalog 64. Registry:
49/77 partly checked, 28 rows still need named-variety enumeration, 45 source
follow-ups. Photos: 45 references / 44 unknown reuse / zero new public approvals.
All prior IDs, stored registration, aliases, notes and human decisions survive.
Native table alphabet/code search/reset/berry filter and exact Nives handoff
pass; photo rendering, refresh and Hide verified. Phone acceptance unverified.
79 focused tests pass (53.25s; one existing warning); records validate; all
1,992 original JSON files and expansion guide unchanged. Parent draft #346
has all four green exact-head checks (4,298 tests). This draft requires its
own pushed-head checks. See MATTIVI-SOURCE-VARIETIES-REVIEW.md. CAT-01/CAT-02/
TD-116 remain open. No merge/deploy or other-berry Landscape rollout.

October 8 grower-source continuation: eleven complete-page checks add 53
literal name occurrences for FreshKampo, California Giant and Cuna de Platero.
Language spellings, ambiguous newsletter wording, historical dates and the
separate summer strawberry calendar stay explicit. A Cupla image from its
named page has source attribution but unknown reuse: hidden by default, with
session-only Ignore permission / Hide photo verified. No permission is saved.
Real audit: 195 sections / 881 occurrences / 62 text matches / 819 review needs /
655 candidate keys; catalog 64. Registry: 48/77 partly checked, 29 rows still
need named-variety enumeration, with 45 source follow-ups. Batch ordering
preserves every existing provisional ID, including Cleopatra. Human rejection,
registration and user edits win. Final focused tests: 75 passed / one existing
warning in 41.23 seconds. Native alphabet/search/reset, blueberry company
scope, exact Cupla handoff, photo rendering/refresh/hide pass desktop review.
Records validate; all 1,992 original JSON files and expansion guide unchanged.
Parent draft #345 has four green checks (4,291 tests); this draft needs its own
pushed-head checks. See GROWER-SOURCE-VARIETIES-REVIEW.md. CAT-01/CAT-02/TD-116
remain open. No merge/deploy or other-berry Landscape rollout.

October 8 Wish Farms / market-source continuation: fourteen bounded sections
add the four blackberry names in Wish Farms' 2019 grower announcement. Original
publication date and differing article dateline remain separate. Existing IDs,
registration and human decisions win; no inferred spelling aliases or roles.
Gem-Pack's complete original packaging sheet contains labels, not cultivar
denominations. Surexport, Perfection and Pairwise categories, brands and trait
labels remain coverage gaps. A company with zero captured names now gets an
upfront explanation that its varieties may still be missing.
Real audit: 184 sections / 828 occurrences / 58 text matches / 770 review needs /
636 candidate keys; catalog 64. Registry: 45/77 partly checked, 32 rows still
need named-variety enumeration, with 43 source follow-ups. No new gallery assets
or public photo approvals. Final focused tests: 77 passed / one existing warning
in 55.94 seconds. Native Wish search/alphabet/reset and candidate/source handoff,
and Surexport's six read pages / zero captured names, pass desktop review.
Records validate; all 1,992 original JSON files and expansion guide unchanged.
Parent draft #344 has four green checks (4,285 tests); this draft needs its own
pushed-head checks. See WISH-FARMS-MARKET-SOURCE-VARIETIES-REVIEW.md.
CAT-01/CAT-02/TD-116 remain open. No merge/deploy or other-berry rollout.

October 8 Family Tree Farms / Miyoshi source continuation: eight bounded
source sections add four historical Family Tree Farms blueberry labels and
Miyoshi's 19FAG-1 / Berry Pop SAKURA source pairing. Existing Star identity,
saved registration and human decisions win; Snow Chaser remains separate from
Snowchaser pending review. Product categories, comparator Benihope and cached
Japanese labels are excluded. Current inaccessible pages remain explicit gaps.
Real audit: 170 sections / 824 occurrences / 57 text matches / 767 review needs /
635 candidate keys; catalog 64. Registry: 44/77 partly checked, 33 initial checks
and 30 source follow-ups remain. No new photo assets or public image approvals.
Company search, alphabet/reset and candidate handoff pass native browser review.
Review badges use plain language and patent cautions appear only for patents.
All 94 final focused tests pass (57.32s); records and all 1,992 original JSON
files validate/preserve. The expansion guide is unchanged. Parent draft #343's
four exact-head gates are green (4,280 tests); this draft needs its own gates.
CAT-01/CAT-02/TD-116 remain open. No merge/deploy or other-berry rollout.
See FAMILYTREE-MIYOSHI-SOURCE-VARIETIES-REVIEW.md. Earlier counts are historical.


October 8 source-specific patent continuation: later original patent
references now show their own claim links and filing/grant metadata without
replacing existing candidate IDs or saved registration, aliases or decisions.
Lagorai Plus and Dafne original PDFs are fully read/visually checked; Ofelia SO
now has all nine pages checked. Two small named fruit thumbnails remain held
for unknown reuse, with session-only preview. Current company snapshots no
longer say their technical sheets are unread. Sun Belle's brand-only page and
Well-Pict's DNS failure remain explicit source gaps, not empty portfolios.
Real audit: 162 sections / 819 occurrences / 57 text matches / 762 review needs /
631 keys; catalog 64. Registry: 42/77 partly checked, 35 initial checks and 24
follow-ups open. Photos: 40 references / 39 reuse unknown / zero new public.
All 103 final focused tests pass; private browser review confirms hidden,
session preview, reload and Hide behavior. Phone acceptance remains unverified.
Parent #342 is green (4,274 tests); this draft needs its own pushed-head gates.
CAT-01/CAT-02/TD-116 remain open. No merge/deploy or other-berry rollout.
See VARIETY-SOURCE-PATENT-LINKS-REVIEW.md.


October 8 Sant’Orsola original-document continuation: eleven visually
checked technical sheets and the original Ofelia SO patent add twelve source
observations, claim/filing links and one held low-resolution fruit photo.
Ofelia and Ofelia SO stay separate; all eleven older candidate links survive.
Real audit: 158 sections / 817 occurrences / 57 text matches / 760 review needs /
631 candidate keys. Catalog stays 64. Registry: 42/77 partly checked, 35 initial
checks and 22 capture follow-ups open. Photos: 38 references / 37 reuse-unknown /
zero newly approved public. Twenty-one PDF photo objects remain document links,
not gallery assets. No aliases, rights status, traits, roles or growing regions
approved. Native session preview/hide passes; records and 1,992-file preservation
pass. See SANTORSOLA-DOCUMENT-REFERENCES-REVIEW.md. Parent #341 exact-head gates
are green (4,270 tests); this draft requires its own pushed-head checks.
No merge/deploy or other-berry Landscape rollout; CAT-01/CAT-02/TD-116 stay open.

Earlier checkpoints below are historical; current counts are those above.


October 8 Sant’Orsola continuation: the live breeding page adds eleven
name observations, including Delfi and ten raspberry labels, with exact linked
technical-sheet URLs. Two enumerated crop sections and one explicit document
follow-up bring the real audit to 146 sections / 805 occurrences / 57 text
matches / 748 review needs / 630 candidate keys. Catalog stays 64; 42/77
registry rows have some enumeration, 35 initial checks and 22 follow-ups remain.
Photos remain 37 references / 36 reuse-unconfirmed / zero newly approved public.
The technical sheets are linked but not yet read; no patent status, aliases,
roles, traits or growing region is approved. Native company search and scoped
coverage handoff are reviewed. All 37 focused checks, record validation and
1,992-original-JSON preservation pass. See SANTORSOLA-VARIETY-REVIEW.md.
Draft #340 is pushed and all four exact-head checks pass (4,267 tests); this
continuation requires its own exact-head checks. No merge, deployment or
other-berry Landscape rollout. CAT-01/CAT-02/TD-116 remain open.

Earlier checkpoints below are historical. Current source denominators and
delivery state are those above; a checked page is not a complete portfolio.


October 8 BerryWorld/Oishii/Queensland continuation: eleven sections add 57
source-name occurrences and one permission-held Koyo photo. Regional/brand and
historical labels remain separate; the Queensland abstract's seven-versus-six
count conflict is retained. Company coverage links now scope sources, counts
and registry rows and preserve the company through filter submissions. Native
desktop review and 88 unique focused tests pass; phone verification remains open.
Records and original 1,992 JSON preservation pass. Real audit: 143 sections /
794 occurrences / 57 text matches / 737 review needs / 619 keys, catalog 64;
41/77 partly checked, 36 initial checks and 21 follow-ups remain. Photos 37,
36 reuse-unconfirmed, zero newly approved public. See
BERRYWORLD-OISHII-QUEENSLAND-VARIETY-REVIEW.md. Drafts338/339 are pushed and
all four exact-head checks pass (4,202/4,260 tests). This next continuation
still requires its own draft and exact-head checks; no merge, deployment or
other-berry Landscape rollout. CAT-01/CAT-02/TD-116 remain open.

Earlier checkpoints below are historical; their local-only/approval-pending
delivery descriptions are superseded by the pushed drafts above.


October 8 NIAB/Bayer/Masiá source continuation: 12 sections add 44 name
occurrences and five held fruit photos. NIAB's transferred strawberries stay
separate from legacy names and raspberries; Bayer trademark ownership does not
approve cultivar ownership. Baya Solara/EM2836 retains Subject to approval, and
later source codes now appear in the company table. Shared Masia photo withheld;
historical Selene retained; crop headings, propagator repeats and comparators
excluded. 112 unique local tests, records, session JavaScript and preservation
pass; 1,992 original JSON unchanged. Desktop photo/control/code review passes;
mobile sizing could not be applied and remains unverified for this continuation.
Audit: 132 sections / 737 occurrences / 53 matches / 684 review needs / 573 keys;
38/77 partly checked, 39 initial checks and 20 follow-ups; catalog 64, photos
36/35 held/zero newly approved public. See NIAB-BAYER-MASIA-VARIETY-REVIEW.md.
CAT-01/CAT-02/TD-116 and full redesign/release remain open. Local only; pinned
parent push approval unanswered, no new draft/remote CI, merge/deploy or
other-berry Landscape rollout.


**October 7 CFIA source-code photos:** Two original strawberry records and four
held photographs add dated review context. Exact source-code/berry matching
permits private candidate previews while uncoded AVA pairings and canonical
associations retain their identity gate. Native desktop/360px phone review also
repairs tall-image caption overlap and selected-card visibility. Additive
private import/replay preserves all prior records and decisions; no human trust
approvals or canonical additions. 144 relevant local tests and records pass.
Catalog 64; 55 sections / 542 occurrences / 34 matches / 508 review needs /
452 derived candidate keys; 14 photos, 13 held, zero approved public. Fifty-five
initial checks, seven follow-ups and broader independent recall remain open.
See CFIA-CODED-VARIETY-PHOTO-REVIEW.md; exact-head CI is recorded on the draft.

**October 7 crop-scoped authoring:** The checked distinct-candidate workflow now
permits separate same-name varieties in known disjoint berry crops. Same-crop,
unknown-crop and ambiguous duplicate guards remain; registration collisions are
still flagged regardless crop. Source review preserves checked scope rather
than expanding it from review aids. Native isolated fictional acceptance plus
74 focused regressions verifies original-record preservation and separate
source/claim gates. No real identity/source decisions, catalog additions or
coverage-count changes. This supersedes the authoring blocker below; broader
CAT-01/CAT-02/TD-116 remain open. See VARIETY-CROP-SCOPED-CATALOG-REVIEW.md.

October 7 release/patent photo follow-up: three source-labeled images from
the USDA Keepsake strawberry release and FC11-164 patent figure now reach private
galleries with individual session-only Ignore permission controls. Strawberry
Keepsake stays separate from blueberry Keepsake. A misleading cross-crop catalog
shortcut is corrected; catalog preparation remains blocked until crop-specific
creation can preserve the generic writer's duplicate guard. No saved permission,
human identity, canonical variety, rights or region decision changes.
106 focused checks, session JavaScript and record validation pass; native desktop
loads and reversible photo choices are verified without runtime file changes.
Current coverage: 64 catalog varieties, 53 sections, 540 occurrences, 34 text
matches, 506 review needs, 450 derived candidate keys before private state.
Ten source photos: nine held and zero approved public; 55 initial company checks
and seven follow-ups remain. Mobile acceptance of these new views is unverified.
See VARIETY-RELEASE-PATENT-PHOTO-REVIEW.md. CAT-01/CAT-02/TD-116 remain open;
exact-head CI is recorded with the draft. No merge/deploy/other-berry rollout.


October 7 patent Reader repair: a real FC11-164 source capture returned only a
legal-event note while its original document contained an abstract, description
and claim. The shared live Reader now preserves bounded plain-text document
sections, headings, lists and table cells, with section jumps and explicit
Reload source text. A failed same-source refresh preserves the previous capture;
source edits and human review gates remain intact. This private reading aid does
not approve identity, traits, rights or legal status, and does not appear in the
readonly/static snapshot. Google Patents semantic HTML is supported; other
registry formats and full PDF text remain coverage gaps. No domain schema,
canonical variety record, model qualification or collection setting changes.
See PATENT-READER-DOCUMENT-REVIEW.md. The parent recall draft #334 passes all four
required checks on 42b7cac: 4,159 passed / 11 skipped / two existing warnings.
The 60/64 synthetic recall diagnostic retains four body-only misses, and actual
catalog/portfolio counts stay unchanged; CAT-01/CAT-02/TD-116 remain open.
No merge, deployment or other-berry Landscape rollout is authorized here.


October 7 explicit-list recall follow-up: the unchanged 24-case diagnostic now
finds 60 of 64 expected name occurrences (previously 50), with zero unexpected
names and 23 cases passing every specified check. Mixed crop/name/code tables
and explicit Spanish/Polish declarations preserve each crop, whole name, code
and original source URL. Unknown/malformed rows are held; article bodies and
unpublished drafts are not scanned. Human rejections and edits remain intact.
This synthetic diagnostic is not independently human-verified, model
qualification or a global completeness measure. Four body-only misses remain.

The actual stored-source audit is unchanged: 1,269 sources / 95 observations /
32 text matches / 63 review needs. Catalog remains 64; primary occurrences
537 / matches 33 / review needs 504 in 51 sections; derived candidate keys 448
before private state. Of 77 registry rows, 22 have some enumerated checks and
55 still need initial checks; seven source follow-ups remain. Seven source-labeled
photos (six held, zero approved public photos) and the session-only Ignore
permission control from draft #333 are retained. That exact parent head passes
all four checks: 4,138 passed / 11 skipped / two existing warnings.

The final focused regression and this draft's executable CI are recorded with
the PR; no source approval, identity decision, canonical addition, merge,
deployment or other-berry Landscape rollout is implied. CAT-01/CAT-02/TD-116
remain open. See VARIETY-EXPLICIT-LIST-RECALL-REVIEW.md and the retained session
photo behavior in VARIETY-SESSION-PHOTO-PREVIEW.md.

October 7 executable photo follow-up: private gallery/thumbnail/editor support
and one correctly credited source-labeled Columbia Star photo are implemented.
Corrections/removals survive source refreshes through existing profile history;
same-name/different-berry and ambiguous associations are blocked. Unknown reuse
stays link-only and all new associations stay out of readonly/static output.
Broad photo population, public human publication, source completeness, verified
catalog identities and rights/claims depth remain open; this does not resolve
TD-116. See VARIETY-ATTRIBUTED-PHOTO-COVERAGE.md.

October 7 named-photo follow-up: properly attributed photographs of the actual
variety are an explicit part of rich profiles, with compact directory/review
previews and larger expanded views. Source photos need a recorded caption,
credit, reuse basis and identity association; collected article illustrations
do not establish named-variety photo coverage. This remains open; no new assets
or trusted associations were created. See VARIETY-ATTRIBUTED-PHOTO-COVERAGE.md.

October 7 review usability/rights follow-up: floating alphabet, phone picker
and List top / Filters address the long candidate queue without changing its
decisions or identity store. Candidate details retain recorded dates and link
stored tier-1 patent/PVR or registry sources. Registry indexes remain indexes;
portfolio sources are not relabeled legal records. Full patent/PVR coverage,
original-document and claim-level provenance, dated jurisdiction/status checks,
actual catalog authoring and independently scored recall remain open. No source
observations or trusted records were added in this UI slice. See
VARIETY-REVIEW-QUICK-NAVIGATION.md; TD-116 remains active.

October 7 visual historical-source follow-up: all 38 pages of a UGA public
presentation are accounted for, including two handwritten photograph labels
missed by extracted text. Eleven unreviewed name/code observations add ten
candidate keys; Alapaha remains an explicit ambiguous-label exclusion. Three
named blueberries and six experimental ornamental selections keep separate
contexts; Premier and T-959 are photo-only leads, and T-959 is not an approved
Titan alias. Primary totals are 506 occurrences / 33 catalog matches / 473
review needs in 46 sections, with 423 derived candidate keys before private
state. Canonical catalog remains 64; 57 initial registry checks and four source
gaps remain. GRIN now has 132 missing exact names / 14 queued / two catalog
matches before private state, because Premier has a primary-source lead.
Portfolio-derived references no longer become official registry attribution;
stored human records are preserved. 86 focused/static tests pass. Parent #328 passed
all four exact-head gates (4,100 passed / 11 skipped / two warnings). This draft's
CI is pending; no trust promotion, merge, deployment or Milestone B rollout.
See VARIETY-HISTORICAL-BLUEBERRY-VISUAL-REVIEW.md.

October 7 blueberry public comparison adds an independently counted GRIN
baseline: 2,113 search results, 178 checked-species Cultivar records / 148 names,
53 unresolved hybrid labels, and explicit other-taxon/material exclusions.
133 scoped names have no exact catalog/queue match, 13 match queued names and
two match catalog text before private state. An individual additive private
identity-review handoff makes scoped missing names actionable; generic hybrids
withhold crop/matching and existing human decisions/edits win. Catalog 64,
primary 495/33/462, 413 derived candidate keys, 57 initial checks and four source
gaps remain. 77 focused checks, record validation and desktop/phone review pass;
draft CI is pending, parent #327 has four green gates (4,083 / 11 skipped).
No Source onboarding or trust decisions. See
VARIETY-BLUEBERRY-GERMPLASM-COVERAGE-REVIEW.md. Original release/rights checks,
hybrid resolution, actual authoring, independent recall and rich profiles keep
TD-116 open.

October 7 independent public comparison: a native GDR Fragaria/Rubus CSV has
26,905 rows representing 6,453 collection keys and 2,372 genus/name pairs.
2,267 lack exact catalog/queue name matches before private state. Existing
coverage UI now exposes missing labels with search, pagination and source
identifiers. This does not import or approve labels as released varieties;
canonical 64 and primary 495/33/462 remain unchanged. Raw export is ignored.
50 focused checks and record validation pass; parent #326 has four green gates
(4,070 passed / 11 skipped). Vaccinium baseline, 57 initial registry checks,
four source gaps, actual human identity authoring and cited profile depth remain.
See VARIETY-EXTERNAL-GERMPLASM-COVERAGE-REVIEW.md; TD-116 is still open.

October 7 historical identity follow-up: 495/33/462 primary occurrences in 45
sections; 413 candidate keys before private state, catalog 64. Shared labels
with differing/missing codes now expose unresolved source pairings and withhold
unconfirmed matches, preserving human decisions and edits. Six Hutton legacy
entries do not close its 23-cultivar lifetime portfolio. The USDA Lewis PDF is
partial pending visual pedigree accounting after direct retrieval returned 502.
Four source gaps and 57 initial registry checks remain. Parent #325 passed four
gates (4,063 passed / 11 skipped). Independent recall, actual catalog authoring
and cited profile depth remain open. See VARIETY-HISTORICAL-IDENTITY-COVERAGE-REVIEW.md.

October 7 public-program follow-up: 476/33/443 primary occurrences in 43
sections; 20 registry rows have some checks, 57 need initial checks. Combined
candidate keys before private state 399; catalog stays 64. Three explicit source
gaps stay visible, including a 23-cultivar lifetime claim with only nine names
and UGA's inaccessible licensing list. Wild breeding material, genome names and
species are not silently converted into released cultivars. 37 related checks
pass; parent #324 has four green gates (4,056 passed / 11 skipped). Full portfolios,
acquisition, independent recall, human authoring and cited profile depth remain
open. See VARIETY-PUBLIC-PROGRAM-COVERAGE-REVIEW.md.

October 7 acquisition follow-up: the guarded four-source pilot retrieved two
pending current copies; the university trial returned no readable body and
HortWeek blocked access. Native comparison caught an article date taken from
latest-news chrome. Shared article acquisition v2 now accepts explicit
publication metadata/marked article dates and leaves unsupported dates unknown.
The fresh two-source run records June 8 for BluGenix and unknown for SEKOYA;
zero trusted changes, analyst decisions or new readiness. 93 related tests
pass. The date defect is repaired for new captures; old artifacts are retained,
and human fidelity review, further acquisition, table/multilingual recall and
the remaining 60 initial source checks stay open. See
ARTICLE-PUBLICATION-DATE-FIDELITY-REVIEW.md.

October 7 UC Davis/source-content follow-up: 456 occurrences / 33 matches /
423 review needs in 39 sections; 17 registry rows have some checks, 60 need
initial checks. Combined candidate keys before private state: 383. Two ambiguous
historical labels stay excluded with reasons. Existing websites and analyst
edit/clear now carry into the source plan. Older canonical published records have
1,198 unavailable bodies and 71 access screens; this excludes pending news.
Full-text acquisition must be addressed separately from extraction recall via
existing guarded workflows. No canonical additions or trust decisions.
See VARIETY-SOURCE-COVERAGE-REVIEW.md. Prior numbers below are historical.

October 7 university/historical follow-up: 30 additional source occurrences and
a nonduplicating 18-name Arkansas refresh. Primary total 411/33/378 in 37 sections;
16 of 77 registry rows have some checks, 61 need initial checks. Candidate keys
before private state: 355; canonical catalog and stored-source counts unchanged.
Historic dates and selection-code/trade-name uncertainty remain explicit. Current
pages do not account for all historical releases. No automatic aliases or human
approval. Existing discovery still misses some Cornell summary names even where
the catalog already has them; source reconciliation is not a general recall fix.
See VARIETY-UNIVERSITY-PORTFOLIOS-REVIEW.md. Prior numbers below are historical.

October 7 title precision follow-up: five real headline mistakes are repaired
without deleting saved decisions. Stored-source audit: 95 observations / 32
catalog matches / 63 candidates; 336 combined candidate keys before private
state. Catalog and primary portfolio counts are unchanged. Targeted 14-case
diagnostic passes 13 cases with one F1 miss; original diagnostic retains 14
table/multilingual/body misses. Catalog totals no longer imply blanket trust.
Observed phone table overflow is fixed. Independent scoring, 62 initial primary
checks, historical coverage, rights/aliases and rich profiles remain open.
See VARIETY-TITLE-PRECISION-REVIEW.md; prior counts below are historical.

October 7 diagnostic: 24 curated synthetic four-berry cases improve from 46/64
expected names plus one unexpected name to 50/64 and zero unexpected names after
spaced-code/long-F1 summary repairs. Tables, Spanish, Polish and body-only text
still miss 14 names. This is not independently human-verified or qualification.
Actual canonical additions remain open: distinct is not catalog creation.
#320 connects explicit identity decisions to existing human source review,
which can create an unverified entity; statements remain separately reviewed.
See VARIETY-NAME-RECALL-DIAGNOSTIC-V1.md and VARIETY-CATALOG-REVIEW-HANDOFF.md.

October 7 correctness follow-up: primary portfolio work found that the CPVO
species map misclassified black raspberry (`Rubus occidentalis L.`). The narrow
correction follows USDA and the existing raspberry entity, affects new draft
context only, and preserves operator edits and existing filings. Older private
tags, if affected, require explicit review. This does not widen registry queries
or close portfolio completeness debt. See VARIETY-REGISTRY-SPECIES-CORRECTION.md.

| Field | Value |
|---|---|
| Status | Open; immediate stored-summary recall and visibility repaired |
| Portfolio follow-up | October 7 program/nursery slice retains 77 registry rows and 32 dated sections: 381 source occurrences, 25 catalog matches, 356 review needs; 273 keys additional to stored-source discovery (341 combined before private state). Fifteen registry rows have some checks; 62 need primary checks. Page accounting excludes 31 prior product cards and three species-ambiguous clone cards with reasons. Code/label discrepancies, nursery/experimental context, historical unreadable sources and the Oregon website mismatch stay explicit. Full portfolios, rights checks, manual recall scoring and human canonical additions remain; see VARIETY-PROGRAM-PORTFOLIOS-REVIEW.md. |
| Evidence | October 7 corpus audit: 64 canonical varieties, 1,269 published sources, 99 explicit named identities, 31 exact catalog matches and 68 candidate names before private inbox state. Hortifrut's 11 names and MBG's 16 code/name pairs were largely absent from discovery. Shared explicit-list parsing and existing candidate workflow now account for them; this does not approve new identities or roles. |
| Risk | A visible source portfolio can exceed catalog coverage, misleading users about competitors' genetics. Other berries, tables, multilingual catalogs, truncated text and aliases remain under-reconciled. Generic descriptors and brand/code combinations can produce false positives without a benchmark. |
| Next | Complete per-breeder/per-berry portfolio reconciliation, authoritative-source freshness manifest, manually verified recall benchmark and human canonical-authoring handoff. Use existing intake/qualified extraction; preserve operator decisions and data. See VARIETY-CATALOG-COMPREHENSIVENESS-MISSION.md and the repeatable audit artifact. |


**TD-116 catalog handoff follow-up (October 7):** The missing candidate-to-authoring navigation is addressed through existing human intake/publication review, which already supports unverified match/create. A reviewed distinct candidate can prepare source review, and current identity/catalog checks block stale decisions or duplicates before writes. Candidate history remains private; source/claim gates stay separate. No new writer/schema or real canonical additions. The 62 primary checks, independently scored recall, unresolved formats/languages, historical depth and rich profiles remain open. See VARIETY-CATALOG-REVIEW-HANDOFF.md.

**October 7 local TD-116 source-coverage follow-up:**

Five bounded sections add ASD/Benning/Inka's source coverage and two held,
credited blueberry photos. Current scope is 60 sections / 554 mentions /
34 text matches / 520 review needs / 461 derived keys; 16 photos, 15 held,
zero approved public. Catalog stays 64. 25 of 77 subjects have some page
enumeration and 52 lack an initial checked section; no complete-portfolio
claim. Seven capture/accounting follow-ups, named Benning planting sources,
Inka's historical report, independent recall and profile depth remain open.
67 tests and records pass; native Matías session preview is verified.
Delivery is on a separate local branch. Preceding 0ce865d push awaits specific user
authorization after two automatic approval-review rejections; no new PR/CI.
TD-116 remains open. See COMPANY-NAMED-PHOTO-COVERAGE-REVIEW.md.

**October 7 local European TD-116 follow-up:** CIV/Hansabred/Nova Siri add six
bounded sections, 40 names and four held attributed photos. Current totals:
66 sections / 594 mentions / 36 text matches / 558 review needs / 495 derived
keys; 28/77 subjects with some enumeration, 49 lacking initial checks; photos
20, unknown-reuse holds 19, approved public zero. Catalog stays 64. 71 local
regressions, records and native desktop/phone preview pass; existing records
and review/permission state unchanged. Source-reported identifiers, code/name
pairs, wild-hybrid use and comparators remain separate from canonical facts.
Seven source gaps, linked technical sheets, full histories, official rights,
independent recall and profile depth remain open. Delivery is local pending
specific parent-push approval after automatic rejection; no new PR/CI.
See EUROPEAN-PORTFOLIO-NAME-PHOTO-REVIEW.md; TD-116 remains open.

**October 7 local CIV sheet TD-116 follow-up:** Eleven body attempts retain
nine name observations and four separate, unreviewed code leads. Comparison
mentions do not become own portfolio entries; protection symbols do not
become verified rights. Seven sections have bounded enumeration, two remain
partial and two unreadable. Current totals are 77 sections / 603 mentions /
36 text matches / 567 review needs / 499 keys; 49 initial subject checks and
eleven source gaps remain. All existing 1,992 JSON files unchanged; catalog 64,
photos 20/19 held/zero approved public. 72 focused tests, records and native
candidate review pass. Official verification, historical completeness,
independent recall and profile depth remain open; TD-116 is not resolved.
See CIV-TECHNICAL-SHEET-IDENTITY-REVIEW.md. Local follow-up only; exact parent
push approval remains pending after automatic rejection. No new PR/CI.

**October 7 local Mountain Blue/Costa TD-116 follow-up:** Seven sections add
28 observations and three held images; unnamed placeholders and repeated
panels do not become extra cultivars. Conflicting Dazzle photo filename is
retained without photo assignment; SI-145 and Nebula retain capture/taxon limits.
Current scope: 84 sections / 631 occurrences / 42 text matches / 589 review
needs / 511 keys. 47 initial checks and twelve source gaps remain. All 1,992
original JSON unchanged, catalog 64; photos 23/22 held/zero approved public.
Four new plus 61 existing regressions, records and native Bounty preview pass.
Complete portfolios, independent recall and rich profiles/official rights stay
open. See MOUNTAIN-BLUE-COSTA-PORTFOLIO-REVIEW.md. TD-116 remains open; local
delivery pending exact parent push approval, no new PR/CI or rollout.

**October 7 local PSG/OZblu TD-116 follow-up:** Nine bounded sections add nine
name observations and two held photos. Three original PSG catalogs fail to
load and remain unreadable; current consumer grades/packs are not varieties.
Rejoice code forms/platform scope and EB 12-19 caption/package conflict stay
unresolved, without aliases or photo reassignment. Magica's exact existing
catalog alias is reused. Desktop photo/context columns and phone stacking
remove the profile's empty band; 52 profile/photo tests and native session
controls pass; another 32 public-snapshot/portfolio tests pass. All 1,992 original JSON unchanged; catalog 64. Latest scope:
93 sections / 640 occurrences / 44 text matches / 596 review needs / 518 keys;
45 initial checks and 15 source follow-ups remain. Photos 25/24 held/zero public.
Full historical coverage, independent recall and profile/rights depth remain
open. See PSG-OZBLU-PORTFOLIO-PHOTO-REVIEW.md. TD-116 remains open, local-only
pending parent push approval; no new PR/CI, merge/deploy or Landscape rollout.

**TD-116 local patent/source recheck:** October 7 local patent/source recheck: eight original blueberry filing subjects
reuse existing catalog identities; wrong PP25,358 ornamental subject excluded.
OZblu old mapping redirect and blank Rejoice English PDF remain source gaps.
40 focused checks pass; records validate and original 1,992 JSON unchanged.
Latest totals: 104 sections / 648 occurrences / 52 catalog text matches /
596 review needs / 518 candidate keys; 32/77 subjects partly checked, 45
initial checks and 17 follow-ups remain. Blueberry 185, strawberry 306,
raspberry 101, blackberry 56. Catalog 64; photos 25/24 held/zero public.
See docs/v2/OZBLU-PATENT-SOURCE-RECHECK.md (or same-directory note).
CAT-01/CAT-02/TD-116 and full mission stay open. Local-only pending parent
push approval; no new PR/CI, merge/deploy or Landscape rollout.

October 7 selected-article follow-up: the private Reader can find explicit
variety names in one stored/cached article and send new names to identity review.
Catalog matches and earlier human decisions remain intact; publication status,
original URLs and declaration context stay visible. Filters/alphabet preserve
article scope; no provider calls, global body hydration or automatic approval.
The unchanged summary diagnostic remains 60/64, four raw-body misses, zero extras;
selected-article behavior has separate tests, not a new global recall claim.
Default coverage stays 104 sections / 648 occurrences / 518 candidate keys;
45 initial company checks, 17 follow-ups and CAT-01/CAT-02/TD-116 stay open.
See VARIETY-SELECTED-ARTICLE-REVIEW.md. Local only pending pinned-parent push
approval; no new PR/CI, merge/deploy or other-berry Landscape rollout.

**TD-116 October 8 source continuation:**
October 8 local source continuation (checks begun October 7): Marionnet/FNM/
NC State add 16 bounded sections, 45 occurrences and six held fruit photos.
Marvella MAR118/MAR109 and Marly photo captions stay unresolved; Pink Star
codes stay separate. FNM catalog-body names include menu omissions; Noelia
is raspberry. NC State recommendations are separate from release records;
Ervin/NC 740 pairing and source dates remain unreviewed. 66 affected checks
pass, plus six overlapping final checks; records and original 1,992 JSON
preservation pass. Latest audit: 120 sections / 693 occurrences / 53 catalog
text matches / 640 review needs / 546 keys; 35/77 subjects partly checked,
42 initial checks and 18 source follow-ups remain. Blueberry 185, strawberry
328, raspberry 113, blackberry 67. Catalog 64; photos 31/30 held/zero newly
approved public. See MARIONNET-FNM-NCSTATE-PORTFOLIO-REVIEW.md. CAT-01/CAT-02/
TD-116 and full redesign/release goal remain open. Local-only; pinned-parent
push approval unanswered, no new PR/CI, merge/deploy or Landscape rollout.

**TD-116 October 8 company source visibility:**
October 8 company-page visibility fix: private company Varieties tabs and
detailed portfolios now show additional names from checked sources in a compact
searchable table, with berry/alphabet navigation and exact review destinations.
Catalog matches do not approve company roles; repeated sources retain provenance,
different codes stay separate, and rejected names stay closed. Public/static
views exclude this list. No acquisition or canonical/review/permission writes;
1,992 original JSON files unchanged. Coverage remains 120 sections / 693 name
occurrences / 546 keys / catalog 64, with 42 initial checks and 18 follow-ups.
See COMPANY-SOURCE-VARIETY-VISIBILITY-REVIEW.md; CAT-01/CAT-02/TD-116 remain open.
Local only; exact pinned-parent push approval unanswered, no new PR/remote CI,
merge/deploy or other-berry Landscape rollout.

**October 9 original patent/profile follow-up:** Recorded `us_plant_patent`
and `breeding_program` fields now render; private reconciled filing links lead
to actual claims/documents/figures. Shared reconciliation now respects a saved
human distinct/rejected decision over an exact name match. One original
Colossus grant is explicitly page-accounted; no legal-status, identity, role,
trait, region or image-reuse approval is inferred. The 59 affected checks pass.
See ORIGINAL-PATENT-PROFILE-LINKS-REVIEW.md. CAT-01/CAT-02/TD-116 remain open;
complete portfolios, official current rights, independently reviewed recall,
human catalog authoring and the integrated release are still required.

**October 9 original USDA pedigree follow-up:** The earlier Lewis paper PDF
access gap is resolved by reading all four original pages. Eleven historical
review leads from Figure 2 retain source context, earlier candidate IDs and
operator decisions. A code with unclear punctuation stays held; no current USDA
release, legal status, ancestry edge or photo permission is inferred. The 44
affected checks pass. See LEWIS-ORIGINAL-PEDIGREE-REVIEW.md. CAT-01/CAT-02/TD-116
remain open; full portfolios, independent recall, human catalog authoring,
phone verification and the integrated release still require completion.


## October 9 follow-up: Rutgers original filing and historical names

See [original Rutgers filing review](RUTGERS-ORIGINAL-FILING-REVIEW.md). One focal
grant plus four separate parent/comparison mentions are now discoverable, including
the source's explicit NJ09-2-1 / Rutgers D'Light pairing. No catalog alias, entity,
company role, current right, region or image permission is approved automatically.
The bounded audit is now 378 sections /1,549 occurrences /88 catalog matches /
1,461 needing review /1,124 source-derived candidate keys. All 31 requirements and
their order are retained; CAT-01, CAT-02, TD-116 and REL-01 stay open. Current and
historical portfolio completeness, original current rights, human authoring,
independent recall, phone review and integrated release preparation remain.


## October 9 follow-up: human variety-name review packet

The [human name-review worksheet](VARIETY-HUMAN-RECALL-PACKET-REVIEW.md) now
prepares all32 retained Article copies with blank expected lists. A read-only
captured-text view hides stored summaries and approval controls. Browser-local
drafts and partial JSON export are verified with fictional sources; none of the
actual32 expected lists is completed. Offline assembly verifies source fingerprints,
refuses unfinished/shortened inputs and uses the existing scorer without a
qualification marker. Source acceptance, catalog authoring and independent
benchmark qualification remain separate. This prepares the human packet; it does
not complete the human-owned recall requirement. Full scope, phone, blueberry
feedback and integrated release gates remain open. All 31 requirement IDs/order stay.


## October 10 UTC: original Chandler source follow-up

Original claim/code references and seven separate parent/comparison observations retain existing candidate anchors, crop boundaries and human decisions. The bounded audit is 380 sections /1,557 occurrences /88 matched /1,469 requiring review /1,126 derived keys, with 64 canonical varieties and 122 unchanged photo references. Parent #390 passes all four required checks /4,618 tests; this child needs fresh CI. The actual 32-source human worksheet remains unfinished. Full corpus/portfolio/rights/profile coverage, independent human recall and catalog authoring, phone review, blueberry feedback and integrated release remain open. See [Chandler source review](CHANDLER-ORIGINAL-FILING-REVIEW.md). No merge/deploy or other-berry Landscape rollout.

## October 7 follow-up: translation-first UI and actual SociaVault trial

The [multi-platform measured trial](SOCIAL-SOCIAVAULT-MULTIPLATFORM-TRIAL.md) supersedes earlier statements that no SociaVault key/account or live social sample was available. Actual bounded discovery returned content from six platforms; 24 one-time free credits consumed, 26 remaining, $0 paid. LinkedIn is blocked and two TikTok responses exceeded the byte ceiling. Original images can be loaded explicitly; translation-first text keeps original wording on hover/focus/tap. Production scheduling, source-specific retention/redisplay permission, independent accuracy/global coverage, automatic dossier/briefing assembly and published dependency retraction remain unproven or unmet. The isolated preview is localhost18345; public git contains counts/manifests and invented demo screenshots, not real raw posts. No merge/deployment occurred.


## Visual reader and successful LinkedIn follow-up — October7

See [the current reader/LinkedIn report](SOCIAL-VISUAL-READER-LINKEDIN.md): public company retrieval, two independently located named-variety posts and broader undated keyword search all succeeded.21 retained rows added19 unique records; total isolated records171. Four additional free credits used; total28 consumed,22 remaining,$0 paid. Earlier404 failures remain recorded with unresolved cause. Public native LinkedIn embedding rendered without a LinkedIn login. The reader now leads with native video players/photos and compact supporting detail. No ongoing collection, rights/accuracy qualification, merge or deploy.


October7 Social continuation: Facebook public company pages and X company searches now demonstrated via bounded vendor follow-up (six Facebook posts,20 retained X posts;$0,18 free credits remain). Source language/translation controls hide unreadable records; Facebook groups/comments/general keyword search and independent qualification remain unmet. See [current measured report](SOCIAL-VISUAL-READER-LINKEDIN.md).


### All-berry rollout authorized — 2026-10-07

The user approved the blueberry workspace and authorized strawberry, raspberry and blackberry expansion. See [all-berry review](SOCIAL-ALL-BERRIES-REVIEW.md), measured `artifacts/social-all-berries/trial-summary.json` and separate synthetic evaluation. Six additional X/Reddit probes returned HTTP200 at $0, six free credits consumed; 38 cumulative consumed, 12 remain. No ongoing collection, merge or deployment. Layout approval does not qualify independent relevance/role/language accuracy, redisplay/deletion rights, watch persistence or automatic downstream assembly. Historical blueberry-only gate statements above describe the earlier checkpoint. Landscape Explorer retains its separate scope.

October 7 continuation: [research scope follow-up](SOCIAL-RESEARCH-SCOPE-FOLLOWUP.md) tightens the opt-in social context hook's publication window and explicit purchase-market geography before its result cap. Canonical geography mapping/containment is supplied read-only; unknown, query-only, origin and author location cannot establish market sightings. No additional acquisition or spend. Automatic downstream assembly/retraction and independent qualification remain open. Latest prior picture recovery left 11 free credits (39 consumed), with the ten-credit reserve intact; older balances above describe earlier batches.

October 7 saved-view follow-up: [Saved Social Listening views](SOCIAL-SAVED-VIEWS.md) persist applied filters and optional reviewed registry-linked targets in the existing private Watchlist state. Shared atomic writes preserve existing watches; stale revisions and invalid profiles fail closed. Collection remains disabled. Source execution plans, rights/deletion refresh, recovery drills and downstream assembly/retraction remain open. No acquisition or spend.

Apify follow-up2026-10-07: Free-account real Facebook/LinkedIn/Instagram runs and strict post-schema normalization are demonstrated; 31 offline checks pass. Comments returned empty, video/article-body mapping, estimated-date representation, production transport, matched-provider recall, retention/removal and multilingual qualification remain open. Raw receipts stay private; no preview import or unattended collection. See SOCIAL-APIFY-TRIAL.md.


Social deleted-source follow-up (user approved October 8 local time): new-output exclusion is implemented for explicit deleted receipts and transitive published dependencies, with canonical history retained and saved-report PDF export blocked until regeneration. See SOCIAL-DELETED-SOURCE-OUTPUT-POLICY.md. This narrows the published-output gap in TD-117; source deletion refresh, rights/retention qualification and independent accuracy remain open. No automatic trust-state retraction or unattended collection.

October 12 manual social production: operator purchased the approved one-time credit pack. See [manual collection](SOCIAL-MANUAL-PRODUCTION.md). Manual prepaid collection is a separate guarded path; no scheduler, top-up, API integration sprint or trial-guard bypass. Independent language/role accuracy, representative platform coverage, redisplay rights and ongoing deletion refresh remain open. Short or non-English unreadable records stay pending.


October 13 daily News/access follow-up: measured repeated relevance regex work and unchanged pending metadata parsing are addressed in the independent usability candidate. The local warmed data path falls from 2.630 to 0.478 seconds with identical results; live post-release performance is still unverified. Additional analyst credentials preserve the operator login and first-login Help, but shared analyst state, per-user digests/preferences, role management, multi-worker writes and wider cold/mobile/collection performance remain open. Unresolved Google wrappers and publisher access limits retain explicit fallback links rather than fabricated text. See NEWS-ACCESS-USABILITY-FIXES.md. No candidate deployment or catalog trust change.

October 14 continuation: release authorized for News/reader/performance and Julio.A. The implementation retains the deployed SQLite account store and onboarding history. One News click refreshes and displays results; one story click starts bounded source retrieval automatically. Mixed consent/first-visit notices are filtered in both reader presentations, and undecodable Google wrappers can resolve through a unique exact publisher-headline link. Production-runtime-copy measurements retain all 1,493 matching IDs/order and improve warm News from 2.96–3.05 s to 0.60–0.73 s. Read-only startup warming handles the cold computation. Publisher access limits and mobile/network/large-corpus performance remain disclosed follow-up debt. See NEWS-ACCESS-USABILITY-FIXES.md for the release contract.

October 23, 2026 — Analyst living workspaces ([delivery notes](ANALYST-LIVING-WORKSPACES.md)):

- **TD-LIVING-001, authoring UX:** native portable block editor and keyboard reordering are implemented; rich inline formatting/slash commands, drag gestures and physical-touch QA remain outside the demonstrated behavior.
- **TD-LIVING-002, taxonomy identity:** existing canonical IDs/aliases are reused. Missing technology/topic identities remain explicitly unresolved private stubs; there is no automatic canonical-name merge. Feed facets currently expose taxonomy IDs and keywords.
- **TD-LIVING-003, output/runtime:** Markdown/JSON exports preserve source references; direct living-document PDF/DOCX export is unavailable. Keep the private SQLite database and existing evidence projections on persistent mounts/backups. Account scope follows the existing shared analyst workspace; per-user page ACLs/co-editing are not added.
- **TD-LIVING-004, external validation:** deterministic/model-fixture synthesis and simulated ingestion arrivals are tested. Live provider synthesis, physical touch hardware and production collection cadence are not verified by this candidate. Prior gene-editing research debt remains open; the preview is not an eleven-company research-completion claim.

October 13 printed-code review: ABB135/ABB 135 and ABB136/ABB 136 source formatting produced false discrepancy holds. The issuer-specific comparison correction preserves literal records, canonical names/aliases and real different-number holds; 79 affected tests pass. The genuine Baridi ABB132/ABB137 conflict, RedSayra/Plared 15121 legal-name review, other-jurisdiction rights, source completeness and photo reuse remain open. Source snapshots and two named Ervin images are review metadata only. See PRINTED-CODE-REGISTER-FOLLOWUP.md. No qualification, canonical profile or production change.


### November 2, 2026 — TD-122 presentation copy cost

Reader closeout: the canonical-target release found a 538.9 ms warm request
against its unchanged 500 ms test. [Exact-pattern preparation](READER-CLOSEOUT-PERFORMANCE-REVIEW.md)
removes repeated escape/regex-cache work while preserving full contexts and HTML
in twelve controls. Long/nonbuiltin inputs retain the old path and cached
patterns are bounded. Host variation and broad cold-load latency remain open;
local medians alone do not close TD-122 or authorize deployment.

Directory follow-up: the [one-handler preparation review](VARIETY-DIRECTORY-PREPARATION-REVIEW.md)
addresses 23,606 repeated photo validations and 58 source-identity rebuilds on a
profiled cold request. Existing request-local helpers preserve complete typed
models and HTML in two controlled pairs: 10.65 to 2.25 seconds cold and 7.03 to
1.09 seconds repeat on public fixtures. All 396 affected tests and native
desktop/phone checks pass. Source edits, hides, ambiguity and unknown photo
permission remain effective on each request. Exact-head CI and fresh isolated
server-copy preservation remain. No matcher, validator, source or domain-schema
change; TD-122 is still open and release approval is separate.

The actual Coverage handler still spends substantial time copying cached builtin graphs. [This isolated presentation-copy child](PRESENTATION-COPY-PERFORMANCE-REVIEW.md) retains the parent handler, matcher, full models and all cache invalidation/admission rules. Its slower Python-walk prototype was rejected. The final public-fixture pair preserves every HTML byte and 294,508/159,171 typed model nodes while measuring 4.48→4.24 seconds cold and 2.37→2.04 seconds on repeat requests. All 459 affected checks pass; final-head CI and fresh server-copy preservation remain. Snapshot bytes are process-local only, with class/reducer creation and class/global loading denied; dates/custom objects/nonfinite values use legacy copies. TD-122 remains open for broad cold loads, repeated graph construction and real-device/network measurements. No domain, source or human review gate changes; no merge/deployment or inherited approval.

### November 2, 2026 — Learn's deep-research provider fidelity

The requirement audit found LEARN-02 used `preset=medium` despite the current provider documenting `effort=high` for deep, source-heavy research. The isolated Learn correction uses the current field, records effective submission settings and the returned effort/version, preserves historical jobs/edits and duplicate-charge protections, and retains medium depth for Company/Map callers. Historical medium responses are not high-depth runs. See [contract and evidence](LEARN-DEEP-RESEARCH-CONTRACT-2026-11-02.md). This is an implemented draft repair, pending exact-head CI, native review and separately approved release; not a claim of live deployment or a new extraction qualification.


### November 2 — TD-122 narrow company/text preparation follow-up

See [measured candidate](COLD-LOAD-PREPARATION-REVIEW.md). Company-scoped News
uses unchanged conservative scope before expensive general screening; Candidates
uses existing request-local lookup; literal decoding has bounded short-string
reuse. All363 affected checks pass. Reader/source selection, discovery grammar,
data and human gates remain. Development-copy cold Candidates and company views
improve, but global News is flat and deeper first visits remain slow. Final-head
CI/native/fresh acceptance and separate release review remain; TD-122 stays open.


### November 3 — TD-122 same-thread catalog continuation

Approved #476 is verified live at50659fcd with backup/rollback and all state
preserved. The user explicitly continues this mission here. The new isolated
company-tab change avoids News/location models on tabs that do not render them;
Overview retains both, News retains every News field and Regions retains every
location field. The first head passes all four required checks; 76 affected
local tests and a fresh isolated production-copy review pass. All64 complete
responses and active/other contexts match, with the 16-request workflow
21.41s → 18.89s. First Splendor Varieties remains essentially flat at5.9s;
global News is slightly slower. This does not close the cold-load issue.

Phone review also exposes excessive secondary context above the selected tab.
The same draft groups the existing research destinations under a collapsed menu
and compacts header spacing (first panel178px higher at412×915). Its intentional
template/style changes require renewed final-head tests, native review and fresh
production-copy checks. Earlier exact-head evidence is retained separately.

A bounded production-copy experiment compared63,113 text predicates including
15,761 positives. Reordering UI checks or using a literal-union regex preserved
all decisions but produced no useful improvement; both variants are rejected.
No Reader/source/discovery/identity changes are retained. TD-122 remains open.
### November 3 — CAT-01 captured-article handoff gap

The retained Hortifrut article is readable but its explicit Vicentina raspberry
wording produces zero mentions; Company Varieties also ignores article candidates.
See [bounded repair](COMPANY-ARTICLE-NAME-HANDOFF-REVIEW.md). This draft recognizes
an adjacent-crop possessive declaration and reuses article mentions for private
company handoffs. Original portfolio rows, exact-source identity and current
human decisions remain. No canonical entity, role, footprint, subscription or
review decision is created. Final acceptance remains; CAT-01/TD-116 and TD-122
stay open. This is not a worldwide completeness or performance claim.
### November 3 — Company Intelligence presentation follow-up

[The UI-03/INT-01 follow-up](COMPANY-DOSSIER-READABILITY-REVIEW.md) moves registry metadata and record IDs into closed disclosures, humanizes profile codes for display only and keeps questions, literal reviewed statements, source quotations and assessment prerequisites intact. Native/final checks and separate release approval remain. This does not close broader UI review, TD-122 cold loads or any catalog/source/rights/Map/Learn human decision. No provider call or data addition.

### November 3 — Real Learn acceptance and visual reading gap

[One authorized real-provider run](LEARN-REAL-PROVIDER-ACCEPTANCE-2026-11-03.md)
completed at reported USD0.13679, with no duplicate POST or trust promotion.
The actual result exposed absent default visual context, a duplicate title and
raw emphasis/numbered-list presentation. The same draft reuses canonical visuals
only for one literal title/alias match, keeps explicit selections, and preserves
every saved text/request/source/edit. All92 affected checks pass. Fresh combined
acceptance and separate release approval remain. Unknown/ambiguous topics do not
guess a diagram. No provider field, acquisition, source identity or qualification
change. Broader media/source review and TD-122 remain open.

### November 3 — TD-122 source text preparation

The catalog-batch experiment #481 is withdrawn: preservation passed but fresh
production-copy pages were flat. Its code is excluded. A subsequent server
profile identifies source-text preparation and article declaration checks as
larger costs. The [source-prose prototype](SOURCE-PROSE-PERFORMANCE-REVIEW.md)
preserves complete typed discovery models and HTML while improving both tested
cold routes. The isolated implementation changes two runtime files; 544 affected
Reader/News/article/source-fidelity checks pass. Final acceptance and separate
release approval remain.
TD-122 stays open; no coverage or human decision is upgraded.

### November 3 — NEWS-03 publisher navigation clarity

[The source destination child](READER-SOURCE-DESTINATIONS-REVIEW.md) corrects Google News links described as publisher articles and rejects failed/mismatched/consent/homepage capture destinations. It preserves recorded URLs, source bodies and human decisions. Initial 112 focused checks pass; desktop/phone, final CI and release review remain. The feed stays metadata-only; opaque wrappers with no existing resolution still require publisher navigation. This does not close TD-122 or source/body availability and fidelity review.

### November 3 — TD-122 empty declaration preparation

[The empty-declaration child](EMPTY-DECLARATION-PERFORMANCE-REVIEW.md) skips only base-parser paths that cannot contain an existing declaration. The isolated prototype preserves all complete typed outputs/HTML across eight fresh processes, with modest variable gains. All 294 affected checks pass. No grammar, source, canonical identity, human decision or cache change; final current-code acceptance remains. Frozen #483 retains its separate approval scope. TD-122 stays open.

### November 3 — News refresh finalization after optional tagging failure

A live scheduled refresh completed source capture but optional semantic tag
classification raised a provider quota/auth error. The collector exited and
released its lease; the News status stayed `running` because completion and the
run receipt were written after the unhandled optional step. This also blocked
a release drain without an active collector. The bounded repair finalizes the
useful capture as partial, retains its story count and existing classifier-job
failure, and writes the normal completion receipt. Collection failures still
fail; there is no paid retry, provider/configuration change, data migration or
review promotion. Separate final tests and release approval remain required.
The provider's exhausted quota is an operational dependency, not repaired by
this code. TD-122 cold catalog work remains open.

### November 3 — TD-122 live #490 and rejected follow-ups

Approved performance #490 is independently live at `3ffe5bad`, exact reviewed
head `10d49757`. All four checks /6,324 tests, desktop/phone and fresh isolated
preservation pass; five accounts, 65 profiles, 10,540 existing JSON records,
four databases and 1,115 research files remain with zero data changes. Its
necessary-syntax guard gives modest complete-workflow gains on the tested copy;
Company cold loading is essentially flat. The approval is fulfilled.

[The current investigation](COLD-CATALOG-INVESTIGATION-2026-11-03.md) records two
rejected source-index variants and a rejected exact identity-filter reorder.
The latter passes 605 affected checks and preserves all 24 complete responses,
but its 0.7–1.3% workflow differences do not justify slower visits after new
news. Its runtime/test edits are archived and reverted. No new cache, matcher,
source filtering, provider call, data write or human decision is introduced.
TD-122 remains open; source/catalog/photo/Map and independent recall review
remain separate unfinished requirements in this mission.

### November 4 — source-scoped collection handoffs

[The comparison follow-up](REFERENCE-COLLECTION-CROP-HANDOFFS-2026-11-04.md)
closes the missing strawberry/raspberry/blackberry queue action on the existing
Coverage page. Checked source species separate raspberry/blackberry namesakes;
unknown and mixed taxonomy remain visible and held. Individual additions are
weak unreviewed leads; existing edits/rejections, source references and old
blueberry IDs remain. No schema, canonical catalog, source import or human
decision changes. CAT-01/CAT-02/TD-116 remain open for original-source depth,
independent human recall and actual identity/rights/photo decisions. TD-122,
fresh private rehearsal and separate release acceptance remain open.

### November 4 — TD-122 further prototypes excluded

The current-head profile and two complete-output prototypes are recorded in
[the cold-load investigation](COLD-CATALOG-INVESTIGATION-2026-11-03.md#november-4--current-head-calculation-and-source-loader-probes).
Owned candidate construction has uneven Windows results; the bounded Linux
source-loader cache regresses Company-first total and both cold medians. Neither
becomes an application change. Tested platform #500 and source-only #498 retain
their separate fresh-private and release gates. TD-122, broader catalog/source
quality and human source/name/rights/photo/Map decisions stay open. Live #490 is
unchanged; no new provider request, backup cleanup or deployment occurs.

### November 4 — shortlisted crop compatibility

[The isolated identity follow-up](IDENTITY-SHORTLIST-PERFORMANCE-2026-11-04.md)
applies the existing crop compatibility rule after name/registration/token
lookup, retaining the unchanged matcher and wrong-crop exact-name fallback.
The production-copy prototype preserves all 24 complete responses and 25,633
input files across eight fresh processes, including an in-memory new article.
Measured three-page workflows improve 6–7% relative to reviewed #506; cold
first visits remain about five seconds. The prototype passes all 276 existing
identity-oracle checks, and the actual file passes 288 identity/batch checks.
One workflow replicate regresses, so further counterbalanced samples are pending.
Full CI and separate release acceptance
remain required. This does not change frozen #506, live data, review decisions,
source scope or any provider configuration. TD-122 remains open.

## Collection settings review checkpoint — 2026-10-26

- **TD-COLLECTION-UI-001 (open):** the new `/settings/collection` editor holds the shared collection lease and checks per-entry revisions; older `/sources` mutations and optional legacy polling still use whole-registry writes outside that lease. Source snapshots are now atomic, but a full migration of legacy writes to one transaction service remains open. Keep the legacy poller disabled and use the new editor. See `COLLECTION-SETTINGS-V1.md`.
- **TD-COLLECTION-UI-002 (open):** account authorization remains the existing shared analyst/authoring model. A read-only viewer role and per-account collection-editor permission are not implemented. The editor uses authentication, authoring checks and expiring session-bound form tokens; these do not constitute role-based authorization.

- **TD-COLLECTION-UI-003 (open):** explicit historical backfill is bounded to scoped builder monitors, Perplexity Search, five-year ranges and twenty staged articles per run. Raw legacy/default monitors require a new scoped monitor; no automatic conversion or second historical provider is implemented. In-process background tasks persist run progress but do not resume after restart; interrupted status becomes visible after twenty minutes, with acquired drafts preserved. A resumable worker and broader historical-provider coverage remain future work. The live Floricane sample's acquisition path now works; this does not establish complete historical recall. See KEYWORD-MONITOR-BACKFILL-V1.md.

- **TD-SOURCE-DEFAULTS-001 (open, October 27):** pre-deployment default audit found deterministic starvation in the six-host official News path (three fixed hosts then first three alphabetically), divergent Source registry/live specialist catalogs, and 33 enabled legacy keywords without modern discovery adapters. Portuguese/Polish additions also require shared query, screening, tagging, backfill and retrieval crop-alias support. The audit proposes eight English monitors plus two language-dependent monitors and targeted primary-program sources; none were activated. Source-level production yield is not measured in this worktree. See DEFAULT-SOURCE-AND-KEYWORD-AUDIT-2026-10-27.md.


October 27 TD-SOURCE-DEFAULTS-001 implementation update: starvation, divergent breeder feed wiring and misleading enabled legacy-keyword status are repaired in the review candidate, with ten scoped monitors and shared Polish/Portuguese processing. Production yield remains unmeasured. Direct InHort access, exact Embrapa publication-date extraction, representative native-language precision, incremental full-body/development recall and non-Google primary paths remain open. The paired snapshot adds mostly historical metadata candidates; two additional recent candidates did not produce a confirmed full-scope readable article. The Google parentheses regression was fixed and tested. See DEFAULT-COLLECTION-REPAIRS-V1.md. No deployment.

TD-COLLECTION-UI-003 scope update: the ten new scoped defaults now support historical backfill directly as well as custom builder monitors; raw legacy defaults still require an explicit scoped monitor. Advanced backfill enforces Boolean alternatives on captured bodies. Existing one-provider, five-year/twenty-article limits and non-resumable background-worker debt remain.


TD-SOURCE-DEFAULTS-001 native follow-up: fixed the demonstrated Polish headline/adjective region false negative and Embrapa news-header publication dates, with scoped parser and negative regressions. Four actual older native articles now stage as pending review in the isolated preview, including the previously rejected Pola/Soten page and undated Fênix recommendation. Native Polish capture is demonstrated on Jagodnik/Kobieta w Sadzie, not the still-blocked InHort portal. Other date templates (including publication-library metadata), broader inflections, current-week yield, access limits and the Expointer body-extraction mismatch remain open. Capture cache versioning prevents pre-fix undated captures from masking the repair. See DEFAULT-COLLECTION-REPAIRS-V1.md. No deployment.


**TD-VARIETY-SOURCE-PARITY-001 (open):** primary website information still exceeds structured variety profiles. The current checkout has 64 catalog identities, 33 without structured trait rows, and no readable bodies in its 1,272 stored published source records (private pending/captured sources are separate). The isolated search preview omitted the existing public variety corpus and portfolio imports; that fixture gap is repaired. Private profile source details now expose stored/captured text and missing-body gaps without approving claims or links. Complete primary-page/technical-sheet acquisition, native explicit-name intake (G-Viva/Pola/Soten diagnostic), structured reviewed field coverage, source freshness and independent source-to-profile parity remain open under the existing catalog-comprehensiveness mission. See VARIETY-SOURCE-PARITY-AUDIT-2026-10-27.md. No deployment.

TD-VARIETY-SOURCE-PARITY-001 follow-up: fixed 33-profile acquisition adds 138 unreviewed, cited source-detail rows visible in authenticated profiles. 26 real profiles have substantive source descriptions, Arana has limited qualitative information, four retain explicit identity/source holds and two are excluded demo identities. The canonical trait-gap count remains 33; source-note display is not review approval. Fixed dated imports require deliberate refresh; automatic monitoring, complete technical-sheet coverage, pending identity reconciliation and trusted claim review remain open. Bonita's pre-existing PP25,358 reference is unrelated and needs reconciliation; it is excluded from the notes. See the audit's fixed-sample follow-up. Deployment remains held.

TD-VARIETY-SOURCE-PARITY-001 cleanup checkpoint: the two fictional varieties and their related fictional organizations/articles are now isolated test fixtures, leaving 62 real varieties, 1,269 published source records and 31 canonical trait gaps. The same 138 pending source-note rows remain. The reviewed cleanup and sheet styling are local/draft only; persistent deployed stores must be checked during an approved release. No new production-data write or trust promotion occurred. See VARIETY-SHEET-AND-SEED-CLEANUP-V1.md.


TD-VARIETY-SOURCE-PARITY-001 October 27 workbench follow-up: user-authorized admission of 432 source-backed proper names raises the catalog to 494 and the canonical trait-row gap to 463; 693 audit candidates remain held. This is identity admission from dated existing source snapshots, not universal website re-verification or claim approval. Saved analyst column/filter state, cited full-source keyword matching, reversible catalog removal and explicit in-app web/Ask Berry research address workflow gaps. Complete breeder/technical-sheet acquisition, current official rights, refreshed awards/news coverage, disputed identities and reviewed structured traits remain open. The 138 source-note rows remain pending across 31 profiles. Merge/deployment remain held. See VARIETY-SHEET-AND-SEED-CLEANUP-V1.md.


TD-SEARCH-001 October 30 continuation: 395 pooled judgments and ten comparable Google captures remain missing. Semantic review covers all 72 frozen replay quotations but flags 13 issues; this is not semantic acceptance or source-truth certification. Development-query source-ownership, cross-crop, licensing-intent and Raspberry Pi homonym repairs are documented in SEARCH-RESEARCH-QUALITY-V1.md. General entity precision, trial geography, conflict handling and the broader mission remain active. Deployment remains held.


TD-SEARCH-001 October 30 resolution checkpoint: all 13 frozen replay citation contexts are handled for regenerated reporting, including four replacement passages, one background reclassification, one irrelevant-candidate exclusion and seven withheld quotations. The conflicting source remains on a quote hold, not truth-approved. Rebased onto canonical 3b0b4acc retaining its photo/coverage/navigation safeguards and verbatim guide. There are still 376 unjudged pairs, ten non-comparable original Google queries, fresh blind holdouts and broader mission acceptance work. Final-head full CI and user review remain required; deployment remains held. Historical snapshots/exports are not rewritten.

TD-SEARCH-001 November 2 continuation: reconciled current canonical 7fa7dd53 without replacing its guide or newer comparison/patent-research features. Fifteen additional judgments leave 361/516 pooled pairs unjudged; nine new annotations inspect originally unversioned source rows against later public content, explicitly not a fresh contemporary comparison. Ten comparable Google captures, fresh blind holdouts and broader precision remain open. Primary university documents strengthen the Immaculate negative quote hold; formal release, public availability and later technical publication dates remain distinct. All 13 original reporting dispositions replay unchanged with zero quotation-fidelity failures; no trusted claim is promoted. Prior-head full CI passed; new exact-head CI and review are required. No merge/deployment.


TD-SEARCH-001 November 2 blind evaluation: 184 new historical grades bring coverage to 339/516; 177 remain unassessable with explicit access/date dispositions. All ten capture gaps now have separate same-day candidate/Google comparisons plus two anchors/eight fresh queries on frozen 39ce1ed5. Fresh grades 203/316, 113 unknown; parity remains UNVERIFIED. Candidate pruning precision 0.40 versus Google 0.60 and UK primocane trial direct hits 2 versus at least 4 establish regressions. Seven new semantic report-context flags remain despite 36/36 quotation-fidelity checks passing. No post-holdout tuning, source-truth approval, merge or deployment. See SEARCH-RESEARCH-QUALITY-V1.md and new metadata for exact limitations; same operator acquisition/judging is not independent human adjudication.

TD-SEARCH-001 November 3 UTC recovery: legitimate Europe PMC open copies and publisher Crossref deposits recover material for 37 inaccessible URLs/41 query-source pairs. Inspected abstract-scope supplements do not rewrite sealed full-text judgments. Known seven-context regression replay now has two dated-study background passages, one source-owned replacement and four withheld quotations; 26 quotations over 20 queries pass fidelity. Exact identity, copy scope, unknown-date handling and saved-workspace provenance are enforced. General source access, observed comparative precision, new unseen acceptance questions, provider-neutral integration and broader variety source parity remain open; no merge/deployment or trust promotion.


TD-SEARCH-001 November 3 follow-up: all 314 fresh source units dispositioned (231 graded/94 unknown pairs). Twenty real comparable Google captures and 16 prospective questions are preserved; aggregate parity/nDCG/event coverage remain unverified. Five new quotation contexts handled in v11: four withheld and one review moved to background; 17 inspected quotations pass exact fidelity with zero open contexts in this replay. Source-copy label/provenance auditing repaired. UK trial precision and remaining access gaps remain explicit. Current-head full CI and user deployment review remain required; no trusted writes or merge/deployment.


TD-VARIETY-SOURCE-PARITY-001 November 3 recovery: ten new pending source-detail rows from four primary sources bring the fixed import to 148 rows. Twilight breeder-card units are unknown; Victoria robotics observations retain technical limits; Zara’s conditional CFIA coded dossier conflicts with the prior comparison; BK 6-13 retains an unresolved patent identity bridge. All four holds and canonical trait gaps remain. No trust promotion or deployment.


TD-SEARCH-001 November 3 UK repair: registered country aliases now supply one bounded discovery variant, and multiword country tokens no longer preempt the trial-location check. Post-inspection UK diagnostic improves from two to six inspected direct top-ten sources (one unknown); AHDB recovered as rank-11 verification lead. Frozen acceptance unchanged, aggregate parity unverified. Cumulative paid search 127/128; warm rerun zero. Full CI required on final head; deployment held.

TD-SEARCH-001 final evaluation preparation: measured extraction omitted article-owned list/table results and stopped after 24 paragraphs. The bounded reader now retains up to 96 passages, ordered captions/cell boundaries and owned list items, excluding navigation/recommendation tails. Topic capture cache version advances; partial captures stay partial. Sixty-five focused reader tests pass. A separate final evaluation must assess this candidate without rewriting earlier seals. Full CI and deployment review remain required.

TD-SEARCH-001 final source/citation follow-up: a separate retry of 94 inaccessible source URLs yields seven new source-scoped assessments; 87 original query/source pairs remain unassessable. Frozen candidate 83b6f779 completes twenty questions with fourteen prospective holdouts using 43/64 permitted provider requests; warm runs make zero. All forty quotations pass fidelity, while manual semantic inspection flags one unnumbered dated bibliography and one mixed-product trial context. Post-inspection safeguards remove the reference, add a conservative negative scope hold, and apply registered trial-location checks to evaluation wording (v13). This follow-up is not a replacement blind score. Broader comparative acceptance and human trust review remain open; deployment held.

TD-VARIETY-SOURCE-PARITY-001 final primary-table recovery: newly readable OSU technical tables add twelve explicitly regional pending rows across twelve raspberry profiles. The same bounded import now contains 160 rows over 42 profiles, with four identity holds unchanged. Exact canonical-name matching only; no new aliases, traits, rights, or footprint approvals. Overall catalog still has 494 varieties; complete breeder/patent/award parity remains unverified.


TD-SEARCH-001 November 3 parity continuation: v14 recognizes longer registered cultivar-code prefixes and uses an existing spaced/hyphenated alias for one bounded discovery variant, preserving literal quotes/exclusions and ambiguous identities. Patent offspring titles cannot borrow parent-code traits. Exact publisher-host preference breaks otherwise equal date/scope ties only. Official Crossref deposited abstracts and exact ISHS article-number copies provide explicit abstract editions when primary text is unavailable; citation-only metadata, denial pages and truncated active scripts are excluded. Eighty-eight focused tests pass; a separate frozen comparison and exact-head full CI remain required. Aggregate Google parity remains unverified; deployment held.

TD-VARIETY-SOURCE-PARITY-001 November 3 primary release expansion: seven clear Arkansas breeder names are admitted under the user’s standing identity-only authorization, bringing the catalog to 501. Prime-Ark 45 remains held by the coded-name guard. Thirty-eight additional pending detail rows cover twelve profiles (54 profiles/198 rows total); four previous identity holds remain. Caddo/Freedom release-year disagreements, Eterna’s single exceptional record fruit, German Glen Carron examination conditions and Malling Ace disease limitations remain explicit. No aliases, trusted traits, current rights, growing footprints or Source approvals are inferred. Complete variety coverage remains open.


TD-SEARCH-001 November 3 provider recovery: an actual HTTP 401/insufficient-credit interruption is handled by a disclosed, credit-free metadata fallback (Europe PMC, Crossref, Google News RSS and already registered primary identity URLs). A credential-scoped five-minute circuit avoids repeated primary requests; successful fallback caches preserve the partial-coverage warning and warm counters become zero. Dates become scholarly publication filters, not bibliographic words. Source captures still require the original quote, exclusion, crop, identity, disease/intervention and research-geography scope. Trademark marks no longer turn into literal TM name tokens; bounded 2,400-character owned windows preserve complete scientific abstracts without joining unrelated paragraphs. Eighty focused tests pass. Consumed-question follow-ups are separate from sealed blind comparisons; aggregate Google/event parity remains unverified. Deployment and trust approvals held.

TD-VARIETY-SOURCE-PARITY-001 November 3 recovered-profile follow-up: primary CFIA/WSU/OSU sources support three additional identity-only names (Glen Dee, Cascade Delight, Autumn Bliss; 504 catalog records). Five additional profiles receive sixteen pending rows (59 profiles/214 rows total). Cascade Delight disease wording differs between sources; Autumn Bliss row versus per-cane yield, German examination conditions, Aurora historical origin and Malling Champion versus Allure scope remain explicit. Four prior identity holds and coded-name reviews remain. No reviewed traits, aliases, rights, roles or growing footprints approved. Complete source parity remains unverified.


November 3 research-panel continuity: the existing variety/company public-search panel now shares the same disclosed credit-free fallback as topic research. GET remains inert, only the entered public query is submitted, results remain unreviewed and no canonical record is written. Five focused route tests pass. Full exact-head CI and user release review remain required; deployment held.

November 3 final citation replay: a published Glen Dee breeder attribution conflicts with the official CFIA variety account. Negative quotation holds cover the inspected Europe PMC and PMC editions; the source remains a visible verification lead and unrelated experiments are not adjudicated. The public entity-research panel uses a distinct route after canonical imported-patent research introduced a URL collision. Full final-head CI and broader source/event/Google parity remain required; deployment held.

November 3 credit-free follow-up: discovery reuses validated, attributed technical-profile citations as scoped URL leads, excluding identity-held and removed entries. The lead set and identity URL participate in cache identity. Readable undated NCBI HTML can use an exact, identity-checked official JATS edition with a complete publication date; unknown dates are not guessed. Eleven additional university-backed profiles add 26 pending rows (70 profiles/240 rows); four identity holds and 473 canonical trait gaps remain. Full-web Google parity is still unproven. A new frozen cohort and current-head CI are required; deployment held.

November 3 closeout continuation: v17 enforces licensing operation and geographic context, specific experimental interventions, and document-format intent without requiring the words technical sheet in the source. Saved reports recheck intent before quotation. Four prior licensing-context flags are withheld in regenerated reports, preserving frozen historical artifacts. Existing explicit published entity citations become discovery leads; OpenAIRE Graph v4 adds a disclosed credit-free metadata/repository lane under its anonymous request allowance and a conservative process budget. Partial-route results cache briefly; total outages remain retryable. Exact DOI editions group as the same work, without inferring independent corroboration. CFIA explicitly supplies Victoria/DrisBlackSix identity and trial context: 70 profiles / 243 pending rows, three identity holds. Human trust review, independent comparative adjudication and measured Google parity remain open. Deployment held.

November 3 named-sheet continuation: registered primary catalogs now expose a bounded set of exact-name, same-host links, prioritizing PDFs without recursive crawling or guessed URL rewrites. Source-page failures remain explicit and use a short retry cache. Breeder requests require local breeding/origin context, not image captions. Trial-location checks retain their narrower location grammar; future assessments for a market do not establish a trial there. EPUB/ZIP bytes remain an explicit unsupported-format gap instead of article text. Earlier frozen comparisons are preserved as failed acceptance samples, not relabeled as success. Full candidate CI and renewed comparison remain required; deployment held.

November 3 final scope replay: the fresh frozen credit-free comparison remains below Google and is preserved unchanged. Contextual inspection additionally found a potted honeybee experiment borrowing the word field from field capacity, and a proposed field evaluation presented as background. v18 requires requested bumblebee context, excludes field-capacity wording as a field site, and withholds proposed field work from completed-experiment quotations. This is a post-evaluation engineering repair, not a replacement blind score. Canonical 3ffe5bad is reconciled with both documentation histories and the guide preserved. The selector preservation test retains its exact 18-name increment and every prior candidate key across authorized catalog admissions. Final full CI remains required; deployment held.

November 3 known-case follow-up: v19 recognizes bounded main-season/day-neutral cultivar descriptions and reconstructs explicitly numbered proceedings abstracts across up to three contiguous PDF pages, ending at Keywords. It does not join adjacent abstracts or mutate original captures; derived section/page locators remain hash-auditable. This repairs the inspected Alice wording and Promyk continuation gaps, with regression tests for people, other crops, incomplete abstracts, missing pages and adjacent trials. These consumed-case repairs do not replace failed blind parity judgments. Publication-date precision, inaccessible sources, unresolved identities and broad variety depth remain open; deployment held.

November 3 fresh diagnostic: the sealed 310b35a3 four-variety sample remains below Google even under optimistic unknown bounds (app P@10 2.5–7.5%, Google 12.5–72.5%). Post-unmask source research supplies qualified manual profile notes but does not repair general-web coverage or blocked automated acquisition. Full-source tables can be absent from short captures while public research access exposes them; retain this extraction/access limitation and do not count metadata-only sources as quoted evidence. Exact-head CI is required for the subsequent data follow-up; deployment held.

November 3 strict credit-free continuation: Mwmbl anonymous general-web metadata, advertised same-host WordPress search, local public-reference condition leads, direct Crossref abstracts and partial SIDOF table extraction address inspected acquisition gaps. Private cross-query FTS5 body reuse preserves source hashes, dates and unreviewed status; it is not a canonical archive and never seeds from evaluation pools. Research gateway Perplexity calls are disabled by BIOS_RESEARCH_CREDIT_FREE_ONLY=1. Anonymous quotas, sparse indexing, source access and unknown dates remain real coverage limits; no provider credit purchase or bypass is authorized. Three ambiguous identity holds remain valid review dispositions. Pending profile details are 75 / 261 rows with distinct Ervin introduction/licensing events. Prior failed parity evaluations remain frozen. Current-head CI and fresh comparison must be reported honestly; deployment held.

November 3 post-seal source-registry repair: exact public company/program citations and existing attributed gene-editing import URL/title metadata become discovery leads. Pending claims retain review status, and crop-unassigned companies require crop-bearing citation metadata. Public nested evidence paths are indexed without guessing identities or URLs. The sealed 24-query benchmark still fails broad parity; this repair must not retroactively change its score. No canonical trust/domain schema changes; deployment held.

November 3 quotation-context repair: v21 adds source-passage condition checks for breeding, foliar calcium/firmness, chilling/flowering, root rot, nighttime and postharvest leakage. The frozen 24-query diagnostic exposed these leaks; its score remains unchanged. New assertions test both rejection of unrelated paragraphs and preservation of positive source wording. Existing public company/program citation backlinks are discovery-only; no trust promotion. Exact-head CI and final review remain required; deployment held.

November 3 region-scope closeout: explicit geography now constrains ordinary breeding/catalog questions, without requiring a trial when none was requested. Names embedded in an explicitly requested organization or cultivar do not become separate region restrictions. Related outside-region sources remain verification leads. This closes a diagnosed scope leak, not the independent general-web recall gap; deployment held.

TD-GLOBAL-WATCHLIST-001 (November 4, 2026): Global Watchlist reuses the September 15 spreadsheet transcription with its unreviewed_import status. The original workbook or independently verified transcription, formal tier definitions and any more recent scoped assignments remain missing inputs. Regional/effective-date scopes are preserved by the repeatable import; mixed scopes remain unassigned rather than silently choosing a tier. Private source-association corrections are durable overlays, not edits to reviewed Fact statements or capability judgments. See docs/missions/global-watchlist-20261104/HANDOFF.md. No new source coverage or maturity claim is made.

November 4 source-intelligence #508 release: canonical `00adb635` deploys bounded selection fairness and narrow Spanish blueberry-industry relevance. All four exact-head checks pass (6,675 passed / 11 skipped); corrected offline proof reads/hashes all 26,281 snapshot files as app UID. Fresh release backup and 16 live checks preserve 4,552 data files, four databases, photos/private files and 1,268 varieties. News timer/selector retained; no new recurring media/STT activation, provider spend, trust promotion or new canonical Source/data records. Real transcript Readers remain available; audio word accuracy, broader destination capture, manual production collection canary, Exa allowance, linked-page Reader and sealed analyst outcomes remain open. Earlier failed comparisons are unchanged. See [release #508](SOURCE-INTELLIGENCE-RELEASE-508-2026-11-04.md).

November 4 owned-portfolio calculation follow-up (TD-122): a separate local draft prepares one owned catalog per pure portfolio rebuild while retaining the original matcher, ordinary per-lookup freshness, human decisions and existing complete-input memo. 610 affected checks pass; complete public-data output comparisons and counterbalanced workflow confirmation are retained in [the validation note](OWNED-PORTFOLIO-CALCULATION-PERFORMANCE-2026-11-04.md). Individual visit timings vary; no private/live latency or release acceptance is claimed. This does not modify #514’s frozen staging head or grant image-transfer, merge or deployment approval. Keep TD-122 open.

November 4 production source checkpoint: the backed-up manual Business of Blueberries canary now passes after #507: two current description-only podcast drafts, zero duplicate drafts on repeat, historical backlog suppressed. Strict root/app-UID inventories cover 26,306 before / 26,314 after; all 4,552 canonical files, 1,754 prior drafts, private media/account/review state and four logical databases preserved. Existing News selector/timer retained; no recurring/STT/model/paid activation. First recovery stop was only a byte-identical SQLite SHM timestamp; read order corrected without weakening coverage. New-draft presentation, browser/profile/report capture, exact episode binding, video staging, audio accuracy, provider allowance and sealed outcomes remain open. See SOURCE-INTELLIGENCE-MANUAL-CANARY-2026-11-04.md.

November 4 source presentation follow-up: authenticated live HTTP verifies both new podcast drafts in the same unfiltered All-media corpus, exact-title searches, Podcasts filter and description-only Readers; first-page absence is newest-publication pagination, not format exclusion. Draft hashes/reviews unchanged. Native Chrome was signed out, so visual acceptance remains open. Existing News capture separately reports incomplete article-tag updates while retaining prior tags; retain this degraded-state observation, refresh release snapshots after the continued News worker, and do not label it a podcast-canary failure. See SOURCE-INTELLIGENCE-MANUAL-CANARY-2026-11-04.md.


November 5 source-intelligence capture checkpoint: native production feed/filter/transcript acceptance is complete. A real local browser capture exposed clock text contaminating transcript quotes; the candidate preserves spoken wording, code-point offsets, transcript version/language and time-cited evidence/export. Three corrected real captures and both recording reopen checks pass; 51 focused regressions pass. Four-file production owner repair remains explicitly awaiting human permission after automatic approval review rejection; no repair, new deployment, recurring collection/STT or paid routing occurred. Company Related research and the explicitly associated Biloxi pending-publication profile entry also pass native review. Audio accuracy, standalone Reports flow, linked Reader, Exa allowance and fresh sealed outcomes remain open. See [capture review](SOURCE-INTELLIGENCE-CAPTURE-REVIEW-2026-11-05.md).


November 5 bounded blog/feed continuation: registered UF blog Source observed 104 sitemap entries, persisted only two discoveries and one thin unreviewed local draft; both body acquisitions were unusable and the repeat added nothing. All 3,446 prior protected fixture files were preserved; production untouched. Real browser review exposed and the candidate corrects declared Blog publisher classification and a dropped saved-passage exclusion marker in streaming previews. The Blogs filter now includes UF and a retained historical InvestChile blog; the video feed excludes saved excerpt duplicates while retaining workspace/profile captures. 89 focused regressions pass. Publisher presentation download is retained as an open linked-document case, not verified full-text acquisition. See [capture review](SOURCE-INTELLIGENCE-CAPTURE-REVIEW-2026-11-05.md).


November 5 approved source-file ownership repair: exactly four new podcast discovery/draft files changed UID 0 to 1000 under explicit human approval. Fresh hashes, groups, modes, modification times, sizes, inodes and unreviewed decisions were preserved; app UID read/write access passes for all four. Durable before/after receipt is sourcegap-canary-owner-repair-20261105T161521Z. No other owner, data, account, review, collection, model/STT or recurring setting changed. #517 remains undeployed and must reconcile the separately approved #516 release before fresh private preservation testing and exact-head CI. See [capture review](SOURCE-INTELLIGENCE-CAPTURE-REVIEW-2026-11-05.md).

TD-GLOBAL-BERRY-LANDSCAPE-001 tracks outstanding role and legal-territory checks for sparse markets and current licensing terms. Hosted reconciliation and analyst publication decisions are pending. Company-specific Strategy Review assessments require approved internal capability inputs.

November 11 News recalibration: production metadata confirmed incidental name collisions and broad sustainability bypasses on the default first page. The correction requires a source-grounded berry subject, preserves explicit adjacent-topic access, provides offline English title/summary presentation and replaces repeated generated-photo fallbacks with publisher placeholders. Remaining gaps include machine-translation semantic validation, unsupported languages, article-body translation and the prospective pilot's unmeasured final recall/precision/latency gates. See NEWS-RELEVANCE-RECALIBRATION-2026-11-11.md.

November 11 News visual coverage: bounded scheduled recovery checks 12 missing publisher thumbnails across 108 eligible records per run. A 24-photo local reference catalog records public-domain/CC0 source designations, creator credits, frozen license-page revisions and image SHA256. Crop/topic selection and page-level diversification replace empty photo panels while preserving real publisher images and human trust decisions. Publisher access barriers, additional context categories and per-file rights re-review remain open. No discovery/recall upgrade is claimed from image availability. See NEWS-VISUAL-COVERAGE-2026-11-11.md.


November 11 global News expansion: 26 additional publisher metadata routes extend the existing rotating lane to mainstream desks and regional outlets in Huelva, Morocco, Chile, Peru, Colombia, Quebec, British Columbia, Germany, New Zealand and India. Arabic/German crop recognition and native price/season wording address measured filtering gaps; multilingual recipe exclusions remain. Collection Ops separates raw candidates from retained leads, without asserting event recall. Stale WSJ RSS and blocked Hespress/RNZ direct feeds remain inactive. Independent pilot scores, original-link/body acquisition and global public-record coverage remain open. See GLOBAL-NEWS-COVERAGE-EXPANSION-2026-11-11.md.


November 11 local News translation integrity: actual global-expansion output changed source quantities, crop terminology and a place name. Six public presentation-cache corrections are audited separately from trust. Source-conserving local validation now checks numeric values, percentages/currency markers, controlled berry terms and regional place names before cache admission and cached display; unsafe output retains the original as pending. Existing originals/cache contents remain unchanged by read-time checks. Full semantic accuracy, unsupported languages and body translation remain open. See NEWS-LOCAL-TRANSLATION-INTEGRITY-2026-11-11.md.


November 11 global News product ambiguity: actual live stock-token and decorative shelf-paper false positives are excluded by shared deterministic discovery and News screens. Existing retained records receive the same projection correction without URL/publisher blacklists or trust mutation. Agricultural packaging, traceability and robotics controls remain eligible. Broader consumer/SEO precision remains unmeasured. See NEWS-PRODUCT-NOISE-CONTROLS-2026-11-11.md.


November 11 material-event recovery: shared source-metadata screens now recognize labor enforcement, wage protections, irrigation restrictions and explicit food-recall actions. The consumed Australian blueberry labor case was discovered but hidden by News; recovery must retain the failed pilot observation. English/French official Canada food-alert routes expand the priority lane to 48, with current transport/dated entries verified and zero current berry hits. The shallow feed window, archive completeness, original-body retrieval, other languages and independent gate scoring remain open. See NEWS-MATERIAL-EVENTS-2026-11-11.md.


November 11 retained News source links: the stored Greek strawberry story contained both FreshPlaza and HortiDaily URLs, but the read-only metadata preview omitted discovery_urls. Preserve bounded link metadata, expose safe distinct additional URLs with an explicit independence limitation, and retain grouped URLs across refreshes without discarding raw tracking provenance. This restores access to consumed source metadata; it is not new discovery or independent recall credit. Original-body and archive acquisition remain open. See NEWS-RETAINED-SOURCE-LINKS-2026-11-11.md.


TD-BRAND-MEDIA-001 (November 11, 2026): Retained social references are not a
display-ready packaging cohort. The approved private production snapshot has
631 live records and 396 reference-only attachments; no stored objects. Its
two-company shared media pass skips 249 expired records and has 18
unclassified references, 15 exact historical official-account matches and zero
display-eligible images. Usage qualification, image inspection, permitted bytes,
unexpired source/deletion refresh and fresh provider allowance remain open.
The active experience-consolidation DetailHost has no Brand detail kind; consume
the bounded shared media projection only through a coordinated adapter after a
stable handoff. Official-page JSON-LD extraction is offline; a future downloader
needs resolved-IP/connection validation on every redirect, not only lexical URL
checks. No new provider/production activation or broad coverage claim. See
BRAND-MEDIA-INTEGRATION-2026-11-11.md.

November 11 image-display continuation: following the user's direct instruction,
the private preview displays two actual company logos and three visually
inspected Driscoll's pack images from verified official sites. Five image loads,
expansion and Compare pass; 311 affected tests pass. No paid API, image-object
cache or production change. Retained Facebook URLs return HTTP 403; fresh
social image acquisition and coordinated new-app integration remain open.
Reference-display requests preserve unresolved policy metadata and do not add
cache/export grants. The older zero-image counts above describe the social-only
snapshot, not this working official-site reference display.

November 12 public-record acquisition debt: STIPS summary metadata now resolves an observed Serbian raspberry/blackberry crop miss, and the free FSA adapter preserves structured product names behind opaque recall titles. Three verified direct transports join the existing bounded rotation; this is not archive-complete coverage. RappelConso exposes only 20 current notices, FSA is capped at 100, and STIPS at its ten publisher entries. The 2023 SENASA feed and five zero-yield indexed candidates remain inactive. Fair Work original retrieval, current Latin American records, unsupported Serbian/Vietnamese local English presentation and independent global event/latency denominators remain open. Owners: News collection engineering, News language review and pilot coverage assessment. See NEWS-PUBLIC-RECORD-LANGUAGES-2026-11-12.md.


November 12 document-intake debt: PDF-as-HTML failures and removed statistical tables had discarded material public-record content. Acquisition v5 delegates explicit PDFs to the existing bounded parser, retains page locators/partial status and main-article tables, and recognizes GOV.UK first-publication metadata without modified-date substitution. Old acquisition versions and decisions remain preserved; normal URL idempotency is unchanged. Non-suffix PDFs, scans/charts, archive completeness and crop-in-body-only discovery remain open. Spanish plural trade/campaign/congress filtering misses have source-shaped regressions. Owners: News acquisition engineering and source-language review. See NEWS-PRIMARY-DOCUMENT-RECOVERY-2026-11-12.md.

### TD-BRAND-MEDIA-001 — historical preparation checkpoint, November 11 Pacific / November 12 UTC

Still open. The older social-only and five-image preview counts above describe
their original checkpoints. Five official references are now live; the current
isolated expansion prepares 47 references across 19 of 20 attempted existing
entities, not 47 deployed references. It includes 17 full official logos, one
labelled official Fruitist icon fallback and 29 packaging references (one an
official rendering). All four berries occur in the supported product set.
The wider initial-cohort preparation gap has narrowed; source coverage and live
acceptance are not complete.

Remaining source gaps: Angus has no validated company-logo reference, Well-Pict
has an unavailable official source, and five retail-facing entities have no
qualifying selected pack. The retained Google favicon-proxy candidates were
not called or silently qualified; Good Natured's logo never replaces Angus.
The full 20-ID retained scan found no hidden acquired-image library. At 02:07
UTC November 12, 448/631 real social rows are expired; all media remain
references, with only two unexpired originally verified-account image references
(Fall Creek, unclassified). Fresh eligible social packaging, deletion/expiry
refresh and verified allowance before any metered collection remain open.

The additive seed now permits 100 references across at most 20 explicit known
entities, validates before writes and preserves every existing raw analyst
selection/rejection/primary image and omitted optional field. The final local
47-row repeat creates zero rows; no object cache is introduced. Explicit
reference display keeps formal license/cache/export grants unchanged. Four
external references are bound to exact publisher-page/image pairs, and a
light/dark matte preserves original pixels. No provider/API, subscription,
production collection activation or incremental-spend dependency was added.

Delivery gaps remain: final-head repository CI/full required checks; complete
expanded image-load, source-inspection, scope/focus and continuous-recording
proof; coordinated React DetailHost/Compare acceptance; and the existing fresh
backup, isolated restore/preservation rehearsal and quiesced additive live seed
procedure. Do not copy the private social DB/index or overwrite live logo
overrides, and do not use an old code rollback to rewind newer runtime data.
Focused 228-test and subsequent 59-test seed/template passes are local evidence,
not these release gates. The real retained-post-to-packaging-image acceptance
case remains unproven. Owners remain media acquisition/integration and release
coordination. See [initial cohort](BRAND-MEDIA-INITIAL-COHORT-2026-11-11.md) and
[integration checkpoint](BRAND-MEDIA-INTEGRATION-2026-11-11.md).


November 12 official-listing debt: direct bounded SAG/SENASA metadata discovery closes opaque resolution-title crop misses without relying on a news index. Fixed first-page native crop filters and two-page Peru budgets leave body-only crop mentions, deeper archives, synonyms, document attachments and independent first-public visibility open. Chile latest berry listing remains September 8; do not present checked transport as fresh berry yield. Unknown dates and failed pages remain explicit. Fair Work original transport and Morocco/Egypt positive controls remain unresolved. Owners: News source operations, language review and pilot assessment. See NEWS-OFFICIAL-LISTINGS-2026-11-12.md.

November 12 independent-gap debt: the Fruchthandel correction checks at most four crop-headline links from one homepage. Older articles, body-only crop mentions and changed publisher layouts remain uncovered; missing dates remain unknown. Offline fixtures and consumed Moroccan/German controls are not scheduled coverage or independent gate credit. The VBT excerpt requires normal retained-capture preview regeneration, and Havecon still needs current-runtime schema/dedup/dry-run before operator intake. Exact Polish idiom repair is not broad semantic translation validation. All live cutovers, ordinary scheduled attempts and current projections require release-owner evidence. Owner: News source operations and coordinated release owner. See NEWS-GAP-REMEDIES-2026-11-12.md.

November 12 Landscape layout debt: the existing account sheet contract accepts
40 columns. Wider Portfolio company windows remain fully viewable, sortable,
resizable and reorderable, but their layout preferences are session-only when
that wire bound is exceeded. Smaller exact-membership layouts retain the
account adapter; wider views must never truncate or overwrite them. Extending
account persistence requires a separate compatible server/storage migration.
The company-row roster keeps its existing account persistence at every row
count. Curated logos remain available only for identities with eligible assets;
brand imagery must not substitute for a parent company's absent logo.

### TD-REPORT-NEWS-001 — company news report orchestration, November 13

Implementation prepared; release and real-source acceptance remain pending.
The Company news review preset now reuses saved company lists and bounded
archive/public research inside Report Builder. It retains exact dates,
unresolved requests, per-company outcomes, source snapshots, analyst edits and
versioned refresh, with a native reader and PDF/XLSX exports from the same saved
rows. Deterministic tests and isolated browser checks are implementation evidence,
not proof of live discovery recall. See `COMPANY-NEWS-REVIEW-PRESET.md`.

The earlier capability audit remains a dated baseline: the platform had saved
company lists, inclusive date-window news packets,
archive/public topic research, section-based report drafts, citation validation
and PDF export. Research Desk's five-company
scope limit and topic retrieval/discovery top-N limits do not guarantee coverage
of a large company cohort. Independent event-level coverage diagnosis, reviewed
source/collection repairs, historical backfill and held-out recall testing remain
open. The preset exposes gaps; it does not close collection debt by generating a
report or automatically approving newly discovered sources.

The verified private-catalog release now serves the completed strawberry PDF
and workbook. It closes artifact availability. Reuse existing Research Desk, News Packets,
Workspaces and Report Builder rather than a second report catalog or trust
store. Owner: report workflow engineering. See
`docs/audits/STRAWBERRY-COMPANY-REPORT-CAPABILITY-2026-11-13.md`.

### TD-BRAND-MEDIA-001 — last verified live delivery and reader compatibility, November 12 UTC

The native-app initial-cohort #562 release gates passed on tested code head
`c39f2153`, including all four required CI checks. The 47-reference cohort was
verified live on November 12, including preservation on successor #563, after a
verified 29,528-file isolated restore, add42/preserve5 seed,
29,571 protected-file check and fresh backup. Proxy/timer restoration passed.
Public HTTPS verified 20 typed profiles, 18 logos, 29 packaging source links
across 23 distinct source-page URLs and 41 company-only Compare references.
Browser loads and a 4.8-second continuous
recording supplement the source/focus/historical/matte checks. The historical
preparation entry above no longer describes the deployment state.

Keep this item open for source gaps and compatibility: Angus lacks a selected
company logo, Well-Pict's official source is unavailable, five packaging targets
remain review-needed, and retained-social-post-to-pack delivery plus verified
free/prepaid collection allowance remain unproven. The current canonical React
company DetailHost/Compare/roster adapter and `background` support are
implemented. React Brand-detail acceptance remains separate from the dated
native HTML Brand profile checks. No new provider, spend, image-object cache or use-license grant is
implied by these native-app results.

Reader rollback debt: optional `Asset.background` requires the #562-era reader.
Older strict readers reject that field and may omit galleries on a code-only
old-image fallback; all stored media records remain. Preserve the records and
analyst decisions, do not strip the field or rewind runtime data. A compatible
reader/migration or explicit rollback acceptance is needed before relying on
such an older image for gallery continuity.

The initial strict private CSP-presence check failed and is retained. The
reviewed header/meta image-policy check found no CSP on all 20 profiles,
matching the pre-release baseline; no application security change was made.
This does not claim newly enforced CSP protection. The Windows-EOL package
failure also remains recorded: canonical Git-blob packaging replaced it while
keeping exact requirements, model, resource, backup and cleanup gates intact.
Explicitly approved 49-entry build-cache cleanup preserved all 297 images,
runtime and models. Neither operation authorizes broader source/data cleanup.
See [cohort](BRAND-MEDIA-INITIAL-COHORT-2026-11-11.md) and
[integration](BRAND-MEDIA-INTEGRATION-2026-11-11.md).

November 13 closeout boundary: keep this debt item open while the delivered
image-display/cohort and company adapter handoff may close after the queued
docs PR's fresh required checks and merge. Historical code CI does not certify
that docs head. November 12 is the last media production check recorded here;
newer [library release evidence](REGINA-REPORT-LIBRARY-2026-11-13.md) and the
[report/library audit](../audits/STRAWBERRY-COMPANY-REPORT-CAPABILITY-2026-11-13.md)
do not supply a fresh media acceptance test. Acquisition owns social E2E,
verified allowance and source gaps; integration/release owns strict older-reader
compatibility; experience owns React Brand-detail acceptance. The tested
Facebook references returned 403, expired sources remain held and remaining
exact-account references were unclassified. No new metered retrieval or runtime
work is authorized by this documentation closeout.

November 13 News metadata debt: two newly frozen reports exposed commercial-market and crop-technology vocabulary gaps across collection and News projection. Shared recognition and picking-consumer parity now have source-shaped collection/display regressions, but production recovery still requires coordinated deployment and exact-link checks. Metadata-only screening still cannot discover every body-only crop milestone, resolve unknown original publication dates or establish source independence. The four held historical cases, deeper/public-record archives, blocked publishers and prospective human/event/time denominators remain open; no definitive/global coverage or new pilot recall credit is implied. Owner: News source operations and coordinated release owner. See NEWS-MARKET-TECHNOLOGY-2026-11-13.md.

### TD-PUBLICATION-VARIETY-PREFILL-001 — preserve deliberate name review

Implementation prepared, pending release. Publication Review's heuristic could
prefill descriptive words as a variety and omit real selection codes. Clearing
the field and saving did not preserve the correction. Unknown names now remain
qualified candidates with source spans and text basis, requiring explicit use or
manual entry. Saved edits and explicit clearing survive reopen. Existing stored
names and human publication/Atomic review gates remain intact. Focused and
integration regressions pass; source capture and event-level recall remain open.
See `PUBLICATION-VARIETY-REVIEW-REPAIR-2026-11-14.md`.

### TD-INFORMATION-001 — legacy information persistence adapters, November 13

The live catalog now unifies stored Evidence, intake and retained web results;
review and confidence no longer gate News, search, research or report membership.
The physical files remain in their existing directories behind that catalog.
Consolidating storage requires migrating all acquisition/review writers,
attachments, source-body references and exact-ID tombstones together, with a
production backup and preservation rehearsal. Do not create a second persisted
master index or silently move production data to achieve a UI cleanup. Existing
specialist review workflows and domain object types remain available. Local
implementation and validation do not constitute a production migration or deploy.
See `UNIFIED-INFORMATION-CATALOG-2026-11-13.md`.

Open News source limitations (2026-11-14): WSJ public business RSS is a current metadata route, not complete publisher coverage or body access. Tochigi listing has nine undated crop leads in the reviewed input; preserve unknowns rather than guessing from filenames/page updates. Full Japanese PDF bodies, verified first-public times and scheduled route receipts remain unproven until separately evidenced. See NEWS-PUBLIC-ROUTES-2026-11-14.md.

November 15 logo-coverage follow-up: a separate five-company source-reference seed now covers verified official marks for Planasa Genetics, Advanced Berry Breeding, Fresh Forward Breeding & Marketing, Fresas Nuevos Materiales and Masiá Ciscar in offline additive replay. This package is not installed in production. Angus HTTP403, ABZ hostname resolution and Marionnet connection failure remain source-access gaps; broader coverage and dated production acceptance remain open. Original media choices, cache/export holds and older-reader compatibility debt are unchanged. See [supplement](BRAND-MEDIA-LOGO-SUPPLEMENT-2026-11-15.md).
