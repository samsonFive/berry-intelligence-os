# Company directory deep research reports

The company directory and company profiles now offer **Deep research report**.
This is a separate, private research artifact workflow using the existing
Perplexity background research adapter and finished-report library. It does not
promote claims, alter reviewed intelligence, or send private profile edits,
contacts, article bodies or workspace notes to a provider.

The workspace's global credit-free setting remains in force. Company reports
can use a separately authorized private operator allowance,
`INBOX_DIR/company_report_settings.json` with version 1 and
`allow_research_credits: true`. This affects only this feature's credential
lookup; it never changes the environment or enables other paid routes. Without
the allowance in credit-free mode, the generation action is unavailable and
the server rejects starts before creating a job. The existing report library
remains readable. The November 30 user explicitly authorized this scoped use.

An explicit generation request authorizes four sequential high-effort stages:

1. Company identity, structures and regional registries.
2. Varieties, rights, propagation, nurseries and plantings.
3. People, public professional posts and attributable social material.
4. Commerce, current news, retail material and court records.

Each stage is bounded to 15 provider steps and 6,000 output tokens. A visible
research page checks its existing run every 15 seconds. Returning later allows
the same run to continue. GET requests never call providers. Submission
uncertainty requires recovery of the existing reference; it cannot silently
retry a paid submission. Duplicate form tokens and active-company requests
reuse the same run. Two active company reports are allowed at once.

Only structured paragraphs linked to exact provider-native citations are
rendered. Unsafe or generated-only URLs and uncited paragraphs are excluded.
This verifies source-reference membership, not factual correctness. AI-assisted
results retain their unreviewed status and attribution. Claims, allegations,
application-versus-grant status and planting dates must remain qualified in
the prose. No fixed research budget guarantees exhaustive discovery. Restricted
social pages, paid registries and unavailable filings remain coverage limits.

Completed or usable partial reports are saved through POST into
`INBOX_DIR/finished_reports/`, with immutable HTML and PDF assets and an
additive catalog entry. The existing Saved Reports reader and download routes
serve those files. Downloading does not regenerate research. Each artifact
has its own report ID; a later run creates a new report rather than rewriting
an earlier one. Public static builds exclude these jobs and artifacts.

JW Nexgen's directory identity is a minimal, unverified public catalog record
anchored to official Mexican notices. The authored November 30 company brief
is a separate private report; it does not depend on a provider-generated run.

## Validation and release

Focused tests cover citation membership, lifecycle and uncertainty, revision
guards, isolation, safe artifact rendering and existing catalog preservation.
Required current-head CI, canonical merge, runtime preservation rehearsal and
authenticated production verification are required before describing the
feature as live.
