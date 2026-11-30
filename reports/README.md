# Research reports

Finished research reports are shareable documents for reviewing variety profiles, company developments, commercial context, and unanswered questions. The Regina profile is the reference for variety reports. The standard is descriptive; recommendations, decision gates, and review deadlines belong only in reports explicitly commissioned for that purpose.

Company reports open with an executive summary, clickable contents and a drawn
visual timeline that can stand alone as a quick reading of the important events.
Use strong headings, indented primary findings and bullets; qualifications and
status notes are secondary, smaller, muted and italic, with inset shading when
helpful. Use space efficiently while retaining readable type and source links.
PDFs include actual contents page numbers, bookmarks and return links. HTML
offers responsive internal navigation. Use U.S. English and month-day-year
dates, such as November 30, 2026. Preserve original legal identifiers, source
titles and explicitly quoted foreign-language excerpts. The company research
generator follows the supplied NE17 typography and accent palette, adapted to
this information hierarchy rather than copying its newsletter content.

Company briefs use concise, natural American English. A bullet is one coherent
fact or a clearly labeled value; linked clauses and quoted captions stay
together. In generated report text, only an explicit newline requests a new
card bullet. A semicolon remains part of its sentence. Attribute each dated
ownership interest to its holder and use “as of” for the reporting date. Prefer
plain terms such as “rights holder” and “variety names” in general prose while
retaining precise legal terminology in records and tables.

Visible date ranges follow U.S. usage, such as May 25–26, 2022 or June–August
2026. Use “Fall” in authored prose. Retain the source's year, month or day
precision, distinguish an event date from its publication date, and keep plans
and allegations clearly attributed. Useful original-language captions may
accompany natural English translations labeled as translations. Preserve
proper names, source titles, legal identifiers and direct quotations; do not
change them to enforce a prose spelling preference. Authored labels such as
“Application 135” contain a space before the identifier.

## Standard variety profile

Start with [the variety and commercial profile template](templates/variety-commercial-profile.md). Use four pages when the available material supports that length; add pages when useful detail would otherwise be lost.

1. **Findings first:** a short opening that explains what the variety is, the most relevant known details, and any identity limitation that materially affects interpretation. Follow with a compact evidence-position table and an accurately captioned supporting image when available.
2. **Identity and context:** breeding background, company roles, ownership and rights, agronomic characteristics, and fruit/postharvest information. Distinguish a commercial name from an authenticated cultivar denomination. Keep similarly named crops separate.
3. **Comparisons and open questions:** show relevant varieties side by side using comparable, geographically scoped information. Describe missing information and records that could answer the questions; do not invent performance rankings or decision thresholds.
4. **Research links:** individually clickable citations and source titles, with dates, relevant pages, and a short explanation of what each source contributes.

Use concise headings, bullets, and tables. Expand abbreviations on first use. Keep company roles, acquisition announcements, and completion dates precise. Promotional claims remain attributed claims; missing information is not evidence of absence. Use an industry-neutral viewpoint without assuming a particular client.

Keep retrieval detail, methodology, confidence definitions, excluded identity matches, and repository integration in a separate `research-notes/` document. Qualifications that change how a finding should be understood stay next to that finding. Supporting images must identify their source and whether they depict the subject variety, a comparator, or unspecified material; do not imply that a comparator's patent or retail image depicts the subject.

## Authoring and export

Keep the editable source in `reports/`. Place local images under `reports/assets/`. The renderer embeds those images and the shared stylesheet into the HTML, so the finished HTML needs no network access to display. External citations, image-source links, and video links remain clickable in HTML and PDF.

```powershell
python scripts/render_variety_report.py reports/regina-blackberry-intelligence.md --html reports/regina-blackberry-intelligence.html --pdf reports/downloads/regina-blackberry-variety-profile.pdf
```

HTML generation uses Python's standard library. PDF generation uses the locally installed Playwright and Chromium; export does not install dependencies or retrieve external content. It runs during authoring, not when someone downloads a report.

