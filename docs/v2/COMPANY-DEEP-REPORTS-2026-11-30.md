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

After the four research stages, one medium-effort editorial stage (3 provider
steps, 6,000 output tokens) prepares the executive summary and visual timeline
from a balanced, bounded selection of retained public findings. Its citations
must match sources already attached to those findings. It cannot introduce a
new source or silently convert an announcement, expectation or allegation into
an established event. Missing editorial output is marked partial. The original
four-stage history format remains readable without changing saved history.

The report design follows the supplied NE17 reference: embedded Montserrat and
Open Sans, teal and berry accents, warm cream details, compact body flow and
clear visual hierarchy. PDF contents entries show actual page numbers and link
to chapter destinations; bookmarks and page-foot return links provide alternate
navigation. HTML provides a responsive contents rail and the same sourced
summary, timeline, detailed findings and reference index. The timeline separates
recorded events, company announcements, future expectations and allegations.
Reference fonts retain their open-license notices and source hashes.
Primary findings use indented bullets beneath strong chapter headings.
Source-supported clarifications have an explicit optional qualification field
or secondary paragraph role, rendered smaller in muted italic type with inset
shading. Material attribution remains in the main finding. Timeline graphics
draw a continuous rail, date markers and event panels, including a dashed
future-expectation treatment; they are not a relabeled bullet list. Oversized
legacy timeline entries paginate without losing text or citations.
Reports use U.S. Letter pages. All generated prose is requested in U.S. English. Visible metadata dates and
full timeline dates use month-day-year order; chronological sort keys remain
ISO. Original official identifiers and source titles remain faithful.
Compact executive findings and comparable short records use two-column cards,
with longer findings retaining a full-width reading measure. The model is
asked for concise labeled statements and fragments, without dropping material
facts or attribution to meet a word target. Secondary notes stay attached to
their finding. Cards collapse to one column on small screens.

Research and synthesis share one versioned editorial standard. New prompts use
natural, concise American English, clear ownership subjects and “as of” dates,
plain terminology in general prose, and labeled English translations alongside
useful original-language captions. Proper names, legal identifiers, source
titles and quoted wording stay faithful. Source labels have readable spacing;
source URLs and identifier values are never rewritten for appearance.

Explicit JSON-escaped newlines separate independent card points. Semicolons and
sentence punctuation never create bullets, so linked clauses, abbreviations
and quoted captions remain coherent. Single statements stay single statements;
the renderer does not capitalize a dangling clause to disguise a bad boundary.
The existing text, source URLs, role and qualification fields are unchanged.
Claims and allegations retain material attribution in their primary finding;
supporting scope notes remain smaller, muted and italic.

Visible single dates, date ranges and seasons use U.S. forms: November 13, 2025;
May 25–26, 2022; June–August 2026; and Fall 2014. A validated timeline range
must begin at its chronological sort key and preserve the source's precision.
Invalid dates, reversed ranges and mismatched first bounds are excluded by the
same source-bound synthesis validation. Stored sort keys remain ISO. Formatting
does not invent a month or day, convert a publication date into an event date,
or change official source wording. Older saved history remains readable without
an on-disk migration or a new research request.

Only structured paragraphs linked to exact provider-native citations are
rendered. Unsafe or generated-only URLs and uncited paragraphs are excluded.
This verifies source-reference membership, not factual correctness. AI-assisted
results retain their unreviewed status and attribution. Claims, allegations,
application-versus-grant status and planting dates must remain qualified in
the prose. No fixed research budget guarantees exhaustive discovery. Restricted
social pages, paid registries and unavailable filings remain coverage limits.
Native sources explicitly referenced by the returned findings are retained
ahead of unused search hits, so the source cap does not preferentially discard
later primary records. A real company identity run exposed and verified this
case: 17 cited paragraphs survive the retained-source cap after prioritization.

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