The supported Markdown subset is headings, paragraphs, unordered and numbered lists, tables, bold/italic text, links, local images, reference definitions such as `[R01]: https://...`, and explicit `<!-- page -->` breaks. Citation groups such as `[1,2,3][R01]` produce three separate source links. Keep table cells and list items on a single source line. Reference definitions require HTTP or HTTPS URLs; local images must remain within the source document's directory tree.

Before adding a finished report to the Reports library:

- Check material statements against their sources and keep the full research notes.
- Render and visually inspect every PDF page for readability, clipped content, and table breaks.
- Confirm the page count and that source, image, and video links survive PDF export.
- Keep the finished PDF and any accompanying Excel workbook under `reports/downloads/` and register only the intended artifacts in the library catalog. Research notes and other working files are not automatically served.

The finished-report library is separate from generated Report Builder drafts. Adding a report does not create trusted Evidence, variety records, assessments, or recommendations, and does not deploy the application.

## Library and direct downloads

In Berry OS, use **Reports & Briefings → Reports → Research reports**. Each report has an in-app reader and a **Download PDF** button. Reports with an available workbook also show **Download Excel**. Downloads serve the finished artifacts; they do not regenerate the report or contact a research provider.

The allowlist in `reports/library.json` contains `reports` entries with `id`, `title`, `subtitle`, `summary`, `published_date` (`YYYY-MM-DD`), `berry_id`, `page_count`, and `files` (`html` and `pdf` paths relative to that catalog's directory, plus optional `xlsx`). IDs use lowercase letters, numbers, and single separating hyphens. HTML and PDF must exist within this directory tree for the report to appear. Missing or invalid optional XLSX files remove only the Excel download. Every format uses the same path confinement and suffix validation.

The library inherits the existing private Reports access controls and is excluded from the public static build. The application package includes explicitly committed examples. Private authored reports use the same catalog format under `INBOX_DIR/finished_reports/`, in persistent runtime storage, and are never copied into a public source repository or public static build. Supporting notes and authoring assets are not served by these routes. Ambiguous duplicate report IDs across catalogs fail closed.

## Private report registration

Private runtime packages contain `library.json`, finished HTML, and a `downloads/` directory containing PDF and optional XLSX files. A supporting `research-notes/` directory may retain the authored input without exposing it through a file route. Install the files through the release owner's normal additive runtime procedure, validating the catalog and artifact hashes before publishing the manifest. Preserve existing IDs and files; do not replace the current private catalog with an older package.

Registration makes a completed report available; it does not add automatic report generation. The capability audit and the proposed reuse of saved company lists, Competitor News Packets, Research Desk, and Report Builder are documented in `docs/audits/STRAWBERRY-COMPANY-REPORT-CAPABILITY-2026-11-13.md`.

Company-list research is implemented separately as a preset in the existing
Report Builder. It retains a fixed publication window, per-company outcomes,
editable source-backed rows and matching PDF/Excel exports. See
`docs/v2/COMPANY-NEWS-REVIEW-PRESET.md` for behavior and coverage limits.

## Connecting finished reports to variety profiles

Use the existing private `variety_research` import for source-attributed profile additions. Optional `report_url`, `findings` (`topic`, `value`, `source_urls`) and `gaps` (`topic`, `missing_information`, `capture_path`, `review_needed`) fields retain the finished report link, individual findings and the information needed to close each gap. They appear in the existing private research section; capture details stay collapsed. Every source URL uses the importer's public HTTP(S) validation.

A crop-scoped existing catalog identity receives a research dossier without changes to its canonical record. An unresolved name stays an explicit research lead. Source-reported aliases, roles and traits remain unreviewed research until normal human publication and atomic-evidence review. Preserve earlier imports, source snapshots and edits; register a new immutable batch rather than replacing them. Keep authored research artifacts and import packets in private runtime storage, outside the public Git repository.
