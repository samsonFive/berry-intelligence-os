from __future__ import annotations

import asyncio
import difflib
import json
import mimetypes
import os
import re
import secrets
import shutil
import sys
import time
from collections import Counter, defaultdict
from contextlib import asynccontextmanager
from copy import deepcopy
from dataclasses import replace
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any
from urllib.parse import quote, urlencode, urlparse, urlsplit

import feedparser
import httpx
from fastapi import BackgroundTasks, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from jsonschema import Draft202012Validator, FormatChecker

from app.composition import (
    get_domain_services,
    get_pending_review_query_service,
    get_query_services,
    get_repositories,
    get_unit_of_work,
)
from app.queries.timeline import entity_activity, entity_intelligence_timeline, max_priority_level
from app.services.berries.geography import (
    REGIONS,
    REGION_LOOKUP,
    berry_label,
    entity_regions,
    evidence_regions,
    geography_region,
)
from app.services.berries.variety import (
    _normalize_patent_number,
    variety_patent_link,
    variety_trait_profile,
)
from app.repositories.base import DuplicateRecord
from app.services.deterministic_tagging import apply_known_name_matches, matchers_from_entities
from app.services.entity_alias_recall import linked_evidence_for_entity
from app.services.media_discovery import list_discovered_items, read_source_discovery_state
from app.services.review_publish import ApproveClaimRequest, PublishRequest, ReviewPublishService
from app.services.evidence_claim_review import (
    ORIGIN_PUBLICATION_PROSE,
    evidence_trust_tier,
    trust_tier_label,
)
from app.services.publication_review_workspace import (
    apply_dossier_prefill,
    build_publication_review_dossier,
)
from app.services.html_text import decode_html_text
from app.services.company_news_coverage import company_news_coverage
from app.services.article_acquisition_outcomes import aggregate_acquisition_summaries, source_acquisition_summary
from app.services.review_events import append_review_event, remove_created_event
from app.services.source_freshness import (
    FRESHNESS_LABELS,
    SOURCE_CADENCE_DAYS,
    aggregate_source_execution,
    aggregate_source_coverage,
    classify_source_freshness,
    index_latest_item_dates,
    source_execution_status,
)
from app.services.source_fidelity_recovery import (
    decide_recovery_artifact,
    load_recovery_artifacts,
    save_recovery_decision,
)
from app.services.source_fidelity_workbench import (
    berry_labels,
    build_queue_rows,
    consequence_preview,
    filter_query,
    identity_proof_items,
    named_ids,
    neighbor_ids,
    reader_payload,
    recovery_kind,
    review_status,
    warning_codes,
)
from app.services.ui_context import (
    apply_ui_cookies,
    matches_berry_context,
    parse_berry,
    parse_feed_view,
    persist_ui_prefs,
    read_ui_context,
)
from app.services.analyst_queue import (
    apply_action as apply_queue_action,
    build_dimension_page,
    bulk_dismiss_pending,
    bulk_mark_read,
    DERIVED_REVIEW_OBJECT_TYPES,
    is_open_signal_alert,
    is_pending_dismissed,
    load_state as load_analyst_queue_state,
    pending_position_proposals,
    present_queue_item,
    proposal_state,
    signal_alert_state,
    work_counts,
)
from app.services.derived_review import present_derived_review, section_review_key
from app.services.commercial_positions import commercial_page_model
from app.services.review_operations import build_review_operations
from app.services.publication_review_readonly import (
    build_publication_review_readonly_view,
    rehearsal_ui_allowed,
    select_source_drafts,
)
from app.services.publication_review_domain import REVIEW_STATES as PUBLICATION_REVIEW_STATES
from app.services.publication_review_query import get_detail as publication_review_get_detail
from app.services.publication_review_query import list_queue as publication_review_list_queue
from app.services.publication_review_query import status_summary as publication_review_status_summary
from app.services.publication_review_repository import DurableReviewRepository, resolve_review_state_dir
from app.services.collection_ops import (
    DEFAULT_RUN_SIZE,
    RUN_SIZE_CHOICES,
    build_status_report,
    list_recent_runs,
    trigger_bounded_run,
)
from app.services.today import build_today
from app.services.front_page import build_front_page
from app.services.stakeholder_ui import (
    REPORT_EXAMPLE_PROMPTS,
    brief_handoff_query_string,
    compose_stakeholder_front,
    humanize_label,
)
from app.services.coverage_assurance import build_coverage_report
from app.services.industry_pulse import audit_freshness, load_snapshot, query_count, run_pulse
from app.services.industry_pulse.providers import GoogleNewsRssProvider
from app.services.industry_pulse.perplexity_provider import PerplexitySearchProvider
from app.services.industry_pulse.credentials import has_perplexity
from app.services.industry_pulse.newsroom_cycle import (
    load_recent_runs as load_recent_newsroom_runs,
    newsroom_lock_status,
    run_newsroom_cycle,
)
from app.services.industry_pulse.intake import intake_qualified_hits
from app.services.competitor_pulse import (
    DEFAULT_WINDOW as PULSE_DEFAULT_WINDOW,
    LIVE_WINDOWS as PULSE_LIVE_WINDOWS,
    find_live_hit_by_url as pulse_find_live_hit_by_url,
    generate_current_brief as pulse_generate_current_brief,
    run_company_pulse,
)
from app.services.global_week import (
    DEFAULT_WINDOW as WEEK_DEFAULT_WINDOW,
    LIVE_WINDOWS as WEEK_LIVE_WINDOWS,
    find_week_hit_by_url,
    generate_week_brief,
    run_week_intelligence,
)
from app.services.emerging_radar import (
    cache_is_fresh,
    developments_for,
    edition_from_cache,
    run_radar_intelligence,
)
from app.services.competitive_moves.board import compose_moves_board
from app.services.competitive_moves.research_desk import competitive_moves_for
from app.services.research_decision_support import build_research_decision_support
from app.services.geography_hierarchy import resolve_geography_scope
from app.services.whitespace_radar import (
    compose_whitespace_landscape,
    default_demo_scope,
    parse_id_list,
)
from app.services.watchtower.compose import compose_watchtower
from app.services.watchtower.store import apply_alert_action
from app.services.war_room.compose import compose_war_room
from app.services.war_room.models import WarRoomScope
from app.services.war_room.notes import add_note as war_room_add_note
from app.services.guided_analyst import freshness_clock_label
from app.services.guided_analyst import (
    atomic_pending_count,
    build_attention_queues,
    nav_count_labels,
    variety_identity_waiting_count,
    watch_monitoring_snapshot,
)
from app.services.chronology import date_label, dated_label, meaningful_date_text, meaningful_stamp
from app.services.request_corpus import (
    RequestCorpus,
    bind_request_corpus,
    get_request_corpus,
    reset_request_corpus,
    should_skip_corpus,
)
from app.services.review_session import (
    CONTINUE_PATH,
    create_session,
    is_session_return,
    list_recent_sessions,
    load_session,
    present_session,
    reconcile_session,
    skip_current,
    stop_session,
)
from app.services.saved_brief_packs import (
    archive_pack,
    duplicate_pack,
    list_packs,
    load_pack,
    pack_query_string,
    present_pack_row,
    save_pack,
    unarchive_pack,
)
from app.services.watchlist import (
    WATCH_TYPES,
    add_watch,
    is_watched,
    load_watches,
    mark_watch_seen,
    remove_watch,
    watchlist_index,
)
from app.services.testing_workspace import enrich_testing_item, related_indexes, testing_page_model
from app.services.draft_attribution import attribute_draft, draft_matches_entity
from app.services.review_workbench import (
    analyst_transcript_label,
    attach_publication_card,
    build_review_workbench,
    build_scanner_summary,
    format_locator,
    load_publication_transcript_readiness,
    unknown_transcript_readiness,
)
from app.runtime_config import (
    credentials_match,
    remote_interactive_enabled,
    resolve_data_dir,
    resolve_inbox_dir,
    review_username,
    validate_remote_interactive_config,
)
from app.services.intelligence_feed import (
    annotate_feed_semantics,
    build_intelligence_feed,
    build_reader,
    classify_kind,
    present_feed_item,
)
from app.services.assessment_scope import (
    assessment_berry_scope,
    assessment_market_berry_ids,
    attach_assessment_scope,
    parse_assessment_market_ids,
)
from app.services.morning_brief import brief_last_seen, build_morning_brief, pending_freshness_telemetry
from app.services.monitor_workspace import (
    failing_source_health_rows,
    group_source_health,
    monitor_page_model,
    present_source_health_rows,
    retry_hints_by_source,
)
from app.services.variety_workspace import (
    VIEWS as VARIETY_VIEWS,
    COMPARE_MAX_VARIETIES,
    berry_inventory,
    present_competition,
    present_observation_workspace,
    present_variety_compare,
    present_variety_detail,
    present_variety_index,
)
from app.services.variety_universe.candidates import (
    VarietyCandidateError,
    apply_identity_decision,
    candidate_by_id as variety_candidate_by_id,
    identity_issues_for_variety,
    load_variety_candidates,
    persist_variety_candidates,
)
from app.services.variety_universe.coverage import coverage_matrix, universe_headcounts
from app.services.variety_universe.corpus_discovery import (
    build_discovered_candidates,
    merge_visible_candidates,
)
from app.services.company_workspace import (
    COMPARE_MAX_COMPANIES,
    _company_portfolio_roles,
    _portfolio_variety_ids,
    present_company_compare,
    present_company_portfolio,
)
from app.services.entity_identity import (
    audit_entity_identity,
    canonical_entity_id,
    living_entities,
    load_identity_redirects,
)
from app.services.geography_workspace import geography_detail, geography_index
from app.services.strategic_question_workspace import (
    strategic_question_detail as present_strategic_question_detail,
    strategic_question_index as present_strategic_question_index,
)
from app.services.global_search import (
    GROUP_CAP_DEFAULT,
    SearchPools,
    build_search_documents,
    search_documents,
)
from app.services.learner import (
    all_concepts as learn_all_concepts,
    berry_notes_for_display as learn_berry_notes_for_display,
    concept_by_slug as learn_concept_by_slug,
    concepts_by_pillar as learn_concepts_by_pillar,
    freshness_summary as learn_freshness_summary,
    glossary_hits_for_text as learn_glossary_hits_for_text,
    growing_profile_for_company as learn_growing_profile_for_company,
    growing_profile_for_varieties as learn_growing_profile_for_varieties,
    learn_href_for_trait_id,
    related_concepts as learn_related_concepts,
    related_intelligence_for_concept,
    search_concepts as learn_search_concepts,
)
from app.services.berries.landscape import PRIMARY_SOURCE_TYPES as LANDSCAPE_PRIMARY_SOURCE_TYPES
from app.services.competitor_landscape import (
    adapter_from_repositories,
    build_landscape_context,
    parse_filters,
)
from app.services.brief_pack import compose_brief_pack
from app.services.ai_gateway.credentials import resolve_perplexity_api_key
from app.services.ai_gateway.perplexity_research import PerplexityResearchClient
from app.services.ai_gateway.untrusted_complete import maybe_untrusted_completer
from app.services.report_builder.coverage import report_coverage
from app.services.report_library import get_combined_finished_report, list_combined_finished_reports
from app.services.cultivar_measurements import (
    CultivarMeasurementError,
    load_evidence_dependencies as cultivar_evidence_dependencies,
    list_measurements as list_cultivar_measurements,
    review_measurement as review_cultivar_measurement,
)
from app.services.cultivar_measurement_workspace import (
    acquisition_backlog as cultivar_acquisition_backlog,
    import_packets as cultivar_import_packets,
    present_measurement as present_cultivar_measurement,
    source_artifact as cultivar_source_artifact,
    source_dependency_ids as cultivar_source_dependency_ids,
    workspace as cultivar_workspace,
)
from app.services.report_builder.decision_memo import build_decision_memo_packet, generate_decision_memo_sections
from app.services.report_builder.packet import build_report_packet
from app.services.report_builder.pdf_export import render_report_pdf
from app.services.report_builder.presentation import section_text as report_section_text, display_sections as report_display_sections, report_sources
from app.services.report_builder.perplexity_gap_research import PublicQueryContext, research_public_gaps
from app.services.report_builder.research_evidence_draft import build_perplexity_research_draft
from app.services.report_builder.reports_store import (
    append_research_batch,
    archive_report as archive_report_record,
    create_report,
    find_research_finding,
    list_reports,
    load_report,
    present_report_row,
    replace_section,
    save_report_edits,
    update_research_finding,
)
from app.services.report_builder.scope import (
    REPORT_TYPE_LABELS,
    REPORT_TYPES,
    ResolvedScope,
    interpret_scope_text,
    resolve_scope,
)
from app.services.change_scenario import build_change_scenario
from app.services.market_reality.research_desk import market_context_for_research_scope
from app.services.report_builder.synthesis import generate_report_sections
from app.services.research_desk import (
    ResearchScope,
    assemble_research_packet,
    comparison_candidate_ids,
    compose_research_answer,
    interpret_research_scope,
    run_live_research,
)
from app.services.executive_readout import (
    caution as executive_readout_caution,
    top_assessments as executive_readout_top_assessments,
    top_signals as executive_readout_top_signals,
    what_changed as executive_readout_what_changed,
    what_we_know as executive_readout_what_we_know,
)
from app.services.signal_candidates import SignalCandidateError, load_candidates
from app.services.signal_review import (
    EMERGING_STATUSES,
    StaleSignalCandidateError,
    apply_and_persist_decision,
    candidate_by_id,
    candidates_for_thread,
    evidence_quality_for_record,
    lookup_candidate,
    open_signals_for_entity,
    present_candidates,
    present_review,
    triage_groups,
)
from app.services.story_threads import (
    compress_recent_intelligence,
    expand_with_related,
    live_thread_candidate_universe,
    thread_for_item,
)
from app.session_auth import (
    EnvSessionMiddleware,
    auth_template_context,
    investigation_return_context,
    clear_login_failures,
    clear_session,
    establish_session,
    login_is_throttled,
    record_login_failure,
    remote_auth_middleware,
    safe_next_path,
    session_username,
)

BASE_DIR = Path(__file__).resolve().parents[1]
REPORT_LIBRARY_DIR = BASE_DIR / "reports"
DATA_DIR = resolve_data_dir(BASE_DIR)
INBOX_DIR = resolve_inbox_dir(BASE_DIR)
SCHEMAS_DIR = BASE_DIR / "schemas"

# Authoring mode permits local writes (intake, review, publish). A future
# read-only / static deployment sets BIOS_MODE=readonly so write endpoints
# are unavailable.
AUTHORING_MODE = os.environ.get("BIOS_MODE", "authoring") == "authoring"

# Off by default on purpose: the poll loop fires an immediate check as soon
# as it starts (see source_polling_loop() below), so leaving this on by
# default meant every plain dev-server restart during iteration silently
# fired live network requests against every configured source and wrote
# real evidence into the dataset -- discovered the hard way after seeding
# ~40 keyword sources and restarting the app twice while testing a template
# change, which produced over 1000 auto-captured records in minutes. A real
# deployment that wants monitoring sets ENABLE_SOURCE_POLLING=true
# explicitly; nothing else changes that decision on its behalf.
SOURCE_POLLING_ENABLED = os.environ.get("ENABLE_SOURCE_POLLING", "").lower() in {"1", "true", "yes"}

# Perplexity Semantic Pulse Activation V1: an operator opts a paid semantic
# catch-net INTO Industry Pulse alongside (never instead of) Google News RSS
# by setting ENABLE_PERPLEXITY_PULSE=true explicitly. Default is off in every
# environment. With the flag off, or with it on but PERPLEXITY_API_KEY unset,
# /industry-pulse/run behaves exactly as before this mission (Google-only,
# no crash, no degraded UX) -- run_pulse()'s own credential pre-check makes
# this safe even if the flag were left on with no key configured.
PERPLEXITY_PULSE_ENABLED = os.environ.get("ENABLE_PERPLEXITY_PULSE", "").lower() in {"1", "true", "yes"}

INTAKE_TYPES = {
    "article_or_url": "Article or URL",
    "note_or_observation": "Note / Observation",
    "uploaded_report": "Upload Report",
    "standalone_fact": "Standalone Fact",
}

INTAKE_SOURCE_TYPES = {
    "article_or_url": "article",
    "note_or_observation": "note_observation",
    "uploaded_report": "uploaded_report",
    "standalone_fact": "standalone_fact",
}

# The multi-berry foundation declared in the PRD (section 1), not a
# privileged-entity assumption: every berry is offered identically.
BERRIES = {
    "berry-blueberry": "Blueberry",
    "berry-raspberry": "Raspberry",
    "berry-strawberry": "Strawberry",
    "berry-blackberry": "Blackberry",
}

ENTITY_FOLDER_OVERRIDES = {
    "company": "companies",
    "variety": "varieties",
    "geography": "geographies",
    "person": "people",
    "berry": "berries",
}

RELATIONSHIP_PREDICATES = [
    "owns", "develops", "licenses", "distributes", "grows",
    "trials", "sells", "carries", "partners_with", "operates_in",
]

FACT_CLASSIFICATIONS = ["fact", "claim"]
FACT_CONFIDENCE_LEVELS = ["low", "medium", "high"]
NUM_FACT_ROWS = 3
NUM_RELATIONSHIP_ROWS = 2

REJECTION_CATEGORIES = {
    "not_decision_relevant": "Not decision-relevant",
    "unsupported": "Unsupported by source/transcript",
    "overstates_source": "Overstates source",
    "duplicate": "Duplicate",
    "not_atomic": "Not atomic",
    "transcript_error": "Transcript error",
    "wrong_links": "Wrong links/entities",
    "other": "Other",
}

SIGNAL_DIRECTIONS = ["strengthening", "weakening", "emerging", "stable"]
SIGNAL_STRENGTHS = ["low", "medium", "high"]
SIGNAL_STATUSES = ["active", "watch", "resolved"]
PRIORITY_RANK = {"high": 0, "medium": 1, "low": 2, "none": 3}

# Assessment and Recommendation are human-authored interpretation/action
# objects, downstream of Facts/Evidence and Signals respectively (see
# docs/v2/03-DOMAIN-MODEL.md's Recommendation -> Assessment/Signal -> Facts
# -> Evidence -> Source lineage chain). Both reuse FACT_CONFIDENCE_LEVELS'
# low/medium/high value set for their own confidence/priority scalars rather
# than redefining an identical list.
INTELLIGENCE_RECORD_STATUSES = ["active", "superseded", "withdrawn"]
RECOMMENDATION_PRIORITIES = ["low", "medium", "high"]

SOURCE_TYPES = {
    "rss": "RSS / Atom feed",
    "keyword": "Keyword search",
    "reference": "Reference (manually reviewed)",
}
SOURCE_POLL_INTERVAL_SECONDS = 15 * 60
SOURCE_FETCH_TIMEOUT_SECONDS = 15
SOURCE_USER_AGENT = "berry-intelligence-os-source-monitor/1.0"
SOURCE_MAX_NEW_ITEMS_PER_CHECK = 20

# A source's own coverage-taxonomy fields (entity type, region, priority,
# cadence). Deliberately separate from the entity/evidence system's own
# taxonomies below:
# - SOURCE_REGIONS is a coarser, self-declared "what does this outlet cover"
#   tag (North America / South America / Europe / Asia-Pacific / Africa /
#   Global), not the finer Americas/Europe/Oceania/Middle East & Africa
#   REGIONS used for evidence/entities (derived from actual geography
#   linkage via entity_regions()/evidence_regions()). Forcing sources onto
#   that taxonomy would either lose the Americas-Africa/Asia-Pacific split
#   this list needs or require reworking region filtering everywhere else
#   for a directory feature that doesn't need that precision.
SOURCE_ENTITY_TYPES = {
    "breeding_program": "Breeding Program",
    "genetics_company": "Genetics Company / IP Licensor",
    "grower_marketer": "Grower-Marketer / Large-Scale Producer",
    "nursery_propagator": "Nursery / Propagator",
    "trade_association": "Trade Association / Industry Council",
    "government_regulatory": "Government / Regulatory / Statistical Agency",
    "trade_press": "Trade Press / News Outlet",
    "market_research": "Market Research / Data Analytics",
    "retailer_foodservice": "Retailer / Foodservice Buyer",
    "academic_journal": "Academic Journal / Conference Proceeding",
}
SOURCE_REGIONS = {
    "north_america": "North America",
    "south_america": "South America",
    "europe": "Europe",
    "asia_pacific": "Asia-Pacific",
    "africa": "Africa",
    "global": "Global",
}
SOURCE_PRIORITIES = {"high": "High", "medium": "Medium", "low": "Low"}
SOURCE_CADENCES = {
    "realtime": "Real-time Filing",
    "daily": "Daily",
    "weekly": "Weekly News",
    "biweekly": "Biweekly",
    "monthly": "Monthly",
    "quarterly": "Quarterly Data Release",
    "annual": "Annual Report",
    "event_driven": "Event-driven",
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Fail closed before serving if remote interactive mode is on without
    # credentials. Skip the hard startup raise under pytest so request-level
    # tests can observe the 503; uvicorn production still refuses to boot.
    if "pytest" not in sys.modules:
        validate_remote_interactive_config()
    INBOX_DIR.mkdir(parents=True, exist_ok=True)
    from app.services.information_storage import InformationStorageError, enabled, information_directory
    if enabled(data_dir=DATA_DIR) != enabled(inbox_dir=INBOX_DIR):
        raise InformationStorageError("Data and inbox must both use the same active information store")
    enabled(data_dir=DATA_DIR, inbox_dir=INBOX_DIR)
    information_directory(inbox_dir=INBOX_DIR).mkdir(parents=True, exist_ok=True)
    if "pytest" not in sys.modules and AUTHORING_MODE:
        from app.services.landscape_workspace import seed_watchlist_views
        seed_watchlist_views(INBOX_DIR)
    # Never poll external sources during tests -- pytest importing this
    # module must not trigger real network calls. Real deployments always
    # have "pytest" absent from sys.modules. Also gated on
    # SOURCE_POLLING_ENABLED, off by default -- see its definition above.
    task = None
    if "pytest" not in sys.modules and AUTHORING_MODE and SOURCE_POLLING_ENABLED:
        task = asyncio.create_task(source_polling_loop())
    if "pytest" not in sys.modules and AUTHORING_MODE and remote_interactive_enabled():
        from app.services.news_warmup import warm_news_cache
        await asyncio.to_thread(warm_news_cache)
    yield
    if task is not None:
        task.cancel()


app = FastAPI(title="Berry Intelligence OS", version="0.1.0", lifespan=lifespan)
app.middleware("http")(remote_auth_middleware)
app.add_middleware(EnvSessionMiddleware)
# Minimal Linux images may lack the system MIME database for WebP.
mimetypes.add_type("image/webp", ".webp")
app.mount("/static", StaticFiles(directory=BASE_DIR / "app" / "static"), name="static")


@app.middleware("http")
async def private_briefings_middleware(request: Request, call_next):
    """Private reporting stores/actions must not open in published-only mode."""
    path = request.url.path.rstrip("/")
    if path == "/static/investigation/index.html":
        if not AUTHORING_MODE:
            return HTMLResponse("Investigations require private authoring access.", status_code=403)
        # Assets are code-only; the application HTML always enters through the
        # session-protected /app route, including direct built-index requests.
        target = "/app/landscape" + ("?" + request.url.query if request.url.query else "")
        return RedirectResponse(target, status_code=307, headers={"Cache-Control": "private, no-store"})
    private_home = path in {"/briefings", "/brief-pack", "/brief-packs", "/war-room", "/reports", "/monitor", "/operations", "/watches", "/watchtower", "/queues/monitoring", "/review-ops", "/collection-ops", "/research-ops", "/coverage-assurance"}
    private_detail = path.startswith(("/reports/", "/brief-packs/", "/war-room/", "/watches/", "/watchtower/", "/review-ops/", "/collection-ops/", "/exports/"))
    if not AUTHORING_MODE and (private_home or private_detail):
        return HTMLResponse("This personal or operator workspace requires private authoring access.", status_code=403)
    return await call_next(request)


@app.middleware("http")
async def request_corpus_middleware(request: Request, call_next):
    """Bind a lazy RequestCorpus for HTML/API routes that need trusted data.

    /login, /healthz, and /static never construct a corpus so cold auth and
    static asset paths stay cheap.
    """
    path = str(getattr(request.url, "path", "") or "")
    if should_skip_corpus(path):
        return await call_next(request)
    corpus = RequestCorpus(data_dir=DATA_DIR, schemas_dir=SCHEMAS_DIR, inbox_dir=INBOX_DIR,
                           include_workspace_corrections=AUTHORING_MODE, public_only=not AUTHORING_MODE)
    token = bind_request_corpus(corpus)
    try:
        request.state.corpus = corpus
        return await call_next(request)
    finally:
        reset_request_corpus(token)



def _assemble_morning_brief(
    *,
    mark_seen: bool = False,
    include_coverage: bool = False,
    mode: str = "full",
    include_signal_candidates: bool | None = None,
    drafts: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    published = published_evidence()
    coverage = {}
    freshness = {}
    discovered: list[dict[str, Any]] = []
    recommendations: list[dict[str, Any]] = []
    if include_coverage:
        sources_ctx = sources_page_context(None, None, None, None, None, "entity_type", None)
        coverage = sources_ctx.get("source_coverage") or {}
        freshness = sources_ctx.get("freshness_by_source") or {}
        discovered = list_discovered_items(INBOX_DIR)
        recommendations = all_recommendations()
    return build_morning_brief(
        inbox_dir=INBOX_DIR,
        published=published,
        drafts=list_pending_drafts() if drafts is None else drafts,
        unvalidated=unvalidated_auto_captured_evidence() if drafts is None else [],
        signals=[] if mode == "pending" else all_signals(),
        entities=entity_index(),
        sources=load_sources(),
        berry_labels=BERRIES,
        source_coverage=coverage,
        freshness_by_source=freshness,
        discovered=discovered,
        recommendations=recommendations,
        mark_seen=mark_seen,
        include_signal_candidates=True if include_signal_candidates is None else include_signal_candidates,
        mode=mode,
    )


_NAV_WORK_CACHE: dict[str, Any] = {"key": None, "value": None}
_SEARCH_DOC_CACHE: dict[str, Any] = {"key": None, "docs": None}
COMPANY_BERRY_ORDER = ("berry-strawberry", "berry-blueberry", "berry-raspberry", "berry-blackberry")
COMPANY_WHAT_CHANGED_DAYS = 30


def _path_sig(path: Path) -> tuple[str, int, int]:
    try:
        st = path.stat()
    except OSError:
        return (str(path), 0, 0)
    return (str(path), int(st.st_mtime_ns), int(st.st_size))


def _json_folder_sig(folder: Path) -> tuple[tuple[str, int, int], ...]:
    if folder == DATA_DIR / "evidence" or folder == INBOX_DIR / "evidence":
        from app.services.information_storage import information_directory
        folder = information_directory(data_dir=DATA_DIR) if folder == DATA_DIR / "evidence" else information_directory(inbox_dir=INBOX_DIR)
    if not folder.is_dir():
        return ()
    rows: list[tuple[str, int, int]] = []
    for path in folder.glob("*.json"):
        try:
            st = path.stat()
        except OSError:
            continue
        rows.append((path.name, int(st.st_mtime_ns), int(st.st_size)))
    return tuple(sorted(rows))


def _json_tree_sig(folder: Path) -> tuple[tuple[str, int, int], ...]:
    if not folder.is_dir():
        return ()
    rows: list[tuple[str, int, int]] = []
    for path in folder.rglob("*.json"):
        try:
            st = path.stat()
        except OSError:
            continue
        rows.append((str(path.relative_to(folder)), int(st.st_mtime_ns), int(st.st_size)))
    return tuple(sorted(rows))


def _output_landscape_service():
    from app.services.social_intelligence.output_eligibility import OutputRepositories, output_exclusions
    blocked=output_exclusions(DATA_DIR,INBOX_DIR)
    if not blocked:return get_domain_services(DATA_DIR).landscape
    from app.services.berries.landscape import BerriesLandscapeService
    from app.composition import get_query_services
    return BerriesLandscapeService(OutputRepositories(get_repositories(DATA_DIR,SCHEMAS_DIR),blocked),get_query_services(DATA_DIR,SCHEMAS_DIR))


def _social_output_signature():
    from app.services.social_intelligence.output_eligibility import deleted_sources
    return tuple(sorted((r['id'],r['source'],r['native_id'],r['mode'],r['media_id']) for r in deleted_sources(INBOX_DIR)))


def _nav_work_cache_key() -> tuple[Any, ...]:
    from app.services.personal_scope import account_key
    return (
        account_key(),
        _social_output_signature(),
        str(INBOX_DIR),
        str(DATA_DIR),
        _json_folder_sig(INBOX_DIR / "evidence"),
        _path_sig(INBOX_DIR / "analyst_queue_state.json"),
        _json_folder_sig(INBOX_DIR / "signal_candidates"),
        _json_folder_sig(DATA_DIR / "evidence"),
        _json_folder_sig(DATA_DIR / "signals"),
    )


# Landscape (V2) recomputes an O(companies x evidence) + O(varieties x
# evidence) aggregation per request (see BerriesLandscapeService docstring);
# uncached this was 2-3s per berry and 4-8s for the cross-berry ALL view --
# the exact "old Pending Review mistake" this mission was told not to
# repeat. Trusted data/ only changes between deploys/publications, so a
# folder-signature-keyed cache (same pattern as _NAV_WORK_CACHE above) is
# safe and correct: a publish/promotion changes file mtimes, invalidating
# the key automatically.
_LANDSCAPE_CACHE: dict[str, Any] = {"key": None, "value": {}}


def _landscape_cache_key() -> tuple[Any, ...]:
    return (
        _social_output_signature(),
        _json_tree_sig(DATA_DIR / "entities"),
        _json_folder_sig(DATA_DIR / "evidence"),
        _json_folder_sig(DATA_DIR / "relationships"),
        _json_folder_sig(DATA_DIR / "signals"),
        _json_folder_sig(DATA_DIR / "assessments"),
        _json_folder_sig(DATA_DIR / "recommendations"),
        _json_folder_sig(DATA_DIR / "strategic-questions"),
        # Added for Executive Readout V1, which reads Facts directly
        # (coverage.fact_confidence_and_disputes) -- Landscape's own
        # evidence_coverage.disputed_fact_count/confidence_distribution
        # read Facts too and had been silently missing this folder from
        # the cache key since the original Landscape V2 cache was added.
        _json_folder_sig(DATA_DIR / "facts"),
    )


def _cached_landscape_context(berry_id: str, region: str, intelligence_state: str) -> dict[str, Any]:
    key = _landscape_cache_key()
    cache_key = (key, "berry", berry_id, region, intelligence_state)
    if _LANDSCAPE_CACHE["key"] != key:
        _LANDSCAPE_CACHE["key"] = key
        _LANDSCAPE_CACHE["value"] = {}
    if cache_key not in _LANDSCAPE_CACHE["value"]:
        _LANDSCAPE_CACHE["value"][cache_key] = landscape_context(berry_id, region, intelligence_state)
    return _LANDSCAPE_CACHE["value"][cache_key]


def _cached_landscape_context_all() -> dict[str, Any]:
    key = _landscape_cache_key()
    cache_key = (key, "all")
    if _LANDSCAPE_CACHE["key"] != key:
        _LANDSCAPE_CACHE["key"] = key
        _LANDSCAPE_CACHE["value"] = {}
    if cache_key not in _LANDSCAPE_CACHE["value"]:
        _LANDSCAPE_CACHE["value"][cache_key] = _output_landscape_service().landscape_context_all_berries(BERRIES)
    return _LANDSCAPE_CACHE["value"][cache_key]


def _cached_whitespace_landscape(
    berry_id: str,
    company_ids: list[str],
    geography_ids: list[str],
    window_days: int,
) -> dict[str, Any]:
    """Whitespace is query-scoped and also reads the Radar cache."""
    key = _landscape_cache_key()
    radar_sig = _path_sig(INBOX_DIR / "operations" / "radar" / "cache.json")
    cache_key = (
        key,
        "whitespace",
        berry_id,
        tuple(company_ids),
        tuple(geography_ids),
        window_days,
        radar_sig,
    )
    if _LANDSCAPE_CACHE["key"] != key:
        _LANDSCAPE_CACHE["key"] = key
        _LANDSCAPE_CACHE["value"] = {}
    if cache_key not in _LANDSCAPE_CACHE["value"]:
        board = compose_moves_board(inbox_dir=INBOX_DIR)
        timeframe = "7d" if window_days == 7 else "30d"
        relationships = all_relationships()
        expanded_geos: list[str] = []
        for geography_id in geography_ids:
            expanded_geos.extend(resolve_geography_scope(geography_id, relationships=relationships).all_ids)
        moves = competitive_moves_for(
            berries=[berry_id],
            geography=expanded_geos or None,
            timeframe=timeframe,
            moves=board.moves,
        )
        _LANDSCAPE_CACHE["value"][cache_key] = compose_whitespace_landscape(
            berry_id=berry_id,
            company_ids=company_ids,
            geography_ids=geography_ids,
            window_days=window_days,
            entities=entity_index(),
            relationships=relationships,
            published_evidence=published_evidence(),
            moves=moves,
            market_repo=get_repositories(DATA_DIR, SCHEMAS_DIR).market_observations,
        )
    return _LANDSCAPE_CACHE["value"][cache_key]


def _cached_readout_context() -> dict[str, Any]:
    """Executive Intelligence Readout V1. Reuses the same folder-signature
    cache as Landscape -- both read the same trusted-data folders -- and
    reuses Landscape's own cross-berry actors_to_watch/berry_rows for
    "who/what matters" rather than recomputing a second version of it."""
    key = _landscape_cache_key()
    cache_key = (key, "readout")
    if _LANDSCAPE_CACHE["key"] != key:
        _LANDSCAPE_CACHE["key"] = key
        _LANDSCAPE_CACHE["value"] = {}
    if cache_key not in _LANDSCAPE_CACHE["value"]:
        evidence = published_evidence()
        signals = all_signals()
        assessments = all_assessments()
        recommendations = all_recommendations()
        facts = all_facts()
        landscape_all = _cached_landscape_context_all()
        coverage_service = get_query_services(DATA_DIR, SCHEMAS_DIR).coverage
        all_entity_ids = {e["id"] for e in all_entities() if e.get("id")}
        _LANDSCAPE_CACHE["value"][cache_key] = {
            "what_changed": executive_readout_what_changed(
                published_evidence=evidence, signals=signals, assessments=assessments
            ),
            "who_matters": {
                "berry_rows": landscape_all["berry_rows"],
                "actors_to_watch": landscape_all["actors_to_watch"],
            },
            "what_we_know": executive_readout_what_we_know(
                published_evidence=evidence,
                facts=facts,
                coverage_service=coverage_service,
                primary_source_types=LANDSCAPE_PRIMARY_SOURCE_TYPES,
            ),
            "assessments": executive_readout_top_assessments(assessments, recommendations),
            "signals": executive_readout_top_signals(signals),
            "caution": executive_readout_caution(
                disputed_relationship_count=len(coverage_service.disputed_relationships(all_entity_ids)),
                unresolved_strategic_question_count=len(coverage_service.active_strategic_questions()),
            ),
            "header_stats": {
                "company_count": landscape_all["header_stats"]["company_count"],
                "variety_count": landscape_all["header_stats"]["variety_count"],
                "evidence_count": len(evidence),
                "signal_count": len(signals),
                "assessment_count": len(assessments),
            },
        }
    return _LANDSCAPE_CACHE["value"][cache_key]


def _record_activity_stamp(record: dict[str, Any]) -> str:
    return str(
        record.get("captured_date")
        or record.get("published_date")
        or record.get("reviewed_at")
        or record.get("created_at")
        or ""
    )


def _compute_nav_work_counts() -> dict[str, Any]:
    """Cheap HTML-nav badges. Ranked Brief / Pending work stays on those pages."""

    published = published_evidence()
    signals = all_signals()
    counts = work_counts(inbox_dir=INBOX_DIR, published=published, signals=signals)
    state = load_analyst_queue_state(INBOX_DIR)
    pending_rows = list(list_pending_drafts())
    pending_rows.extend(
        record
        for record in published
        if record.get("auto_captured") and not record.get("validated")
    )
    pending_open = 0
    for record in pending_rows:
        item_id = str(record.get("id") or "")
        if item_id and not is_pending_dismissed(item_id, state):
            pending_open += 1
    counts["pending_open"] = pending_open
    # Nav Pending is uncleared decisions, not ranked Review-now.
    counts["review_now"] = pending_open
    last_seen = brief_last_seen(INBOX_DIR)
    if last_seen:
        seen_ids: set[str] = set()
        brief_action = 0
        for record in [*published, *pending_rows]:
            item_id = str(record.get("id") or "")
            if not item_id or item_id in seen_ids:
                continue
            seen_ids.add(item_id)
            stamp = _record_activity_stamp(record)
            if stamp and stamp > last_seen and not is_pending_dismissed(item_id, state):
                brief_action += 1
        counts["brief_action"] = brief_action
    else:
        counts["brief_action"] = int(counts.get("reading_action") or 0)
    counts["emerging_signals"] = sum(
        1 for candidate in load_candidates(INBOX_DIR) if candidate.get("status") in EMERGING_STATUSES
    )
    counts["atomic_pending"] = atomic_pending_count(pending_rows)
    counts["variety_identity"] = variety_identity_waiting_count(INBOX_DIR)
    counts["labels"] = nav_count_labels(counts)
    return counts


def nav_work_template_context(request: Request) -> dict[str, Any]:
    """Nav action counts for HTML pages. Overlay fragments skip nav work entirely."""

    ui_context = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    variety_workspace = (request.url.path.startswith("/entities/variety") and request.query_params.get("view") != "legacy") or request.url.path == "/varieties/candidates"
    landscape_workspace = request.url.path.startswith(("/landscapes/explorer", "/landscapes/global", "/strategy-reviews/berries", "/strategy-inputs"))
    personal_reader = request.url.path.startswith("/intelligence/") and request.query_params.get("personal") == "1"
    # Statement detail uses the same lightweight Library shell. Its selected
    # references must not hydrate every article merely to calculate old badges.
    if request.url.path.startswith(("/facts/", "/variety-plantings")):
        return {"nav_work_counts": {}, "ui_context": ui_context, "berries": BERRIES}
    if variety_workspace or landscape_workspace or personal_reader or str(getattr(request.url, "path", "") or "").startswith(("/api/", "/viewer", "/exports/viewer", "/news-packets", "/variety-seeds", "/reports", "/brief-pack", "/war-room", "/learn", "/competitive-evaluation", "/global-watchlist", "/coverage/archive")) or request.url.path in {"/today", "/digest", "/saved", "/briefings", "/readout", "/landscapes", "/monitor", "/operations", "/review-ops", "/collection-ops", "/coverage-assurance"}:
        return {
            "nav_work_counts": {},
            "ui_context": ui_context,
            "berries": BERRIES,
        }
    key = _nav_work_cache_key()
    if _NAV_WORK_CACHE["key"] != key or _NAV_WORK_CACHE["value"] is None:
        _NAV_WORK_CACHE["key"] = key
        _NAV_WORK_CACHE["value"] = _compute_nav_work_counts()
    return {
        "nav_work_counts": _NAV_WORK_CACHE["value"],
        "ui_context": ui_context,
        "berries": BERRIES,
    }


templates = Jinja2Templates(
    directory=BASE_DIR / "app" / "templates",
    context_processors=[auth_template_context, nav_work_template_context, investigation_return_context],
)
def pending_review_count_value() -> int:
    """Sidebar badge. Prefer warm nav cache; avoid a second full rescan."""
    key = _nav_work_cache_key()
    cached = _NAV_WORK_CACHE.get("value")
    if _NAV_WORK_CACHE.get("key") == key and isinstance(cached, dict):
        if "pending_open" in cached:
            return int(cached.get("pending_open") or 0)
        if "review_now" in cached:
            return int(cached.get("review_now") or 0)
    return len(list_pending_drafts()) + len(unvalidated_auto_captured_evidence())


templates.env.globals["pending_review_count"] = pending_review_count_value
from app.services.source_body import safe_source_record
templates.env.globals["safe_source_record"] = safe_source_record
from app.services.map_regions import public_source_url
templates.env.globals["public_source_url"] = public_source_url
templates.env.globals["queue_counts"] = lambda: queue_counts()
templates.env.globals["learn_href_for_trait"] = learn_href_for_trait_id
templates.env.globals["learn_glossary_hits"] = learn_glossary_hits_for_text
templates.env.globals["nav_work"] = lambda: work_counts(
    inbox_dir=INBOX_DIR,
    published=published_evidence(),
    signals=all_signals(),
)


def _derived_review_for_template(
    item_id: str, *, object_type: str, trusted_context: Any = None, return_to: str = ""
) -> dict[str, Any]:
    """Jinja global so _move_card.html/_alert_card.html (shared partials
    included from several pages) can render the compact analyst-review
    disclosure without every including page threading queue state through
    by hand (Analyst Dogfood Loop Phase 4)."""
    return present_derived_review(
        item_id,
        object_type=object_type,
        state=load_analyst_queue_state(INBOX_DIR),
        return_to=return_to,
        trusted_context=trusted_context,
    )


templates.env.globals["derived_review_for"] = _derived_review_for_template


def _request_full_path(request: Request) -> str:
    """request.url.path alone drops the query string -- on a scoped page
    like /war-room?berry=...&geography_ids=...&company_ids=... that silently
    throws the composed scope away on the post-review redirect. Templates
    that need a return_to reflecting the CURRENT scoped URL should call this
    rather than reading request.url.path directly."""
    url = request.url
    return f"{url.path}?{url.query}" if url.query else url.path


templates.env.globals["request_full_path"] = _request_full_path


@app.get("/healthz")
def healthz() -> dict[str, Any]:
    """Liveness probe. Unauthenticated even in remote interactive mode."""

    return {
        "ok": True,
        "remote_interactive": remote_interactive_enabled(),
    }


def _source_fidelity_folder() -> Path:
    return INBOX_DIR / "source_fidelity" / "artifacts"


def _source_fidelity_filters(request: Request) -> dict[str, str]:
    return {
        key: str(request.query_params.get(key) or "")
        for key in ("state", "artifact_type", "recovery_kind", "berry", "source", "match_class", "warning")
    }


def _source_fidelity_queue_rows(filters: dict[str, str]) -> list[dict[str, Any]]:
    trusted_by_id = {row["id"]: row for row in published_evidence()}
    entities = {row["id"]: row for row in all_entities() if row.get("id")}
    signal_ids: set[str] = set()
    try:
        for signal in get_repositories(DATA_DIR, SCHEMAS_DIR).signals.list():
            signal_ids.update(str(item) for item in (signal.get("evidence_ids") or []) if item)
    except Exception:
        signal_ids = set()
    return build_queue_rows(
        load_recovery_artifacts(_source_fidelity_folder()),
        trusted_by_id,
        filters=filters,
        entities=entities,
        signal_ids=signal_ids,
    )


@app.get("/source-fidelity", response_class=HTMLResponse)
def source_fidelity_queue(request: Request) -> HTMLResponse:
    filters = _source_fidelity_filters(request)
    if not filters.get("state"):
        filters["state"] = "pending"
    rows = _source_fidelity_queue_rows(filters)
    pending_count = sum(1 for row in rows if row["review_state"] == "pending") if filters["state"] == "pending" else sum(
        1 for row in _source_fidelity_queue_rows({**filters, "state": "pending"})
    )
    return templates.TemplateResponse(
        request=request,
        name="source_fidelity_queue.html",
        context={
            "rows": rows,
            "filters": filters,
            "pending_count": pending_count,
            "pending_count": pending_count,
            "filter_query": filter_query(filters),
            "filter_query": filter_query(filters),
        },
    )


@app.get("/source-fidelity/{evidence_id}", response_class=HTMLResponse)
def source_fidelity_detail(request: Request, evidence_id: str) -> HTMLResponse:
    trusted = get_repositories(DATA_DIR, SCHEMAS_DIR).evidence.get(evidence_id)
    path = _source_fidelity_folder() / f"{evidence_id}.json"
    if not trusted or trusted.get("status") != "published" or not path.is_file():
        raise HTTPException(status_code=404, detail="source-fidelity recovery not found")
    artifact = json.loads(path.read_text(encoding="utf-8"))
    filters = _source_fidelity_filters(request)
    if not filters.get("state"):
        filters["state"] = "all"
    rows = _source_fidelity_queue_rows(filters)
    previous_id, next_id = neighbor_ids(rows, evidence_id)
    entities = {row["id"]: row for row in all_entities() if row.get("id")}
    query = filter_query(filters)
    return templates.TemplateResponse(
        request=request,
        name="source_fidelity_detail.html",
        context={
            "trusted": trusted,
            "artifact": artifact,
            "match_label": identity_proof_items(artifact)[0]["display_label"] if identity_proof_items(artifact) else "No matching details recorded",
            "reviewer": session_username(request) or review_username() or "",
            "review_state": review_status(artifact),
            "review_state": review_status(artifact),
            "recovery_kind": recovery_kind(artifact),
            "recovery_kind": recovery_kind(artifact),
            "identity_proof": identity_proof_items(artifact),
            "identity_proof": identity_proof_items(artifact),
            "warnings": warning_codes(artifact, trusted),
            "consequences": consequence_preview(trusted, artifact),
            "reader": reader_payload(artifact),
            "source_berries": berry_labels(trusted),
            "entities": named_ids(list(trusted.get("entity_ids") or []), entities),
            "geographies": named_ids(list(trusted.get("geography_ids") or trusted.get("region_ids") or []), entities),
            "previous_id": previous_id,
            "previous_id": previous_id,
            "next_id": next_id,
            "filter_query": query,
            "filter_query": query,
            "confirm_error": request.query_params.get("confirm_error") == "1",
            "confirm_error": request.query_params.get("confirm_error") == "1",
            "return_to": request.query_params.get("return_to") or "",
        },
    )


@app.post("/source-fidelity/{evidence_id}/decision")
def source_fidelity_decision(
    request: Request,
    evidence_id: str,
    decision: str = Form(...),
    reviewer: str = Form(""),
    confirm_affirm: str = Form(""),
    advance: str = Form(""),
    return_to: str = Form(""),
) -> RedirectResponse:
    trusted = get_repositories(DATA_DIR, SCHEMAS_DIR).evidence.get(evidence_id)
    path = _source_fidelity_folder() / f"{evidence_id}.json"
    if not trusted or trusted.get("status") != "published" or not path.is_file():
        raise HTTPException(status_code=404, detail="source-fidelity recovery not found")
    filters = _source_fidelity_filters(request)
    query = filter_query(filters)
    suffix = f"?{query}" if query else ""
    if decision == "affirmed" and confirm_affirm != "1":
        join = "&" if query else "?"
        return RedirectResponse(
            url=f"/source-fidelity/{evidence_id}{suffix}{join}confirm_error=1",
            status_code=303,
        )
    before = json.loads(path.read_text(encoding="utf-8"))
    # Resolve the next item before this decision removes the current item from
    # a pending/rejected/etc. filtered queue. Never mutate a second source.
    next_target = ""
    if advance == "1":
        nav_filters = dict(filters)
        if not nav_filters.get("state"):
            nav_filters["state"] = "pending"
        _previous_id, next_target = neighbor_ids(_source_fidelity_queue_rows(nav_filters), evidence_id)
    actor = session_username(request) or reviewer.strip() or review_username() or ""
    prior_state = str((before.get("review") or {}).get("status") or "pending")
    event = None
    try:
        after = decide_recovery_artifact(before, trusted, decision=decision, reviewer=actor)
        event = append_review_event(
            INBOX_DIR,
            workflow="source_fidelity_review",
            object_id=evidence_id,
            object_type="source_artifact",
            action=decision,
            prior_state=prior_state,
            new_state=decision,
            actor=actor,
            subject=trusted,
        )
        save_recovery_decision(path, before, after)
    except ValueError as exc:
        if event is not None:
            remove_created_event(event)
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except Exception:
        if event is not None:
            remove_created_event(event)
        raise
    session_return = _safe_review_return(return_to, fallback="")
    if is_session_return(session_return):
        return RedirectResponse(url=session_return, status_code=303)
    target = next_target or evidence_id
    return RedirectResponse(url=f"/source-fidelity/{target}{suffix}", status_code=303)


LOGIN_ERROR = "Username or password is incorrect."
LOGIN_THROTTLED = "Too many sign-in attempts. Try again in a few minutes."


def _login_page(
    request: Request,
    *,
    next_path: str,
    username: str = "",
    error: str | None = None,
) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={
            "next_path": safe_next_path(next_path),
            "username": username,
            "error": error,
        },
    )


@app.get("/login", response_class=HTMLResponse, response_model=None)
def login_form(request: Request, next: str = "") -> HTMLResponse | RedirectResponse:
    destination = safe_next_path(next)
    if session_username(request):
        return RedirectResponse(url=destination, status_code=303)
    return _login_page(request, next_path=destination)


@app.post("/login", response_model=None)
async def login_submit(
    request: Request,
    username: str = Form(""),
    password: str = Form(""),
    next: str = Form(""),
) -> HTMLResponse | RedirectResponse:
    destination = safe_next_path(next)
    presented_username = username.strip()
    if login_is_throttled(request):
        return _login_page(
            request,
            next_path=destination,
            username=presented_username,
            error=LOGIN_THROTTLED,
        )
    from app.services.analyst_accounts import account_credentials_match, first_login_destination
    operator_login = credentials_match(presented_username, password)
    if operator_login or account_credentials_match(INBOX_DIR, presented_username, password):
        try:
            destination = first_login_destination(INBOX_DIR, presented_username, destination)
        except ValueError:
            response = _login_page(request, next_path=destination, username=presented_username,
                                   error="Sign-in is temporarily unavailable. Please try again.")
            response.status_code = 503
            return response
        establish_session(request, presented_username)
        clear_login_failures(request)
        return RedirectResponse(url=destination, status_code=303)
    record_login_failure(request)
    return _login_page(
        request,
        next_path=destination,
        username=presented_username,
        error=LOGIN_ERROR,
    )


@app.post("/logout")
async def logout(request: Request) -> RedirectResponse:
    clear_session(request)
    return RedirectResponse(url="/login", status_code=303)


@app.post("/ui/context")
async def set_ui_context(
    request: Request,
    berry: str = Form(default="global"),
    view: str = Form(default=""),
    next: str = Form(default="/today"),
) -> RedirectResponse:
    current = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    berry_id = parse_berry(berry, BERRIES)
    feed_view = parse_feed_view(view or current["feed_view"])
    persist_ui_prefs(INBOX_DIR, berry=berry_id, feed_view=feed_view)
    response = RedirectResponse(url=safe_next_path(next), status_code=303)
    apply_ui_cookies(response, berry=berry_id, feed_view=feed_view)
    return response


_JSON_FOLDER_CACHE: dict[Path, tuple[tuple[tuple[str, int, int], ...], list[dict[str, Any]]]] = {}


def load_json_files(folder: Path) -> list[dict[str, Any]]:
    """Read every *.json file in a folder, cached against a signature of
    (filename, mtime) for every file currently in it.

    At the record volumes this project now runs at (1500+ evidence files
    from a single auto-capture session), re-reading and re-parsing every
    file on every call -- which this function did unconditionally before,
    and which every route calls at least once per request, often more --
    measured at 0.6-1.1s per call and made the whole app close to unusable.
    stat()-ing every file is still O(n), but a stat is microseconds versus
    milliseconds for a full read+parse, so this is a ~100-1000x speedup for
    the common case where nothing changed between calls.

    Correct by construction rather than by remembering to invalidate: the
    signature is recomputed from the actual filesystem state on every call,
    so any write through any code path -- save_evidence(), a direct
    path.write_text() elsewhere, even hand-editing a file outside the app --
    is picked up on the very next call. No dirty flag to forget to set.

    The signature includes st_size, not just mtime: some filesystems
    (notably overlayfs, used by many containers/CI) give coarse mtime
    granularity, so two writes to the same file within one tick can share an
    identical st_mtime_ns. Keying on mtime alone silently returned a stale
    cached read after a same-tick rewrite (e.g. saving a draft then
    re-listing in the same request). Including the byte size detects every
    content-length change through any code path; the only remaining blind
    spot is a same-size rewrite landing in the same mtime tick, which a
    content hash would close at the cost of the read this cache exists to
    avoid."""
    if not folder.exists():
        return []
    paths = sorted(folder.rglob("*.json"))

    def _signature_entry(path: Path) -> tuple[str, int, int]:
        stat_result = path.stat()
        return (str(path), stat_result.st_mtime_ns, stat_result.st_size)

    signature = tuple(_signature_entry(p) for p in paths)
    cached = _JSON_FOLDER_CACHE.get(folder)
    if cached is not None and cached[0] == signature:
        return cached[1]
    records: list[dict[str, Any]] = []
    for path in paths:
        with path.open("r", encoding="utf-8") as handle:
            records.append(json.load(handle))
    _JSON_FOLDER_CACHE[folder] = (signature, records)
    return records


def all_evidence() -> list[dict[str, Any]]:
    corpus = get_request_corpus()
    if corpus is not None:
        return corpus.evidence
    return get_repositories(DATA_DIR, SCHEMAS_DIR).evidence.list()


def unified_information(*, include_private: bool | None = None) -> list[dict[str, Any]]:
    """One live catalog. Public/static callers retain explicit export scope."""
    from app.services.information_catalog import load_information, stored_information_previews
    if include_private is None:
        include_private = AUTHORING_MODE
    corpus = get_request_corpus()
    if corpus is not None and include_private:
        return corpus.information
    from app.services.information_storage import enabled
    evidence = (stored_information_previews(INBOX_DIR) if include_private and enabled(inbox_dir=INBOX_DIR)
                else all_evidence() if include_private else published_evidence())
    return _social_eligible_outputs(load_information(evidence, INBOX_DIR, include_private=include_private))


def _social_eligible_outputs(records):
    from app.services.social_intelligence.output_eligibility import for_new_outputs
    return for_new_outputs(records, DATA_DIR, INBOX_DIR)


def published_evidence() -> list[dict[str, Any]]:
    corpus = get_request_corpus()
    if corpus is not None:
        return corpus.published_evidence
    records = _social_eligible_outputs([r for r in all_evidence() if r.get("status") == "published"
        and (AUTHORING_MODE or r.get("publication_scope") != "private")])
    return sorted(records, key=lambda r: r.get("published_date") or r.get("captured_date", ""), reverse=True)


def _evidence_index() -> dict[str, dict[str, Any]]:
    return {record["id"]: record for record in unified_information() if record.get("id")}


def unvalidated_auto_captured_evidence() -> list[dict[str, Any]]:
    """Auto-captured evidence still awaiting a human validate/purge decision
    -- already live in the newsfeed (see the "AUTO-CAPTURED -- UNVALIDATED"
    banner there), but also surfaced here so there's one place that shows
    everything waiting on a review decision, not just intake drafts.
    Excludes the pre-auto-capture seed dataset, which predates the
    `validated` field and was never part of this workflow.

    Sorted by the source's own monitoring_priority (the same field shown on
    the Sources page) so the most important items surface first -- a
    transparent, human-set signal, not an inferred score."""
    records = [r for r in all_evidence() if r.get("auto_captured") and not r.get("validated")]
    priority_by_source = {s["id"]: s.get("monitoring_priority") for s in load_sources()}
    return sorted(
        records,
        key=lambda r: (
            SOURCE_PRIORITY_RANK.get(priority_by_source.get(r.get("source_id")), 3),
            r.get("captured_date", ""),
        ),
    )


def all_entities() -> list[dict[str, Any]]:
    corpus = get_request_corpus()
    records = corpus.entities if corpus is not None else get_repositories(DATA_DIR, SCHEMAS_DIR).entities.list()
    return [row for row in records if AUTHORING_MODE or (row.get("attributes") or {}).get("catalog_visibility") != "workspace"]


def entity_index() -> dict[str, dict[str, Any]]:
    corpus = get_request_corpus()
    if corpus is not None:
        return {key: row for key, row in corpus.entity_index.items() if AUTHORING_MODE or (row.get("attributes") or {}).get("catalog_visibility") != "workspace"}
    return {entity["id"]: entity for entity in all_entities() if entity.get("id")}


def identity_redirects() -> list[dict[str, Any]]:
    return load_identity_redirects(DATA_DIR)


def living_catalog() -> list[dict[str, Any]]:
    return living_entities(all_entities(), redirects=identity_redirects())


# berry_label() lives in app/services/berries/geography.py (V2 Phase 2B.2)
# and is imported above; re-exported under this name for every existing
# caller (templates, scripts/build_static.py, tests).


def us_date(value: str | None) -> str:
    """Render a stored ISO YYYY-MM-DD date as US-style M/D/YYYY for display.
    Storage stays ISO everywhere (sorting, form inputs); this is display-only.
    Anything that isn't a plain ISO date (None, "—", partial/free text) is
    passed through unchanged rather than raising."""
    if not value or not isinstance(value, str):
        return value
    try:
        year, month, day = value.split("-")
        return f"{int(month)}/{int(day)}/{year}"
    except (ValueError, TypeError):
        return value


SENTENCE_SPLIT = re.compile(r'(?<=[a-z0-9)])([.!?])\s+(?=[A-Z"\'])')


def as_bullets(text: str | None) -> list[str]:
    """Split a prose field (evidence.summary, fact.statement, etc.) into its
    individual sentences for bullet-point display, without altering a single
    word of the stored text -- display-only, same as us_date.

    Imported evidence/fact text is dense (multiple distinct claims chained
    with commas and "and" into one paragraph) but not padded with literal
    filler; verified against every stored summary/why_it_matters/statement
    that this split point -- lowercase/digit/close-paren, then . ! or ?,
    then whitespace, then an uppercase letter or quote -- never lands mid
    sentence. The obvious naive regex (any ". " before a capital) would
    wrongly break mid-sentence on a person's middle initial ("David M.
    Brazelton"); requiring a non-capital before the punctuation avoids that
    without an abbreviation exception list."""
    if not text:
        return []
    parts = SENTENCE_SPLIT.split(text)
    sentences: list[str] = []
    buf = ""
    for i, part in enumerate(parts):
        if i % 2 == 0:
            buf = part
        else:
            sentences.append(buf + part)
            buf = ""
    if buf:
        sentences.append(buf)
    return [s.strip() for s in sentences if s.strip()]


def is_redundant_summary(summary: str | None, title: str | None) -> bool:
    """True when a "summary" carries no information beyond the headline --
    Google News search results always look like this, since their RSS
    <description> repeats "<headline>&nbsp;&nbsp;<publisher>" (no dash)
    while the matching title is "<headline> - <publisher>" (confirmed
    against the actual capture backlog). Showing that text as if it were a
    summary is worse than showing nothing: it looks like context was
    provided when none was. A direct publisher RSS feed's description is a
    real excerpt and won't match this.

    Compares against the headline portion of the title (before the last
    " - ") rather than the whole title, since the two fields use different
    headline/publisher delimiters -- a straight full-string comparison
    would miss the redundancy entirely."""
    def normalize(text: str | None) -> str:
        return re.sub(r"\s+", " ", (text or "").replace("&nbsp;", " ")).strip().lower()

    headline = title.rsplit(" - ", 1)[0] if title and " - " in title else title
    normalized_headline = normalize(headline)
    normalized_summary = normalize(summary)
    return bool(normalized_headline) and normalized_summary.startswith(normalized_headline)


def entity_path(entity_type: str, entity_id: str) -> str:
    """Canonical live/static href for an entity. Geography uses the
    Geography Intelligence workspace, not the generic entity shell."""
    if entity_type == "geography":
        return f"/geographies/{entity_id}"
    return f"/entities/{entity_type}/{entity_id}"


templates.env.filters["us_date"] = us_date
templates.env.filters["as_bullets"] = as_bullets
templates.env.filters["is_redundant_summary"] = is_redundant_summary
templates.env.filters["dated_label"] = dated_label
templates.env.filters["humanize_label"] = humanize_label
templates.env.globals["entity_path"] = entity_path


# REGIONS, REGION_LOOKUP, geography_region(), evidence_regions(),
# entity_regions() moved to app/services/berries/geography.py (V2 Phase
# 2B.2) and imported above -- re-exported under these names for every
# existing caller (templates, scripts/build_static.py, tests).


def related_entity_ids(entity_id: str, relationships: list[dict[str, Any]]) -> set[str]:
    related: set[str] = set()
    for rel in relationships:
        if rel.get("subject_id") == entity_id and rel.get("object_id"):
            related.add(rel["object_id"])
        elif rel.get("object_id") == entity_id and rel.get("subject_id"):
            related.add(rel["subject_id"])
    return related


def text_matches(needle: str, haystack: str) -> bool:
    """Case-insensitive search matching shared by the newsfeed, entity list,
    and global search. Tries an exact substring match first (fast path,
    preserves exact behavior for phrase queries like "example blue"). If
    that fails, falls back to per-word matching -- each query word must
    either appear as a substring somewhere in the haystack, or fuzzy-match
    one of its words -- so a near-miss spelling ("hortifruit", "hortifrit")
    still finds "Hortifrut". This is needed because, unlike the static
    build's Pagefind search, the live app has no other typo tolerance.
    Words under 4 characters are excluded from the fuzzy fallback: fuzzy
    matching on short strings produces too many unrelated near-hits to be
    useful ("cost" vs "costa" scores high on similarity but isn't a typo)."""
    needle = needle.strip().lower()
    if not needle:
        return True
    haystack = haystack.lower()
    if needle in haystack:
        return True

    haystack_words = re.findall(r"[a-z0-9]+", haystack)
    query_words = re.findall(r"[a-z0-9]+", needle)
    if not query_words:
        return False
    for word in query_words:
        if word in haystack:
            continue
        if len(word) < 4 or not difflib.get_close_matches(word, haystack_words, n=1, cutoff=0.82):
            return False
    return True


def filter_evidence(
    records: list[dict[str, Any]],
    q: str | None = None,
    berry: str | None = None,
    source: str | None = None,
    priority: str | None = None,
    competitor: str | None = None,
    geography: str | None = None,
    region: str | None = None,
    media_format: str | None = None,
    entities: dict[str, dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    results = records

    if q:
        needle = q.strip().lower()
        if needle:
            def matches_text(record: dict[str, Any]) -> bool:
                from app.services.topic_retrieval import match_record, plan_query, record_passages
                plan = plan_query(q)
                if match_record(record, plan, entities=entities):
                    return True
                if plan.cane_type or plan.exclusions or plan.phrases or plan.start or plan.end:
                    return False
                haystack = " ".join(
                    [
                        record.get("title", ""),
                        record.get("summary", ""),
                        record.get("why_it_matters", ""),
                        " ".join(record.get("tags", [])),
                        " ".join(p for _, p in record_passages(record)),
                    ]
                )
                return text_matches(needle, haystack)

            results = [r for r in results if matches_text(r)]

    if berry:
        results = [r for r in results if berry in (r.get("berry_ids") or [])]

    if source:
        results = [r for r in results if r.get("source_type") == source]

    if media_format:
        results = [r for r in results if r.get("media_format") == media_format]

    if competitor:
        results = [r for r in results if competitor in (r.get("entity_ids") or [])]

    if geography:
        # Same dual convention as evidence_regions(): a geography may only
        # appear in entity_ids, not the dedicated geography_ids array.
        results = [
            r for r in results
            if geography in (r.get("geography_ids") or []) or geography in (r.get("entity_ids") or [])
        ]

    if region:
        region_entities = entities if entities is not None else entity_index()
        results = [r for r in results if region in evidence_regions(r, region_entities)]

    if priority:
        dimension, _, level = priority.partition(":")
        if dimension and level:
            def matches_priority(record: dict[str, Any]) -> bool:
                value = (record.get("priority") or {}).get(dimension) or {}
                return value.get("level") == level

            results = [r for r in results if matches_priority(r)]

    return results


def filter_options(records: list[dict[str, Any]], entities: dict[str, dict[str, Any]]) -> dict[str, Any]:
    berries = sorted({b for r in records for b in (r.get("berry_ids") or [])})
    sources = sorted({r.get("source_type") for r in records if r.get("source_type")})
    media_formats = sorted({r.get("media_format") for r in records if r.get("media_format")})
    competitor_ids = {
        e for r in records for e in (r.get("entity_ids") or []) if entities.get(e, {}).get("entity_type") == "company"
    }
    geography_ids = {g for r in records for g in (r.get("geography_ids") or []) if g in entities}
    geography_ids |= {
        e for r in records for e in (r.get("entity_ids") or []) if entities.get(e, {}).get("entity_type") == "geography"
    }
    competitors = sorted(
        ({"id": i, "name": entities[i]["name"]} for i in competitor_ids), key=lambda c: c["name"]
    )
    geographies = sorted(
        ({"id": i, "name": entities[i]["name"]} for i in geography_ids), key=lambda g: g["name"]
    )
    return {
        "berries": berries,
        "sources": sources,
        "media_formats": media_formats,
        "competitors": competitors,
        "geographies": geographies,
        "regions": REGIONS,
    }


def filter_entities(
    records: list[dict[str, Any]],
    all_entities_idx: dict[str, dict[str, Any]],
    all_evidence_list: list[dict[str, Any]],
    all_relationships_list: list[dict[str, Any]],
    q: str | None = None,
    berry: str | None = None,
    region: str | None = None,
    company: str | None = None,
) -> list[dict[str, Any]]:
    results = [r for r in records if not (r.get('entity_type') == 'variety' and (r.get('attributes') or {}).get('catalog_removed'))]

    if q:
        needle = q.strip().lower()

        def matches_text(entity: dict[str, Any]) -> bool:
            attrs = entity.get("attributes") or {}
            haystack = " ".join(
                [
                    entity.get("name", ""),
                    " ".join(entity.get("aliases", [])),
                    entity.get("description", ""),
                    str(attrs.get("selection_code", "")),
                    str(attrs.get("breeder_code", "")),
                    str(attrs.get("patent_number", "")),
                    str(attrs.get("trade_name", "")),
                    str(attrs.get("commercial_name", "")),
                    str(attrs.get("denomination", "")),
                    " ".join(str(row.get("note") or "") for row in attrs.get("catalog_sources", [])),
                    " ".join(str(row.get("number") or "") for row in attrs.get("catalog_rights", [])),
                    " ".join(str(row.get("name") or "") for row in attrs.get("catalog_connections", [])),
                ]
            )
            return text_matches(needle, haystack)

        results = [e for e in results if matches_text(e)]

    if berry:
        results = [e for e in results if berry in (e.get("berry_ids") or [])]

    if region:
        results = [e for e in results if region in entity_regions(e, all_entities_idx, all_evidence_list)]

    if company:
        related = related_entity_ids(company, all_relationships_list)
        if AUTHORING_MODE and any(e.get("entity_type") == "variety" for e in results):
            from app.services.variety_catalog_import import effective_record, imported_enrichment
            enrichment = imported_enrichment(INBOX_DIR)
            related = set(related) | {e["id"] for e in results if e.get("entity_type") == "variety"
                and any(row.get("entity_id") == company for row in effective_record(e, enrichment).get("attributes", {}).get("catalog_connections", []))}
        results = [e for e in results if e["id"] in related]

    return results


PRIORITY_DIMENSIONS = ["reading", "testing", "commercial_position", "monitoring"]
PRIORITY_LEVELS = ["high", "medium", "low", "none"]


def slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return re.sub(r"-{2,}", "-", text).strip("-")


def new_draft_id(title: str) -> str:
    stamp = datetime.now().strftime("%Y%m%d%H%M%S")
    suffix = secrets.token_hex(2)
    slug = slugify(title)[:40] or "draft"
    return f"ev-{stamp}-{suffix}-{slug}"


def safe_filename(name: str) -> str:
    name = Path(name).name
    name = re.sub(r"[^A-Za-z0-9._-]", "_", name)
    return name or "attachment"


def list_drafts() -> list[dict[str, Any]]:
    from app.services.information_storage import enabled, information_directory
    records = load_json_files(information_directory(inbox_dir=INBOX_DIR))
    if enabled(inbox_dir=INBOX_DIR):
        records = [record for record in records if record.get("status") != "published"]
    return sorted(records, key=lambda r: r.get("captured_date", ""), reverse=True)


_DRAFT_BODY_FIELDS = {
    "article",
    "transcript",
    "transcript_segments",
    "transcript_excerpt",
    "raw_content",
    "raw_html",
    "source_text",
    "publisher_description",
    "attachments",
    "source_artifact",
}


def list_drafts_metadata() -> list[dict[str, Any]]:
    """Body-free draft inventory for ops surfaces that only need metadata."""
    return [
        {key: value for key, value in record.items() if key not in _DRAFT_BODY_FIELDS}
        for record in list_drafts()
    ]


def list_pending_drafts() -> list[dict[str, Any]]:
    """Active review queue only; list_drafts() remains the complete audit set.

    Static leak checks and duplicate detection must still see rejected drafts,
    even though an explicit decision removes them from the active queue.
    """
    return [record for record in list_drafts() if record.get("status", "draft") != "rejected"]


def get_draft(draft_id: str) -> dict[str, Any] | None:
    if not AUTHORING_MODE:
        return None
    from app.services.information_storage import enabled, get_record
    if enabled(inbox_dir=INBOX_DIR):
        record = get_record(draft_id, inbox_dir=INBOX_DIR)
        return record if record is not None and record.get("status") != "published" else None
    path = INBOX_DIR / "evidence" / f"{draft_id}.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def pending_publication_drafts() -> list[dict[str, Any]]:
    drafts = [
        record
        for record in list_pending_drafts()
        if record.get("evidence_role") == "publication_artifact"
    ]
    # Recency first within a tier, but direct berry intelligence must
    # outrank adjacent stories (agtech/trade/labor/weather with only an
    # incidental berry mention) by default -- two stable sorts achieve
    # "tier first, recency second" without a mixed asc/desc sort key.
    # Podcast/video drafts carry no relevance_tier at all (that screen is
    # article-specific) and are treated as tier-neutral, same rank as direct.
    drafts.sort(
        key=lambda record: record.get("published_date") or record.get("captured_date") or "",
        reverse=True,
    )
    drafts.sort(key=lambda record: 1 if record.get("relevance_tier") == "adjacent" else 0)
    return drafts


def adjacent_publication_draft_id(draft_id: str, *, step: int = 1) -> str | None:
    ids = [record["id"] for record in pending_publication_drafts() if record.get("id")]
    if not ids:
        return None
    try:
        index = ids.index(draft_id)
    except ValueError:
        return ids[0]
    next_index = index + step
    if 0 <= next_index < len(ids):
        return ids[next_index]
    return None


def save_draft(record: dict[str, Any], *, review_update: bool = False) -> None:
    from app.services.information_storage import upsert_record
    upsert_record(record, inbox_dir=INBOX_DIR, origin="intake", preserve_existing=False,
                  allow_review_update=review_update)
    from app.services import news_tags
    news_tags.incremental(INBOX_DIR, [record])


def save_attachment(draft_id: str, upload: UploadFile) -> dict[str, str]:
    from app.services.information_storage import assets_dir
    folder = assets_dir(inbox_dir=INBOX_DIR) / draft_id
    folder.mkdir(parents=True, exist_ok=True)
    filename = safe_filename(upload.filename or "attachment")
    path = folder / filename
    with path.open("wb") as handle:
        handle.write(upload.file.read())
    return {
        "filename": filename,
        "content_type": upload.content_type or "",
        "url": f"/intake/{draft_id}/attachments/{filename}",
    }


def split_list(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


def append_unique(items: list[str], value: str) -> list[str]:
    return items if value in items else [*items, value]


def entity_folder(entity_type: str) -> str:
    return ENTITY_FOLDER_OVERRIDES.get(entity_type, f"{entity_type}s")


def all_facts() -> list[dict[str, Any]]:
    corpus = get_request_corpus()
    if corpus is not None:
        return corpus.facts
    return _social_eligible_outputs(get_repositories(DATA_DIR, SCHEMAS_DIR).facts.list())


def variety_candidate_universe() -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    """Read-only mix of inbox candidates and corpus-discovered names.

    GET never writes inbox or trusted data. Discovered rows are proposed
    Variety Candidates, never canonical Varieties.
    """
    entities = all_entities()
    varieties = [entity for entity in entities if entity.get("entity_type") == "variety"]
    inbox = load_variety_candidates(INBOX_DIR) if AUTHORING_MODE else []
    published = published_evidence()
    article_sources, article_counts = [], None
    if AUTHORING_MODE:
        from app.services.variety_universe.article_sources import available_article_sources
        article_sources, article_counts = available_article_sources(
            published, INBOX_DIR, pending=list_drafts())
    report = build_discovered_candidates(
        varieties=varieties,
        entities=entities,
        published_evidence=published,
        facts=all_facts(),
        existing_candidates=inbox,
        source_text_records=article_sources,
    )
    if article_counts is not None:
        report["article_sources"] = article_counts
        company_ids = {row['id'] for row in entities if row.get('entity_type') in {'company','brand','breeding_program'}}
        # Body-free metadata from the already-selected exact-identity article
        # inventory. Reuse it for private company handoffs without another scan.
        report['article_source_context'] = {row['id']: {
            'company_ids': [key for key in row.get('entity_ids') or [] if key in company_ids],
            'title': row.get('title') or '', 'source_name': row.get('source_name') or '',
            'source_url': row.get('source_url') or '', 'published_date': row.get('published_date') or '',
            'reviewed': row.get('status') == 'published',
        } for row in article_sources}
    visible = merge_visible_candidates(inbox, report["candidates"], report=report)
    if AUTHORING_MODE:
        from app.services.variety_portfolio_coverage import load_portfolio_observations, reconcile_portfolios
        try:
            _portfolio_sources, visible = reconcile_portfolios(
                sources=load_portfolio_observations(DATA_DIR), varieties=varieties,
                entities=entities, candidates=visible,
            )
            report["portfolio_sources"] = _portfolio_sources
        except ValueError as exc:
            report["portfolio_error"] = str(exc)
    return varieties, visible, report


def company_source_varieties(entity_id: str, portfolio: dict | None) -> dict | None:
    """Private, read-only source names; never part of trusted portfolio metrics."""
    if not AUTHORING_MODE:
        return None
    from app.services.company_variety_discoveries import company_variety_discoveries
    from app.services.identity_read_model import identity_read_model_scope
    with identity_read_model_scope():
        _varieties, _candidates, report = variety_candidate_universe()
    return company_variety_discoveries(
        entity_id=entity_id, sources=report.get("portfolio_sources", []),
        article_mentions=report.get('mentions', []), candidates=_candidates,
        article_context=report.get('article_source_context', {}),
        catalog_variety_ids={row['id'] for row in _varieties},
        linked_variety_ids={row["id"] for row in (portfolio or {}).get("variety_rows", [])},
        error=report.get("portfolio_error", ""),
    )


def all_relationships() -> list[dict[str, Any]]:
    corpus = get_request_corpus()
    if corpus is not None:
        return corpus.relationships
    return get_repositories(DATA_DIR, SCHEMAS_DIR).relationships.list()


def facts_for_evidence(evidence_id: str) -> list[dict[str, Any]]:
    return get_query_services(DATA_DIR, SCHEMAS_DIR).reference.facts_for_evidence(evidence_id)


def relationships_for_evidence(evidence_id: str) -> list[dict[str, Any]]:
    return get_query_services(DATA_DIR, SCHEMAS_DIR).reference.relationships_for_evidence(evidence_id)


def facts_for_entity(entity_id: str) -> list[dict[str, Any]]:
    return get_query_services(DATA_DIR, SCHEMAS_DIR).entity_intelligence.facts_for_entity(entity_id)


def relationships_for_entity(entity_id: str, relationships: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [r for r in relationships if entity_id in (r.get("subject_id"), r.get("object_id"))]


def grouped_relationships_for_entity(
    entity_id: str, relationships: list[dict[str, Any]], entities: dict[str, dict[str, Any]]
) -> list[dict[str, Any]]:
    """An entity's relationships as directed, evidence-linked edges to the
    *other* entity on each one -- generic and entity-type-agnostic (V2 Phase
    1.5B, BL-027/BL-028). Renders honestly: the predicate itself (owns,
    licenses, develops, sells, ...) is shown as recorded, never collapsed
    into a stronger/weaker implied relationship (e.g. a 'licenses' edge is
    never displayed or treated as if it were 'owns'). 'direction' lets a
    template phrase it naturally ("X owns Y" vs "Y is owned by X") without
    guessing which side is more important."""
    rows = []
    for rel in relationships_for_entity(entity_id, relationships):
        if rel.get("subject_id") == entity_id:
            other_id, direction = rel.get("object_id"), "outgoing"
        else:
            other_id, direction = rel.get("subject_id"), "incoming"
        other = entities.get(other_id)
        if other is None:
            continue
        rows.append(
            {
                "predicate": rel.get("predicate"),
                "direction": direction,
                "other": other,
                "status": rel.get("status"),
                "confidence": rel.get("confidence"),
                "effective_date": rel.get("effective_date"),
                "notes": rel.get("notes"),
                "evidence_ids": rel.get("evidence_ids") or [],
            }
        )
    return rows


def signals_for_entity(entity_id: str) -> list[dict[str, Any]]:
    return get_query_services(DATA_DIR, SCHEMAS_DIR).entity_intelligence.signals_for_entity(entity_id)


def assessments_for_entity(entity_id: str) -> list[dict[str, Any]]:
    return get_query_services(DATA_DIR, SCHEMAS_DIR).entity_intelligence.assessments_for_entity(entity_id)


def recommendations_for_entity(entity_id: str) -> list[dict[str, Any]]:
    return get_query_services(DATA_DIR, SCHEMAS_DIR).entity_intelligence.recommendations_for_entity(entity_id)


def strategic_questions_for_entity(
    entity_id: str,
    linked_evidence: list[dict[str, Any]],
    entity_signals: list[dict[str, Any]],
    entity_assessments: list[dict[str, Any]],
    entity_recommendations: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Strategic Questions this entity actually bears on -- the union of SQs
    named on its own linked Evidence and on any Signal/Assessment/
    Recommendation that touches it. Generic and core: the mechanism is
    entity-type-agnostic, it just follows the strategic_question_ids field
    every one of these record types already carries. entity_id is unused
    (kept for call-site compatibility -- it always was)."""
    return get_query_services(DATA_DIR, SCHEMAS_DIR).entity_intelligence.strategic_questions_for_entity(
        linked_evidence, entity_signals, entity_assessments, entity_recommendations
    )


# variety_trait_profile(), _normalize_patent_number(), variety_patent_link()
# moved to app/services/berries/variety.py (V2 Phase 2B.2) and imported
# above -- re-exported under these names for every existing caller.

# SEED_FIXTURE_ENTITY_IDS, SEED_FIXTURE_EVIDENCE_IDS, PRIMARY_SOURCE_TYPES,
# and every landscape_*() helper moved to app/services/berries/landscape.py's
# BerriesLandscapeService (V2 Phase 2B.2). landscape_context() below is now
# a thin route-facing wrapper -- tests and scripts/build_static.py call
# main.landscape_context() exactly as before; only its internals changed.


def landscape_context(
    berry_id: str, region: str = "global", intelligence_state: str = "all"
) -> dict[str, Any]:
    allowed_regions = {"global", "americas", "emea", "australia-nz", "asia"}
    allowed_states = {"all", "observed", "tested"}
    region = region if region in allowed_regions else "global"
    intelligence_state = intelligence_state if intelligence_state in allowed_states else "all"
    return {
        **_output_landscape_service().landscape_context(berry_id),
        "berry_label": berry_label(berry_id),
        "selected_region": region,
        "selected_intelligence_state": intelligence_state,
    }


# max_priority_level() and entity_activity() moved to app/queries/timeline.py
# (V2 Phase 2B.2) and imported above -- re-exported under these names for
# every existing caller.


def load_strategic_questions() -> list[dict[str, Any]]:
    corpus = get_request_corpus()
    if corpus is not None:
        return corpus.strategic_questions
    return get_repositories(DATA_DIR, SCHEMAS_DIR).strategic_questions.list()


def strategic_question_by_id(sq_id: str) -> dict[str, Any] | None:
    for sq in load_strategic_questions():
        if sq.get("id") == sq_id:
            return sq
    return None


def evidence_for_strategic_question(sq_id: str) -> list[dict[str, Any]]:
    return get_query_services(DATA_DIR, SCHEMAS_DIR).reference.evidence_for_strategic_question(sq_id)


def resolve_strategic_question_ids(text: str) -> list[str]:
    """Same matching rule as the Signal create route: each comma-separated
    entry may be an existing strategic question's id or its title."""
    sq_ids: list[str] = []
    strategic_questions = load_strategic_questions()
    for entry in split_list(text):
        needle = entry.strip().lower()
        for sq in strategic_questions:
            if sq.get("id", "").lower() == needle or sq.get("title", "").lower() == needle:
                sq_ids.append(sq["id"])
                break
    return sq_ids


def all_signals() -> list[dict[str, Any]]:
    corpus = get_request_corpus()
    if corpus is not None:
        return corpus.signals
    return _social_eligible_outputs(get_repositories(DATA_DIR, SCHEMAS_DIR).signals.list())


def signal_by_id(signal_id: str) -> dict[str, Any] | None:
    for signal in all_signals():
        if signal.get("id") == signal_id:
            return signal
    return None


def save_signal(record: dict[str, Any]) -> None:
    get_repositories(DATA_DIR, SCHEMAS_DIR).signals.create(record)


def new_signal_id(title: str) -> str:
    stamp = datetime.now().strftime("%Y%m%d%H%M%S")
    suffix = secrets.token_hex(2)
    slug = slugify(title)[:40] or "signal"
    return f"signal-{stamp}-{suffix}-{slug}"


def all_assessments() -> list[dict[str, Any]]:
    corpus = get_request_corpus()
    if corpus is not None:
        return corpus.assessments
    return _social_eligible_outputs(get_repositories(DATA_DIR, SCHEMAS_DIR).assessments.list())


def assessment_by_id(assessment_id: str) -> dict[str, Any] | None:
    for record in all_assessments():
        if record.get("id") == assessment_id:
            return record
    return None


def save_assessment(record: dict[str, Any]) -> None:
    get_repositories(DATA_DIR, SCHEMAS_DIR).assessments.create(record)


def update_assessment(record: dict[str, Any]) -> None:
    get_repositories(DATA_DIR, SCHEMAS_DIR).assessments.update(record["id"], record)


def new_assessment_id(title: str) -> str:
    stamp = datetime.now().strftime("%Y%m%d%H%M%S")
    suffix = secrets.token_hex(2)
    slug = slugify(title)[:40] or "assessment"
    return f"assessment-{stamp}-{suffix}-{slug}"


def all_recommendations() -> list[dict[str, Any]]:
    corpus = get_request_corpus()
    if corpus is not None:
        return corpus.recommendations
    return _social_eligible_outputs(get_repositories(DATA_DIR, SCHEMAS_DIR).recommendations.list())


def recommendation_by_id(recommendation_id: str) -> dict[str, Any] | None:
    for record in all_recommendations():
        if record.get("id") == recommendation_id:
            return record
    return None


def save_recommendation(record: dict[str, Any]) -> None:
    get_repositories(DATA_DIR, SCHEMAS_DIR).recommendations.create(record)


def new_recommendation_id(title: str) -> str:
    stamp = datetime.now().strftime("%Y%m%d%H%M%S")
    suffix = secrets.token_hex(2)
    slug = slugify(title)[:40] or "recommendation"
    return f"recommendation-{stamp}-{suffix}-{slug}"


def queue_items(dimension: str) -> list[dict[str, Any]]:
    items = [r for r in published_evidence() if (r.get("priority") or {}).get(dimension, {}).get("level", "none") != "none"]
    # Two stable sorts compose: newest-first within a level, levels ordered high -> low.
    items = sorted(items, key=lambda r: r.get("published_date") or r.get("captured_date", ""), reverse=True)
    items = sorted(
        items,
        key=lambda r: PRIORITY_RANK.get((r.get("priority") or {}).get(dimension, {}).get("level"), 9),
    )
    return items


def queue_counts() -> dict[str, int]:
    return {dim: len(queue_items(dim)) for dim in PRIORITY_DIMENSIONS}


def unresolved_entities() -> list[dict[str, Any]]:
    return [e for e in all_entities() if e.get("status") == "unverified"]


def sources_file() -> Path:
    return DATA_DIR / "configuration" / "sources.json"


def load_sources() -> list[dict[str, Any]]:
    corpus = get_request_corpus()
    if corpus is not None:
        return corpus.sources
    return get_repositories(DATA_DIR, SCHEMAS_DIR).sources.list()


def save_sources(sources: list[dict[str, Any]]) -> None:
    repository = get_repositories(DATA_DIR, SCHEMAS_DIR).sources
    desired = {source["id"]: source for source in sources}
    existing_ids = {source["id"] for source in repository.list()}
    for source_id in existing_ids - desired.keys():
        repository.delete(source_id)
    for source_id, source in desired.items():
        if source_id in existing_ids:
            repository.update(source_id, source)
        else:
            repository.create(source)


def bump_source_tally(source_id: str | None, field: str) -> None:
    """Record a human Validate/Purge decision against the source that
    captured the item -- the transparent, inspectable feedback signal this
    project uses instead of a black-box relevance model: every count here
    traces back to an actual reviewer decision on an actual item, visible
    on the Sources page, not a learned score nobody can audit."""
    if not source_id:
        return
    sources = load_sources()
    for source in sources:
        if source["id"] == source_id:
            source[field] = source.get(field, 0) + 1
            save_sources(sources)
            return


def blocked_domains_file() -> Path:
    return DATA_DIR / "configuration" / "blocked_domains.json"


def load_blocked_domains() -> list[str]:
    path = blocked_domains_file()
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def save_blocked_domains(domains: list[str]) -> None:
    path = blocked_domains_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(sorted(set(domains)), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def domain_of(url: str) -> str:
    return urlparse(url).netloc.lower().removeprefix("www.")


# Never a legitimate block target: it's Google News's own redirect host,
# not a publisher. Records captured before origin_domain existed (or any
# future bug that fails to resolve a real publisher) fall back to this
# domain -- blocking it would silently disable every keyword source at
# once, not just one noisy outlet. block_domain() below is the only place
# that's allowed to add to the blocklist, specifically so this guard can't
# be bypassed by a new call site forgetting to check it.
UNBLOCKABLE_DOMAINS = {"news.google.com"}


def add_blocked_domain(domain: str) -> bool:
    """Add a domain to the blocklist. Returns False (no-op) for a domain in
    UNBLOCKABLE_DOMAINS or empty, True if it was actually added."""
    if not domain or domain in UNBLOCKABLE_DOMAINS:
        return False
    domains = load_blocked_domains()
    domains.append(domain)
    save_blocked_domains(domains)
    return True


def new_source_id(label: str) -> str:
    stamp = datetime.now().strftime("%Y%m%d%H%M%S")
    suffix = secrets.token_hex(2)
    slug = slugify(label)[:40] or "source"
    return f"source-{stamp}-{suffix}-{slug}"


def google_news_rss_url(term: str) -> str:
    return f"https://news.google.com/rss/search?q={quote(term)}&hl=en-US&gl=US&ceid=US:en"


def next_check_due(source: dict[str, Any]) -> str | None:
    """When a source is next due for review, derived from update_cadence +
    last_checked_at rather than stored -- so it's never stale relative to
    whatever "today" actually is. None means "never due" (event-driven
    cadence, or no cadence set), not "overdue"."""
    cadence = source.get("update_cadence")
    days = SOURCE_CADENCE_DAYS.get(cadence)
    if days is None:
        return None
    last_checked = source.get("last_checked_at")
    if not last_checked:
        return date.today().isoformat()
    try:
        last_date = datetime.fromisoformat(last_checked).date()
    except ValueError:
        return date.today().isoformat()
    return (last_date + timedelta(days=days)).isoformat()


def source_is_due(source: dict[str, Any]) -> bool:
    due = next_check_due(source)
    return bool(due and due <= date.today().isoformat())


def source_has_coverage_gap(source: dict[str, Any]) -> bool:
    return not source.get("berry_ids") or not source.get("region_coverage")


def filter_sources(
    sources: list[dict[str, Any]],
    entity_type: str | None = None,
    berry: str | None = None,
    region: str | None = None,
    priority: str | None = None,
    view: str | None = None,
) -> list[dict[str, Any]]:
    results = sources
    if entity_type:
        results = [s for s in results if entity_type in (s.get("entity_types") or [])]
    if berry:
        results = [s for s in results if berry in (s.get("berry_ids") or [])]
    if region:
        results = [s for s in results if region in (s.get("region_coverage") or [])]
    if priority:
        results = [s for s in results if s.get("monitoring_priority") == priority]
    if view == "gaps":
        results = [s for s in results if source_has_coverage_gap(s)]
    elif view == "due":
        results = [s for s in results if source_is_due(s)]
    return results


SOURCE_PRIORITY_RANK = {"high": 0, "medium": 1, "low": 2}


def group_sources(sources: list[dict[str, Any]], group_by: str) -> list[tuple[str, list[dict[str, Any]]]]:
    """Group already-filtered sources for display, sorted High-priority-first
    within each group (per the spec's grouped views). A source with several
    values for the grouping field (e.g. covers three berries) legitimately
    appears in each of those groups -- that's the multi-select tagging
    working as intended, not a duplicate bug."""
    labels = {"berry": BERRIES, "region": SOURCE_REGIONS, "entity_type": SOURCE_ENTITY_TYPES}.get(
        group_by, SOURCE_ENTITY_TYPES
    )
    key_field = {"berry": "berry_ids", "region": "region_coverage", "entity_type": "entity_types"}.get(
        group_by, "entity_types"
    )
    sorted_sources = sorted(sources, key=lambda s: SOURCE_PRIORITY_RANK.get(s.get("monitoring_priority"), 3))

    groups: dict[str, list[dict[str, Any]]] = {}
    for source in sorted_sources:
        keys = source.get(key_field) or []
        if not keys:
            groups.setdefault("Untagged", []).append(source)
        for key in keys:
            groups.setdefault(labels.get(key, key), []).append(source)
    return sorted(groups.items(), key=lambda item: (item[0] == "Untagged", item[0]))


def source_feed_url(source: dict[str, Any]) -> str:
    if source.get("type") == "keyword":
        return google_news_rss_url(source.get("value", ""))
    return source.get("value", "")


def existing_evidence_source_urls() -> set[str]:
    return {r["source_url"] for r in all_evidence() if r.get("source_url")}


_HTML_TAG_RE = re.compile(r"<[^>]+>")


def strip_html(text: str) -> str:
    return _HTML_TAG_RE.sub("", text or "").strip()


def entry_published_date(entry: Any) -> str | None:
    parsed = getattr(entry, "published_parsed", None) or getattr(entry, "updated_parsed", None)
    if not parsed:
        return None
    try:
        return date(parsed.tm_year, parsed.tm_mon, parsed.tm_mday).isoformat()
    except (TypeError, ValueError):
        return None


def build_auto_evidence(entry: Any, source: dict[str, Any]) -> dict[str, Any]:
    title = strip_html(getattr(entry, "title", "") or "(untitled)")
    summary = strip_html(getattr(entry, "summary", "") or getattr(entry, "description", ""))
    evidence_id = new_draft_id(title)
    rationale = f"Auto-captured from source '{source.get('label')}'; not yet reviewed."

    # A keyword source's link is a Google News redirect (news.google.com),
    # never the publisher's own domain -- every keyword-captured item would
    # otherwise report the same fake domain, which both mislabels who
    # actually published it and makes the domain blocklist useless (blocking
    # "news.google.com" would block every keyword source at once). Google
    # News RSS entries carry the real outlet in entry.source.{href,title};
    # a plain RSS feed entry has no .source at all because it IS already the
    # publisher's own feed, so the feed's own link/label are already correct.
    origin = getattr(entry, "source", None)
    publisher_name = (origin.get("title") if origin else None) or source.get("label", "")
    publisher_url = (origin.get("href") if origin else None) or getattr(entry, "link", "") or ""

    return {
        "id": evidence_id,
        "record_type": "evidence",
        "status": "published",
        "source_type": "rss_feed" if source.get("type") == "rss" else "news_search",
        "title": title,
        "source_name": publisher_name,
        "source_id": source.get("id"),
        "source_url": getattr(entry, "link", "") or "",
        "origin_domain": domain_of(publisher_url),
        "published_date": entry_published_date(entry),
        "captured_date": date.today().isoformat(),
        "summary": summary[:2000],
        "why_it_matters": "",
        "submitted_by": f"source-monitor:{source.get('label', source.get('id', ''))}",
        "berry_ids": list(source.get("berry_ids") or []),
        "geography_ids": [],
        "entity_ids": [],
        "fact_ids": [],
        "relationship_ids": [],
        "strategic_question_ids": [],
        "tags": [t for t in [source.get("label")] if t],
        "auto_captured": True,
        "validated": False,
        "priority": {
            dim: {"level": "none", "rationale": rationale}
            for dim in PRIORITY_DIMENSIONS
        },
    }


def name_matchers_for_type(entity_type: str, entities: dict[str, dict[str, Any]] | None = None) -> list[tuple[str, "re.Pattern[str]"]]:
    """(entity_id, compiled word-boundary regex) for every name/alias of the
    given entity type, at least 4 characters. The length floor exists
    because this project's actual geography/company names are all >=4
    chars (shortest is "Peru") -- a shorter floor would risk matching
    common words as false positives (an unfiltered "US" would match the
    pronoun "us" in ordinary prose)."""
    records = entities if entities is not None else entity_index()
    return matchers_from_entities(records, entity_type)


def auto_tag_geography_and_entities(
    record: dict[str, Any],
    geo_matchers: list[tuple[str, "re.Pattern[str]"]] | None = None,
    company_matchers: list[tuple[str, "re.Pattern[str]"]] | None = None,
) -> dict[str, Any]:
    """Best-effort, deterministic name/alias matching against known
    geography and company entities, applied only to still-unreviewed
    auto-captured evidence -- never touches a record a human has already
    validated. This is pattern matching, not verification: it exists so a
    newsfeed card isn't blank on region/company where the real answer is
    knowable from the text, not to assert the match is correct. Records it
    tags get auto_tagged: true so every display surface can show that
    distinction rather than presenting an inferred tag as a reviewed one.

    Pass precomputed matchers when tagging many records in a loop (e.g. a
    backfill pass) -- name_matchers_for_type() rebuilds its list from every
    entity on each call, wasteful to redo per record."""
    if not record.get("auto_captured") or record.get("validated"):
        return record
    if geo_matchers is None:
        geo_matchers = name_matchers_for_type("geography")
    if company_matchers is None:
        company_matchers = name_matchers_for_type("company")

    haystack = f"{record.get('title', '')} {record.get('summary', '')}"
    return apply_known_name_matches(
        record,
        haystack,
        geo_matchers=geo_matchers,
        company_matchers=company_matchers,
    )


def fetch_source_entries(source: dict[str, Any]) -> list[Any]:
    url = source_feed_url(source)
    if not url:
        return []
    response = httpx.get(
        url,
        timeout=SOURCE_FETCH_TIMEOUT_SECONDS,
        headers={"User-Agent": SOURCE_USER_AGENT},
        follow_redirects=True,
    )
    response.raise_for_status()
    parsed = feedparser.parse(response.content)
    return list(parsed.entries or [])


def check_source(source: dict[str, Any], seen_urls: set[str], blocked_domains: set[str] | None = None) -> int:
    """Fetch one source, write genuinely new evidence (capped per check), return count written.

    A broad first-time source (especially a keyword search) can match dozens
    of historical items at once; writing all of them in one pass would flood
    the feed. Anything past the cap is simply left unwritten and picked up
    on a later check, since it's still "new" until it's actually written.

    Reference sources (annual reports, government statistics portals,
    association reports -- most of the seeded source registry) have no feed
    to fetch at all; they're tracked for review cadence, not polled.
    """
    if source.get("type") == "reference":
        return 0
    entries = fetch_source_entries(source)
    blocked = load_blocked_domains() if blocked_domains is None else blocked_domains
    geo_matchers = name_matchers_for_type("geography")
    company_matchers = name_matchers_for_type("company")
    written = 0
    for entry in entries:
        if written >= SOURCE_MAX_NEW_ITEMS_PER_CHECK:
            break
        link = getattr(entry, "link", "") or ""
        if not link or link in seen_urls:
            continue
        record = build_auto_evidence(entry, source)
        if blocked and record["origin_domain"] in blocked:
            continue
        record = auto_tag_geography_and_entities(record, geo_matchers, company_matchers)
        save_evidence(record)
        seen_urls.add(link)
        written += 1
    return written


def check_all_sources() -> dict[str, Any]:
    sources = load_sources()
    seen_urls = existing_evidence_source_urls()
    blocked_domains = set(load_blocked_domains())
    total_written = 0
    checked = 0
    for source in sources:
        if not source.get("enabled", True) or source.get("type") == "reference":
            # Reference sources have nothing to fetch; last_checked_at for
            # them means "a human reviewed it", set only by the manual
            # mark-checked action, never by the automated poll loop.
            continue
        checked += 1
        source["last_checked_at"] = datetime.now().isoformat(timespec="seconds")
        try:
            written = check_source(source, seen_urls, blocked_domains)
            source["last_status"] = f"ok: {written} new item(s)" if written else "ok: no new items"
            total_written += written
        except Exception as exc:                       # noqa: BLE001
            source["last_status"] = f"error: {exc}"
    save_sources(sources)
    return {"sources_checked": checked, "items_written": total_written}


async def source_polling_loop() -> None:
    while True:
        try:
            await asyncio.to_thread(check_all_sources)
        except Exception:                               # noqa: BLE001
            pass
        await asyncio.sleep(SOURCE_POLL_INTERVAL_SECONDS)


def normalize_title(text: str) -> str:
    text = text.lower().strip()
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def find_possible_duplicates(title: str, exclude_id: str | None = None) -> list[dict[str, Any]]:
    needle = normalize_title(title)
    if not needle:
        return []
    matches = []
    candidates = all_evidence() + list_drafts()
    seen_ids: set[str] = set()
    for record in candidates:
        record_id = record.get("id")
        if not record_id or record_id == exclude_id or record_id in seen_ids:
            continue
        haystack = normalize_title(record.get("title", ""))
        if not haystack:
            continue
        if haystack == needle or needle in haystack or haystack in needle:
            matches.append(record)
            seen_ids.add(record_id)
    return matches


def unique_entity_id(entity_type: str, name: str, existing_ids: set[str]) -> str:
    base = f"{entity_type}-{slugify(name)}" or f"{entity_type}-entity"
    candidate = base
    suffix = 2
    while candidate in existing_ids:
        candidate = f"{base}-{suffix}"
        suffix += 1
    return candidate


def save_entity(record: dict[str, Any]) -> None:
    repository = get_repositories(DATA_DIR, SCHEMAS_DIR).entities
    if repository.get(record["id"]) is None:
        repository.create(record)
    else:
        repository.update(record["id"], record)


def save_fact(record: dict[str, Any]) -> None:
    get_repositories(DATA_DIR, SCHEMAS_DIR).facts.create(record)


def save_relationship(record: dict[str, Any]) -> None:
    get_repositories(DATA_DIR, SCHEMAS_DIR).relationships.create(record)


def save_evidence(record: dict[str, Any]) -> None:
    get_repositories(DATA_DIR, SCHEMAS_DIR).evidence.create(record)


def delete_draft(draft_id: str) -> None:
    from app.services.information_storage import enabled, get_record, write_record
    if enabled(inbox_dir=INBOX_DIR):
        record = get_record(draft_id, inbox_dir=INBOX_DIR)
        if record is not None and record.get("status") != "published":
            write_record({**record, "status": "archived"}, inbox_dir=INBOX_DIR, origin="intake")
        return
    path = INBOX_DIR / "evidence" / f"{draft_id}.json"
    if path.exists():
        path.unlink()


def move_draft_attachments(draft_id: str, evidence_id: str, attachments: list[dict[str, str]]) -> list[dict[str, str]]:
    from app.services.information_storage import enabled, assets_dir
    if enabled(inbox_dir=INBOX_DIR):
        if draft_id != evidence_id:
            raise ValueError("Source review must retain the information record identity")
        folder = assets_dir(inbox_dir=INBOX_DIR) / draft_id
        return [{**attachment, "url": f"/evidence/{evidence_id}/attachments/{attachment['filename']}"}
                for attachment in attachments if (folder / attachment["filename"]).is_file()]
    source_dir = INBOX_DIR / "attachments" / draft_id
    if not source_dir.exists() or not attachments:
        return []
    target_dir = DATA_DIR / "attachments" / evidence_id
    target_dir.mkdir(parents=True, exist_ok=True)
    moved: list[dict[str, str]] = []
    for attachment in attachments:
        filename = attachment["filename"]
        source_path = source_dir / filename
        if not source_path.exists():
            continue
        shutil.move(str(source_path), str(target_dir / filename))
        moved.append(
            {
                "filename": filename,
                "content_type": attachment.get("content_type", ""),
                "url": f"/evidence/{evidence_id}/attachments/{filename}",
            }
        )
    if source_dir.exists() and not any(source_dir.iterdir()):
        source_dir.rmdir()
    return moved


def restore_draft_attachments(draft_id: str, evidence_id: str, attachments: list[dict[str, str]]) -> None:
    """Reverse move_draft_attachments() -- used only when a structured-data
    publish transaction that already moved attachment files out of inbox/
    subsequently fails and rolls back (ReviewPublishService), so a retry's
    own move_draft_attachments() call finds the files back where it
    expects them instead of silently publishing with no attachments."""
    from app.services.information_storage import enabled
    if enabled(inbox_dir=INBOX_DIR) or not attachments:
        return
    source_dir = DATA_DIR / "attachments" / evidence_id
    if not source_dir.exists():
        return
    target_dir = INBOX_DIR / "attachments" / draft_id
    target_dir.mkdir(parents=True, exist_ok=True)
    for attachment in attachments:
        filename = attachment["filename"]
        source_path = source_dir / filename
        if source_path.exists():
            shutil.move(str(source_path), str(target_dir / filename))
    if source_dir.exists() and not any(source_dir.iterdir()):
        source_dir.rmdir()


_SCHEMA_CACHE: dict[str, Draft202012Validator] = {}


def get_validator(schema_name: str) -> Draft202012Validator:
    if schema_name not in _SCHEMA_CACHE:
        schema = json.loads((SCHEMAS_DIR / schema_name).read_text(encoding="utf-8"))
        _SCHEMA_CACHE[schema_name] = Draft202012Validator(schema, format_checker=FormatChecker())
    return _SCHEMA_CACHE[schema_name]


@app.get("/", response_class=HTMLResponse)
def home(
    request: Request,
    q: str | None = None,
    berry: str | None = None,
    source: str | None = None,
    priority: str | None = None,
    competitor: str | None = None,
    geography: str | None = None,
    region: str | None = None,
    media_format: str | None = None,
) -> HTMLResponse:
    if not request.url.query:
        return RedirectResponse(url="/today", status_code=307)
    evidence = published_evidence()
    entities = entity_index()
    options = filter_options(evidence, entities)
    filtered = filter_evidence(
        evidence,
        q=q, berry=berry, source=source, priority=priority,
        competitor=competitor, geography=geography, region=region,
        media_format=media_format, entities=entities,
    )
    return templates.TemplateResponse(
        request=request,
        name="feed.html",
        context={
            "evidence": filtered,
            "total_count": len(evidence),
            "berry_label": berry_label,
            "options": options,
            "entities": entities,
            "filters": {
                "q": q or "",
                "berry": berry or "",
                "source": source or "",
                "priority": priority or "",
                "competitor": competitor or "",
                "geography": geography or "",
                "region": region or "",
                "media_format": media_format or "",
            },
            "priority_dimensions": PRIORITY_DIMENSIONS,
            "priority_levels": PRIORITY_LEVELS,
            "authoring_mode": AUTHORING_MODE,
        },
    )


@app.get("/facts/{record_id}", response_class=HTMLResponse)
def canonical_statement_detail(request: Request, record_id: str) -> HTMLResponse:
    from app.services.canonical_statements import statement_detail

    fact = next((row for row in all_facts() if row.get("id") == record_id), None)
    if fact is None:
        raise HTTPException(status_code=404, detail="Reviewed statement not found")
    evidence_repo = get_repositories(DATA_DIR, SCHEMAS_DIR).evidence
    sources = [source for identity in dict.fromkeys(fact.get("evidence_ids") or [])
               if (source := evidence_repo.get(identity)) is not None]
    statement = statement_detail(fact, _social_eligible_outputs(sources), entity_index(),
                                 include_history=AUTHORING_MODE)
    if statement is None:
        raise HTTPException(status_code=404, detail="Reviewed statement not found")
    return templates.TemplateResponse(request=request, name="canonical_statement.html", context={
        "statement": statement, "authoring_mode": AUTHORING_MODE, "static_build": False,
        "nav_work_counts": {},
    })


@app.get("/evidence/{record_id}", response_class=HTMLResponse)
def evidence_detail(request: Request, record_id: str) -> HTMLResponse:
    for record in all_evidence() if AUTHORING_MODE else published_evidence():
        if record.get("id") == record_id:
            entities = entity_index()
            linked_entities = [entities[e] for e in record.get("entity_ids", []) if e in entities]
            facts = facts_for_evidence(record_id)
            relationships = []
            for rel in relationships_for_evidence(record_id):
                relationships.append(
                    {
                        **rel,
                        "subject": entities.get(rel.get("subject_id"), {}).get("name", rel.get("subject_id")),
                        "object": entities.get(rel.get("object_id"), {}).get("name", rel.get("object_id")),
                    }
                )
            lineage = get_query_services(DATA_DIR, SCHEMAS_DIR).lineage
            return templates.TemplateResponse(
                request=request,
                name="evidence.html",
                context={
                    "record": record,
                    "linked_entities": linked_entities,
                    "facts": facts,
                    "relationships": relationships,
                    "citing_signals": lineage.resolve_signals_citing_evidence(record_id),
                    "citing_assessments": lineage.resolve_assessments_citing_evidence(record_id),
                    "linked_strategic_questions": lineage.resolve_linked_strategic_questions(
                        record.get("strategic_question_ids")
                    ),
                    "berry_label": berry_label,
                    "authoring_mode": AUTHORING_MODE,
                    "static_build": False,
                },
            )
    raise HTTPException(status_code=404, detail="Evidence record not found")


@app.get("/evidence/{record_id}/attachments/{filename}")
def evidence_attachment(record_id: str, filename: str) -> FileResponse:
    from app.services.information_storage import assets_dir
    if not AUTHORING_MODE and _load_intelligence_record(record_id) is None:
        raise HTTPException(status_code=404, detail="Attachment not found")
    directory = (assets_dir(data_dir=DATA_DIR) / record_id).resolve()
    target = (directory / filename).resolve()
    if not target.is_file() or not target.is_relative_to(directory):
        raise HTTPException(status_code=404, detail="Attachment not found")
    return FileResponse(target)


_ALLOWED_EVIDENCE_ACTION_REDIRECTS = {"/", "/review"}


@app.post("/evidence/{record_id}/validate")
def evidence_validate(record_id: str, redirect_to: str = Form("")) -> RedirectResponse:
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Validating evidence is only available in authoring mode")
    repository = get_repositories(DATA_DIR, SCHEMAS_DIR).evidence
    record = repository.get(record_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Evidence record not found")
    record["validated"] = True
    repository.update(record_id, record)
    if record.get("auto_captured"):
        bump_source_tally(record.get("source_id"), "validated_count")
    # Only ever redirects to a fixed, known-safe in-app path -- never the raw
    # form value -- so this can't be turned into an open redirect.
    destination = redirect_to if redirect_to in _ALLOWED_EVIDENCE_ACTION_REDIRECTS else f"/evidence/{record_id}"
    return RedirectResponse(url=destination, status_code=303)


@app.post("/evidence/{record_id}/purge")
def evidence_purge(record_id: str, block_domain: bool = Form(False), redirect_to: str = Form("")) -> RedirectResponse:
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Purging evidence is only available in authoring mode")
    repository = get_repositories(DATA_DIR, SCHEMAS_DIR).evidence
    record = repository.get(record_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Evidence record not found")
    if not record.get("auto_captured"):
        raise HTTPException(status_code=400, detail="Purge is only available for auto-captured evidence")
    if record.get("source_id"):
        bump_source_tally(record["source_id"], "purged_count")
    if block_domain:
        # origin_domain is the real publisher (e.g. freshplaza.com); older
        # records captured before that field existed fall back to
        # source_url, which is only correct for direct-RSS sources -- a
        # keyword-captured record's source_url is a Google News redirect,
        # not a real domain. add_blocked_domain() refuses to add that
        # redirect host itself, which would otherwise silently disable
        # every keyword source instead of just one noisy outlet.
        domain = record.get("origin_domain") or domain_of(record.get("source_url", ""))
        add_blocked_domain(domain)
    repository.delete(record_id)
    destination = redirect_to if redirect_to in _ALLOWED_EVIDENCE_ACTION_REDIRECTS else "/"
    return RedirectResponse(url=destination, status_code=303)


@app.get("/entities/identity", response_class=HTMLResponse)
def entity_identity_page(request: Request) -> HTMLResponse:
    """Authoring-only, read-only identity collision inventory. GET never writes."""
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Entity identity integrity is authoring-only")
    report = audit_entity_identity(
        all_entities(),
        relationships=all_relationships(),
        candidates=load_variety_candidates(INBOX_DIR),
        redirects=identity_redirects(),
    )
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    response = templates.TemplateResponse(
        request=request,
        name="entity_identity.html",
        context={
            "report": report,
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "ui_context": ui,
            "berries": BERRIES,
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.get("/entities/{entity_type}", response_class=HTMLResponse)
def entity_list(
    request: Request,
    entity_type: str,
    q: str | None = None,
    berry: str | None = None,
    region: str | None = None,
    company: str | None = None,
    view: str | None = None,
    has_rights: str | None = None,
    has_observation: str | None = None,
    has_product_evidence: str | None = None,
    has_signal: str | None = None,
    has_recent_intelligence: str | None = None,
    market: str | None = None,
    ip_and_observation: str | None = None,
    catalog_status: str | None = None,
) -> HTMLResponse:
    all_of_type = sorted(
        (e for e in living_catalog() if e.get("entity_type") == entity_type),
        key=lambda e: e.get("name", ""),
    )
    if entity_type == "company" and view == "legacy" and AUTHORING_MODE:
        params = [(key, value) for key, value in request.query_params.multi_items() if key != "view"]
        return RedirectResponse("/entities/company" + ("?" + urlencode(params) if params else ""), status_code=303)
    if entity_type == "company" and view != "legacy":
        from app.company_routes import company_directory_page
        return company_directory_page(request)
    if not all_of_type and entity_type != "variety":
        raise HTTPException(status_code=404, detail=f"No entities found for type '{entity_type}'")

    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    if entity_type == "variety" and "berry" not in request.query_params and ui["berry"] != "global":
        berry = ui["berry"]

    entities_idx = entity_index()
    evidence = published_evidence()
    relationships = all_relationships()
    variety_keyword_hits = None
    if entity_type == 'variety' and view != 'legacy' and q:
        from app.services.variety_keyword_search import search_varieties
        from app.services.variety_profile_sources import all_profile_source_details
        from app.services.variety_source_reading import stored_source_reading
        from app.services.variety_catalog_import import effective_record, imported_enrichment
        search_enrichment = imported_enrichment(INBOX_DIR) if AUTHORING_MODE else {}
        try:
            variety_keyword_hits = search_varieties(q, varieties=[effective_record(row, search_enrichment) for row in all_of_type],
                records=[*evidence, *(list_drafts_metadata() if AUTHORING_MODE else [])],
                notes=all_profile_source_details(DATA_DIR, varieties=[v for v in entities_idx.values() if v.get('entity_type') == 'variety']) if AUTHORING_MODE else {},
                facts=all_facts(), names_only=request.query_params.get('search_scope') == 'names',
                record_loader=(lambda record: stored_source_reading(record['id'], load_record=lambda _: record, inbox_dir=INBOX_DIR)) if AUTHORING_MODE else None)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
    filtered = filter_entities(
        all_of_type, entities_idx, evidence, relationships, q=q if variety_keyword_hits is None else None, berry=berry, region=region, company=company
    )
    if variety_keyword_hits is not None:
        filtered = [v for v in filtered if v['id'] in variety_keyword_hits]
    if entity_type == "variety" and catalog_status:
        from app.services.variety_catalog import STATUSES
        if catalog_status not in STATUSES:
            raise HTTPException(422, "Choose an available catalog status")
        filtered = [row for row in filtered if row.get("status") == catalog_status]
    companies = sorted(
        ({"id": e["id"], "name": e["name"]} for e in living_catalog() if e.get("entity_type") == "company"),
        key=lambda c: c["name"],
    )
    context: dict[str, Any] = {
        "entities": filtered,
        "total_count": len(all_of_type),
        "entity_type": entity_type,
        "variety_keyword_hits": variety_keyword_hits or {},
        "search_scope": request.query_params.get("search_scope", "all"),
        "berries": BERRIES,
        "regions": REGIONS,
        "companies": companies,
        "filters": {
            "q": q or "",
            "search_scope": request.query_params.get("search_scope", "all"),
            "berry": berry or "",
            "region": region or "",
            "company": company or "",
            "has_rights": has_rights or "",
            "has_observation": has_observation or "",
            "has_product_evidence": has_product_evidence or "",
            "has_signal": has_signal or "",
            "has_recent_intelligence": has_recent_intelligence or "",
            "market": market or "",
            "ip_and_observation": ip_and_observation or "",
            "catalog_status": catalog_status or "",
        },
        "authoring_mode": AUTHORING_MODE,
        "ui_context": ui,
        "variety_view": "index",
        "variety_cards": [],
        "berry_inventory": [],
        "unnamed_observation_count": 0,
        "observation_total_count": 0,
        "observation_workspace": {},
        "competition": {},
        "geographies": [],
    }
    if entity_type == "variety":
        variety_view = view if view in VARIETY_VIEWS else "index"
        drafts = [row for row in list_drafts_metadata() if row.get("status", "draft") != "rejected"] if AUTHORING_MODE else []
        geographies = sorted(
            ({"id": e["id"], "name": e["name"]} for e in entities_idx.values() if e.get("entity_type") == "geography"),
            key=lambda row: row["name"],
        )
        context.update(
            {
                "variety_view": variety_view,
                "berry_inventory": berry_inventory(all_of_type, BERRIES),
                "geographies": geographies,
            }
        )
        varieties_all = [e for e in entities_idx.values() if e.get("entity_type") == "variety"]
        from app.services.identity_read_model import identity_read_model_scope
        # A large paged catalog does not need a full source-recall audit before
        # showing its first hundred records. Searches/company scopes retain the
        # existing discovered-name handoff; full review remains one link away.
        context["catalog_discovery_deferred"] = bool(len(varieties_all) > 100 and variety_view == "index" and view != "legacy" and not q and not company and not berry and not request.query_params.get("letter"))
        if context["catalog_discovery_deferred"]:
            visible_candidates = []
            context["universe"] = None
        else:
            with identity_read_model_scope():
                _inbox_vars, visible_candidates, _corpus = variety_candidate_universe()
            context["universe"] = universe_headcounts(varieties=varieties_all, candidates=visible_candidates)
        if variety_view == "index":
            index_model = present_variety_index(
                varieties=filtered,
                entities=list(entities_idx.values()),
                relationships=relationships,
                published_evidence=evidence,
                berry_labels=BERRIES,
                inbox_drafts=drafts,
                signals=all_signals(),
                candidates=load_candidates(INBOX_DIR) if AUTHORING_MODE and INBOX_DIR else [],
                facts=all_facts(),
                filters={
                    "has_rights": has_rights or "",
                    "has_observation": has_observation or "",
                    "has_product_evidence": has_product_evidence or "",
                    "has_signal": has_signal or "",
                    "has_recent_intelligence": has_recent_intelligence or "",
                },
            )
            context["variety_cards"] = index_model["cards"]
            context["unnamed_observation_count"] = index_model["unnamed_observation_count"]
            context["observation_total_count"] = index_model["observation_total_count"]
        elif variety_view == "observations":
            context["observation_workspace"] = present_observation_workspace(
                entities=list(entities_idx.values()),
                published_evidence=evidence,
                inbox_drafts=drafts,
                berry_labels=BERRIES,
                berry_id=berry,
            )
        elif variety_view == "compete":
            context["competition"] = present_competition(
                berry_id=berry,
                country_geo_id=market,
                entities=list(entities_idx.values()),
                relationships=relationships,
                published_evidence=evidence,
                inbox_drafts=drafts,
                berry_labels=BERRIES,
                ip_and_observation=ip_and_observation in {"1", "true", "yes", "on"},
            )
    template_name = "entity_list.html"
    if entity_type == "variety" and view != "legacy":
        from app.services import variety_navigation, feed_first
        context["companies"] = sorted(
            ({"id": row["id"], "name": row["name"]} for row in living_catalog() if row.get("entity_type") in {"company", "brand", "breeding_program"}),
            key=lambda row: row["name"].casefold(),
        )
        region_rows = variety_navigation.region_rows(entities_idx, relationships, evidence, INBOX_DIR, AUTHORING_MODE)
        state = feed_first.load_state(INBOX_DIR) if AUTHORING_MODE else feed_first.empty_state()
        try:
            context.update(variety_navigation.directory(
                context["variety_cards"], params={**dict(request.query_params), **context["filters"]}, state=state,
                entities=entities_idx, relationships=relationships, regions=region_rows,
            ))
            from app.services.variety_catalog_import import effective_record, imported_enrichment
            catalog_enrichment = imported_enrichment(INBOX_DIR) if AUTHORING_MODE else {}
            for card in context["variety_rows"]:
                catalog_record = effective_record(entities_idx.get(card["id"], {}), catalog_enrichment)
                card["catalog_status"] = catalog_record.get("status", "unverified")
                from app.services.variety_catalog import present_connections
                card["catalog_connections"] = present_connections(catalog_record.get("attributes", {}).get("catalog_connections", []), entities_idx)
            if AUTHORING_MODE:
                from app.services import variety_photos, company_directory
                from app.services.variety_portfolio_coverage import load_portfolio_observations
                from app.services.variety_photo_review import photo_identity_reviews
                photo_sources = load_portfolio_observations(DATA_DIR)
                photo_profiles = company_directory.load_profiles(INBOX_DIR)["profiles"]
                photo_index = (variety_photos.SourcePhotoIndex(photo_sources, varieties_all)
                    if len(context["variety_rows"]) > 1 else None)
                for card in context["variety_rows"]:
                    target = entities_idx.get(card["id"], {})
                    sourced_photos = variety_photos.source_photos(target, sources=photo_sources, varieties=varieties_all,
                        _index=photo_index)
                    card["photo_identity_reviews"] = photo_identity_reviews(target, sources=photo_sources,
                        varieties=varieties_all, sourced=sourced_photos, _index=photo_index)
                    card["photos"] = variety_photos.gallery(target, authoring=True,
                        sourced=sourced_photos,
                        profile=photo_profiles.get(card["id"]))
            if AUTHORING_MODE:
                name_scope = {key: context["filters"].get(key, "") for key in ("q", "berry", "company")}
                name_scope["letter"] = request.query_params.get("letter", "")
                name_queue = variety_navigation.candidate_queue(visible_candidates, name_scope)
                context["discovered_names"] = name_queue["candidates"]
                context["discovered_name_query"] = urlencode(name_scope)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
        context["growing_geographies"] = sorted({row["geography_id"]: row["country"] for row in region_rows if row["kind"] == "variety"}.items(), key=lambda row: row[1].casefold())
        context["static_build"] = False
        template_name = "variety_directory.html"
    response = templates.TemplateResponse(
        request=request,
        name=template_name,
        context=context,
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


def recent_intelligence_for_entity(
    entity_id: str,
    *,
    linked_evidence: list[dict[str, Any]],
    include_pending: bool,
    limit: int = 8,
) -> list[dict[str, Any]]:
    """Recency-first feed of what's actually known about this entity,
    trusted Evidence first-class and (live app only, never on the public
    static build -- see entity_synthesis_context()'s include_pending) any
    pending-review discoveries that already name it, each item clearly
    marked TRUSTED or PENDING REVIEW so an unreviewed article can never be
    mistaken for trusted intelligence. Sorted by real publication date,
    falling back to capture date only when no publication date exists --
    the same date-preference convention published_evidence() and
    pending_publication_drafts() already use, so recency ordering is
    consistent everywhere in the app, not just here."""
    items: list[dict[str, Any]] = [
        {
            "kind": "trusted",
            "record": record,
            "date": meaningful_date_text(record),
            "date_is_published": meaningful_stamp(record)[1] == "published",
            "date_label": date_label(meaningful_stamp(record)[1]),
        }
        for record in linked_evidence
    ]
    pending_items: list[dict[str, Any]] = []
    if include_pending:
        entities = entity_index()
        source_index = {str(source.get("id")): source for source in load_sources() if source.get("id")}
        entity = entities.get(entity_id) or {"id": entity_id}
        pending_items = [
            {
                "kind": "pending",
                "record": record,
                "date": meaningful_date_text(record),
                "date_is_published": meaningful_stamp(record)[1] == "published",
                "date_label": date_label(meaningful_stamp(record)[1]),
            }
            for record in pending_publication_drafts()
            if draft_matches_entity(record, entity, entities, sources=source_index)
        ]
        pending_items.sort(key=lambda item: item["date"] or "", reverse=True)
        for row in pending_items:
            record = row["record"]
            attribution = attribute_draft(record, entities, sources=source_index)
            primary = attribution.get("primary") or {}
            if primary.get("id") or primary.get("name"):
                record["primary_subject"] = primary
    items.sort(key=lambda item: item["date"] or "", reverse=True)
    if include_pending and pending_items:
        pinned = pending_items[:6]
        seen = {str((row.get("record") or {}).get("id")) for row in pinned}
        rest = [row for row in items if str((row.get("record") or {}).get("id")) not in seen]
        return compress_recent_intelligence((pinned + rest)[: limit + 6])[:limit]
    return items[:limit]


def company_berry_portfolio(entity: dict[str, Any]) -> list[dict[str, str]]:
    ids = [str(value) for value in (entity.get("berry_ids") or []) if value]
    ordered = [berry_id for berry_id in COMPANY_BERRY_ORDER if berry_id in ids]
    ordered.extend(berry_id for berry_id in ids if berry_id not in ordered)
    return [
        {
            "id": berry_id,
            "label": berry_label(berry_id).upper(),
            "slug": berry_id.removeprefix("berry-"),
        }
        for berry_id in ordered
    ]


def _matches_company_berry(item: dict[str, Any], berry: str) -> bool:
    if berry == "global":
        return True
    if matches_berry_context(item, berry):
        return True
    record = item.get("record")
    if isinstance(record, dict) and matches_berry_context(record, berry):
        return True
    thread = item.get("thread") if isinstance(item.get("thread"), dict) else {}
    for member in thread.get("members") or []:
        if isinstance(member, dict) and matches_berry_context(member, berry):
            return True
    return False


def _filter_recent_by_berry(items: list[dict[str, Any]], berry: str) -> list[dict[str, Any]]:
    if berry == "global":
        return list(items)
    return [item for item in items if _matches_company_berry(item, berry)]


def _filter_open_signals_by_berry(
    open_signals: dict[str, list[dict[str, Any]]], berry: str
) -> dict[str, list[dict[str, Any]]]:
    if berry == "global":
        return open_signals
    return {
        key: [row for row in (open_signals.get(key) or []) if matches_berry_context(row, berry)]
        for key in ("emerging", "confirmed", "deferred")
    }


def _filter_relationships_by_berry(
    rows: list[dict[str, Any]], berry: str
) -> list[dict[str, Any]]:
    if berry == "global":
        return list(rows)
    out: list[dict[str, Any]] = []
    for row in rows:
        other = row.get("other") or {}
        if matches_berry_context(other, berry) or not (other.get("berry_ids") or []):
            out.append(row)
    return out


def _company_is_watched(linked_evidence: list[dict[str, Any]]) -> bool:
    for record in linked_evidence:
        level = ((record.get("priority") or {}).get("monitoring") or {}).get("level")
        if level and str(level) != "none":
            return True
    return False


def _company_feed_cards(
    items: list[dict[str, Any]],
    entities: dict[str, dict[str, Any]],
    *,
    include_candidates: bool,
) -> list[dict[str, Any]]:
    cards: list[dict[str, Any]] = []
    for item in items:
        record = item.get("record") or {}
        if not record.get("id"):
            continue
        card = present_feed_item(record, entities=entities, berry_labels=BERRIES)
        if item.get("is_thread"):
            card["is_thread"] = True
            card["story_thread"] = item.get("thread")
            card["title"] = item.get("developing_label") or card["title"]
        cards.append(card)
    candidates = load_candidates(INBOX_DIR) if include_candidates and INBOX_DIR else []
    annotate_feed_semantics(cards, signals=all_signals(), candidates=candidates)
    return cards


def company_profile_context(
    entity: dict[str, Any],
    entities: dict[str, dict[str, Any]],
    *,
    recent_intelligence: list[dict[str, Any]],
    grouped_relationships: list[dict[str, Any]],
    open_signals: dict[str, list[dict[str, Any]]],
    linked_evidence: list[dict[str, Any]],
    berry: str = "global",
    include_candidates: bool = True,
) -> dict[str, Any]:
    recent = _filter_recent_by_berry(recent_intelligence, berry)
    cutoff = (date.today() - timedelta(days=COMPANY_WHAT_CHANGED_DAYS)).isoformat()
    what_changed = [item for item in recent if str(item.get("date") or "") >= cutoff]
    varieties = _filter_relationships_by_berry(
        [
            row
            for row in grouped_relationships
            if row.get("predicate") == "develops" and (row.get("other") or {}).get("entity_type") == "variety"
        ],
        berry,
    )
    geos = _filter_relationships_by_berry(
        [
            row
            for row in grouped_relationships
            if row.get("predicate") == "operates_in" and (row.get("other") or {}).get("entity_type") == "geography"
        ],
        berry,
    )
    variety_ids = {str((row.get("other") or {}).get("id") or "") for row in varieties}
    geo_ids = {str((row.get("other") or {}).get("id") or "") for row in geos}
    network = [
        row
        for row in grouped_relationships
        if str((row.get("other") or {}).get("id") or "") not in variety_ids
        and str((row.get("other") or {}).get("id") or "") not in geo_ids
    ]
    competitive_moves: list[dict[str, Any]] = []
    move_pattern: dict[str, Any] | None = None
    if include_candidates:
        from app.services.competitive_moves.board import compose_moves_board

        board = compose_moves_board(inbox_dir=INBOX_DIR)
        berry_key = "" if berry in {"", "global"} else berry
        if berry_key.startswith("berry-"):
            berry_id = berry_key
        elif berry_key:
            berry_id = f"berry-{berry_key}"
        else:
            berry_id = ""
        for move in board.moves:
            if move.company_id != entity.get("id"):
                continue
            if berry_id and move.berry_ids and berry_id not in move.berry_ids:
                continue
            competitive_moves.append(move.as_dict())
            if len(competitive_moves) >= 8:
                break
        move_pattern = next(
            (row.as_dict() for row in board.patterns if row.company_id == entity.get("id")),
            None,
        )
    return {
        "company_portfolio": company_berry_portfolio(entity),
        "company_what_changed": _company_feed_cards(
            what_changed, entities, include_candidates=include_candidates
        ),
        "company_recent_cards": _company_feed_cards(
            recent, entities, include_candidates=include_candidates
        ),
        "open_signals": _filter_open_signals_by_berry(open_signals, berry),
        "company_varieties": varieties,
        "company_geographies": geos,
        "company_network": network,
        "company_watched": _company_is_watched(linked_evidence),
        "company_berry_filter": berry,
        "company_competitive_moves": competitive_moves,
        "company_move_pattern": move_pattern,
    }


def entity_synthesis_context(
    entity: dict[str, Any],
    entities: dict[str, dict[str, Any]],
    *,
    include_pending: bool = True,
    linked_evidence: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """The generic, entity-type-agnostic synthesis fields added in Phase
    1.5B (BL-027/BL-028): intelligence objects touching this entity, its
    relationships to other entities as directed/evidenced edges, and the
    Strategic Questions it bears on. Shared by the live entity_detail()
    route and scripts/build_static.py so both stay in sync by construction.
    `include_pending` gates the "Recent Intelligence" pending-review feed
    (added for cross-object freshness/recall): the live app defaults to
    True, but scripts/build_static.py must always pass False -- pending
    drafts live in gitignored inbox/ and must never appear in the public
    GitHub Pages build alongside trusted intelligence. `linked_evidence`
    lets static generation deliberately supply its structured-only set and
    lets the live route reuse its already-computed conservative recall set."""
    entity_id = entity["id"]
    if linked_evidence is None:
        linked_evidence = linked_evidence_for_entity(entity, published_evidence(), entities=entities)
    entity_signals = signals_for_entity(entity_id)
    entity_assessments = attach_assessment_scope(assessments_for_entity(entity_id), BERRIES)
    entity_recommendations = recommendations_for_entity(entity_id)
    context: dict[str, Any] = {
        "entity_signals": entity_signals,
        "entity_assessments": entity_assessments,
        "entity_recommendations": entity_recommendations,
        "entity_strategic_questions": strategic_questions_for_entity(
            entity_id, linked_evidence, entity_signals, entity_assessments, entity_recommendations
        ),
        "grouped_relationships": grouped_relationships_for_entity(entity_id, all_relationships(), entities),
        "recent_intelligence": recent_intelligence_for_entity(
            entity_id, linked_evidence=linked_evidence, include_pending=include_pending
        ),
        "open_signals": {"emerging": [], "confirmed": [], "deferred": []},
    }
    if entity.get("entity_type") == "variety":
        all_patents = [e for e in entities.values() if e.get("entity_type") == "patent"]
        variety_attributes = entity.get("attributes") or {}
        breeding_program_id = variety_attributes.get("breeding_program_id") or variety_attributes.get("breeding_program")
        context["variety_trait_profile"] = variety_trait_profile(entity, entities)
        context["variety_patent_link"] = variety_patent_link(entity, all_patents)
        breeding_program = entities.get(breeding_program_id) if isinstance(breeding_program_id, str) else None
        context["variety_breeding_program"] = breeding_program if breeding_program and breeding_program.get("entity_type") == "breeding_program" else None
        context["variety_original_patents"] = []
        context["variety_original_patent_error"] = False
        if AUTHORING_MODE and include_pending:
            from app.services.variety_patent_references import original_patent_references, load_registry_filing_observations
            from app.services.variety_portfolio_coverage import load_portfolio_observations
            try:
                filing_sources = load_portfolio_observations(DATA_DIR)
                try:
                    filing_sources += load_registry_filing_observations(DATA_DIR)
                except ValueError:
                    # An invalid imported register reference must not suppress
                    # otherwise available original filing links.
                    context["variety_original_patent_error"] = True
                context["variety_original_patents"] = original_patent_references(
                    variety=entity,
                    varieties=[e for e in entities.values() if e.get("entity_type") == "variety"],
                    entities=list(entities.values()), candidates=load_variety_candidates(INBOX_DIR),
                    sources=filing_sources,
                )
            except ValueError:
                context["variety_original_patent_error"] = True
    if entity.get("entity_type") == "company":
        context.update(
            company_profile_context(
                entity,
                entities,
                recent_intelligence=context["recent_intelligence"],
                grouped_relationships=context["grouped_relationships"],
                open_signals=context["open_signals"],
                linked_evidence=linked_evidence,
                berry="global",
                include_candidates=include_pending,
            )
        )
    return context


@app.get("/learn", response_class=HTMLResponse)
def learn_home(request: Request, q: str = "", view: str = "") -> HTMLResponse:
    """Learner Mode home -- deterministic browse/glossary over concept
    records (data/learn/concepts/*.json). Search is a plain
    substring match over name/alias/pillar/summary, not semantic search,
    per Learner Mode governance (docs/v2/feature-requests/LEARNER-MODE.md,
    INTELLIGENCE-EXPANSION-BUILD-GUIDE.md section 12a). Educational
    knowledge, not Competitive Intelligence -- no Evidence/Fact/Signal
    objects are created or implied here. `view=stale` is an operator
    cadence list, not a trust queue."""
    search_results = learn_search_concepts(q) if q.strip() else None
    stale_view = view.strip().lower() == "stale" and search_results is None
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    from app.services import learn_research
    learning_error = ""
    try:
        learning = learn_research.load(INBOX_DIR) if AUTHORING_MODE else {"lessons": {}, "jobs": {}}
    except ValueError:
        learning = {"lessons": {}, "jobs": {}}
        learning_error = "Your saved research could not be opened. It has been left unchanged; the learning library is still available."
    learning_lessons = list(learning["lessons"].values())
    learning_jobs = [row for row in learning["jobs"].values() if not row.get("lesson_id")]
    if q.strip():
        needle = q.strip().casefold()
        learning_lessons = [row for row in learning_lessons if needle in (row["title"] + " " + row["request"]["topic"]).casefold()]
        learning_jobs = [row for row in learning_jobs if needle in row["request"]["topic"].casefold()]
    response = templates.TemplateResponse(
        request=request,
        name="learn_workspace_home.html",
        context={
            "pillars": learn_concepts_by_pillar(),
            "concept_count": len(learn_all_concepts()),
            "search_query": q,
            "search_results": search_results,
            "stale_view": stale_view,
            "freshness": learn_freshness_summary(),
            "static_build": False,
            "ui_context": ui,
            "berries": BERRIES,
            "authoring_mode": AUTHORING_MODE,
            "learning_error": learning_error,
            "learning_lessons": sorted(learning_lessons, key=lambda row: row["updated_at"], reverse=True),
            "learning_jobs": sorted(learning_jobs, key=lambda row: row["created_at"], reverse=True),
            "active_href": "/learn",
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.get("/learn/{slug}", response_class=HTMLResponse)
def learn_concept_detail(request: Request, slug: str) -> HTMLResponse:
    """Learner Mode V1 concept page. related_intelligence_for_concept()
    reuses only already-loaded, trusted Facts/Evidence -- the same recall
    mechanism Variety Intelligence V2 uses -- and never touches inbox/
    drafts or Signal Candidates."""
    concept = learn_concept_by_slug(slug)
    if not concept:
        raise HTTPException(status_code=404, detail="Learner Mode concept not found")
    entities = entity_index()
    related_intel = related_intelligence_for_concept(
        concept,
        facts=all_facts(),
        entities=entities,
        evidence_by_id={r["id"]: r for r in all_evidence() if r.get("id")},
    )
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    from app.services.learner_visuals import presentation
    from app.services.learn_research import return_path as learn_return_path
    response = templates.TemplateResponse(
        request=request,
        name="learn_workspace_concept.html",
        context={
            "concept": presentation(concept),
            "return_to": learn_return_path(request.query_params.get("return_to")),
            "related": learn_related_concepts(concept),
            "related_intelligence": related_intel,
            "berry_notes": learn_berry_notes_for_display(concept, ui["berry"]),
            "static_build": False,
            "ui_context": ui,
            "berries": BERRIES,
            "authoring_mode": AUTHORING_MODE,
            "active_href": "/learn",
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.get("/varieties/coverage", response_class=HTMLResponse)
def variety_coverage_page(request: Request) -> HTMLResponse:
    """Render read-only coverage with optional request-local lookup preparation."""
    from app.services.identity_read_model import identity_read_model_scope
    with identity_read_model_scope():
        return _render_variety_coverage_page(request)


def _render_variety_coverage_page(request: Request) -> HTMLResponse:
    """Explainable Variety universe counts. GET is read-only."""
    varieties, candidates, corpus_report = variety_candidate_universe()
    coverage = coverage_matrix(
        varieties=varieties,
        entities=all_entities(),
        relationships=all_relationships(),
        published_evidence=published_evidence(),
        facts=all_facts(),
        candidates=candidates,
    )
    coverage["corpus"] = {
        "explicit_cultivar_mentions": corpus_report["mention_count"],
        "already_canonical": len(corpus_report["already_canonical"]),
        "already_candidate": len(corpus_report["already_candidate"]),
        "new_candidates": len(corpus_report["candidates"]),
        "possible_aliases": len(corpus_report["possible_aliases"]),
        "unresolved": len(corpus_report["unresolved"]),
        "exclusions": len(corpus_report["exclusions"]),
    }
    coverage["article_sources"] = corpus_report.get("article_sources")
    if AUTHORING_MODE and corpus_report.get("portfolio_error"):
        coverage["portfolio_error"] = corpus_report["portfolio_error"]
    elif AUTHORING_MODE:
        from app.services.variety_portfolio_coverage import load_portfolio_observations, portfolio_coverage, source_content_coverage
        from app.services import company_directory
        try:
            entities = all_entities()
            profile_records = company_directory.load_profiles(INBOX_DIR)["profiles"]
            portfolio_sources = load_portfolio_observations(DATA_DIR)
            company_catalog = company_directory.catalog(
                {row["id"]: row for row in entities},
                profiles=profile_records,
            )
            coverage["portfolios"] = portfolio_coverage(
                data_dir=DATA_DIR, sources=portfolio_sources,
                varieties=varieties, entities=entities, candidates=candidates,
                filters=dict(request.query_params), company_catalog=company_catalog,
            )
            coverage["portfolios"]["source_content"] = source_content_coverage(published_evidence())
            # Large inventories should not ship every closed source body.
            # Keep small/filtered views inline to avoid needless round trips.
            coverage["defer_portfolio_details"] = len(coverage["portfolios"]["sources"]) > 40
            coverage["portfolio_source_query"] = urlencode({
                key: value for key, value in request.query_params.items() if key != "fragment"
            })
            from app.services.variety_profile_coverage import profile_field_coverage
            from app.services.variety_patent_references import load_registry_filing_observations
            try:
                registry_references = load_registry_filing_observations(DATA_DIR)
            except ValueError:
                registry_references = []
                coverage["registry_reference_error"] = True
            coverage["profile_fields"] = profile_field_coverage(
                varieties=varieties, entities=entities, relationships=all_relationships(),
                facts=all_facts(),
                published_evidence=published_evidence(), portfolio_sources=portfolio_sources,
                reference_sources=registry_references,
                reconciled_sources=corpus_report.get("portfolio_sources"),
                candidates=candidates, profiles=profile_records,
                filters=dict(request.query_params),
            )
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
    if AUTHORING_MODE:
        from app.services.variety_external_coverage import load_external_baselines, external_coverage_view
        try:
            coverage["external"] = external_coverage_view(baselines=load_external_baselines(DATA_DIR),
                varieties=varieties, candidates=candidates, filters=dict(request.query_params))
        except (ValueError, KeyError, TypeError, OSError):
            coverage["external_error"] = "The saved public comparison needs checking. Catalog and identity review remain available."
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    response = templates.TemplateResponse(
        request=request,
        name="variety_coverage.html",
        context={
            "coverage": coverage,
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "ui_context": ui,
            "berries": BERRIES,
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.get("/varieties/coverage/source/{source_id}", response_class=HTMLResponse)
def variety_coverage_source_page(request: Request, source_id: str) -> HTMLResponse:
    """Read one source in the same current filter/review scope; never persist."""
    if not AUTHORING_MODE:
        raise HTTPException(403, "Source checks require the analyst workspace")
    if len(source_id) > 200:
        raise HTTPException(404, "Source check not found")
    from app.services import company_directory
    from app.services.variety_portfolio_coverage import load_portfolio_observations, portfolio_coverage
    varieties, candidates, _report = variety_candidate_universe()
    entities = all_entities()
    filters = {key: value for key, value in request.query_params.items() if key != "fragment"}
    try:
        portfolios = portfolio_coverage(
            data_dir=DATA_DIR, sources=load_portfolio_observations(DATA_DIR),
            varieties=varieties, entities=entities, candidates=candidates, filters=filters,
            company_catalog=company_directory.catalog(
                {row["id"]: row for row in entities},
                profiles=company_directory.load_profiles(INBOX_DIR)["profiles"],
            ),
        )
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    source = next((row for row in portfolios["sources"] if row["id"] == source_id), None)
    if source is None:
        raise HTTPException(404, "Source check not found in these filters")
    fragment = request.query_params.get("fragment") == "1"
    context = {"source": source, "portfolios": portfolios, "authoring_mode": True,
               "static_build": False, "berries": BERRIES}
    headers = {"Cache-Control": "private, no-store", "Vary": "Cookie"}
    if fragment:
        headers["X-Berry-Portfolio-Fragment"] = "1"
    else:
        context["back_href"] = "/varieties/coverage" + ("?" + urlencode(filters) if filters else "") + "#portfolio-source-" + quote(source_id, safe="")
        context["ui_context"] = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    return templates.TemplateResponse(
        request=request,
        name="_variety_portfolio_source_body.html" if fragment else "variety_coverage_source.html",
        context=context, headers=headers,
    )


@app.post("/varieties/external/identity-lead")
def variety_external_identity_lead(request: Request, baseline_id: str = Form(...), name: str = Form(...), input_sha256: str = Form(...), genus: str = Form("")) -> RedirectResponse:
    if not AUTHORING_MODE:
        raise HTTPException(403, "Identity leads require the analyst workspace")
    from app.personal_digest_routes import require_edit
    from app.services.variety_external_coverage import load_external_baselines, prepare_external_identity_lead
    require_edit(request)
    varieties, candidates, _report = variety_candidate_universe()
    try:
        plan = prepare_external_identity_lead(baselines=load_external_baselines(DATA_DIR), baseline_id=baseline_id,
            name=name, input_sha256=input_sha256, varieties=varieties, candidates=candidates, genus=genus)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        raise HTTPException(422, "The source lead needs checking. Refresh the comparison and verify its crop before continuing.") from exc
    if plan["candidate"]:
        persist_variety_candidates([plan["candidate"]], inbox_dir=INBOX_DIR)
    return RedirectResponse(plan["href"], status_code=303)


@app.get("/varieties/candidates", response_class=HTMLResponse)
def variety_candidates_page(request: Request) -> HTMLResponse:
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Variety candidates are authoring-only")
    from app.services.identity_read_model import identity_read_model_scope
    with identity_read_model_scope():
        return _render_variety_candidates_page(request)


def _render_variety_candidates_page(request: Request) -> HTMLResponse:
    _varieties, candidates, _report = variety_candidate_universe()
    source_text_report = None
    if request.query_params.get('discovery') == 'source-text' and request.query_params.get('source'):
        from app.personal_digest_routes import source_variety_report
        from app.services.variety_universe.corpus_discovery import source_catalog_coverage
        _main, selected_report = source_variety_report(request.query_params['source'], existing_candidates=candidates)
        candidates = merge_visible_candidates(candidates, selected_report['candidates'], report=selected_report)
        source_text_report = source_catalog_coverage(selected_report).get(request.query_params['source'], [])
    from app.services.variety_navigation import candidate_queue
    from app.services.variety_catalog_management import promotion_plan
    try:
        queue = candidate_queue(candidates, dict(request.query_params))
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    from app.services import variety_photos, company_directory
    profiles = company_directory.load_profiles(INBOX_DIR)["profiles"]
    queue["candidates"] = [dict(row) for row in queue["candidates"]]
    for row in queue["candidates"]:
        row["photos"] = variety_photos.gallery(row, authoring=True,
            sourced=variety_photos.source_photos(row, candidate=True), profile=profiles.get(row["id"]))
    response = templates.TemplateResponse(
        request=request,
        name="variety_candidates.html",
        context={
            **queue,
            "catalog_handoffs": {row["id"]: _variety_catalog_handoff(row, _varieties) for row in queue["candidates"]},
            "catalog_promotion_plans": {row['id']: promotion_plan(row, varieties=_varieties, candidates=candidates) for row in queue['candidates']},
            "portfolio_error": _report.get("portfolio_error"),
            "source_text_report": source_text_report,
            "article_sources": _report.get("article_sources"),
            "candidate_entities": entity_index(),
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "ui_context": ui,
            "berries": BERRIES,
            "berry_label": berry_label,
            "reviewer": session_username(request) or review_username() or "",
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.post("/varieties/candidates/{candidate_id}/decision")
def variety_candidate_decision(
    request: Request,
    candidate_id: str,
    decision: str = Form(...),
    reviewer: str = Form(""),
    notes: str = Form(""),
    return_to: str = Form(""),
) -> RedirectResponse:
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Variety-candidate decisions are only available in authoring mode")
    from app.personal_digest_routes import require_edit
    require_edit(request)
    candidate = variety_candidate_by_id(INBOX_DIR, candidate_id)
    if candidate is None:
        _varieties, visible, _report = variety_candidate_universe()
        candidate = next((row for row in visible if row.get("id") == candidate_id), None)
        if candidate is None:
            raise HTTPException(status_code=404, detail="Variety candidate not found")
    try:
        updated = apply_identity_decision(
            candidate,
            decision=decision,
            reviewer=reviewer or session_username(request) or review_username() or "",
            notes=notes,
        )
    except VarietyCandidateError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    persist_variety_candidates([updated], inbox_dir=INBOX_DIR, overwrite=True)
    from urllib.parse import urlsplit
    try:
        parts = urlsplit(return_to)
        safe = not parts.scheme and not parts.netloc and parts.path == "/varieties/candidates" and "\\" not in return_to and not any(ord(c) < 32 for c in return_to)
    except ValueError:
        safe = False
    target = return_to if safe else "/varieties/candidates"
    return RedirectResponse(url=target, status_code=303)


def _variety_catalog_handoff(candidate, varieties):
    from app.services.variety_catalog_handoff import catalog_handoff
    return catalog_handoff(candidate, varieties)


def _catalog_intake_candidate(candidate_id: str):
    if not AUTHORING_MODE:
        raise HTTPException(403, "Catalog preparation requires the analyst workspace")
    varieties, visible, _report = variety_candidate_universe()
    candidate = next((row for row in visible if row.get("id") == candidate_id), None)
    if candidate is None:
        raise HTTPException(404, "Variety candidate not found")
    return candidate, varieties


@app.get("/entities/variety/compare", response_class=HTMLResponse)
def variety_compare_page(request: Request, ids: str = "") -> HTMLResponse:
    """Variety Compare V1 -- side-by-side trusted intelligence for up to
    COMPARE_MAX_VARIETIES varieties. Registered before the generic
    /entities/{entity_type}/{entity_id} route so "compare" is never
    matched as an entity_id. Canonical-ID-only query string (?ids=a,b,c)
    is the entire selection state -- reloading or sharing the URL
    reproduces the same comparison, no private runtime state involved."""
    requested_ids = [part.strip() for part in ids.split(",") if part.strip()]
    entities = entity_index()
    result = present_variety_compare(
        requested_ids,
        entities=entities,
        relationships=all_relationships(),
        published_evidence=published_evidence(),
        facts=all_facts(),
        evidence_by_id={r["id"]: r for r in all_evidence() if r.get("id")},
        signals=all_signals(),
        assessments=all_assessments(),
        berry_labels=BERRIES,
    )
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    response = templates.TemplateResponse(
        request=request,
        name="variety_compare.html",
        context={
            "compare": result,
            "ids_param": ids,
            "berries": BERRIES,
            "compare_max": COMPARE_MAX_VARIETIES,
            "authoring_mode": AUTHORING_MODE,
            "ui_context": ui,
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.get("/entities/company/compare", response_class=HTMLResponse)
def company_compare_page(request: Request, ids: str = "") -> HTMLResponse:
    """Company Compare V1 -- side-by-side trusted intelligence for up to
    COMPARE_MAX_COMPANIES companies. Registered before the generic
    /entities/{entity_type}/{entity_id} route so "compare" is never
    matched as an entity_id. Canonical-ID-only query string (?ids=a,b,c)
    is the entire selection state -- reloading or sharing the URL
    reproduces the same comparison, no private runtime state involved."""
    requested_ids = [part.strip() for part in ids.split(",") if part.strip()]
    entities = entity_index()
    from app.services.company_profile_intelligence import project_records
    project = lambda rows: project_records(rows, entities=entities, redirects=identity_redirects())
    result = present_company_compare(
        requested_ids,
        entities=entities,
        redirects=identity_redirects(),
        relationships=project(all_relationships()),
        published_evidence=project(published_evidence()),
        facts=project(all_facts()),
        evidence_by_id={r["id"]: r for r in all_evidence() if r.get("id")},
        signals=project(all_signals()),
        assessments=project(all_assessments()),
        berry_labels=BERRIES,
    )
    if AUTHORING_MODE:
        from app.services.brand_media import entity_media
        media_by_entity = entity_media(INBOX_DIR, [card['id'] for card in result['companies']])
        for card in result['companies']:
            card['media'] = media_by_entity.get(card['id'])
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    response = templates.TemplateResponse(
        request=request,
        name="company_compare.html",
        context={
            "compare": result,
            "ids_param": ids,
            "berries": BERRIES,
            "compare_max": COMPARE_MAX_COMPANIES,
            "authoring_mode": AUTHORING_MODE,
            "ui_context": ui,
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.get("/entities/company/{entity_id}/portfolio", response_class=HTMLResponse)
def company_portfolio_page(request: Request, entity_id: str) -> HTMLResponse:
    """Company Variety Portfolio Intelligence V1 -- one Company's derived
    Variety/genetics portfolio: role-bucketed varieties, berry grouping,
    rights/IP vs. commercial footprint kept separate, product/production
    evidence coverage, recent portfolio moves, and honest sparse/coverage
    counts. Registered before the generic /entities/{entity_type}/{entity_id}
    route for the same reason Company/Variety Compare are -- though this
    4-segment path does not actually collide with that 3-segment catch-all,
    keeping it grouped with Compare here documents the same discipline."""
    entities = entity_index()
    survivor_id = canonical_entity_id(entity_id, entities=entities, redirects=identity_redirects())
    if survivor_id and survivor_id != entity_id:
        query = "?" + request.url.query if request.url.query else ""
        return RedirectResponse(f"/entities/company/{survivor_id}/portfolio{query}", status_code=303)
    from app.services.company_profile_intelligence import project_records
    project = lambda rows: project_records(rows, entities=entities, redirects=identity_redirects())
    portfolio = present_company_portfolio(
        entity_id,
        entities=entities,
        relationships=project(all_relationships()),
        published_evidence=project(published_evidence()),
        facts=project(all_facts()),
        evidence_by_id={r["id"]: r for r in all_evidence() if r.get("id")},
        signals=project(all_signals()),
        assessments=project(all_assessments()),
        berry_labels=BERRIES,
        strategic_questions=load_strategic_questions(),
    )
    if portfolio is None:
        raise HTTPException(status_code=404, detail="Company record not found")
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    response = templates.TemplateResponse(
        request=request,
        name="company_portfolio.html",
        context={
            "portfolio": portfolio,
            "company_source_varieties": company_source_varieties(entity_id, portfolio),
            "berries": BERRIES,
            "authoring_mode": AUTHORING_MODE,
            "ui_context": ui,
            "is_watched": is_watched(INBOX_DIR, "company", entity_id, entities=entities, redirects=identity_redirects()),
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


def _wants_feed_first_profile(request: Request) -> bool:
    view = str(request.query_params.get("view") or "").strip().lower()
    if view == "legacy":
        return False
    return True


def _feed_first_company_response(request: Request, entity_id: str) -> HTMLResponse | None:
    from app.services.entity_dossier import build_company_backbone, build_dossier
    from app.services.entity_logo_overrides import load_logo_choices, project_logo_overrides
    from app.services.people_watchlist import discover_people
    from app.services.seed_roster import seed_profile
    from app.services.operator_variety_seed import company_seed_count
    from app.services.brand_media import entity_media

    world = _feed_first_world()
    logo_overrides = project_logo_overrides(load_logo_choices(INBOX_DIR),
        entities={row["id"]: row for row in world["existing"] if row.get("id")},
        redirects=identity_redirects()) if AUTHORING_MODE else {}
    trusted = next(
        (
            entity
            for entity in world["existing"]
            if entity.get("id") == entity_id and entity.get("entity_type") in {"company", "brand", "breeding_program"}
        ),
        None,
    )
    seed = seed_profile(entity_id, world["existing"], logo_overrides=logo_overrides)
    if trusted is None and seed is None:
        return None
    if seed and seed.get("id") != entity_id and trusted is None:
        target = seed["profile_url"].split("?")[0]
        return RedirectResponse(target + ("?" + urlencode(dict(request.query_params)) if request.query_params else ""), status_code=303)
    linked_people = [row for row in discover_people(world["existing"]) if entity_id in row.get("entity_ids", [])]
    name = (trusted or {}).get("name") or (seed or {}).get("canonical_name") or entity_id
    entity_rows = all_entities()
    entities_by_id = {str(row.get("id")): row for row in entity_rows if row.get("id")}
    from app.services.company_profile_intelligence import build_profile_intelligence, build_profile_review_work, project_records
    project = lambda rows: project_records(rows, entities=entities_by_id, redirects=identity_redirects())
    relationships = project(all_relationships())
    facts = project(all_facts())
    growing_profile = learn_growing_profile_for_company(
        entity_id,
        relationships=relationships,
        entities=entities_by_id,
        facts=facts,
    )
    backbone = build_company_backbone(
        entity_id,
        entities=entities_by_id,
        relationships=relationships,
        published_evidence=project(published_evidence()),
        facts=facts,
        evidence_by_id={row["id"]: row for row in all_evidence() if row.get("id")},
        signals=project(all_signals()),
        assessments=project(all_assessments()),
        berry_labels=BERRIES,
        strategic_questions=load_strategic_questions(),
    )
    dossier = build_dossier(
        entity_id=entity_id,
        entity=trusted,
        profile=seed,
        state=world["state"],
        people=linked_people,
        backbone=backbone,
    )
    from app.company_routes import profile_context
    company_ui = profile_context(request, entity_id, world["existing"])
    name = (company_ui.get("company") or {}).get("display_name") or name
    intelligence = None
    review_work = None
    if company_ui.get("tab") == "intelligence":
        from app.services.personal_digest import source_records
        inventory = source_records(unified_information(include_private=AUTHORING_MODE), INBOX_DIR,
                                   include_private=AUTHORING_MODE, catalog=True)
        intelligence = build_profile_intelligence(
            entity_id, entities=entities_by_id, redirects=identity_redirects(),
            sources=list(inventory.values()), facts=facts, relationships=relationships,
            signals=all_signals(), assessments=all_assessments(),
            recommendations=all_recommendations(), strategic_questions=load_strategic_questions(),
            berry_labels=BERRIES,
        )
        if AUTHORING_MODE:
            review_work = build_profile_review_work(
                entity_id, entities=entities_by_id, redirects=identity_redirects(),
                candidates=present_candidates(INBOX_DIR, evidence_by_id=_evidence_index(), entities=entities_by_id),
            )
    from app.services.variety_navigation import program_variety_rows
    portfolio = (backbone or {}).get("portfolio")
    linked_varieties = (portfolio or {}).get("variety_rows", []) if portfolio else program_variety_rows(
        entity_id, entities_by_id, relationships)
    return templates.TemplateResponse(
        request=request,
        name="feed_first_company.html",
        context={
            **company_ui,
            "entity": trusted or {},
            "profile": seed,
            "name": name,
            "aliases": list((trusted or {}).get("aliases") or (seed or {}).get("aliases") or []),
            "description": (trusted or {}).get("description") or (seed or {}).get("parent_or_successor") or "",
            "status": (trusted or {}).get("status") or (seed or {}).get("status") or "unverified",
            "verification_label": "Unverified" if (trusted or {}).get("status") == "unverified" else (
                (seed or {}).get("verification_label") or ("Trusted catalog record" if trusted else "Unverified")
            ),
            "candidate": bool((seed or {}).get("candidate")) or (trusted or {}).get("status") == "unverified",
            "is_registry": bool((seed or {}).get("is_registry")),
            "crops": (seed or {}).get("crops")
            or [str(item).removeprefix("berry-") for item in (trusted or {}).get("berry_ids") or []],
            "watches": (seed or {}).get("watches") or [{"kind": "mention", "query": name}],
            "official_website": (seed or {}).get("official_website") or "",
            "resolved_website": (seed or {}).get("resolved_website") or "",
            "statements": _feed_first_entity_statements(entity_id),
            "people": linked_people,
            "social_channels": (seed or {}).get("social_channels") or [],
            "related_entities": (seed or {}).get("related_entities") or [],
            "growing_profile": growing_profile,
            "company_berry_portfolio": company_berry_portfolio(trusted or {"berry_ids": ["berry-" + str(crop) for crop in (seed or {}).get("crops") or []]}),
            "dossier": dossier,
            "company_intelligence": intelligence,
            "company_review_work": review_work,
            "intelligence_timeline": (intelligence or {}).get("timeline") or {},
            "company_linked_varieties": linked_varieties,
            "company_source_varieties": company_source_varieties(entity_id, {"variety_rows": linked_varieties})
                if request.query_params.get("tab") == "varieties" else None,
            "legacy_href": f"/entities/company/{entity_id}?view=legacy" if trusted else "",
            "monogram": (seed or {}).get("monogram") or name[:2].upper(),
            "logo_url": (company_ui.get("company") or {}).get("logo_url") or "",
            "logo_override": (logo_overrides.get(entity_id) or {}) if (logo_overrides.get(entity_id) or {}).get("url") else {},
            "logo_status": str(request.query_params.get("logo_status") or ""),
            "logo_error": str(request.query_params.get("logo_error") or ""),
            "entity_id": entity_id,
            "entity_media": entity_media(INBOX_DIR, [entity_id]).get(entity_id) if AUTHORING_MODE else None,
            "registry_seed_count": company_seed_count(DATA_DIR, entity_id),
            "nav": world["nav"],
            "active_href": "/entities",
            "counts": world["counts"],
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
        },
    )


@app.get("/varieties/season", response_class=HTMLResponse)
def variety_season_page(request: Request, berry: str = "berry-blackberry", q: str = "", habit: str | None = None) -> HTMLResponse:
    from app.services.variety_season import FACETS, SEASON_CROPS, berry_season, comparison_path

    if berry not in SEASON_CROPS or not (DATA_DIR / comparison_path(berry)).is_file():
        raise HTTPException(status_code=404, detail="A season comparison is not available for this berry.")
    filters = {field: request.query_params.get(field, "") for field in FACETS}
    filters["habit"] = habit if habit is not None else ("Floricane" if berry == "berry-blackberry" else "")
    comparison = berry_season(DATA_DIR, berry, q, filters, repositories=get_repositories(DATA_DIR, SCHEMAS_DIR))
    return templates.TemplateResponse(
        request=request,
        name="variety_season.html",
        context={"comparison": comparison, "filters": filters, "query": q, "berry": berry, "crop": BERRIES[berry], "season_crops": {key: BERRIES[key] for key in SEASON_CROPS}},
    )


@app.get("/varieties/research/sheet", response_class=HTMLResponse)
def imported_variety_research_sheet(request: Request) -> HTMLResponse:
    if not AUTHORING_MODE:
        raise HTTPException(404, "Research sheet not found")
    from app.services.variety_research_sheet import sheet
    model = sheet(INBOX_DIR, request.query_params.get("batch", ""))
    return templates.TemplateResponse(request=request, name="variety_research_sheet.html",
        context={"sheet": model, "authoring_mode": True, "static_build": False},
        headers={"Cache-Control": "private, no-store", "X-Robots-Tag": "noindex"})


@app.get("/varieties/research", response_class=HTMLResponse)
def imported_variety_research(request: Request) -> HTMLResponse:
    if not AUTHORING_MODE:
        raise HTTPException(404, "Research workspace not found")
    from app.services import variety_research
    research = variety_research.index(INBOX_DIR, q=request.query_params.get("q", ""),
        berry=request.query_params.get("berry", ""), state=request.query_params.get("state", ""))
    return templates.TemplateResponse(request=request, name="variety_research.html",
        context={"research": research, "authoring_mode": True, "static_build": False},
        headers={"Cache-Control": "private, no-store", "X-Robots-Tag": "noindex"})


@app.get("/variety-research-captures/{batch_id}/{filename}")
def imported_variety_research_capture(batch_id: str, filename: str) -> FileResponse:
    if not AUTHORING_MODE:
        raise HTTPException(404, "Research capture not found")
    from app.services.variety_research import capture_file
    path = capture_file(INBOX_DIR, batch_id, filename)
    if path is None:
        raise HTTPException(404, "Research capture not found")
    return FileResponse(path, media_type="image/png",
        headers={"Cache-Control": "private, no-store", "X-Robots-Tag": "noindex"})


@app.get("/entity-logos/{entity_id}/{filename}")
def entity_logo_asset(entity_id: str, filename: str) -> FileResponse:
    from app.services.entity_logo_overrides import LogoOverrideError, logo_file

    if not AUTHORING_MODE:
        raise HTTPException(404, "Logo not found")
    try:
        path, media_type = logo_file(INBOX_DIR, entity_id, filename)
    except LogoOverrideError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return FileResponse(path, media_type=media_type)


@app.post("/entities/company/{entity_id}/logo")
async def update_company_logo(
    request: Request,
    entity_id: str,
    action: str = Form("save"),
    logo_url: str = Form(""),
    logo_file_upload: UploadFile | None = File(None),
) -> RedirectResponse:
    from app.personal_digest_routes import require_edit
    require_edit(request)
    from app.services.entity_logo_overrides import (
        LogoOverrideError,
        MAX_LOGO_BYTES,
        clear_logo_override,
        set_logo_upload,
        set_logo_url,
    )
    from app.services.seed_roster import seed_profile

    world = _feed_first_world()
    entity_id = canonical_entity_id(entity_id, entities=world["entities"], redirects=identity_redirects())
    trusted = any(
        row.get("id") == entity_id and row.get("entity_type") in {"company", "brand", "breeding_program"}
        for row in world["existing"]
    )
    if not trusted and seed_profile(entity_id, world["existing"]) is None:
        raise HTTPException(status_code=404, detail="Company not found")
    try:
        if action == "clear":
            clear_logo_override(INBOX_DIR, entity_id)
            status = "Logo override cleared"
        elif logo_file_upload and logo_file_upload.filename:
            data = await logo_file_upload.read(MAX_LOGO_BYTES + 1)
            set_logo_upload(INBOX_DIR, entity_id, data)
            status = "Uploaded logo saved"
        elif logo_url.strip():
            set_logo_url(INBOX_DIR, entity_id, logo_url)
            status = "Logo URL saved"
        else:
            raise LogoOverrideError("paste a public logo URL or choose an image")
    except LogoOverrideError as exc:
        target = f"/entities/company/{quote(entity_id)}?logo_error={quote(str(exc))}"
        return RedirectResponse(target, status_code=303)
    target = f"/entities/company/{quote(entity_id)}?tab=details&logo_status={quote(status)}"
    return RedirectResponse(target, status_code=303)


@app.get("/api/varieties/{entity_id}/name-review", response_class=HTMLResponse)
def variety_name_review(request: Request, entity_id: str) -> HTMLResponse:
    if not AUTHORING_MODE:
        raise HTTPException(status_code=404, detail="Name review is unavailable")
    entity = entity_index().get(entity_id)
    if not entity or entity.get("entity_type") != "variety":
        raise HTTPException(status_code=404, detail="Variety not found")
    issues = identity_issues_for_variety(entity_id, variety_candidate_universe()[1])
    return templates.TemplateResponse(
        request=request, name="_variety_name_review_results.html",
        context={"identity_issues": issues},
        headers={"Cache-Control": "private, no-store", "X-Robots-Tag": "noindex"},
    )


@app.get("/entities/{entity_type}/{entity_id}", response_class=HTMLResponse)
def entity_detail(request: Request, entity_type: str, entity_id: str) -> HTMLResponse:
    if entity_type == "variety":
        from app.services.variety_catalog import visible
        corpus = get_request_corpus()
        stored = corpus.entity_index.get(entity_id) if corpus is not None else get_repositories(DATA_DIR, SCHEMAS_DIR).entities.get(entity_id)
        if stored and not visible(stored, private=AUTHORING_MODE):
            raise HTTPException(410 if AUTHORING_MODE else 404, "This variety has been removed from the catalog" if AUTHORING_MODE else "Variety not found")
    if entity_type == "geography":
        return RedirectResponse(url=f"/geographies/{entity_id}", status_code=303)
    survivor_id = canonical_entity_id(entity_id, entities=entity_index(), redirects=identity_redirects())
    if survivor_id and survivor_id != entity_id:
        survivor = entity_index().get(survivor_id)
        dest_type = survivor.get("entity_type") if survivor else entity_type
        query = "?" + request.url.query if request.url.query else ""
        return RedirectResponse(url=f"/entities/{dest_type}/{survivor_id}{query}", status_code=303)
    if entity_type in {"company", "brand", "breeding_program"} and str(request.query_params.get("view") or "").lower() in {"legacy", "dossier"}:
        query = dict(request.query_params)
        query.pop("view", None)
        query.setdefault("tab", "intelligence")
        return RedirectResponse(url=f"/entities/{entity_type}/{entity_id}?{urlencode(query)}", status_code=303)
    if entity_type in {"company", "brand", "breeding_program"} and _wants_feed_first_profile(request):
        feed_first = _feed_first_company_response(request, entity_id)
        if feed_first is not None:
            return feed_first
    private_research_entity = None
    if AUTHORING_MODE:
        from app.services.variety_research import private_entity
        private_research_entity = private_entity(INBOX_DIR, entity_type, entity_id)
    for entity in [*all_entities(), *([private_research_entity] if private_research_entity else [])]:
        if entity.get("id") == entity_id and entity.get("entity_type") == entity_type:
            if AUTHORING_MODE and entity_type == "variety":
                from app.services.variety_catalog_import import effective_record, imported_enrichment
                entity = effective_record(entity, imported_enrichment(INBOX_DIR))
            entities = {**entity_index(), entity_id: entity}
            if AUTHORING_MODE and entity_type == "variety":
                from app.services.variety_catalog import present_connections
                entity.setdefault("attributes", {})["catalog_connections"] = present_connections(entity.get("attributes", {}).get("catalog_connections", []), entities)
            linked_evidence = linked_evidence_for_entity(entity, published_evidence(), entities=entities)
            independent_sources = {r.get("source_name") for r in linked_evidence if r.get("source_name")}
            last_updated = linked_evidence[0].get("published_date") or linked_evidence[0].get("captured_date") if linked_evidence else None
            regions = sorted(entity_regions(entity, entities, linked_evidence))
            entity_facts = facts_for_entity(entity_id)
            entity_relationships = relationships_for_entity(entity_id, all_relationships())
            evidence_idx = {r["id"]: r for r in all_evidence() if r.get("id")}
            activity = entity_activity(linked_evidence, entity_facts, entity_relationships, entities, evidence_idx)
            presented_candidates = present_candidates(
                INBOX_DIR,
                evidence_by_id=_evidence_index(),
                entities=entities,
            ) if AUTHORING_MODE or entity_type != "variety" else []
            synthesis = entity_synthesis_context(entity, entities, linked_evidence=linked_evidence, include_pending=AUTHORING_MODE or entity_type != "variety")
            open_signals = open_signals_for_entity(entity_id, presented_candidates)
            ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
            if entity.get("entity_type") in ("company", "variety"):
                synthesis["intelligence_timeline"] = entity_intelligence_timeline(
                    entity_id=entity_id,
                    entities=entities,
                    linked_evidence=linked_evidence,
                    entity_facts=entity_facts,
                    entity_relationships=entity_relationships,
                    entity_signals=synthesis["entity_signals"],
                    entity_assessments=synthesis["entity_assessments"],
                    evidence_idx=evidence_idx,
                )
            if entity.get("entity_type") == "company":
                synthesis["company_news"] = company_news_coverage(
                    entity, published=linked_evidence, pending=pending_publication_drafts(),
                )
                synthesis.update(
                    company_profile_context(
                        entity,
                        entities,
                        recent_intelligence=synthesis["recent_intelligence"],
                        grouped_relationships=synthesis["grouped_relationships"],
                        open_signals=open_signals,
                        linked_evidence=linked_evidence,
                        berry=ui["berry"],
                    )
                )
            elif entity.get("entity_type") == "variety":
                synthesis["open_signals"] = open_signals
                name_review_expanded = AUTHORING_MODE and request.query_params.get("review_names") == "1"
                story_threads = [
                    item["thread"]
                    for item in synthesis.get("recent_intelligence") or []
                    if item.get("is_thread") and item.get("thread")
                ]
                synthesis.update(
                    present_variety_detail(
                        entity,
                        entities=entities,
                        relationships=all_relationships(),
                        published_evidence=published_evidence(),
                        grouped_relationships=synthesis["grouped_relationships"],
                        recent_intelligence=synthesis["recent_intelligence"],
                        berry_labels=BERRIES,
                        inbox_drafts=[row for row in list_drafts_metadata() if row.get("status", "draft") != "rejected"] if AUTHORING_MODE else [],
                        story_threads=story_threads,
                        signals=all_signals(),
                        include_candidates=AUTHORING_MODE,
                        facts=entity_facts,
                        evidence_by_id=evidence_idx,
                        identity_issues=identity_issues_for_variety(
                            entity_id,
                            variety_candidate_universe()[1] if name_review_expanded else [],
                        ),
                    )
                )
                synthesis["identity_issues_deferred"] = AUTHORING_MODE and not name_review_expanded
                synthesis["identity_issues_expanded"] = name_review_expanded
                synthesis["identity_issues_url"] = f"/api/varieties/{quote(entity_id, safe='')}/name-review"
                synthesis["identity_issues_fallback"] = f"/entities/variety/{quote(entity_id, safe='')}?review_names=1#identity-issues"
                synthesis["growing_profile"] = learn_growing_profile_for_varieties(
                    [entity_id], facts=entity_facts, entities=entities
                )
            else:
                synthesis["open_signals"] = open_signals
            if entity.get("entity_type") == "company":
                facts_pool: list[dict[str, Any]] = []
                seen_facts: set[str] = set()
                vids = _portfolio_variety_ids(
                    _company_portfolio_roles(
                        entity_id, relationships=entity_relationships, entities=entities
                    )
                )
                for vid in vids:
                    for fact in facts_for_entity(vid):
                        fact_id = str(fact.get("id") or "")
                        if fact_id and fact_id in seen_facts:
                            continue
                        if fact_id:
                            seen_facts.add(fact_id)
                        facts_pool.append(fact)
                synthesis["growing_profile"] = learn_growing_profile_for_varieties(
                    vids, facts=facts_pool, entities=entities
                )
            competitor_profile = None
            if entity.get("entity_type") in ("company", "brand", "breeding_program"):
                from app.services.competitor_profile import build_competitor_profile

                competitor_profile = build_competitor_profile(
                    entity_id,
                    data_dir=DATA_DIR,
                    entities=all_entities(),
                    sources=load_sources(),
                    relationships=all_relationships(),
                    published=published_evidence(),
                    inbox_dir=INBOX_DIR,
                )
            if AUTHORING_MODE:
                from app.services import variety_research
                synthesis["variety_research"] = variety_research.profile(INBOX_DIR, entity_id) if entity_type == "variety" else None
                synthesis["company_variety_research"] = variety_research.company_research(INBOX_DIR, entity_id) if entity_type in {"company", "brand", "breeding_program"} else None
            template_name = "entity.html"
            if AUTHORING_MODE and entity_type in {'company', 'brand', 'retailer'}:
                from app.services.brand_media import entity_media
                synthesis['entity_media'] = entity_media(INBOX_DIR, [entity_id]).get(entity_id)
            if entity_type == "variety" and AUTHORING_MODE:
                from app.services import variety_photos, company_directory
                from app.services.variety_portfolio_coverage import load_portfolio_observations
                from app.services.variety_photo_review import photo_identity_reviews
                photo_sources = load_portfolio_observations(DATA_DIR)
                photo_varieties = [row for row in entities.values() if row.get("entity_type") == "variety"]
                sourced_photos = variety_photos.source_photos(entity, sources=photo_sources, varieties=photo_varieties)
                synthesis["photo_identity_reviews"] = photo_identity_reviews(entity, sources=photo_sources,
                    varieties=photo_varieties, sourced=sourced_photos)
                synthesis["photo_gallery"] = variety_photos.gallery(entity, authoring=True,
                    sourced=sourced_photos,
                    profile=company_directory.load_profiles(INBOX_DIR)["profiles"].get(entity_id))
            if entity_type == "variety" and request.query_params.get("view") != "legacy":
                from app.services.variety_navigation import region_rows
                synthesis["growing_regions"] = [row for row in region_rows(entities, all_relationships(), published_evidence(), INBOX_DIR, AUTHORING_MODE) if row["entity_id"] == entity_id]
                if AUTHORING_MODE:
                    from app.services import variety_photos, company_directory
                    from app.services.variety_source_reading import profile_source_reading, stored_source_reading
                    from app.services.variety_profile_sources import profile_source_details
                    synthesis['variety_profile_sources'] = profile_source_details(DATA_DIR, entity,
                        varieties=[row for row in entities.values() if row.get('entity_type') == 'variety'])
                    from app.services.variety_portfolio_coverage import load_portfolio_observations
                    synthesis['variety_source_reading'] = profile_source_reading(entity,
                        varieties=[row for row in entities.values() if row.get('entity_type') == 'variety'],
                        records=[*published_evidence(), *list_drafts_metadata()],
                        load_record=lambda item_id: stored_source_reading(item_id, load_record=_load_intelligence_record, inbox_dir=INBOX_DIR))
                    from app.services.variety_keyword_search import source_activity
                    synthesis['variety_source_activity'] = source_activity(notes=synthesis.get('variety_profile_sources'), reading=synthesis['variety_source_reading'], filings=synthesis.get('variety_original_patents'))
                template_name = "variety_profile.html"
            response = templates.TemplateResponse(
                request=request,
                name=template_name,
                context={
                    "entity": entity,
                    "linked_evidence": linked_evidence,
                    "linked_facts": entity_facts,
                    "activity": activity,
                    "evidence_count": len(linked_evidence),
                    "source_count": len(independent_sources),
                    "last_updated": last_updated,
                    "regions": regions,
                    "berry_label": berry_label,
                    "authoring_mode": AUTHORING_MODE,
                    "is_watched": is_watched(INBOX_DIR, entity_type, entity_id) if entity_type in WATCH_TYPES else False,
                    "competitor_profile": competitor_profile,
                    "feed_first_statements": _feed_first_entity_statements(entity_id) if AUTHORING_MODE or entity_type != "variety" else [],
                    **synthesis,
                },
            )
            apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
            if private_research_entity or synthesis.get("variety_research") or synthesis.get("company_variety_research"):
                response.headers["Cache-Control"] = "private, no-store"
                response.headers["X-Robots-Tag"] = "noindex"
            return response
    from app.services.entity_logo_overrides import load_logo_overrides
    from app.services.seed_roster import seed_profile

    profile = seed_profile(
        entity_id,
        all_entities(),
        logo_overrides=load_logo_overrides(INBOX_DIR),
    )
    if profile and entity_type in {"company", "source"}:
        world = _feed_first_world()
        return templates.TemplateResponse(
            request=request,
            name="feed_first_entity.html",
            context={
                "profile": profile,
                "statements": _feed_first_entity_statements(profile["id"]),
                "nav": world["nav"],
                "active_href": "/entities",
                "counts": world["counts"],
                "authoring_mode": AUTHORING_MODE,
                "static_build": False,
            },
        )
    raise HTTPException(status_code=404, detail="Entity record not found")


def _overlay_attribution_companies(values: dict[str, Any], item: dict[str, Any]) -> dict[str, Any]:
    if str(values.get("companies") or "").strip():
        return values
    names: list[str] = []
    primary = item.get("primary_subject") or {}
    if primary.get("entity_type") == "company" and primary.get("name"):
        names.append(str(primary["name"]))
    for company in item.get("title_companies") or []:
        name = str(company.get("name") or "")
        if name and name not in names:
            names.append(name)
    if names:
        values["companies"] = ", ".join(names)
    return values


def _attach_pending_decision_actions(items: list[dict[str, Any]], reviewer: str) -> None:
    for item in items:
        if item.get("is_thread"):
            _attach_pending_decision_actions(item.get("members") or [], reviewer)
            if item.get("primary"):
                _attach_pending_decision_actions([item["primary"]], reviewer)
            continue
        if item.get("status") == "published" or not item.get("id"):
            continue
        values = _default_review_values(item)
        values["reviewer"] = reviewer
        item["review_values"] = _overlay_attribution_companies(values, item)
        item["show_pending_actions"] = True


def _filter_items_for_berry(items: list[dict[str, Any]] | None, berry: str) -> list[dict[str, Any]]:
    return [item for item in (items or []) if matches_berry_context(item, berry)]


def _filter_brief_for_berry(brief: dict[str, Any], berry: str) -> dict[str, Any]:
    if berry == "global":
        return brief
    brief["new_developments"] = _filter_items_for_berry(brief.get("new_developments"), berry)
    brief["important"] = _filter_items_for_berry(brief.get("important"), berry)
    brief["emerging_signals"] = _filter_items_for_berry(brief.get("emerging_signals"), berry)
    brief["top_developments"] = _filter_items_for_berry(brief.get("top_developments"), berry)
    pending = dict(brief.get("pending_triage") or {})
    buckets = []
    for group in pending.get("buckets") or []:
        entries = _filter_items_for_berry(group.get("entries"), berry)
        buckets.append({**group, "entries": entries, "count": len(entries)})
    pending["buckets"] = buckets
    pending_counts = dict(pending.get("counts") or {})
    for group in buckets:
        pending_counts[str(group.get("key") or "")] = int(group.get("count") or 0)
    pending["counts"] = pending_counts
    brief["pending_triage"] = pending
    counts = dict(brief.get("counts") or {})
    counts["new_developments"] = len(brief.get("new_developments") or [])
    counts["emerging_signals"] = len(brief.get("emerging_signals") or [])
    counts["review_now"] = int(pending_counts.get("review_now") or 0)
    brief["counts"] = counts
    return brief


# build_coverage_report() (scanning ~4,300 discovered_media rows plus the
# full variety-candidate corpus) measured at ~26s on real production data
# -- found while timing /today for Overnight Flagship Integration V1's own
# latency requirement, not something the new Morning Edition/Radar/Ask
# Berry OS work introduced. coverage_watch is a secondary operational
# status line (attention_count/cited_not_collected_count), not
# trust-critical, so a bounded TTL is safe and correct here -- unlike
# Landscape's folder-signature cache, this read spans too many
# INBOX_DIR/DATA_DIR subtrees to key precisely without real risk of
# missing an invalidation, and a stale-by-minutes attention count is a far
# smaller product harm than a 26-second blank /today load.
_TODAY_COVERAGE_CACHE: dict[str, Any] = {"value": None, "computed_at": 0.0}
_TODAY_COVERAGE_TTL_SECONDS = 300.0


def _today_coverage_watch() -> dict[str, Any]:
    now = time.monotonic()
    if _TODAY_COVERAGE_CACHE["value"] is not None and now - _TODAY_COVERAGE_CACHE["computed_at"] < _TODAY_COVERAGE_TTL_SECONDS:
        return _TODAY_COVERAGE_CACHE["value"]
    varieties, candidates, _corpus_report = variety_candidate_universe()
    coverage_report = build_coverage_report(
        data_dir=DATA_DIR,
        sources=load_sources(),
        published_evidence=published_evidence(),
        publications=list_drafts_metadata(),
        variety_candidates=candidates,
        varieties=varieties,
        discovered_items=list_discovered_items(INBOX_DIR),
        blocked_domains=load_blocked_domains(),
        inbox_dir=INBOX_DIR,
    )
    value = {
        "attention_count": coverage_report.get("attention_count") or 0,
        "cited_not_collected_count": coverage_report.get("cited_not_collected_count") or 0,
    }
    _TODAY_COVERAGE_CACHE["value"] = value
    _TODAY_COVERAGE_CACHE["computed_at"] = now
    return value


# Strategic Watchtower + Actionable Alerts V1: `compose_watchtower()` itself
# never fetches a provider (it only reads the existing Radar cache, derives
# Moves from it, and reads the Market Observation store), so it is already
# cheap -- this short TTL exists only to avoid a redundant persist_alerts()
# disk write on rapid repeated navigation between /today and /watchtower,
# not to hide an expensive scan the way _today_coverage_watch above does.
_WATCHTOWER_CACHE: dict[str, Any] = {"value": None, "computed_at": 0.0}
_WATCHTOWER_TTL_SECONDS = 60.0


def _watchtower_cached() -> dict[str, Any]:
    now = time.monotonic()
    if _WATCHTOWER_CACHE["value"] is not None and now - _WATCHTOWER_CACHE["computed_at"] < _WATCHTOWER_TTL_SECONDS:
        return _WATCHTOWER_CACHE["value"]
    value = compose_watchtower(
        inbox_dir=INBOX_DIR,
        published_evidence=published_evidence(),
        strategic_questions=load_strategic_questions(),
        entities=entity_index(),
        berry_labels=BERRIES,
        market_repo=get_repositories(DATA_DIR, SCHEMAS_DIR).market_observations,
    )
    _WATCHTOWER_CACHE["value"] = value
    _WATCHTOWER_CACHE["computed_at"] = now
    return value


def _legacy_briefing_today(request: Request) -> HTMLResponse:
    """Preserved Daily Intelligence Briefing (PVS Slice 1) at ?view=briefing."""
    from app.services.briefing_page import present_briefing_page
    from app.services.competitor_landscape import (
        adapter_from_repositories,
        build_landscape_context,
        parse_filters as parse_landscape_filters,
    )
    from app.services.daily_intelligence_briefing import (
        build_daily_intelligence_briefing,
        parse_briefing_filters,
    )

    entities = all_entities()
    sources = load_sources()
    evidence = published_evidence()
    adapter = adapter_from_repositories(
        data_dir=DATA_DIR,
        inbox_dir=INBOX_DIR,
        entities=entities,
        sources=sources,
        evidence=evidence,
    )
    landscape = build_landscape_context(adapter, parse_landscape_filters({}))
    briefing = build_daily_intelligence_briefing(
        evidence=evidence,
        entities=entities,
        sources=sources,
        landscape_completeness=landscape.get("completeness") or {},
        landscape_universe_count=int(landscape.get("universe_count") or 0),
        filters=parse_briefing_filters(dict(request.query_params)),
    )
    page = present_briefing_page(briefing)
    return templates.TemplateResponse(
        request=request,
        name="today.html",
        context={
            "briefing": page,
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
        },
    )


def _feed_first_entity_statements(entity_id: str) -> list[dict[str, Any]]:
    from app.services.feed_first import load_state, statements_for_entity

    return statements_for_entity(load_state(INBOX_DIR), entity_id, entities=entity_index(), redirects=identity_redirects())


def _feed_first_world() -> dict[str, Any]:
    from app.services.feed_first import CROP_LABELS, NAV, load_state, muted_entity_ids
    from app.services.seed_roster import (
        build_roster,
        merge_entities_for_matching,
        official_host_map,
        official_hosts,
        roster_counts,
    )

    existing = living_catalog()
    roster = build_roster(existing)
    raw_state = load_state(INBOX_DIR)
    from app.services.company_identity_context import presentation_context
    marks = presentation_context({row["id"]: row for row in existing}, raw_state, identity_redirects())["marks"]
    # Keep large statement histories shared and read-only; project only marks.
    state = {**raw_state, **marks}
    muted = muted_entity_ids(state)
    host_map = official_host_map(roster)
    hosts = {host for host in official_hosts(roster) if host_map.get(host) not in muted}
    return {
        "existing": existing,
        "roster": roster,
        "entities": merge_entities_for_matching(existing, roster),
        "official_hosts": hosts,
        "official_host_map": host_map,
        "muted_entity_ids": muted,
        "counts": roster_counts(roster),
        "nav": NAV,
        "crop_labels": CROP_LABELS,
        "state": state,
    }


def _feed_first_today(request: Request) -> HTMLResponse:
    from app.services.clock import utc_today
    from app.services.feed_first import build_feed, filters_query, parse_filters
    from app.services.feed_first_live import live_disclosure, live_feed_bundle

    world = _feed_first_world()
    params = dict(request.query_params)
    refresh = str(params.get("refresh") or "").strip().lower() in {"1", "true", "yes"}
    today = utc_today()
    from app.services.people_watchlist import discover_people

    people = discover_people(world["existing"])
    bundle = live_feed_bundle(
        inbox_dir=INBOX_DIR,
        entities=world["entities"],
        sources=load_sources(),
        refresh=refresh,
        today=today,
        official_hosts=world["official_hosts"],
        official_host_map=world["official_host_map"],
        people=people,
        muted_ids=world.get("muted_entity_ids") or set(),
        enrich_lead=refresh,
        acquire_on_miss=False,
    )
    filters = parse_filters(params)
    from app.services.feed_first_reader import capture_item, load_captures

    captures = load_captures(INBOX_DIR)
    records = list(bundle.get("records") or [])
    if filters.get("item"):
        from app.services.feed_first import apply_decision, load_state

        selected_record = next((row for row in records if str(row.get("id")) == filters["item"]), None)
        if selected_record is not None:
            captures[filters["item"]] = capture_item(INBOX_DIR, selected_record)
        try:
            apply_decision(
                INBOX_DIR,
                item_id=filters["item"],
                action="read",
                evidence=records,
                people=people,
            )
            world["state"] = load_state(INBOX_DIR)
        except ValueError:
            pass
    feed = build_feed(
        evidence=records,
        entities=world["entities"],
        state=world["state"],
        filters=filters,
        today=today,
        disclosure=live_disclosure(bundle, window=filters.get("window") or "today"),
        people=people,
        captures=captures,
    )
    if not feed["cards"] and filters.get("window") == "7d":
        recent = sorted(
            [
                row for row in published_evidence()
                if isinstance(row, dict)
                and str(row.get("source_type") or "").casefold() in {
                    "news_search", "trade_press", "company_press_release", "company_website",
                    "brand_website", "industry_association_report", "industry_association_profile",
                    "research_program_publication", "private_equity_press_release",
                }
                and str(row.get("source_url") or "").strip()
            ],
            key=lambda row: str(row.get("published_date") or ""),
            reverse=True,
        )
        if recent:
            fallback_filters = dict(filters)
            fallback_filters["window"] = ""
            feed = build_feed(
                evidence=recent,
                entities=world["entities"],
                state=world["state"],
                filters=fallback_filters,
                today=today,
                disclosure="Live News cache unavailable. Showing stored published news while keeping live acquisition manual.",
                people=people,
                captures=captures,
            )
            feed["filters"] = filters
            freshest = str(recent[0].get("published_date") or "date unknown")
            feed["fallback_notice"] = f"Stored published news · freshest item {freshest} · live cache unavailable"
    feed["fetched_at"] = bundle.get("fetched_at")
    feed["lanes"] = bundle.get("lanes") or []
    feed["lane_errors"] = bundle.get("lane_errors") or []
    feed["same_day_count"] = int((bundle.get("stats") or {}).get("same_day") or 0)
    feed["tracked_companies"] = world["counts"]["tracked_companies"]
    feed["tracked_industry_entities"] = world["counts"]["tracked_industry_entities"]
    feed["tracked_company_count"] = world["counts"]["companies"]
    feed["tracked_other_industry_count"] = world["counts"]["other_industry_entities"]
    feed["cache_state"] = str(bundle.get("cache_state") or "fresh")
    feed["freshness_semantics"] = "stored-published" if feed.get("fallback_notice") else feed["cache_state"]
    if feed["cache_state"] == "missing":
        feed["empty_copy"] = {
            "title": "Ready to fetch live stories",
            "body": "Select Fetch live stories. News loads immediately and acquisition runs only when requested.",
        }
    feed["refresh_href"] = f"/today?{filters_query(filters, refresh='1')}"
    return templates.TemplateResponse(
        request=request,
        name="feed_first_today.html",
        context={
            "feed": feed,
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
        },
    )


@app.get("/today", response_class=HTMLResponse)
def today_page(request: Request) -> HTMLResponse:
    """Core News; preceding feed and briefing remain explicitly addressable."""
    if str(request.query_params.get("view") or "") == "briefing":
        return _legacy_briefing_today(request)
    if str(request.query_params.get("view") or "") == "legacy":
        return _feed_first_today(request)
    from app.news_workspace_routes import news_page
    return news_page(request)


@app.get("/following", response_class=HTMLResponse)
def following_page(request: Request) -> HTMLResponse:
    from app.services.entity_logo_overrides import load_logo_overrides
    from app.services.seed_roster import following_model

    world = _feed_first_world()
    params = request.query_params
    model = following_model(
        world["existing"],
        crop=str(params.get("crop") or "").strip(),
        verification=str(params.get("verification") or "").strip(),
        q=str(params.get("q") or "").strip(),
        include_registries=str(params.get("registries") or "").strip() in {"1", "true", "yes"},
        entity_tiers=(world["state"].get("entity_tiers") or {}),
        logo_overrides=load_logo_overrides(INBOX_DIR),
    )
    return templates.TemplateResponse(
        request=request,
        name="feed_first_following.html",
        context={
            "rows": model["rows"],
            "counts": model["counts"],
            "filters": model["filters"],
            "nav": world["nav"],
            "active_href": "/following",
            "crop_labels": world["crop_labels"],
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
        },
    )


@app.get("/saved", response_class=HTMLResponse)
def saved_page(request: Request) -> HTMLResponse:
    from urllib.parse import urlencode
    return RedirectResponse("/digest?" + urlencode({**dict(request.query_params), "origin": "saved", "status": "all"}), status_code=303)


@app.get("/statements", response_class=HTMLResponse)
def statements_page(request: Request, review: str = "all") -> HTMLResponse:
    if not AUTHORING_MODE:
        raise HTTPException(403, "Statement review is available in the analyst workspace")
    if review not in {"unreviewed", "reviewed", "all"}:
        raise HTTPException(422, "Choose Unreviewed, Reviewed or All statements")
    from app.services.feed_first import statements_review_index
    from app.services.statement_workspace import present_statements

    world = _feed_first_world()
    rows = statements_review_index(world["state"])
    records = {
        str(row.get("id")): row
        for row in unified_information()
        if row.get("id")
    }
    rows = present_statements(rows, records, world["entities"], return_to="/statements?" + urlencode({"review": review}))
    reviewed_count = sum(bool(row.get("human_reviewed")) for row in rows)
    if review == "unreviewed":
        statements = [row for row in rows if not row.get("human_reviewed")]
    elif review == "reviewed":
        statements = [row for row in rows if row.get("human_reviewed")]
    else:
        statements = rows
    return templates.TemplateResponse(
        request=request,
        name="feed_first_statements.html",
        context={
            "statements": statements,
            "statement_count": len(rows),
            "visible_statement_count": len(statements),
            "reviewed_count": reviewed_count,
            "remaining_count": len(rows) - reviewed_count,
            "review_filter": review,
            "counts": world["counts"],
            "nav": world["nav"],
            "active_href": "/statements",
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
        },
    )


@app.get("/entities", response_class=HTMLResponse)
def feed_first_entities_page(request: Request) -> HTMLResponse:
    from app.services.entity_logo_overrides import load_logo_overrides
    from app.services.seed_roster import following_model

    world = _feed_first_world()
    params = request.query_params
    include_registries = str(params.get("registries") or "").strip() in {"1", "true", "yes"}
    verification = str(params.get("verification") or "").strip()
    if verification == "verified-primary":
        include_registries = True
    model = following_model(
        world["existing"],
        crop=str(params.get("crop") or "").strip(),
        verification=verification,
        q=str(params.get("q") or "").strip(),
        include_registries=include_registries,
        logo_overrides=load_logo_overrides(INBOX_DIR),
    )
    entity_letters = {str(row.get("canonical_name") or "")[:1].upper() for row in model["rows"] if row.get("canonical_name")}
    return templates.TemplateResponse(
        request=request,
        name="feed_first_entities.html",
        context={
            "rows": model["rows"],
            "counts": model["counts"],
            "filters": model["filters"],
            "nav": world["nav"],
            "active_href": "/entities",
            "crop_labels": world["crop_labels"],
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "entity_letters": entity_letters,
        },
    )


@app.get("/people", response_class=HTMLResponse)
def people_watchlist_page(request: Request) -> HTMLResponse:
    from app.services.people_watchlist import people_model

    world = _feed_first_world()
    model = people_model(world["existing"])
    return templates.TemplateResponse(
        request=request,
        name="feed_first_people.html",
        context={
            "people": model["people"],
            "people_count": model["count"],
            "people_disclosure": model["disclosure"],
            "social_coverage": model["social_coverage"],
            "mention_coverage": model["mention_coverage"],
            "counts": world["counts"],
            "nav": world["nav"],
            "active_href": "/people",
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
        },
    )


@app.get("/people/{person_id}", response_class=HTMLResponse)
def people_profile_page(request: Request, person_id: str) -> HTMLResponse:
    from app.services.feed_first import statements_for_person
    from app.services.people_watchlist import person_by_id

    world = _feed_first_world()
    person = person_by_id(world["existing"], person_id)
    if person is None:
        raise HTTPException(status_code=404, detail="Person not found")
    return templates.TemplateResponse(
        request=request,
        name="feed_first_person.html",
        context={
            "person": person,
            "statements": statements_for_person(world["state"], person_id),
            "counts": world["counts"],
            "nav": world["nav"],
            "active_href": "/people",
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
        },
    )


_COLLECTION_FORM_SECRET = secrets.token_hex(32)


def _collection_form_signer():
    from itsdangerous import URLSafeTimedSerializer
    from app.runtime_config import session_secret
    return URLSafeTimedSerializer(session_secret() or _COLLECTION_FORM_SECRET, salt="collection-settings-v1")


def _collection_actor(request, csrf_token):
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Collection edits require authoring mode")
    from itsdangerous import BadSignature
    try:
        actor = _collection_form_signer().loads(csrf_token, max_age=7200)
        if actor != (session_username(request) or "local"):
            raise BadSignature("Wrong session")
        return actor
    except BadSignature:
        raise HTTPException(status_code=403, detail="Reload Collection settings before saving") from None


@app.post("/settings/collection/query-preview")
def collection_query_preview(request: Request, csrf_token: str = Form(""), group: str = Form("today_google"),
    query_input: str = Form(""), input_mode: str = Form("simple"), scope_berry: str = Form("all"),
    scope_region: str = Form("global"), term_match: str = Form("any"), search_language: str = Form("automatic")):
    _collection_actor(request, csrf_token)
    from app.services.collection_settings import compile_custom_query, BUILDER_DESTINATIONS
    try:
        if group not in BUILDER_DESTINATIONS:
            raise ValueError("Choose a supported collection destination.")
        compiled = compile_custom_query(query_input=query_input, input_mode=input_mode,
            scope_berry=scope_berry, scope_region=scope_region, term_match=term_match, search_language=search_language)
        return {"expression": compiled["text"], "help": BUILDER_DESTINATIONS[group]["help"]}
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)


def _collection_settings_response(request, *, error=None, status_code=200):
    from app.services.collection_settings import view_model, BUILDER_DESTINATIONS, BERRY_CHOICES, REGION_CHOICES
    try:
        model = view_model(load_sources(), INBOX_DIR, DATA_DIR, _feed_first_world()["official_hosts"])
    except ValueError as exc:
        model = {"sources": [], "queries": [], "feeds": [], "pipelines": [], "history": [], "groups": {},
            "builder_destinations": BUILDER_DESTINATIONS, "berry_choices": BERRY_CHOICES, "region_choices": REGION_CHOICES}
        error, status_code = str(exc), 503
    from app.services.keyword_backfill import recent
    backfills = recent(INBOX_DIR)
    return templates.TemplateResponse(request=request, name="collection_settings.html", context={
        **model, "error": error, "saved": request.query_params.get("saved") == "1",
        "csrf_token": _collection_form_signer().dumps(session_username(request) or "local"),
        "authoring_mode": AUTHORING_MODE, "static_build": False, "active_href": "/settings",
        "source_cadences": SOURCE_CADENCES,
        "backfills": backfills, "backfill_start": (date.today() - timedelta(days=365)).isoformat(),
        "backfill_end": date.today().isoformat(),
    }, status_code=status_code)


@app.post("/settings/collection/backfill", response_model=None)
def collection_keyword_backfill(request: Request, background_tasks: BackgroundTasks,
    csrf_token: str = Form(""), key: str = Form(""), revision: str = Form(""),
    start: str = Form(""), end: str = Form(""), limit: int = Form(10), provider: str = Form("")):
    actor = _collection_actor(request, csrf_token)
    from app.services.keyword_backfill import enqueue, execute
    from app.services.pipeline_lock import pipeline_lock
    from app.services.collection_runner import CollectionLockedError
    try:
        if provider != "perplexity_search":
            raise ValueError("Choose Perplexity Search explicitly before starting a web backfill.")
        with pipeline_lock(INBOX_DIR, 'keyword-backfill-queue'):
            job = enqueue(INBOX_DIR, key=key, revision=revision, start=start, end=end, limit=limit, actor=actor)
        background_tasks.add_task(execute, INBOX_DIR, job['id'], DATA_DIR, SCHEMAS_DIR)
    except CollectionLockedError:
        return _collection_settings_response(request, error="Collection is busy. Retry backfill when it finishes.", status_code=409)
    except ValueError as exc:
        return _collection_settings_response(request, error=str(exc), status_code=400)
    return RedirectResponse('/settings/collection#terms', status_code=303)


@app.get("/settings/collection/backfills/{run_id}")
def collection_keyword_backfill_status(run_id: str):
    from app.services.keyword_backfill import read
    try:
        return {k: v for k, v in read(INBOX_DIR, run_id).items() if k not in {'candidates', 'monitor'}}
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from None


@app.post("/settings/collection/backfills/{run_id}/resume", response_model=None)
def collection_keyword_backfill_resume(run_id: str, request: Request, background_tasks: BackgroundTasks,
                                      csrf_token: str = Form("")):
    actor = _collection_actor(request, csrf_token)
    from app.services.keyword_backfill import resume, execute
    from app.services.pipeline_lock import pipeline_lock
    from app.services.collection_runner import CollectionLockedError
    try:
        with pipeline_lock(INBOX_DIR, 'keyword-backfill-resume'):
            resume(INBOX_DIR, run_id, actor=actor)
        background_tasks.add_task(execute, INBOX_DIR, run_id, DATA_DIR, SCHEMAS_DIR)
    except CollectionLockedError:
        return _collection_settings_response(request, error="Collection is busy. Resume when it finishes.", status_code=409)
    except ValueError as exc:
        return _collection_settings_response(request, error=str(exc), status_code=400)
    return RedirectResponse('/settings/collection#terms', status_code=303)


@app.get("/settings/collection", response_class=HTMLResponse)
def collection_settings_page(request: Request):
    return _collection_settings_response(request)


@app.post("/settings/collection", response_model=None)
def collection_settings_save(request: Request, csrf_token: str = Form(""),
    key: str = Form(""), kind: str = Form(...), group: str = Form("pulse"),
    action: str = Form("save"), revision: str = Form(""), label: str = Form(""),
    text: str = Form(""), enabled: bool = Form(False), source_type: str = Form("rss"),
    priority: str = Form(""), cadence: str = Form(""), query_builder: bool = Form(False),
    query_input: str = Form(""), input_mode: str = Form("simple"), scope_berry: str = Form("all"),
    scope_region: str = Form("global"), term_match: str = Form("any"), search_language: str = Form("automatic")):
    actor = _collection_actor(request, csrf_token)
    from app.services import collection_settings
    from app.services.pipeline_lock import pipeline_lock
    from app.services.collection_runner import CollectionLockedError
    try:
        with pipeline_lock(INBOX_DIR, "collection-settings"):
            if kind == "source":
                collection_settings.load(INBOX_DIR)  # Refuse changes when the private settings store is unreadable.
                changed_key = collection_settings.change_source(get_repositories(DATA_DIR, SCHEMAS_DIR).sources,
                    key=key, action=action, revision=revision, label=label, text=text,
                    enabled=enabled, source_type=source_type, priority=priority, cadence=cadence)
                collection_settings.record_source_change(INBOX_DIR, changed_key, action, actor, label)
            else:
                collection_settings.change(INBOX_DIR, key=key, kind=kind, group=group, action=action,
                    revision=revision, label=label, text=text, enabled=enabled, actor=actor, official_hosts=_feed_first_world()["official_hosts"],
                    query_builder=query_builder, query_input=query_input, input_mode=input_mode,
                    scope_berry=scope_berry, scope_region=scope_region, term_match=term_match, search_language=search_language)
    except CollectionLockedError:
        return _collection_settings_response(request,
            error="Collection is running or another edit is being saved. Try again when it finishes.", status_code=409)
    except ValueError as exc:
        return _collection_settings_response(request, error=str(exc), status_code=409 if "changed since" in str(exc) else 400)
    return RedirectResponse("/settings/collection?saved=1#" + ("sources" if kind == "source" else "feeds" if kind == "feed" else "terms"), status_code=303)


@app.get("/settings", response_class=HTMLResponse)
def feed_first_settings_page(request: Request) -> HTMLResponse:
    world = _feed_first_world()
    return templates.TemplateResponse(
        request=request,
        name="feed_first_settings.html",
        context={
            "nav": world["nav"],
            "active_href": "/settings",
            "counts": world["counts"],
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
        },
    )


@app.get("/research-ops", response_class=HTMLResponse)
def research_ops_health_page(request: Request) -> HTMLResponse:
    from app.services.clock import utc_today
    from app.services.feed_first_live import load_cached_bundle
    from app.services.industry_pulse.credentials import (
        has_apitube,
        has_catchall,
        has_exa,
        has_perplexity,
    )
    from app.services.people_watchlist import people_model

    world = _feed_first_world()
    bundle = load_cached_bundle(INBOX_DIR, today=utc_today()) or {}
    people = people_model(world["existing"])
    from app.services.feed_first_reader import bakeoff_report
    from app.services.seed_roster import official_social_channels

    social_found = sum(len(official_social_channels(row)) for row in world["roster"])
    from app.services.feed_first import latest_snapshot

    snap = latest_snapshot(INBOX_DIR)
    snapshot_name = snap.name if snap else ""
    snapshot_at = ""
    if snap:
        try:
            snapshot_at = str(json.loads(snap.read_text(encoding="utf-8")).get("snapshot_at") or "")
        except (OSError, json.JSONDecodeError):
            snapshot_at = ""
    lanes = {
        "google_news_rss": True,
        "specialist_rss": True,
        "official_site": True,
        "perplexity": has_perplexity(),
        "exa": has_exa(),
        "apitube": has_apitube(),
        "newscatcher_catchall": has_catchall(),
    }
    from app.services.research_ops_health import research_ops_health

    health = research_ops_health(
        bundle=bundle,
        counts=world["counts"],
        entities=world["entities"],
    )
    return templates.TemplateResponse(
        request=request,
        name="feed_first_research_ops.html",
        context={
            "nav": world["nav"],
            "active_href": "/research-ops",
            "counts": world["counts"],
            "lanes": lanes,
            "bundle": bundle,
            "health": health,
            "people_count": people["count"],
            "social_coverage": people["social_coverage"],
            "social_discovered": social_found,
            "social_verified": 0,
            "snapshot_name": snapshot_name,
            "snapshot_at": snapshot_at,
            "bakeoff": bakeoff_report(
                firecrawl=bool(os.environ.get("FIRECRAWL_API_KEY")),
                jina=bool(os.environ.get("JINA_API_KEY")),
                cascade=bundle.get("cascade") if isinstance(bundle, dict) else None,
                stats=(bundle.get("stats") if isinstance(bundle, dict) else None) or {},
            ),
            "cascade": (bundle.get("cascade") if isinstance(bundle, dict) else None) or {},
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
        },
    )


@app.get("/design-system", response_class=HTMLResponse)
def design_system_page(request: Request) -> HTMLResponse:
    from app.services.feed_first import (
        build_feed,
        empty_state,
        parse_filters,
        playground_fixtures,
    )

    fixtures = playground_fixtures()
    entities = all_entities()
    feed = build_feed(
        evidence=fixtures,
        entities=entities,
        state=empty_state(),
        filters=parse_filters({"window": ""}),
        today=date(2026, 6, 1),
    )
    return templates.TemplateResponse(
        request=request,
        name="design_system.html",
        context={
            "items": feed["cards"],
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
        },
    )


@app.post("/api/feed-first/react")
async def feed_first_react(request: Request) -> JSONResponse:
    from app.services.feed_first import apply_decision

    payload = await request.json()
    try:
        from app.services.feed_first_live import cached_live_records, merge_decision_records

        from app.services.people_watchlist import discover_people

        result = apply_decision(
            INBOX_DIR,
            item_id=str(payload.get("item_id") or ""),
            action=str(payload.get("action") or ""),
            evidence=merge_decision_records(published_evidence(), cached_live_records(INBOX_DIR)),
            people=discover_people(all_entities()),
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return JSONResponse(result)


@app.post("/api/feed-first/statement")
async def feed_first_statement(request: Request) -> JSONResponse:
    from app.personal_digest_routes import require_edit
    require_edit(request)
    from app.services.feed_first import (
        load_state,
        mutate_statement,
        mutate_statements,
        statement_by_id,
    )
    from app.services.feed_first_live import cached_live_records, merge_decision_records
    from app.services.feed_first_trust import confirm_feed_statement, _canonical_evidence_id

    payload = await request.json()
    try:
        if not isinstance(payload, dict) or not isinstance(payload.get("statement_ids", []), list):
            raise ValueError("Choose individual statements")
        statement_ids = [
            str(value) for value in (payload.get("statement_ids") or []) if str(value)
        ]
        single_id = str(payload.get("statement_id") or "")
        action = str(payload.get("action") or "")
        ids_to_confirm = statement_ids or ([single_id] if single_id else [])
        canonical_fact_ids: dict[str, str] = {}
        if action == "confirm":
            if len(ids_to_confirm) != 1:
                raise ValueError("Confirm one statement at a time after reviewing its source")
            state = load_state(INBOX_DIR)
            records = {
                str(row.get("id")): row
                for row in merge_decision_records(
                    published_evidence(), cached_live_records(INBOX_DIR)
                )
                if row.get("id")
            }
            repos = get_repositories(DATA_DIR, SCHEMAS_DIR)
            reviewer = _default_reader_reviewer(request, {})
            for statement_id in ids_to_confirm:
                candidate = statement_by_id(state, statement_id)
                if candidate is None:
                    raise ValueError("statement not found")
                if candidate.get("statement_state") not in {"pending_confirmation", "proposed"}:
                    raise ValueError("statement is not awaiting confirmation")
                record = records.get(
                    str(candidate.get("feed_item_id") or "")
                ) or candidate.get("source_context")
                if record is None:
                    raise ValueError("source Feed Item not found")
                from app.services.news_workspace import source_reviewed
                publication = repos.evidence.get(_canonical_evidence_id(record))
                if not publication or not source_reviewed(publication):
                    raise ValueError("Review this source for publication before confirming its statements")
                canonical_fact_ids[statement_id] = confirm_feed_statement(
                    service=_review_publish_service(),
                    repositories=repos,
                    record=record,
                    statement=candidate,
                    reviewer=reviewer,
                )
        if statement_ids:
            statements = mutate_statements(
                INBOX_DIR,
                statement_ids=statement_ids,
                action=action,
                canonical_fact_ids=canonical_fact_ids,
            )
            return JSONResponse({"statements": statements})
        statement = mutate_statement(
            INBOX_DIR,
            statement_id=single_id,
            action=action,
            text=payload.get("text"),
            canonical_fact_id=canonical_fact_ids.get(single_id),
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if statement is None:
        raise HTTPException(status_code=404, detail="statement not found")
    return JSONResponse({"statement": statement})


@app.post("/api/entity-dossier/research")
async def entity_dossier_research(request: Request) -> JSONResponse:
    from app.services.entity_dossier import launch_gap_research

    payload = await request.json()
    try:
        result = launch_gap_research(
            INBOX_DIR,
            entity_id=str(payload.get("entity_id") or ""),
            question_id=str(payload.get("question_id") or ""),
            evidence=published_evidence(),
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return JSONResponse(result)


@app.post("/api/entity-dossier/proposal")
async def entity_dossier_proposal(request: Request) -> JSONResponse:
    from app.services.entity_dossier import decide_proposal
    from app.services.feed_first import load_state
    from app.services.feed_first_trust import confirm_feed_statement

    payload = await request.json()
    try:
        proposal_id = str(payload.get("proposal_id") or "")
        action = str(payload.get("action") or "")
        canonical_fact_id = None
        if action in {"approve", "amend"}:
            if not AUTHORING_MODE:
                raise ValueError("canonical confirmation requires authoring mode")
            proposal = dict(
                (load_state(INBOX_DIR).get("research_proposals") or {}).get(
                    proposal_id
                )
                or {}
            )
            if not proposal:
                raise ValueError("proposal not found")
            statement_text = (
                str(payload.get("text") or "").strip()
                if action == "amend"
                else str(proposal.get("statement_text") or "")
            )
            record = next(
                (
                    row
                    for row in published_evidence()
                    if str(row.get("id")) == str(proposal.get("evidence_id"))
                ),
                None,
            )
            if record is None:
                raise ValueError("proposal source Evidence not found")
            canonical_fact_id = confirm_feed_statement(
                service=_review_publish_service(),
                repositories=get_repositories(DATA_DIR, SCHEMAS_DIR),
                record=record,
                statement={
                    **proposal,
                    "statement_text": statement_text,
                    "original_extraction_text": proposal.get(
                        "original_proposal_text"
                    ),
                    "entity_ids": [proposal.get("entity_id")],
                },
                reviewer=_default_reader_reviewer(request, {}),
            )
        proposal = decide_proposal(
            INBOX_DIR,
            proposal_id=proposal_id,
            action=action,
            text=payload.get("text"),
            canonical_fact_id=canonical_fact_id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if proposal is None:
        raise HTTPException(status_code=404, detail="proposal not found")
    return JSONResponse({"proposal": proposal})


@app.post("/api/feed-first/capture")
async def feed_first_capture(request: Request) -> JSONResponse:
    from app.services.feed_first_live import cached_live_records
    from app.services.feed_first_reader import capture_item

    payload = await request.json()
    item_id = str(payload.get("item_id") or "")
    record = next((row for row in cached_live_records(INBOX_DIR) if str(row.get("id")) == item_id), None)
    if record is None:
        raise HTTPException(status_code=404, detail="item not found")
    capture = capture_item(INBOX_DIR, record, refresh=bool(payload.get("refresh")))
    return JSONResponse(
        {
            "item_id": item_id,
            "availability": capture.get("availability"),
            "passages": capture.get("passages") or [],
            "images": capture.get("images") or [],
            "content_kind": capture.get("content_kind") or "article",
            "frame_allowed": capture.get("frame_allowed"),
            "reader_modes": capture.get("reader_modes") or ["structured_fallback"],
            "reason": capture.get("reason") or "",
        }
    )


@app.post("/api/feed-first/tier")
async def feed_first_tier(request: Request) -> JSONResponse:
    from app.services.feed_first import set_entity_tier

    payload = await request.json()
    try:
        tier = set_entity_tier(
            INBOX_DIR,
            entity_id=str(payload.get("entity_id") or ""),
            tier=str(payload.get("tier") or ""),
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return JSONResponse({"tier": tier, "verification_unchanged": True})


@app.get("/news", response_class=HTMLResponse)
def news_edition_page(request: Request) -> HTMLResponse:
    """Retained archive/news edition. Canonical daily entry remains /today."""
    if request.query_params.get("view") != "archive" and not request.query_params.get("date"):
        from app.news_workspace_routes import news_page
        return news_page(request)
    from app.services.news_edition import select_edition

    entities = all_entities()
    relationships = all_relationships()
    projection = build_front_page(
        published=published_evidence(),
        drafts=pending_publication_drafts(),
        signals=[],
        assessments=[],
        sources=[],
        entities=entities,
        relationships=relationships,
        inbox_dir=INBOX_DIR,
        data_dir=DATA_DIR,
        news_only=True,
    )
    edition = select_edition(
        projection["items"],
        entities=entities,
        relationships=relationships,
        params=request.query_params,
    )
    return templates.TemplateResponse(
        request=request,
        name="news.html",
        context={
            "edition": edition,
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
        },
    )


@app.get("/guide", response_class=HTMLResponse)
def guide_page(request: Request) -> HTMLResponse:
    """Product orientation. Read-only. No inbox, no trust mutation."""
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    return templates.TemplateResponse(
        request=request,
        name="guide.html",
        context={
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "ui_context": ui,
        },
    )


@app.get("/brief", response_class=HTMLResponse)
def morning_brief_page(request: Request) -> HTMLResponse:
    brief = _assemble_morning_brief(mark_seen=True, include_coverage=True, mode="full")
    reviewer = session_username(request) or review_username() or ""
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    brief = _filter_brief_for_berry(brief, ui["berry"])
    for group in (brief.get("pending_triage") or {}).get("buckets") or []:
        _attach_pending_decision_actions(group.get("entries") or [], reviewer)
    return templates.TemplateResponse(
        request=request,
        name="morning_brief.html",
        context={
            "brief": brief,
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "reviewer": reviewer,
            "return_to": "/brief#pending-triage",
        },
    )


@app.get("/pending", response_class=HTMLResponse)
def pending_review_page(request: Request) -> HTMLResponse:
    """Decision workspace for pending publication drafts. Not a Feed clone."""

    ids_param = (request.query_params.get("ids") or "").strip()
    selected_ids = [part.strip() for part in ids_param.split(",") if part.strip()]
    berry = (request.query_params.get("berry") or "").strip()
    berry_id = berry if berry.startswith("berry-") else (f"berry-{berry}" if berry else "")
    source = (request.query_params.get("source") or "").strip()
    completeness = (request.query_params.get("completeness") or "").strip()
    source_type = (request.query_params.get("source_type") or "").strip()
    language = (request.query_params.get("language") or "").strip()
    attribution = (request.query_params.get("attribution") or "").strip()
    entities = entity_index()
    source_rows = load_sources()
    source_index = {str(row.get("id") or ""): row for row in source_rows if row.get("id")}
    pending_snapshot = get_pending_review_query_service(INBOX_DIR).list_pending(
        entities=entities,
        sources=source_index,
        ids=set(selected_ids),
        berry_id=berry_id,
        source=source,
        completeness=completeness,
        source_type=source_type,
        language=language,
        attribution=attribution,
    )
    brief = _assemble_morning_brief(
        mark_seen=False,
        include_coverage=False,
        mode="pending",
        include_signal_candidates=False,
        drafts=pending_snapshot.records,
    )
    brief["pending_query"] = {
        "inventory_count": pending_snapshot.inventory_count,
        "selected_count": len(pending_snapshot.records),
        "parsed_records": pending_snapshot.parsed_records,
        "reused_records": pending_snapshot.reused_records,
        "body_records_omitted": pending_snapshot.body_records_omitted,
    }
    reviewer = session_username(request) or review_username() or ""
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    brief = _filter_brief_for_berry(brief, ui["berry"])
    freshness_telemetry = pending_freshness_telemetry(
        published=published_evidence(),
        pending_triage=brief.get("pending_triage") or {},
        inbox_dir=INBOX_DIR,
    )
    for group in (brief.get("pending_triage") or {}).get("buckets") or []:
        _attach_pending_decision_actions(group.get("entries") or [], reviewer)
        for item in group.get("entries") or []:
            item["pending"] = True
    return templates.TemplateResponse(
        request=request,
        name="pending_review.html",
        context={
            "brief": brief,
            "freshness_telemetry": freshness_telemetry,
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "reviewer": reviewer,
            "return_to": "/pending",
            "ui_context": ui,
            "pending_filters": {
                "berry": berry,
                "source": source,
                "completeness": completeness,
                "source_type": source_type,
                "language": language,
                "attribution": attribution,
            },
        },
    )


@app.get("/review-ops", response_class=HTMLResponse)
def review_operations_page(request: Request) -> HTMLResponse:
    """Private operations cockpit for the three human review workflows."""

    berry = (request.query_params.get("berry") or "").strip()
    berry_id = berry if berry.startswith("berry-") else (f"berry-{berry}" if berry else "")
    source = (request.query_params.get("source") or "").strip()
    age = (request.query_params.get("age") or "").strip()
    entities = entity_index()
    source_index = {str(row.get("id") or ""): row for row in load_sources() if row.get("id")}
    ops = build_review_operations(
        inbox_dir=INBOX_DIR,
        pending_service=get_pending_review_query_service(INBOX_DIR),
        entities=entities,
        sources=source_index,
        published=published_evidence(),
        atomic_drafts=list_drafts_metadata(),
        extraction_gate={"enabled": False, "runnable": False},
        berry_id=berry_id,
        source=source,
        age=age,
        berry_labels=BERRIES,
    )
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    active = load_session(INBOX_DIR)
    return templates.TemplateResponse(
        request=request,
        name="review_operations.html",
        context={
            "ops": ops,
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "ui_context": ui,
            "active_session": present_session(active) if active else None,
            "recent_sessions": list_recent_sessions(INBOX_DIR),
        },
    )


@app.get("/coverage-assurance", response_class=HTMLResponse)
def coverage_assurance_page(request: Request) -> HTMLResponse:
    """Private Coverage Assurance surface. GET is read-only by
    construction -- it never onboards a Source, publishes Evidence, or
    writes the Source Universe registry. Distinguishes known publishers
    from actively collected Sources, technical health from intelligence
    yield, and independent benchmark misses from trusted Evidence; there
    is no completeness score."""
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Coverage Assurance is authoring-only")
    varieties, candidates, _corpus_report = variety_candidate_universe()
    report = build_coverage_report(
        data_dir=DATA_DIR,
        sources=load_sources(),
        published_evidence=published_evidence(),
        publications=list_drafts_metadata(),
        variety_candidates=candidates,
        varieties=varieties,
        discovered_items=list_discovered_items(INBOX_DIR),
        blocked_domains=load_blocked_domains(),
        inbox_dir=INBOX_DIR,
    )
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    response = templates.TemplateResponse(
        request=request,
        name="coverage_assurance.html",
        context={
            "report": report,
            "company_report_reviews": [row for row in list_combined_finished_reports(_report_library_roots()) if row.get("coverage_href")],
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "ui_context": ui,
            "berries": BERRIES,
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.get("/industry-pulse", response_class=HTMLResponse)
def industry_pulse_page(request: Request, ran: str = "", reason: str = "") -> HTMLResponse:
    """Authoring-only catch-net. GET never fetches the public web, never
    publishes Evidence, and never onboards a Source."""
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Industry Pulse is authoring-only")
    sources = load_sources()
    evidence = published_evidence()
    publications = [
        row
        for row in list_drafts_metadata()
        if row.get("evidence_role") == "publication_artifact"
    ]
    discovered = list_discovered_items(INBOX_DIR)
    freshness = audit_freshness(
        sources=sources,
        published_evidence=evidence,
        publications=publications,
        discovered_items=discovered,
    )
    snapshot = load_snapshot(INBOX_DIR)
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    response = templates.TemplateResponse(
        request=request,
        name="industry_pulse.html",
        context={
            "freshness": freshness,
            "snapshot": snapshot,
            "live_query_count": query_count(),
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "ui_context": ui,
            "berries": BERRIES,
            "perplexity_pulse_enabled": PERPLEXITY_PULSE_ENABLED,
            "perplexity_credential_present": has_perplexity(),
            "recent_newsroom_runs": load_recent_newsroom_runs(INBOX_DIR, limit=5),
            "newsroom_lock": newsroom_lock_status(INBOX_DIR),
            "run_outcome": ran,
            "run_refusal_reason": reason,
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.post("/industry-pulse/run")
def industry_pulse_run() -> RedirectResponse:
    """Explicit newsroom-intake cycle: discovery+qualification, then the
    pulse-to-Publication bridge. Writes only inbox metadata and, for
    genuinely novel qualifying results, ordinary Publication drafts under
    inbox/evidence/ -- never trusted Evidence, never a Source, never a
    review bypass. Lock-protected against overlapping the scheduled
    industry_pulse_intake pipeline; refuses instead of running twice."""
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Industry Pulse is authoring-only")
    varieties, _candidates, _report = variety_candidate_universe()
    # has_perplexity() gate here (not just run_pulse()'s own per-query
    # isolation) avoids 20 noisy per-query auth failures when the flag is on
    # but no key is configured -- PerplexitySearchProvider exposes
    # `available()` as a module-level function, not an instance method, so
    # run_pulse()'s generic `catch_net_provider.available()` pre-check does
    # not apply to it.
    catch_net = PerplexitySearchProvider() if (PERPLEXITY_PULSE_ENABLED and has_perplexity()) else None
    publications = [row for row in list_drafts_metadata() if row.get("evidence_role") == "publication_artifact"]
    result = run_newsroom_cycle(
        provider=GoogleNewsRssProvider(),
        catch_net_provider=catch_net,
        sources=load_sources(),
        published_evidence=published_evidence(),
        drafts=list_pending_drafts(),
        varieties=varieties,
        entities=all_entities(),
        publications=publications,
        discovered_items=list_discovered_items(INBOX_DIR),
        inbox_dir=INBOX_DIR,
        data_dir=DATA_DIR,
    )
    ran = "refused" if result["refused"] else "ok"
    reason = result.get("refusal_reason") or ""
    return RedirectResponse(url=f"/industry-pulse?ran={ran}&reason={quote(reason)}", status_code=303)


def _pulse_providers() -> list[Any]:
    from app.services.industry_pulse.live_stack import pulse_discovery_providers

    return pulse_discovery_providers(perplexity_enabled=PERPLEXITY_PULSE_ENABLED)


RESEARCH_EXAMPLE_PROMPTS = (
    "What changed around Hortifrut in the last 90 days?",
    "What changed with Planasa this month?",
    "What scenarios should we watch next in Peru blueberries?",
    "What is happening in European blueberry genetics?",
)


def _research_scope_display(scope: ResearchScope, entities: dict[str, dict[str, Any]]) -> dict[str, Any]:
    from app.services.topic_retrieval import plan_query, _query_identifiers
    from app.services.variety_season import is_blackberry_floricane, season_query_crop
    from app.services import news_tags
    tag_labels = [tag['name'] for tag in news_tags.catalog(INBOX_DIR) if tag['id'] in scope.tag_ids]
    plan = plan_query(scope.question)
    return {
        "has_verified_code": bool(_query_identifiers(plan,entities)),
        "blackberry_season": is_blackberry_floricane(plan, scope.berry_id),
        "season_crop": season_query_crop(plan, scope.berry_id),
        "intelligence_type": humanize_label(scope.intelligence_type),
        "berry": BERRIES.get(scope.berry_id or "", ""),
        "companies": [entities[c].get("name") or c for c in scope.company_ids if c in entities],
        "geographies": [entities[g].get("name") or g for g in scope.geography_ids if g in entities],
        "topics": [humanize_label(topic) for topic in scope.topics] + tag_labels + ([scope.tag_mode.title() + ' selected tags'] if tag_labels else []),
    }


def _radar_developments_for_scope(scope: ResearchScope) -> list[dict[str, Any]]:
    """Ask Berry OS -> Radar seam. Read-only cached-edition filter -- never
    triggers a live Radar fetch from inside a research answer. Only
    relevant developments (already bounded by developments_for()'s own
    company/berry/geography filters, plus a hard cap here), never every
    cached item."""
    if scope.window_days <= 7:
        timeframe = "7d"
    elif scope.window_days <= 30:
        timeframe = "30d"
    else:
        timeframe = "90d"
    rows = developments_for(
        company_ids=scope.company_ids,
        berry_ids=[scope.berry_id] if scope.berry_id else None,
        geography_ids=scope.geography_ids,
        timeframe=timeframe,
        inbox_dir=INBOX_DIR,
    )
    return [
        {
            "id": row.get("id"),
            "title": row.get("title") or row.get("id"),
            "event_type": row.get("event_type") or "",
            "event_date": row.get("event_date") or "",
            "first_seen": row.get("first_seen") or "",
            "latest_update": row.get("latest_update") or "",
            "date": row.get("event_date") or row.get("latest_update") or row.get("first_seen") or "",
            "href": f"/radar/{row.get('id')}",
            "trust_state": row.get("trust_state") or "LIVE / UNREVIEWED DEVELOPMENT",
            "trust_class": "LIVE / UNREVIEWED DEVELOPMENT",
            "company_ids": list(row.get("company_ids") or []),
            "company_names": list(row.get("company_names") or [])[:4],
            "geography_ids": list(row.get("geography_ids") or []),
            "geography_labels": list(row.get("geography_labels") or []),
            "berry_ids": list(row.get("berry_ids") or []),
            "variety_ids": list(row.get("variety_ids") or []),
            "variety_names": list(row.get("variety_names") or []),
            "source_count": int(row.get("independent_source_count") or row.get("source_count") or 1),
        }
        for row in rows[:6]
    ]


def _research_competitive_moves(scope: ResearchScope, board=None) -> list[dict[str, Any]]:
    """Official Competitive Move Detector read seam. Never reads inbox JSON directly."""
    if scope.window_days <= 7:
        timeframe = "7d"
    elif scope.window_days <= 30:
        timeframe = "30d"
    else:
        timeframe = "90d"
    board = board or compose_moves_board(inbox_dir=INBOX_DIR)
    rows = competitive_moves_for(
        companies=scope.company_ids or None,
        geography=scope.geography_ids or None,
        berries=[scope.berry_id] if scope.berry_id else None,
        timeframe=timeframe,
        inbox_dir=INBOX_DIR,
        moves=board.moves,
    )
    adapted: list[dict[str, Any]] = []
    for row in rows[:12]:
        sources = list(row.get("supporting_sources") or [])
        first = sources[0] if sources else {}
        company_id = row.get("company_id")
        source_dates = [
            str(source.get("published_date") or "")[:10]
            for source in sources
            if str(source.get("published_date") or "")[:10]
        ]
        event_date = min(source_dates) if source_dates else ""
        adapted.append({
            "id": row.get("id"),
            "title": row.get("title") or row.get("what_happened"),
            "what_happened": row.get("what_happened"),
            "event_type": row.get("move_type") or "OTHER",
            "move_type": row.get("move_type"),
            "event_date": event_date,
            "first_seen": row.get("first_seen") or "",
            "latest_update": row.get("latest_update") or "",
            "date": event_date or row.get("latest_update") or row.get("first_seen") or "",
            "href": f"/moves/{company_id}" if company_id else "/moves",
            "url": first.get("url") or "",
            "source_name": first.get("publisher") or "Competitive Move Detector",
            "trust_class": "LIVE / UNREVIEWED MOVE",
            "company_ids": [company_id] if company_id else [],
            "company_id": company_id,
            "variety_ids": list(row.get("variety_ids") or []),
            "variety_names": list(row.get("variety_names") or []),
            "geography_ids": list(row.get("geography_ids") or []),
            "geography_labels": list(row.get("geography_labels") or []),
            "berry_ids": list(row.get("berry_ids") or []),
            "berry_labels": list(row.get("berry_labels") or []),
            "sources": sources,
            "source_count": max(1, len(sources)),
            "why_move": list(row.get("why_move") or []),
            "layer": "COMPETITIVE MOVE",
        })
    return adapted


def _research_move_patterns(scope: ResearchScope, move_rows: list[dict[str, Any]], board=None) -> list[dict[str, Any]]:
    board = board or compose_moves_board(inbox_dir=INBOX_DIR)
    selected = {str(row.get("company_id") or "") for row in move_rows} | set(scope.company_ids)
    return [
        row.as_dict()
        for row in board.patterns
        if row.company_id in selected
    ]


def _research_brief_notes(scope: ResearchScope, decision_support: dict[str, Any] | None) -> str:
    lines = [scope.question]
    if decision_support:
        differences = decision_support.get("brief_key_differences") or []
        watch = decision_support.get("brief_watch_next") or []
        source_ids = decision_support.get("selected_source_ids") or []
        companies = [row.get("name") for row in decision_support.get("companies") or [] if row.get("name")]
        if companies:
            lines.extend(["", "Compared companies: " + ", ".join(companies)])
        if differences:
            lines.extend(["", "Key differences:", *[f"- {row}" for row in differences[:5]]])
        if watch:
            lines.extend(["", "Watch next:", *[f"- {row}" for row in watch[:5]]])
        if source_ids:
            lines.extend(["", "Selected Research Desk source IDs: " + ", ".join(source_ids[:12])])
    return "\n".join(lines)


def _present_research_company_compare(company_ids: list[str]) -> dict[str, Any] | None:
    if not company_ids:
        return None
    entities = entity_index()
    evidence = published_evidence()
    facts = all_facts()
    relationships = all_relationships()
    signals = all_signals()
    assessments = all_assessments()
    return present_company_compare(
        company_ids,
        entities=entities,
        relationships=relationships,
        published_evidence=evidence,
        facts=facts,
        evidence_by_id={row["id"]: row for row in evidence if row.get("id")},
        signals=signals,
        assessments=assessments,
        berry_labels=BERRIES,
        redirects=load_identity_redirects(DATA_DIR),
    )


def _research_packet(scope: ResearchScope) -> tuple[dict[str, Any], dict[str, Any] | None, dict[str, Any] | None]:
    entities = entity_index()
    evidence = unified_information()
    if scope.tag_ids:
        from app.services import news_tags
        catalog = news_tags.catalog(INBOX_DIR)
        if set(scope.tag_ids) - {tag['id'] for tag in catalog}:
            raise HTTPException(422, 'A selected tag is unavailable')
        assignments = news_tags.snapshot(INBOX_DIR)
        wanted = set(scope.tag_ids)
        def matches_tags(row):
            assigned = set(news_tags.effective(row, catalog, *assignments))
            return wanted <= assigned if scope.tag_mode == 'all' else bool(wanted & assigned)
        evidence = [row for row in evidence if matches_tags(row)]
    facts = all_facts()
    relationships = all_relationships()
    signals = all_signals()
    assessments = all_assessments()
    if scope.tag_ids:
        source_ids = {row['id'] for row in evidence}
        signals = [row for row in signals if source_ids.intersection(row.get('evidence_ids') or [])]
        assessments = [row for row in assessments if source_ids.intersection(row.get('evidence_ids') or [])]
    market_repo = get_repositories(DATA_DIR, SCHEMAS_DIR).market_observations
    moves_board = compose_moves_board(inbox_dir=INBOX_DIR) if AUTHORING_MODE and not scope.tag_ids else None
    packet = assemble_research_packet(
        scope,
        load_record=_load_intelligence_record,
        entities=entities,
        relationships=relationships,
        published_evidence=evidence,
        facts=facts,
        signals=signals,
        assessments=assessments,
        market_context_provider=(lambda s: market_context_for_research_scope(market_repo, s)) if not scope.tag_ids else None,
        developments_provider=_radar_developments_for_scope if AUTHORING_MODE and not scope.tag_ids else None,
        competitive_moves_provider=(lambda s: _research_competitive_moves(s, moves_board)) if AUTHORING_MODE and not scope.tag_ids else None,
    )
    packet["move_patterns"] = _research_move_patterns(scope, packet.get("competitive_moves") or [], moves_board) if AUTHORING_MODE and not scope.tag_ids else []
    comparison_ids = comparison_candidate_ids(
        scope, packet=packet, entities=entities, relationships=relationships
    ) if (scope.comparison or scope.company_ids) else []
    comparison = _present_research_company_compare(comparison_ids)
    packet["comparison_company_ids"] = [row.get("id") for row in (comparison or {}).get("companies") or []]
    # The existing comparison engine splits a relative window ending today.
    # Do not substitute its compatibility day count for an absolute/all-time scope.
    if scope.all_time or scope.publication_start or scope.publication_end:
        packet["change_scenario"] = None
    else:
        packet["change_scenario"] = build_change_scenario(scope, packet)
    decision_support = build_research_decision_support(scope, packet=packet, company_compare=comparison)
    return packet, comparison, decision_support


@app.get("/research", response_class=HTMLResponse)
def research_desk_page(request: Request) -> HTMLResponse:
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    # "Ask Berry OS about this" handoff from /today and /radar (Overnight
    # Flagship Integration V1, sections 4-5): a natural-language question
    # only -- reuses the existing free-text /research entry point rather
    # than adding a second, structured conversational-state path. No
    # article body is ever passed, only the caller-constructed question.
    prefill_question = str(request.query_params.get("q") or "").strip()
    response = templates.TemplateResponse(
        request=request,
        name="research_desk.html",
        context={
            "scope": None,
            "example_prompts": RESEARCH_EXAMPLE_PROMPTS,
            "prefill_question": prefill_question,
              "prefill_tags": str(request.query_params.get('tag') or ''),
              "prefill_tag_mode": 'any' if request.query_params.get('tag_mode') == 'any' else 'all',
            "authoring_mode": AUTHORING_MODE,
            "ui_context": ui,
            "static_build": False,
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.post("/research", response_class=HTMLResponse)
def research_desk_submit(
    request: Request,
    question: str = Form(""),
    previous_scope: str = Form(""),
    tag: str = Form(''),
    tag_mode: str = Form('all'),
) -> HTMLResponse:
    started = time.monotonic()
    prior = None
    if previous_scope:
        try:
            prior = ResearchScope.from_dict(json.loads(previous_scope))
        except (TypeError, ValueError, json.JSONDecodeError):
            prior = None
    entities_list = living_catalog()
    try:
        scope = interpret_research_scope(
            question,
            berries=BERRIES,
            entities=entities_list,
            questions=load_strategic_questions(),
            relationships=all_relationships(),
            previous=prior,
        )
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    if isinstance(tag, str) and tag:
        from dataclasses import replace
        scope = replace(scope, tag_ids=tuple(dict.fromkeys(filter(None, tag.split(',')))), tag_mode='any' if tag_mode == 'any' else 'all')
    packet, comparison, decision_support = _research_packet(scope)
    answer = compose_research_answer(packet)
    first_content_ms = round((time.monotonic() - started) * 1000)
    scope_json = json.dumps(scope.as_dict(), separators=(",", ":"))
    entities = entity_index()
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    response = templates.TemplateResponse(
        request=request,
        name="research_desk.html",
        context={
            "scope": scope,
            "scope_json": scope_json,
            "scope_display": _research_scope_display(scope, entities),
            "packet": packet,
            "answer": answer,
            "comparison": comparison,
            "decision_support": decision_support,
            "brief_focus_notes": _research_brief_notes(scope, decision_support),
            "phase": "trusted",
            "first_content_ms": first_content_ms,
            "complete_ms": first_content_ms,
            "example_prompts": RESEARCH_EXAMPLE_PROMPTS,
            "authoring_mode": AUTHORING_MODE,
            "ui_context": ui,
            "static_build": False,
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.post("/api/research/live", response_class=HTMLResponse)
async def research_desk_live(request: Request) -> HTMLResponse:
    from app.personal_digest_routes import require_edit
    require_edit(request)
    started = time.monotonic()
    payload = await request.json()
    raw_scope = payload.get("scope") if isinstance(payload, dict) else None
    if not isinstance(raw_scope, dict):
        raise HTTPException(status_code=422, detail="A structured research scope is required")
    try:
        scope = ResearchScope.from_dict(raw_scope)
        from app.services.topic_retrieval import plan_query
        submitted_plan = plan_query(scope.question)
        if submitted_plan.start or submitted_plan.end:
            scope = replace(scope, publication_start=submitted_plan.start, publication_end=submitted_plan.end, all_time=False)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    if scope.tag_ids:
        raise HTTPException(422, 'Tag-scoped research uses stored source assignments. Start a new question to check live sources.')
    if not scope.question.strip():
        raise HTTPException(status_code=422, detail="Enter a research question before checking live sources")
    entities = entity_index()
    # Browser-carried state is selection state only. Unknown/wrong-type IDs
    # are discarded before any packet or provider query is constructed.
    scope = ResearchScope(
        question=scope.question,
        berry_id=scope.berry_id if scope.berry_id in BERRIES else None,
        geography_ids=tuple(g for g in scope.geography_ids if (entities.get(g) or {}).get("entity_type") == "geography"),
        company_ids=tuple(c for c in scope.company_ids if (entities.get(c) or {}).get("entity_type") == "company"),
        variety_ids=tuple(v for v in scope.variety_ids if (entities.get(v) or {}).get("entity_type") == "variety"),
        window_days=scope.window_days,
        topics=scope.topics,
        intelligence_type=scope.intelligence_type,
        comparison=scope.comparison,
        unresolved=scope.unresolved,
        ambiguous=scope.ambiguous,
        interpretation_source=scope.interpretation_source,
        all_time=scope.all_time,
        publication_start=scope.publication_start,
        publication_end=scope.publication_end,
    )
    if 'application/x-ndjson' in request.headers.get('accept', ''):
        from fastapi.responses import StreamingResponse
        from app.services.research_progress import events
        return StreamingResponse(events(lambda progress: _finish_research_live(request, payload, scope, entities, started, progress)),
                                 media_type='application/x-ndjson', headers={'Cache-Control':'no-store', 'X-Accel-Buffering':'no'})
    return await _finish_research_live(request, payload, scope, entities, started)


async def _finish_research_live(request, payload, scope, entities, started, progress=None):
    packet, comparison, _initial_decision_support = _research_packet(scope)
    from app.services.industry_pulse.live_stack import week_background_hits
    from app.services.topic_retrieval import plan_query, _query_identifiers
    topic_plan = plan_query(scope.question)
    from app.services.variety_season import season_candidate_sources
    use_topic_capture = bool(topic_plan.cane_type or _query_identifiers(topic_plan, entities) or season_candidate_sources(DATA_DIR, topic_plan))

    live = await asyncio.to_thread(
        run_live_research,
        scope,
        providers=[] if use_topic_capture else _pulse_providers(),
        entities=entities,
        sources=load_sources(),
        background_hits=week_background_hits(inbox_dir=INBOX_DIR),
        **({'progress':progress} if progress else {}),
    )
    topic_status = None
    if use_topic_capture:
        from app.services.topic_discovery import discover_topic
        if scope.publication_start or scope.publication_end:
            topic_plan = replace(topic_plan,start=scope.publication_start,end=scope.publication_end)
        elif not scope.all_time and not topic_plan.start:
            topic_plan = replace(topic_plan, start=(date.today() - timedelta(days=scope.window_days)).isoformat(), end=date.today().isoformat())
        geo_groups = [[str(name) for eid in ids if eid in entities for name in [entities[eid].get("name"), *(entities[eid].get("aliases") or [])] if name] for ids in (scope.geography_ids, scope.company_ids, scope.variety_ids) if ids]
        public_labels = [str(entities[e].get("name") or "") for e in (*scope.company_ids, *scope.variety_ids, *scope.geography_ids) if e in entities]
        discovered = await asyncio.to_thread(discover_topic, topic_plan, inbox_dir=INBOX_DIR, entities=entities, data_dir=DATA_DIR, constraints={"public_labels": public_labels, "required_label_groups": geo_groups}, **({"progress":progress} if progress else {}))
        topic_status = discovered.get("status")
        live = {
            **live,
            "query": topic_plan.interpreted_query,
            "items": [{**r, "url": r["source_url"], "date": r.get("published_date") or "", "snippet": r.get("passage") or r.get("snippet") or "", "related_emerging": False} for r in discovered.get("items") or []],
            "telemetry": {"perplexity_search": {"queries": discovered.get("queries_this_request", 0) or (1 if discovered.get("cache_hit") else 0), "hits": len(discovered.get("items") or []), "errors": len(discovered.get("failures") or [])}},
            "failures": [{"provider": "perplexity_search", "error": reason} for reason in discovered.get("failures") or []],
        }
    from app.services.research_event_groups import event_groups
    live['event_groups'] = event_groups(live.get('items') or [], entities)
    queried = [row for row in (live.get("telemetry") or {}).values() if row.get("queries", 0) > 0]
    errors = sum(row.get("errors", 0) for row in queried)
    successes = sum(row.get("queries", 0) - row.get("errors", 0) for row in queried)
    live_status = topic_status or ("partial" if errors and successes else "failed" if errors else "complete" if successes else "unavailable")
    if scope.comparison and not scope.company_ids:
        comparison_ids = comparison_candidate_ids(
            scope,
            packet=packet,
            entities=entities,
            relationships=all_relationships(),
            live=live,
        )
        comparison = _present_research_company_compare(comparison_ids)
        packet["comparison_company_ids"] = [row.get("id") for row in (comparison or {}).get("companies") or []]
    answer = compose_research_answer(packet, live=live, completer=maybe_untrusted_completer())
    decision_support = build_research_decision_support(scope, packet=packet, company_compare=comparison, live=live)
    try:
        first_content_ms = int(payload.get("first_content_ms") or 0)
    except (TypeError, ValueError):
        first_content_ms = 0
    # This is browser-supplied UX telemetry, never a performance/trust input.
    first_content_ms = max(0, min(first_content_ms, 60_000))
    complete_ms = first_content_ms + round((time.monotonic() - started) * 1000)
    return templates.TemplateResponse(
        request=request,
        name="_research_result.html",
        context={
            "scope": scope,
            "packet": packet,
            "answer": answer,
            "comparison": comparison,
            "decision_support": decision_support,
            "brief_focus_notes": _research_brief_notes(scope, decision_support),
            "phase": "complete",
            "live_status": live_status,
            "authoring_mode": AUTHORING_MODE,
            "first_content_ms": first_content_ms,
            "complete_ms": complete_ms,
            "static_build": False,
        },
    )


@app.get("/pulse/company/{company_id}", response_class=HTMLResponse)
def pulse_company_page(request: Request, company_id: str, window: str = PULSE_DEFAULT_WINDOW, promoted: str = "") -> HTMLResponse:
    """LIVE RESEARCH PLANE -- structurally separate from the durable trust
    model. Never writes Evidence, never mutates Company truth, never
    creates a Signal/Assessment, never silently onboards a Source. Unlike
    Industry Pulse's 32-query matrix, this is one bounded, company-scoped
    query per provider, so GET runs it directly: the product requirement
    is that a user opening a Company sees current results immediately,
    not after a separate manual "run" step."""
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Competitor Pulse is authoring-only")
    if window not in PULSE_LIVE_WINDOWS:
        window = PULSE_DEFAULT_WINDOW
    entities = entity_index()
    company = entities.get(company_id)
    if not company or company.get("entity_type") != "company":
        raise HTTPException(status_code=404, detail="company not found")
    relationships = relationships_for_entity(company_id, all_relationships())
    providers = _pulse_providers()
    result = run_company_pulse(
        company,
        relationships=relationships,
        entities_by_id=entities,
        window=window,
        providers=providers,
    )
    brief = pulse_generate_current_brief(result.items, completer=maybe_untrusted_completer())
    indexed_items = {f"live-{i}": item for i, item in enumerate(result.items[:25])}
    brief_rows = [
        {"text": statement.text, "sources": [indexed_items[sid] for sid in statement.source_ids if sid in indexed_items]}
        for statement in brief
    ]
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    response = templates.TemplateResponse(
        request=request,
        name="pulse_company.html",
        context={
            "company": company,
            "pulse": result,
            "brief_rows": brief_rows,
            "window": window,
            "windows": PULSE_LIVE_WINDOWS,
            "perplexity_available": any(getattr(p, "name", "") == "perplexity" for p in providers),
            "promoted": promoted,
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "ui_context": ui,
            "berries": BERRIES,
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.post("/pulse/company/{company_id}/promote")
def pulse_company_promote(company_id: str, url: str = Form(...), window: str = Form(PULSE_DEFAULT_WINDOW)) -> RedirectResponse:
    """Optional bridge from a LIVE result into the existing, unchanged
    Publication Review / Evidence Review path -- reuses
    industry_pulse.intake.intake_qualified_hits() verbatim. Re-runs the
    same live query rather than trusting anything cached client-side, so
    the promoted draft is built from a freshly re-qualified hit."""
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Competitor Pulse is authoring-only")
    if window not in PULSE_LIVE_WINDOWS:
        window = PULSE_DEFAULT_WINDOW
    entities = entity_index()
    company = entities.get(company_id)
    if not company or company.get("entity_type") != "company":
        raise HTTPException(status_code=404, detail="company not found")
    relationships = relationships_for_entity(company_id, all_relationships())
    hit = pulse_find_live_hit_by_url(
        company,
        relationships=relationships,
        entities_by_id=entities,
        window=window,
        providers=_pulse_providers(),
        url=url,
    )
    status = "not_found"
    if hit is not None:
        summary = intake_qualified_hits(
            [hit],
            sources=load_sources(),
            published_evidence=published_evidence(),
            drafts=list_pending_drafts(),
            entities=all_entities(),
            inbox_dir=INBOX_DIR,
        )
        status = "promoted" if summary.drafts_created else "already_represented"
    return RedirectResponse(url=f"/pulse/company/{company_id}?window={window}&promoted={status}", status_code=303)


def _week_discovery_stack() -> tuple[list[Any], Any, Any]:
    """Google (+ optional sync high-recall), Perplexity catch-net, specialist RSS."""
    from app.services.industry_pulse.live_stack import week_discovery_stack

    return week_discovery_stack(perplexity_enabled=PERPLEXITY_PULSE_ENABLED)


def _week_edition_context(request: Request, *, window: str, promoted: str = "") -> dict[str, Any]:
    if window not in WEEK_LIVE_WINDOWS:
        window = WEEK_DEFAULT_WINDOW
    entities = all_entities()
    varieties = [row for row in entities if row.get("entity_type") == "variety"]
    providers, catch_net, specialist = _week_discovery_stack()
    from app.services.industry_pulse.live_stack import week_background_hits

    edition = run_week_intelligence(
        window=window,
        providers=providers,
        catch_net_provider=catch_net,
        specialist_provider=specialist,
        entities=entities,
        varieties=varieties,
        sources=load_sources(),
        background_hits=week_background_hits(inbox_dir=INBOX_DIR),
    )
    brief = generate_week_brief(edition.what_matters or edition.items, completer=maybe_untrusted_completer())
    indexed = {f"live-{i}": item for i, item in enumerate((edition.what_matters or edition.items)[:25])}
    brief_rows = [
        {"text": statement.text, "sources": [indexed[sid] for sid in statement.source_ids if sid in indexed]}
        for statement in brief
    ]
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    return {
        "edition": edition,
        "brief_rows": brief_rows,
        "window": window,
        "promoted": promoted,
        "live": True,
        "authoring_mode": AUTHORING_MODE,
        "static_build": False,
        "ui_context": ui,
        "berries": BERRIES,
    }


@app.get("/week", response_class=HTMLResponse)
def week_page(request: Request, window: str = WEEK_DEFAULT_WINDOW) -> HTMLResponse:
    """Stakeholder weekly intelligence shell. GET does not fetch the public
    web -- the live edition loads from /week/live so the first paint is
    immediate. Trust stays visibly LIVE / UNREVIEWED."""
    view = str(request.query_params.get("view") or "feed").strip().lower()
    if view in {"", "feed"}:
        from app.services.clock import utc_today
        from app.services.feed_first import week_model
        from app.services.feed_first_live import cached_live_records

        world = _feed_first_world()
        if window not in WEEK_LIVE_WINDOWS:
            window = WEEK_DEFAULT_WINDOW
        model = week_model(
            world["state"],
            today=utc_today(),
            live_records=cached_live_records(INBOX_DIR),
            entities=world["entities"],
        )
        return templates.TemplateResponse(
            request=request,
            name="feed_first_week.html",
            context={
                **model,
                "window": window,
                "nav": world["nav"],
                "active_href": "/week",
                "counts": world["counts"],
                "authoring_mode": AUTHORING_MODE,
                "static_build": False,
            },
        )
    if window not in WEEK_LIVE_WINDOWS:
        window = WEEK_DEFAULT_WINDOW
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    response = templates.TemplateResponse(
        request=request,
        name="week.html",
        context={
            "edition": None,
            "brief_rows": [],
            "window": window,
            "promoted": "",
            "live": False,
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "ui_context": ui,
            "berries": BERRIES,
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.get("/week/live", response_class=HTMLResponse)
def week_live_page(request: Request, window: str = WEEK_DEFAULT_WINDOW, fragment: str = "", promoted: str = "") -> HTMLResponse:
    """LIVE RESEARCH PLANE. Runs the Industry Pulse query matrix against
    Google News (and Perplexity catch-net when configured). Never writes
    Evidence, Signals, or Assessments."""
    context = _week_edition_context(request, window=window, promoted=promoted)
    template = "week_fragment.html" if fragment in {"1", "true", "yes"} else "week.html"
    ui = context["ui_context"]
    response = templates.TemplateResponse(request=request, name=template, context=context)
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.post("/week/review")
def week_send_to_review(
    url: str = Form(...),
    window: str = Form(WEEK_DEFAULT_WINDOW),
    query_id: str = Form(""),
) -> RedirectResponse:
    """Optional bridge into unchanged Publication Review. Does not approve
    Evidence and does not create a Signal or Assessment."""
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Send to review is authoring-only")
    if window not in WEEK_LIVE_WINDOWS:
        window = WEEK_DEFAULT_WINDOW
    entities = all_entities()
    varieties = [row for row in entities if row.get("entity_type") == "variety"]
    providers, catch_net, specialist = _week_discovery_stack()
    hit = find_week_hit_by_url(
        url=url,
        window=window,
        providers=providers,
        catch_net_provider=catch_net,
        specialist_provider=specialist,
        entities=entities,
        varieties=varieties,
        sources=load_sources(),
        query_id=query_id or None,
    )
    status = "not_found"
    if hit is not None:
        summary = intake_qualified_hits(
            [hit],
            sources=load_sources(),
            published_evidence=published_evidence(),
            drafts=list_pending_drafts(),
            entities=entities,
            inbox_dir=INBOX_DIR,
        )
        status = "promoted" if summary.drafts_created else "already_represented"
    return RedirectResponse(url=f"/week/live?window={window}&promoted={status}", status_code=303)


def _radar_discovery_stack() -> tuple[list[Any], Any, Any]:
    from app.services.industry_pulse.live_stack import radar_discovery_stack

    return radar_discovery_stack(perplexity_enabled=PERPLEXITY_PULSE_ENABLED)


def _radar_edition_live() -> Any:
    entities = all_entities()
    providers, catch_net, specialist = _radar_discovery_stack()
    from app.services.industry_pulse.live_stack import week_background_hits

    return run_radar_intelligence(
        providers=providers,
        catch_net_provider=catch_net,
        specialist_provider=specialist,
        entities=entities,
        sources=load_sources(),
        evidence=published_evidence(),
        assessments=all_assessments(),
        background_hits=week_background_hits(inbox_dir=INBOX_DIR),
        market_repo=get_repositories(DATA_DIR, SCHEMAS_DIR).market_observations,
        inbox_dir=INBOX_DIR,
        persist=True,
    )


def _radar_page_context(request: Request, *, edition: Any, live: bool) -> dict[str, Any]:
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    return {
        "edition": edition,
        "live": live,
        "authoring_mode": AUTHORING_MODE,
        "static_build": False,
        "ui_context": ui,
        "berries": BERRIES,
    }


@app.get("/radar", response_class=HTMLResponse)
def radar_page(request: Request) -> HTMLResponse:
    """Stakeholder Emerging Developments Radar. Serves a fresh cache
    immediately. A stale or missing cache still renders honestly, then
    /radar/live refreshes the bounded Google + specialist + Exa stack.
    Never writes Evidence."""
    cached = edition_from_cache(inbox_dir=INBOX_DIR)
    fresh = cache_is_fresh(inbox_dir=INBOX_DIR)
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    response = templates.TemplateResponse(
        request=request,
        name="radar.html",
        context=_radar_page_context(request, edition=cached, live=bool(cached and fresh)),
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.get("/radar/live", response_class=HTMLResponse)
def radar_live_page(request: Request, fragment: str = "") -> HTMLResponse:
    """LIVE RESEARCH PLANE. Bounded Radar queries only — not Pulse 32."""
    edition = _radar_edition_live()
    template = "radar_fragment.html" if fragment in {"1", "true", "yes"} else "radar.html"
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    response = templates.TemplateResponse(
        request=request,
        name=template,
        context=_radar_page_context(request, edition=edition, live=True),
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.get("/radar/{development_id}", response_class=HTMLResponse)
def radar_detail_page(request: Request, development_id: str) -> HTMLResponse:
    cached = edition_from_cache(inbox_dir=INBOX_DIR)
    development = None
    if cached:
        development = next((row for row in cached.developments if row.id == development_id), None)
    if development is None:
        raise HTTPException(status_code=404, detail="Development not in the current Radar cache")
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    payload = development.as_dict() if hasattr(development, "as_dict") else development
    # "Ask Berry OS about this" handoff (Overnight Flagship Integration V1,
    # section 4): title + entity names only, never development.what_happened
    # or article-body text -- the question reuses the same interpretation
    # path any other free-text question does.
    ask_parts = [str(payload.get("title") or "")]
    ask_parts.extend(str(name) for name in (payload.get("company_names") or [])[:2])
    ask_parts.extend(str(label) for label in (payload.get("geography_labels") or [])[:2])
    ask_question = "What should I know about: " + " -- ".join(p for p in ask_parts if p)
    derived_review = present_derived_review(
        development_id,
        object_type="radar_development",
        state=load_analyst_queue_state(INBOX_DIR),
        return_to=f"/radar/{development_id}",
        trusted_context=payload.get("trusted_context"),
    )
    response = templates.TemplateResponse(
        request=request,
        name="radar_detail.html",
        context={
            "development": payload,
            "ask_berry_os_href": f"/research?{urlencode({'q': ask_question})}",
            "derived_review": derived_review,
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "ui_context": ui,
            "berries": BERRIES,
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.get("/moves", response_class=HTMLResponse)
def moves_page(request: Request) -> HTMLResponse:
    """Who is moving — Competitive Moves derived from the Radar cache.

    Does not fetch providers. Refresh Radar first if the cache is empty.
    """
    board = compose_moves_board(inbox_dir=INBOX_DIR)
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    response = templates.TemplateResponse(
        request=request,
        name="moves.html",
        context={
            "board": board.as_dict(),
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "ui_context": ui,
            "berries": BERRIES,
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.get("/whitespace", response_class=HTMLResponse)
def whitespace_page(
    request: Request,
    berry: str | None = None,
    companies: str | None = None,
    geographies: str | None = None,
    window: int = 30,
) -> HTMLResponse:
    """Observed competitive concentration vs coverage — not opportunity."""
    demo = default_demo_scope()
    berry_id = demo["berry_id"] if berry is None else berry
    if berry_id not in BERRIES:
        raise HTTPException(422, "Choose a berry from the available options")
    if window not in {7, 30}:
        raise HTTPException(422, "Choose a 7-day or 30-day coverage window")
    window_days = window
    scope_entities = entity_index()
    scope_companies = sorted((row for row in scope_entities.values() if row.get("entity_type") == "company"), key=lambda row: row["name"].casefold())
    scope_geographies = sorted((row for row in scope_entities.values() if row.get("entity_type") == "geography"), key=lambda row: row["name"].casefold())

    def selected_scope(field: str, fallback: list[str], choices: list[dict]) -> list[str]:
        if field not in request.query_params:
            return fallback
        selected = list(dict.fromkeys(key.strip() for value in request.query_params.getlist(field) for key in value.split(",") if key.strip()))
        if not selected or any(key not in {row["id"] for row in choices} for key in selected):
            raise HTTPException(422, f"Choose at least one known {'company' if field == 'companies' else 'geography'}")
        return selected

    company_ids = selected_scope("companies", demo["company_ids"], scope_companies)
    geography_ids = selected_scope("geographies", demo["geography_ids"], scope_geographies)
    landscape = _cached_whitespace_landscape(
        berry_id=berry_id,
        company_ids=company_ids,
        geography_ids=geography_ids,
        window_days=window_days,
    )
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    response = templates.TemplateResponse(
        request=request,
        name="whitespace.html",
        context={
            "landscape": landscape,
            "scope_companies": scope_companies,
            "scope_geographies": scope_geographies,
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "ui_context": ui,
            "berries": BERRIES,
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.get("/moves/{company_id}", response_class=HTMLResponse)
def moves_company_page(request: Request, company_id: str) -> HTMLResponse:
    from app.services.company_identity import alias_groups
    entities = entity_index()
    redirects = identity_redirects()
    survivor_id = canonical_entity_id(company_id, entities=entities, redirects=redirects)
    if survivor_id and survivor_id != company_id:
        query = "?" + request.url.query if request.url.query else ""
        return RedirectResponse(f"/moves/{survivor_id}{query}", status_code=303)
    company_ids = set(alias_groups(entities, redirects).get(company_id, (company_id,)))
    board = compose_moves_board(inbox_dir=INBOX_DIR)
    moves = [row.as_dict() for row in board.moves if row.company_id in company_ids]
    patterns = [row.as_dict() for row in board.patterns if row.company_id in company_ids]
    pattern = next(iter(patterns), None)
    entity = entities.get(company_id) or {}
    company_name = entity.get("name") or (moves[0]["company_name"] if moves else company_id)
    timeline = [row for item in moves for row in (item.get("timeline") or [])]
    timeline.sort(key=lambda row: row.get("date") or "", reverse=True)
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    response = templates.TemplateResponse(
        request=request,
        name="moves_company.html",
        context={
            "company_id": company_id,
            "company_name": company_name,
            "moves": moves,
            "pattern": pattern,
            "patterns": patterns,
            "timeline": timeline[:20],
            "trust_label": board.trust_label,
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "ui_context": ui,
            "berries": BERRIES,
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.get("/watchtower", response_class=HTMLResponse)
def watchtower_page(request: Request) -> HTMLResponse:
    """Proactive alerts for watched Companies/Varieties/Geographies/
    Berries/Strategic Questions/Move types -- never fetches a provider
    itself (refresh /radar/live first if the underlying cache is stale)."""
    from app.services.watchtower.present import present_watchtower

    page = present_watchtower(_watchtower_cached())
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    response = templates.TemplateResponse(
        request=request,
        name="watchtower.html",
        context={
            "page": page,
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "ui_context": ui,
            "berries": BERRIES,
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.post("/watchtower/{alert_id}/action")
def watchtower_alert_action(request: Request, alert_id: str, action: str = Form(...), return_to: str = Form("/watchtower")) -> RedirectResponse:
    """Explicit, user-initiated only -- never fired by rendering the page.
    Alert state is a notification-review flag, never a trust mutation: it
    never touches Evidence/Signal/Assessment/Development/Move (mission
    section 11)."""
    from app.personal_digest_routes import require_edit
    require_edit(request)
    try:
        apply_alert_action(INBOX_DIR, alert_id, action)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    safe_target = safe_next_path(return_to)
    if safe_target != return_to:
        safe_target = "/watchtower"
    _WATCHTOWER_CACHE["value"] = None
    return RedirectResponse(url=safe_target, status_code=303)


def _war_room_scope_from_params(request: Request) -> WarRoomScope:
    berry = (request.query_params.get("berry") or "").strip()
    berry_id = berry if not berry or berry.startswith("berry-") else f"berry-{berry}"
    def selected_ids(key: str) -> tuple[str, ...]:
        return tuple(dict.fromkeys(v.strip() for raw in request.query_params.getlist(key) for v in raw.split(",") if v.strip()))
    geography_ids = selected_ids("geography_ids")
    company_ids = selected_ids("company_ids")
    try:
        window_days = int(request.query_params.get("days") or 30)
    except ValueError:
        window_days = 30
    window_days = max(1, min(window_days, 90))
    return WarRoomScope(berry_id=berry_id or None, geography_ids=geography_ids, company_ids=company_ids, window_days=window_days)


def _compose_war_room_for_request(scope: WarRoomScope, *, generate_questions: bool = False) -> dict[str, Any]:
    return compose_war_room(
        scope,
        inbox_dir=INBOX_DIR,
        entities=entity_index(),
        relationships=all_relationships(),
        published_evidence=published_evidence(),
        facts=all_facts(),
        signals=all_signals(),
        assessments=all_assessments(),
        strategic_questions=load_strategic_questions(),
        berry_labels=BERRIES,
        identity_redirects=identity_redirects(),
        market_repo=get_repositories(DATA_DIR, SCHEMAS_DIR).market_observations,
        completer=maybe_untrusted_completer() if generate_questions else None,
    )


@app.get("/war-room", response_class=HTMLResponse)
def war_room_page(request: Request) -> HTMLResponse:
    """Strategy War Room -- a working strategy session, not a homepage.

    Composes from the existing Radar cache / Moves board / Market
    Reality store / trusted Evidence for the requested scope. Never
    fetches a live provider itself; refresh /radar/live first (or use
    /war-room/live) if the underlying cache is stale."""
    return _meeting_prep_response(request, _war_room_scope_from_params(request))


def _meeting_prep_response(request: Request, scope: WarRoomScope, *, generate_questions: bool = False) -> HTMLResponse:
    session = _compose_war_room_for_request(scope, generate_questions=generate_questions) if not scope.is_empty else None
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    response = templates.TemplateResponse(
        request=request,
        name="war_room.html",
        context={
            "session": session,
            "scope": scope.as_dict(),
            "companies": [{"id": e["id"], "name": e.get("name") or e["id"]} for e in all_entities() if e.get("entity_type") == "company"],
            "geographies": [{"id": e["id"], "name": e.get("name") or e["id"]} for e in all_entities() if e.get("entity_type") == "geography"],
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "ui_context": ui,
            "berries": BERRIES,
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.post("/war-room/questions", response_class=HTMLResponse)
def meeting_questions_submit(request: Request) -> HTMLResponse:
    scope = _war_room_scope_from_params(request)
    if scope.is_empty:
        raise HTTPException(422, "Choose a meeting scope first")
    return _meeting_prep_response(request, scope, generate_questions=True)


@app.get("/war-room/live", response_class=HTMLResponse)
def war_room_live_page(request: Request) -> HTMLResponse:
    """Old refresh links now require an explicit POST before provider work."""
    return templates.TemplateResponse(request=request, name="meeting_refresh.html", context={"berries": BERRIES})


@app.post("/war-room/live")
def war_room_live_submit(request: Request) -> RedirectResponse:
    """Deliberate bounded feed refresh; default browsing never calls it."""
    scope = _war_room_scope_from_params(request)
    if not scope.is_empty:
        _radar_edition_live()
    return RedirectResponse(url=f"/war-room?{request.url.query}", status_code=303)


@app.post("/war-room/notes")
def war_room_add_note_route(
    request: Request,
    text: str = Form(...),
    berry: str = Form(""),
    geography_ids: str = Form(""),
    company_ids: str = Form(""),
    return_to: str = Form("/war-room"),
) -> RedirectResponse:
    """Private session takeaway -- never persisted intelligence, never a
    trust object (mission section 9)."""
    berry_id = berry if not berry or berry.startswith("berry-") else f"berry-{berry}"
    try:
        war_room_add_note(
            INBOX_DIR,
            text=text,
            berry_id=berry_id or None,
            geography_ids=tuple(v.strip() for v in geography_ids.split(",") if v.strip()),
            company_ids=tuple(v.strip() for v in company_ids.split(",") if v.strip()),
        )
    except ValueError:
        pass
    safe_target = return_to if return_to.startswith("/") and not return_to.startswith("//") else "/war-room"
    return RedirectResponse(url=safe_target, status_code=303)


@app.get("/collection-ops", response_class=HTMLResponse)
def collection_ops_page(request: Request, ran: str = "", reason: str = "") -> HTMLResponse:
    """Private operator surface exposing EXISTING collection runtime/
    status machinery (CollectionStatusService, CollectionRunner run
    history, Source health) -- read-only by construction; rendering this
    page never starts a run, retries anything, or touches the lock."""
    from app.services.collection_ops import priority_news_route_health

    repositories = get_repositories(DATA_DIR, SCHEMAS_DIR)
    report = build_status_report(repositories=repositories, data_dir=DATA_DIR, inbox_dir=INBOX_DIR)
    sources = load_sources()
    degraded_sources = failing_source_health_rows(sources, inbox_dir=INBOX_DIR)
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    response = templates.TemplateResponse(
        request=request,
        name="collection_ops.html",
        context={
            "report": report,
            "recent_runs": list_recent_runs(INBOX_DIR),
            "priority_news_routes": priority_news_route_health(INBOX_DIR),
            "degraded_sources": degraded_sources,
            "run_size_choices": RUN_SIZE_CHOICES,
            "default_run_size": DEFAULT_RUN_SIZE,
            "polling_enabled": SOURCE_POLLING_ENABLED,
            "just_ran": ran,
            "just_ran_reason": reason,
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "ui_context": ui,
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.post("/collection-ops/run")
def collection_ops_run(max_items: int = Form(DEFAULT_RUN_SIZE)) -> RedirectResponse:
    """Explicit, bounded, POST-only manual collection trigger. Refuses if
    a run is already active; never opts into extraction; shells out to
    the same scripts/run_collection.py the production scheduler already
    uses rather than re-wiring CollectionRunner inside the web process."""
    repositories = get_repositories(DATA_DIR, SCHEMAS_DIR)
    result = trigger_bounded_run(
        repositories=repositories, data_dir=DATA_DIR, inbox_dir=INBOX_DIR, max_items=max_items,
    )
    params = {"ran": result["state"]}
    if result.get("reason"):
        params["reason"] = result["reason"]
    return RedirectResponse(url=f"/collection-ops?{urlencode(params)}", status_code=303)




_PUBLICATION_REVIEW_PAGE_SIZE = 25


def _publication_review_rehearsal_context(
    request: Request,
    *,
    selected_id: str | None = None,
    content_filter: str = "all",
) -> dict[str, Any]:
    """Build the explicitly enabled, fixture-only rehearsal view.

    Production requests never enter this adapter.  It remains available for
    the earlier read-only UI's browser rehearsal and has no mutation routes.
    """
    durable = [
        record
        for record in pending_publication_drafts()
        if record.get("evidence_role") == "publication_artifact"
    ]
    drafts, source = select_source_drafts(durable_drafts=durable)
    view = build_publication_review_readonly_view(
        drafts=drafts,
        selected_id=selected_id,
        content_filter=content_filter or "all",
        source=source,
    )
    return {
        "publication_review": view,
        "authoring_mode": AUTHORING_MODE,
        "static_build": False,
        "ui_context": read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR),
    }


@app.get("/review-ops/publications", response_class=HTMLResponse)
def publication_review_readonly_page(
    request: Request, state: str = "", content_class: str = "", cursor: str = "", selected: str = "",
) -> HTMLResponse:
    """Read-only publication-review queue and detail workspace over the
    durable review-state store (`app.services.publication_review_query`).

    This route renders exactly what the durable repository already
    contains -- it never calls any decision command
    (`PublicationReviewCommandService.approve_publication`/`reject_publication`/
    etc.), never mutates the repository, and exposes no form or button
    that could. It is a pure GET view over an existing, already-tested
    read model; see `artifacts/publication-review-durable-read-model-v1/`
    for that model's own contract and privacy guarantees (no full acquired
    article/transcript body is ever included here either -- only the
    bounded excerpt the read model itself already enforces).
    """
    if rehearsal_ui_allowed():
        content_filter = (request.query_params.get("filter") or "all").strip()
        selected_id = (request.query_params.get("draft") or "").strip() or None
        return templates.TemplateResponse(
            request=request,
            name="publication_review_rehearsal.html",
            context=_publication_review_rehearsal_context(
                request,
                selected_id=selected_id,
                content_filter=content_filter,
            ),
        )

    repository = DurableReviewRepository(resolve_review_state_dir())
    page = publication_review_list_queue(
        repository, state=state or None, content_class=content_class or None,
        page_size=_PUBLICATION_REVIEW_PAGE_SIZE, cursor=cursor or None,
    )
    summary = publication_review_status_summary(repository)

    detail = None
    detail_id = selected.strip()
    if not detail_id and page.items:
        detail_id = page.items[0]["draft_id"]
    if detail_id:
        detail = publication_review_get_detail(repository, detail_id)

    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    response = templates.TemplateResponse(
        request=request,
        name="publication_review_readonly.html",
        context={
            "queue": page.as_dict(),
            "summary": summary,
            "detail": detail,
            "selected_id": detail_id or None,
            "filters": {"state": state, "content_class": content_class},
            "review_states": list(PUBLICATION_REVIEW_STATES),
            "static_build": False,
            "ui_context": ui,
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.get("/review-ops/publications/{draft_id}", response_class=HTMLResponse)
def publication_review_readonly_detail_compat(request: Request, draft_id: str) -> HTMLResponse:
    """Keep fixture rehearsal deep links while production uses the durable page."""
    if not rehearsal_ui_allowed():
        return RedirectResponse(
            url=f"/review-ops/publications?selected={quote(draft_id)}",
            status_code=303,
        )
    content_filter = (request.query_params.get("filter") or "all").strip()
    return templates.TemplateResponse(
        request=request,
        name="publication_review_rehearsal.html",
        context=_publication_review_rehearsal_context(
            request,
            selected_id=draft_id,
            content_filter=content_filter,
        ),
    )


def _reconcile_active_session() -> dict[str, Any] | None:
    session = load_session(INBOX_DIR)
    if not session:
        return None
    return reconcile_session(
        INBOX_DIR,
        session,
        drafts=list_drafts(),
        artifacts=load_recovery_artifacts(_source_fidelity_folder()),
    )


@app.post("/review-ops/session")
def start_review_session(
    queue: str = Form(...),
    size: int = Form(10),
    berry: str = Form(""),
    source: str = Form(""),
    completeness: str = Form(""),
    bucket: str = Form(""),
) -> RedirectResponse:
    berry_id = berry if berry.startswith("berry-") else (f"berry-{berry}" if berry.strip() else "")
    try:
        create_session(
            INBOX_DIR,
            queue=queue,
            size=size,
            pending_service=get_pending_review_query_service(INBOX_DIR),
            entities=entity_index(),
            sources={str(row.get("id") or ""): row for row in load_sources() if row.get("id")},
            published=published_evidence(),
            atomic_drafts=list_drafts_metadata(),
            berry_labels=BERRIES,
            berry_id=berry_id,
            source=source.strip(),
            completeness=completeness.strip(),
            bucket=bucket.strip(),
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return RedirectResponse(url="/review-ops/session", status_code=303)


@app.get("/review-ops/session", response_class=HTMLResponse)
def review_session_page(request: Request) -> HTMLResponse:
    session = _reconcile_active_session()
    if session is None:
        return RedirectResponse(url="/review-ops", status_code=303)
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    return templates.TemplateResponse(
        request=request,
        name="review_session.html",
        context={
            "session": present_session(session),
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "ui_context": ui,
        },
    )


@app.get("/review-ops/session/continue")
def continue_review_session() -> RedirectResponse:
    session = _reconcile_active_session()
    if session is None:
        return RedirectResponse(url="/review-ops", status_code=303)
    view = present_session(session)
    if view["status"] in {"complete", "empty", "stopped"} or not view.get("current_id"):
        return RedirectResponse(url="/review-ops/session", status_code=303)
    return RedirectResponse(url=str(view.get("current_href") or "/review-ops/session"), status_code=303)


@app.post("/review-ops/session/skip")
def skip_review_session_item() -> RedirectResponse:
    session = load_session(INBOX_DIR)
    if session is None:
        return RedirectResponse(url="/review-ops", status_code=303)
    skip_current(INBOX_DIR, session)
    return RedirectResponse(url=CONTINUE_PATH, status_code=303)


@app.post("/review-ops/session/stop")
def stop_review_session() -> RedirectResponse:
    session = load_session(INBOX_DIR)
    if session is None:
        return RedirectResponse(url="/review-ops", status_code=303)
    stop_session(INBOX_DIR, session)
    return RedirectResponse(url="/review-ops/session", status_code=303)


@app.get("/watches", response_class=HTMLResponse)
def watchlist_page(
    request: Request,
    type: str = "",
    new: str = "",
    sort: str = "new_first",
) -> HTMLResponse:
    """Analyst Watchlist + Monitoring Workspace V1 -- private, per-analyst
    monitoring interest in already-trusted Company/Variety/Geography/
    Strategic Question records. Not a second review queue: no route under
    /watches renders or accepts a publish/affirm/approve/reject/confirm-
    signal control."""
    try:
        cards = watchlist_index(
            inbox_dir=INBOX_DIR,
            entities=entity_index(),
            published_evidence=published_evidence(),
            signals=all_signals(),
            assessments=all_assessments(),
            recommendations=all_recommendations(),
            strategic_questions=load_strategic_questions(),
            sources=load_sources(),
            berry_labels=BERRIES,
            watch_type_filter=type,
            has_new_only=bool(new),
            sort=sort,
            redirects=identity_redirects(),
        )
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    response = templates.TemplateResponse(
        request=request,
        name="watchlist.html",
        context={
            "watches": cards,
            "watch_type_filter": type,
            "has_new_only": bool(new),
            "sort": sort,
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "ui_context": ui,
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.post("/watches/toggle")
def toggle_watch(
    request: Request,
    watch_type: str = Form(...),
    object_id: str = Form(...),
    action: str = Form(...),
    return_to: str = Form(""),
) -> RedirectResponse:
    from app.personal_digest_routes import require_edit
    require_edit(request)
    try:
        if action not in {"add", "remove"}:
            raise ValueError("Choose Add watch or Remove watch")
        if action == "remove":
            remove_watch(INBOX_DIR, watch_type, object_id, entities=entity_index(), redirects=identity_redirects())
        else:
            add_watch(INBOX_DIR, watch_type, object_id, entities=entity_index(), redirects=identity_redirects())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    destination = safe_next_path(return_to) or "/watches"
    _WATCHTOWER_CACHE["value"] = None
    return RedirectResponse(url=destination, status_code=303)


@app.get("/watches/open")
def open_watch(request: Request, watch_type: str, object_id: str) -> RedirectResponse:
    """Marks a watch seen only on this explicit open -- never merely
    because /watches itself rendered (mission Section 17)."""
    if watch_type not in WATCH_TYPES:
        raise HTTPException(status_code=400, detail="unsupported watch type")
    if not AUTHORING_MODE:
        raise HTTPException(403, "Watches are private to the analyst workspace")
    entities = entity_index()
    if watch_type == "company":
        object_id = canonical_entity_id(object_id, entities=entities, redirects=identity_redirects())
    known = entities.get(object_id)
    organization_types = {"company", "breeding_program", "brand", "retailer", "nursery", "technology_provider"}
    correct_type = known and (known.get("entity_type") in organization_types if watch_type == "company" else known.get("entity_type") == watch_type)
    if watch_type in {"company", "variety", "geography"} and not correct_type:
        raise HTTPException(404, "The watched subject is unavailable; your watch has been retained")
    if watch_type == "company":
        destination = f"/entities/{known['entity_type']}/{object_id}"
    elif watch_type == "variety":
        destination = f"/entities/variety/{object_id}"
    elif watch_type == "geography":
        destination = f"/geographies/{object_id}"
    elif watch_type == "berry":
        if object_id not in BERRIES:
            raise HTTPException(404, "The watched berry is unavailable")
        destination = "/today?" + urlencode({"berry": object_id})
    elif watch_type == "move_type":
        from app.services.competitive_moves.models import MOVE_LABELS
        if object_id not in MOVE_LABELS:
            raise HTTPException(404, "The watched move type is unavailable")
        destination = "/moves"
    else:
        if not any(row.get("id") == object_id for row in load_strategic_questions()):
            raise HTTPException(404, "The watched question is unavailable; your watch has been retained")
        destination = f"/strategic-questions/{object_id}"
    try:
        mark_watch_seen(INBOX_DIR, watch_type, object_id, entities=entities, redirects=identity_redirects())
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    _WATCHTOWER_CACHE["value"] = None
    return RedirectResponse(url=destination, status_code=303)


@app.get("/work-queue", response_class=HTMLResponse)
def work_queue(request: Request, filter: str = "all") -> HTMLResponse:
    evidence = published_evidence()
    drafts = list_drafts()
    pending_drafts = [record for record in drafts if record.get("status", "draft") != "rejected"]
    entities = entity_index()
    signals = all_signals()
    high_priority = [
        r for r in evidence if any(v.get("level") == "high" for v in (r.get("priority") or {}).values())
    ]
    readiness = load_publication_transcript_readiness(INBOX_DIR)
    feed = build_intelligence_feed(
        records=unified_information(),
        drafts=drafts,
        published=evidence,
        entities=entities,
        berry_labels=BERRIES,
        transcript_readiness=readiness,
        filter_key=filter,
        limit=48,
    )
    reviewer = session_username(request) or review_username() or ""
    source_index = {str(source.get("id")): source for source in load_sources() if source.get("id")}
    from app.services.draft_attribution import build_attribution_match_index
    attribution_index = build_attribution_match_index(entities)
    for item in feed["entries"]:
        if not item.get("pending"):
            continue
        attribution = attribute_draft(item["record"], entities, sources=source_index, match_index=attribution_index)
        item["primary_subject"] = attribution.get("primary")
        item["title_companies"] = [
            hit for hit in (attribution.get("suggested") or [])
            if hit.get("entity_type") == "company" and hit.get("location") in {"title", "source"}
        ]
        values = _default_review_values(item["record"])
        values["reviewer"] = reviewer
        item["review_values"] = _overlay_attribution_companies(values, item)
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    if request.query_params.get("view") or request.query_params.get("berry"):
        persist_ui_prefs(INBOX_DIR, berry=ui["berry"], feed_view=ui["feed_view"])
    feed["entries"] = [item for item in feed["entries"] if matches_berry_context(item, ui["berry"])]
    annotate_feed_semantics(
        feed["entries"],
        signals=signals,
        candidates=load_candidates(INBOX_DIR) if INBOX_DIR else [],
    )
    return_filter = "" if filter in {"", "all"} else f"?filter={filter}"
    response = templates.TemplateResponse(
        request=request,
        name="work_queue.html",
        context={
            "recent_evidence": evidence[:5],
            "drafts": pending_drafts,
            "review_cards": [],
            "feed": feed,
            "feed_view": ui["feed_view"],
            "reviewer": reviewer,
            "return_filter": return_filter,
            "promoted_id": request.query_params.get("promoted") or "",
            "promoted_title": request.query_params.get("promoted_title") or "",
            "promoted_date": request.query_params.get("promoted_date") or "",
            "saved": request.query_params.get("saved") == "1",
            "scanner": build_scanner_summary(
                inbox_dir=INBOX_DIR,
                drafts=drafts,
                published=evidence,
                transcript_readiness=readiness,
            ),
            "unresolved_entities": unresolved_entities(),
            "high_priority": high_priority[:5],
            "recent_signals": signals[:5],
            "queue_summary": queue_counts(),
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


def _load_intelligence_record(item_id: str) -> dict[str, Any] | None:
    from app.services.feed_first import SAFE_ID_RE
    from app.services.information_catalog import INACTIVE_STATES, normalize_information
    if not SAFE_ID_RE.fullmatch(item_id):
        return None
    record = get_repositories(DATA_DIR, SCHEMAS_DIR).evidence.get(item_id)
    if record is not None:
        if any(record.get(key) is not None and not isinstance(record[key], str) for key in ("status", "review_state")):
            return None
        if record.get("status") in INACTIVE_STATES or record.get("review_state") in INACTIVE_STATES:
            return None
        if not AUTHORING_MODE and (record.get("status") != "published" or record.get("publication_scope") == "private"):
            return None
        if not _social_eligible_outputs([record]):
            return None
        return normalize_information(record, origin="inbox" if record.get("publication_scope") == "private" else "data")
    if AUTHORING_MODE:
        try:
            draft = get_draft(item_id)
        except (OSError, ValueError):
            return None
        if draft is not None:
            if draft.get("id") != item_id:
                return None
            if any(draft.get(key) is not None and not isinstance(draft[key], str) for key in ("status", "review_state")):
                return None
            if draft.get("status") in INACTIVE_STATES or draft.get("review_state") in INACTIVE_STATES:
                return None
            if not _social_eligible_outputs([draft]):
                return None
            return normalize_information(draft, origin="inbox")
        from app.services.personal_digest import retained_news
        corpus = get_request_corpus()
        existing = corpus.cached_information_record(item_id) if corpus is not None else None
        if existing is not None and existing.get("status") == "unreviewed":
            return existing
        cached = retained_news(INBOX_DIR, selected_id=item_id)
        if cached:
            if not _social_eligible_outputs([cached[0]]):
                return None
            return normalize_information(cached[0], origin="inbox")
    return None


def _default_reader_reviewer(request: Request, values: dict[str, Any]) -> str:
    return (
        str(values.get("reviewer") or "").strip()
        or session_username(request)
        or review_username()
        or ""
    )


def _source_index() -> dict[str, dict[str, Any]]:
    return {str(source.get("id")): source for source in load_sources() if source.get("id")}


def _related_signal_rows(item_id: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    related_signals = [
        {
            "id": signal.get("id"),
            "title": signal.get("title") or signal.get("label") or signal.get("id"),
            "href": f"/signals/{signal.get('id')}",
            "status": signal.get("status") or "",
        }
        for signal in all_signals()
        if item_id and item_id in (signal.get("evidence_ids") or [])
    ]
    related_candidates = [
        {
            "id": candidate.get("id"),
            "title": candidate.get("label") or candidate.get("pattern_type") or candidate.get("id"),
            "href": f"/signals/candidates/{candidate.get('id')}",
            "status": candidate.get("status") or "",
        }
        for candidate in (load_candidates(INBOX_DIR) if INBOX_DIR else [])
        if item_id and item_id in (candidate.get("supporting_evidence_ids") or [])
    ]
    return related_signals, related_candidates


def _annotate_live_thread_row(
    row: dict[str, Any],
    *,
    entities: dict[str, Any],
    source_index: dict[str, Any],
    published_style: bool,
) -> None:
    """Presentation annotation for a live thread-universe copy.

    Pending/seed rows resolve ``primary_subject`` via ``attribute_draft``.
    Extra published rows keep the existing first company/variety
    ``entity_ids`` convention so stored-link expansion stays comparable.
    """

    if published_style and not row.get("primary_subject"):
        for entity_id in row.get("entity_ids") or []:
            entity = entities.get(entity_id) or {}
            if entity.get("entity_type") in {"company", "variety"}:
                row["primary_subject"] = {
                    "id": entity_id,
                    "name": entity.get("name") or entity_id,
                    "entity_type": entity.get("entity_type"),
                }
                break
    if not row.get("primary_subject"):
        # Body mentions are suggestions and cannot select the primary subject.
        attribution = attribute_draft(row, entities, sources=source_index, include_body=False)
        if attribution.get("primary"):
            row["primary_subject"] = attribution["primary"]
    row["href"] = f"/intelligence/{row.get('id')}"
    row["date"] = row.get("published_date") or row.get("captured_date") or ""
    row["trust"] = "trusted" if row.get("status") == "published" else "pending"
    row["trust_label"] = "Trusted" if row.get("status") == "published" else "Pending"


def _live_story_thread_universe(
    seed: dict[str, Any],
    *,
    entities: dict[str, Any],
    source_index: dict[str, Any],
) -> list[dict[str, Any]]:
    """Candidate universe for live ``/threads`` and the full intelligence reader.

    Pending drafts + the currently viewed record + recent trusted published
    Evidence (existing ``DATE_PROXIMITY_EXACT_TITLE_DAYS`` window). Older
    published records still enter only via one-hop ``expand_with_related``
    so stored same-event links keep working without widening the matcher.
    """

    published = published_evidence()
    seed_id = str(seed.get("id") or "")
    universe = live_thread_candidate_universe(
        pending=list_pending_drafts(),
        seed=seed,
        published=published,
    )
    for row in universe:
        published_style = row.get("status") == "published" and str(row.get("id") or "") != seed_id
        _annotate_live_thread_row(
            row,
            entities=entities,
            source_index=source_index,
            published_style=published_style,
        )
    published_rows: list[dict[str, Any]] = []
    for rec in published:
        rec = dict(rec)
        _annotate_live_thread_row(
            rec,
            entities=entities,
            source_index=source_index,
            published_style=True,
        )
        published_rows.append(rec)
    universe = expand_with_related(universe, published_rows)
    for row in universe:
        if not row.get("href"):
            row["href"] = f"/intelligence/{row.get('id')}"
    return universe


def _intelligence_page_context(
    request: Request,
    record: dict[str, Any],
    *,
    error: str | None = None,
    values: dict[str, Any] | None = None,
    overlay: bool = False,
) -> dict[str, Any]:
    if AUTHORING_MODE:
        from app.services.source_reading import reviewed_original_for_reading
        record = reviewed_original_for_reading(record, INBOX_DIR)
    entities = (
        get_repositories(DATA_DIR, SCHEMAS_DIR).entities.reader_index(include_workspace=AUTHORING_MODE)
        if overlay else entity_index()
    )
    source_index = _source_index()
    is_article = classify_kind(record) == "article"
    reading_record = record
    capture = None
    if is_article and AUTHORING_MODE and record.get("id"):
        from app.services.feed_first_reader import load_capture, merge_capture
        saved_capture = load_capture(INBOX_DIR, record["id"])
        if (saved_capture and saved_capture.get("ok") is True
                and saved_capture.get("item_id") == record["id"]
                and saved_capture.get("requested_url") == record.get("source_url")):
            capture = saved_capture
            reading_record = merge_capture(record, capture)
    if overlay:
        readiness = unknown_transcript_readiness()
        published: list[dict[str, Any]] = []
        atomic_drafts: list[dict[str, Any]] = []
    else:
        readiness_map = load_publication_transcript_readiness(INBOX_DIR)
        readiness = deepcopy(readiness_map.get(record.get("id")) or unknown_transcript_readiness())
        published = published_evidence()
        atomic_drafts = list_drafts()
    reader = build_reader(
        reading_record,
        entities=entities,
        berry_labels=BERRIES,
        inbox_dir=INBOX_DIR,
        published=published,
        atomic_drafts=atomic_drafts,
        transcript_readiness=readiness,
    )
    if is_article:
        from app.services.publisher_coverage import cached_publisher_target
        from app.services.reader_source_links import source_links
        links = source_links(record, capture=capture)
        if links["source_link_unresolved"]:
            source = source_index.get(record.get("source_id"), {})
            cached = cached_publisher_target(INBOX_DIR, record) if AUTHORING_MODE else ""
            links = source_links(record, capture=capture, publisher_url=source.get("url"), resolved_url=cached)
        reader["item"].update(links, source_url=links["source_link_url"], source_action_label=links["source_link_label"])
    if values is None:
        values = {} if record.get("status") == "published" else _default_review_values(record)
    reviewer = _default_reader_reviewer(request, values)
    values = {**values, "reviewer": reviewer}
    if overlay:
        from app.services.draft_attribution import reader_attribution
        attribution = reader_attribution(record, entities, sources=source_index)
    else:
        attribution = attribute_draft(record, entities, sources=source_index)
    if record.get("status") != "published":
        values = _overlay_attribution_companies(values, {"primary_subject": attribution.get("primary"), "title_companies": [
            hit for hit in (attribution.get("suggested") or []) if hit.get("entity_type") == "company" and hit.get("location") == "title"
        ]})
    story_thread = None
    if not overlay and record.get("id"):
        found = thread_for_item(
            str(record.get("id")),
            _live_story_thread_universe(record, entities=entities, source_index=source_index),
        )
        if found and int(found.get("source_count") or 0) > 1:
            story_thread = found
    item_id = str(record.get("id") or "")
    related_signals, related_candidates = _related_signal_rows(item_id)
    quality = evidence_quality_for_record(record)
    return {
        **reader,
        "record": record,
        "values": values,
        "reviewer": reviewer,
        "authoring_mode": AUTHORING_MODE,
        "promoted": request.query_params.get("promoted") == "1",
        "saved": request.query_params.get("saved") == "1",
        "error": error,
        "attribution": attribution,
        "story_thread": story_thread,
        "related_signals": related_signals,
        "related_candidates": related_candidates,
        "evidence_quality": quality,
        "limited_evidence": bool(quality.get("limited")),
        "overlay": overlay,
    }


@app.get("/intelligence/{item_id}", response_class=HTMLResponse)
def intelligence_reader(request: Request, item_id: str) -> HTMLResponse:
    personal = request.query_params.get("personal") == "1"
    record = None if personal else _load_intelligence_record(item_id)
    if personal or record is None:
        from app.personal_digest_routes import reader_context, personal_source_record
        personal_record = personal_source_record(item_id)
        if personal_record is not None:
            return templates.TemplateResponse(request=request, name="personal_reader_page.html", context=reader_context(request, personal_record))
        if personal:
            raise HTTPException(status_code=404, detail="Story not available")
    if record is None:
        raise HTTPException(status_code=404, detail="Intelligence item not found")
    return templates.TemplateResponse(
        request=request,
        name="intelligence_reader.html",
        context=_intelligence_page_context(request, record),
    )


@app.get("/api/intelligence/{item_id}/reader", response_class=HTMLResponse)
def intelligence_reader_fragment(request: Request, item_id: str) -> HTMLResponse:
    personal = request.query_params.get("personal") == "1"
    record = None if personal else _load_intelligence_record(item_id)
    if personal or record is None:
        from app.personal_digest_routes import reader_context, personal_source_record
        personal_record = personal_source_record(item_id)
        if personal_record is not None:
            return templates.TemplateResponse(request=request, name="_personal_reader.html", context=reader_context(request, personal_record))
        if personal:
            raise HTTPException(status_code=404, detail="Story not available")
    if record is None:
        raise HTTPException(status_code=404, detail="Intelligence item not found")
    return templates.TemplateResponse(
        request=request,
        name="_reader_panel.html",
        context={
            **_intelligence_page_context(request, record, overlay=True),
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
        },
    )


@app.get("/threads/{item_id}", response_class=HTMLResponse)
def story_thread_reader(request: Request, item_id: str) -> HTMLResponse:
    seed = _load_intelligence_record(item_id)
    if seed is None:
        raise HTTPException(status_code=404, detail="Story thread not found")
    source_index = {str(source.get("id")): source for source in load_sources() if source.get("id")}
    entities = entity_index()
    universe = _live_story_thread_universe(seed, entities=entities, source_index=source_index)
    thread = thread_for_item(item_id, universe)
    if thread is None:
        raise HTTPException(status_code=404, detail="Story thread not found")
    if int(thread.get("source_count") or 0) <= 1:
        return RedirectResponse(url=f"/intelligence/{item_id}", status_code=303)
    reviewer = session_username(request) or review_username() or ""
    state = load_analyst_queue_state(INBOX_DIR)
    for member in thread.get("members") or []:
        if is_pending_dismissed(str(member.get("id") or ""), state):
            member["dismissed_redundant"] = True
            member["trust_label"] = "Dismissed (kept)"
    _attach_pending_decision_actions(
        [member for member in (thread.get("members") or []) if not member.get("dismissed_redundant")],
        reviewer,
    )
    presented_candidates = present_candidates(
        INBOX_DIR,
        evidence_by_id=_evidence_index(),
        entities=entities,
    )
    member_ids = {str(member.get("id") or "") for member in (thread.get("members") or [])}
    return templates.TemplateResponse(
        request=request,
        name="story_thread.html",
        context={
            "thread": thread,
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "reviewer": reviewer,
            "supporting_signals": candidates_for_thread(member_ids, presented_candidates),
        },
    )


PRIORITY_QUEUE_LABELS = {
    "reading": "Reading Queue",
    "testing": "Claim testing",
    "commercial_position": "Commercial positions",
    "monitoring": "Watches",
}


@app.get("/queues/{dimension}", response_class=HTMLResponse)
def priority_queue(
    request: Request,
    dimension: str,
    region: str | None = None,
    show_completed: str | None = None,
    berry: str | None = None,
    company: str | None = None,
    variety: str | None = None,
    geography: str | None = None,
    status: str | None = None,
) -> HTMLResponse:
    if dimension not in PRIORITY_DIMENSIONS:
        raise HTTPException(status_code=404, detail="Unknown priority dimension")
    entities = entity_index()
    all_items = queue_items(dimension)
    if region:
        all_items = [r for r in all_items if region in evidence_regions(r, entities)]
    completed = show_completed in {"1", "true", "on", "yes"}
    page = build_dimension_page(
        dimension=dimension,
        records=all_items,
        inbox_dir=INBOX_DIR,
        entities=entities,
        berry_labels=BERRIES,
        signals=all_signals(),
        show_completed=completed,
    )
    proposals = pending_position_proposals(all_recommendations(), INBOX_DIR) if dimension == "commercial_position" else []
    alerts = (
        [signal for signal in all_signals() if is_open_signal_alert(signal, load_analyst_queue_state(INBOX_DIR))]
        if dimension == "monitoring"
        else []
    )
    reading_buckets: list[dict[str, Any]] = []
    reading_bucket_counts: dict[str, int] = {}
    monitor = {
        "watch_items": page["items"],
        "monitor_alerts": [],
        "alert_action_count": 0,
        "last_seen_at": None,
    }
    if dimension == "reading" and not completed:
        brief = _assemble_morning_brief(mark_seen=False, include_coverage=False, mode="nav")
        reading_buckets = [group for group in brief.get("reading_buckets") or [] if group.get("key") != "needs_review"]
        if region:
            allowed = {record["id"] for record in all_items if record.get("id")}
            for group in reading_buckets:
                group["entries"] = [item for item in group.get("entries") or [] if item.get("id") in allowed]
                group["count"] = len(group["entries"])
        reading_bucket_counts = {group["key"]: group["count"] for group in reading_buckets}
        candidates = load_candidates(INBOX_DIR) if INBOX_DIR else []
        for group in reading_buckets:
            annotate_feed_semantics(
                group.get("entries") or [],
                signals=all_signals(),
                candidates=candidates,
            )
            for item in group.get("entries") or []:
                item["show_reading_actions"] = bool(item.get("is_active"))
                item["reading_open"] = bool(item.get("needs_consume"))
    elif dimension == "monitoring":
        candidates = load_candidates(INBOX_DIR) if INBOX_DIR else []
        monitor = monitor_page_model(
            watch_items=page["items"],
            entities=entities,
            berry_labels=BERRIES,
            published=published_evidence(),
            drafts=list_pending_drafts(),
            signals=all_signals(),
            candidates=candidates,
            inbox_dir=INBOX_DIR,
            health_rows=failing_source_health_rows(load_sources(), inbox_dir=INBOX_DIR),
            include_drafts=True,
        )
    testing_workspace: dict[str, Any] = {}
    if dimension == "testing":
        repos = get_repositories(DATA_DIR, SCHEMAS_DIR)
        evidence_by_id, facts_by_id = related_indexes(
            all_items,
            get_evidence=repos.evidence.get,
            get_fact=repos.facts.get,
        )
        testing_workspace = testing_page_model(
            records=all_items,
            inbox_dir=INBOX_DIR,
            entities=entities,
            berry_labels=BERRIES,
            evidence_by_id=evidence_by_id,
            facts_by_id=facts_by_id,
            show_completed=completed,
            static_build=False,
            filters={
                "berry": berry or "",
                "company": company or "",
                "variety": variety or "",
                "geography": geography or "",
                "state": status or "",
            },
        )
        page = {**page, **testing_workspace}
    position_workspace: dict[str, Any] = {}
    if dimension == "commercial_position":
        repos = get_repositories(DATA_DIR, SCHEMAS_DIR)
        position_workspace = commercial_page_model(
            records=all_items,
            inbox_dir=INBOX_DIR,
            entities=entities,
            berry_labels=BERRIES,
            facts=repos.facts.list(),
            signals=all_signals(),
            assessments=repos.assessments.list(),
            static_build=False,
            filters={
                "berry": berry or "",
                "company": company or "",
                "variety": variety or "",
                "geography": geography or "",
            },
        )
        page = {**page, **position_workspace}
    return templates.TemplateResponse(
        request=request,
        name="queue.html",
        context={
            **page,
            "berry_label": berry_label,
            "regions": REGIONS,
            "filters": {"region": region or ""},
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "reviewer": session_username(request) or review_username() or "",
            "position_proposals": proposals,
            "signal_alerts": alerts,
            "reading_buckets": reading_buckets,
            "reading_bucket_counts": reading_bucket_counts,
            "return_to": f"/queues/{dimension}",
            **monitor,
            **testing_workspace,
            **position_workspace,
        },
    )


@app.post("/queues/reading/bulk-read")
async def reading_bulk_read(request: Request) -> RedirectResponse:
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Queue actions are only available in authoring mode")
    form = await request.form()
    reviewer = str(form.get("reviewer") or "").strip() or session_username(request) or review_username() or ""
    region = str(form.get("region") or "")
    return_to = safe_next_path(str(form.get("return_to") or ""))
    subjects = {record["id"]: record for record in queue_items("reading") if record.get("id")}
    allowed = set(subjects)
    ids = [value for value in form.getlist("item_id") if isinstance(value, str) and value in allowed]
    bulk_mark_read(INBOX_DIR, ids, reviewer=reviewer, subjects=subjects, sources=_source_index())
    if return_to and return_to.startswith("/brief"):
        return RedirectResponse(url="/brief", status_code=303)
    suffix = f"?region={region}" if region else ""
    return RedirectResponse(url=f"/queues/reading{suffix}", status_code=303)


@app.post("/queues/pending/bulk-dismiss")
async def pending_bulk_dismiss(request: Request) -> RedirectResponse:
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Queue actions are only available in authoring mode")
    form = await request.form()
    reviewer = str(form.get("reviewer") or "").strip() or session_username(request) or review_username() or ""
    return_to = safe_next_path(str(form.get("return_to") or "")) or "/brief#pending-triage"
    subjects = {record["id"]: record for record in list_pending_drafts() if record.get("id")}
    allowed = set(subjects)
    ids = [value for value in form.getlist("item_id") if isinstance(value, str) and value in allowed]
    bulk_dismiss_pending(INBOX_DIR, ids, reviewer=reviewer, subjects=subjects, sources=_source_index())
    return RedirectResponse(
        url=return_to if return_to.startswith(("/brief", "/pending")) else "/pending",
        status_code=303,
    )


@app.post("/queues/pending/{item_id}")
def pending_item_action(
    request: Request,
    item_id: str,
    action: str = Form(...),
    reviewer: str = Form(""),
    return_to: str = Form(""),
) -> RedirectResponse:
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Queue actions are only available in authoring mode")
    allowed = {record["id"]: record for record in list_pending_drafts() if record.get("id")}
    if item_id not in allowed:
        raise HTTPException(status_code=404, detail="Pending draft not found")
    try:
        apply_queue_action(
            INBOX_DIR,
            dimension="pending",
            item_id=item_id,
            action=action,
            reviewer=reviewer.strip() or session_username(request) or review_username() or "",
            subject=allowed[item_id],
            source=_source_index().get(str(allowed[item_id].get("source_id") or "")),
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    next_url = safe_next_path(return_to) or "/pending"
    return RedirectResponse(url=next_url, status_code=303)


@app.get("/queues/testing/{item_id}", response_class=HTMLResponse)
def testing_claim_review(request: Request, item_id: str) -> HTMLResponse:
    entities = entity_index()
    records = queue_items("testing")
    record = next((row for row in records if row.get("id") == item_id), None)
    if record is None:
        raise HTTPException(status_code=404, detail="Claim is not in the testing queue")
    state = load_analyst_queue_state(INBOX_DIR)
    repos = get_repositories(DATA_DIR, SCHEMAS_DIR)
    evidence_by_id, facts_by_id = related_indexes(
        [record],
        get_evidence=repos.evidence.get,
        get_fact=repos.facts.get,
    )
    item = enrich_testing_item(
        record,
        state=state,
        entities=entities,
        berry_labels=BERRIES,
        evidence_by_id=evidence_by_id,
        facts_by_id=facts_by_id,
        static_build=False,
    )
    return templates.TemplateResponse(
        request=request,
        name="testing_detail.html",
        context={
            "item": item,
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "reviewer": session_username(request) or review_username() or "",
        },
    )


@app.post("/queues/{dimension}/{item_id}")
def queue_item_action(
    request: Request,
    dimension: str,
    item_id: str,
    action: str = Form(...),
    reviewer: str = Form(""),
    show_completed: str = Form(""),
    region: str = Form(""),
    return_to: str = Form(""),
) -> RedirectResponse:
    if dimension not in {"reading", "testing", "monitoring"}:
        raise HTTPException(status_code=404, detail="Unknown queue workflow")
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Queue actions are only available in authoring mode")
    from app.personal_digest_routes import require_edit
    require_edit(request)
    allowed = {record["id"]: record for record in queue_items(dimension) if record.get("id")}
    if item_id not in allowed:
        raise HTTPException(status_code=404, detail="Item is not in this queue")
    try:
        apply_queue_action(
            INBOX_DIR,
            dimension=dimension,
            item_id=item_id,
            action=action,
            reviewer=reviewer.strip() or session_username(request) or review_username() or "",
            subject=allowed[item_id],
            source=_source_index().get(str(allowed[item_id].get("source_id") or "")),
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if dimension == "reading" and action == "promote":
        return RedirectResponse(url=f"/intelligence/{item_id}", status_code=303)
    destination = safe_next_path(return_to) if return_to else ""
    monitor_return = dimension == "monitoring" and (destination == "/monitor" or destination.startswith("/monitor?"))
    if destination and destination not in {"/brief"} and not destination.startswith("/queues/") and not monitor_return:
        destination = ""
    if destination:
        return RedirectResponse(url=destination, status_code=303)
    params = []
    if region:
        params.append(f"region={region}")
    if show_completed:
        params.append("show_completed=1")
    suffix = ("?" + "&".join(params)) if params else ""
    return RedirectResponse(url=f"/queues/{dimension}{suffix}", status_code=303)


@app.post("/derived-review/{object_type}/{item_id}")
def derived_review_action(
    request: Request,
    object_type: str,
    item_id: str,
    action: str = Form(...),
    review_notes: str = Form(""),
    reason_category: str = Form(""),
    reviewer: str = Form(""),
    return_to: str = Form(""),
) -> RedirectResponse:
    """Analyst review of a DERIVED intelligence object (Analyst Dogfood
    Loop Phase 4). Confirm/dispute/defer/dismiss records the analyst's
    judgment on this object's INTERPRETATION -- it never touches Evidence/
    Signal/Assessment trust state (mirrors watchtower_alert_action's own
    boundary, generalized across object types via the existing
    analyst_queue "derived_review" dimension)."""
    if object_type not in DERIVED_REVIEW_OBJECT_TYPES:
        raise HTTPException(status_code=404, detail="Unknown derived-review object type")
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Review actions are only available in authoring mode")
    try:
        apply_queue_action(
            INBOX_DIR,
            dimension="derived_review",
            item_id=item_id,
            action=action,
            reviewer=reviewer.strip() or session_username(request) or review_username() or "",
            object_type=object_type,
            notes=review_notes.strip(),
            reason_category=reason_category.strip() or None,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    destination = safe_next_path(return_to) if return_to else ""
    return RedirectResponse(url=destination or "/today", status_code=303)


@app.post("/recommendations/{recommendation_id}/proposal-decision")
def recommendation_proposal_decision(
    request: Request,
    recommendation_id: str,
    action: str = Form(...),
    reviewer: str = Form(""),
) -> RedirectResponse:
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Proposal decisions are only available in authoring mode")
    recommendation = recommendation_by_id(recommendation_id)
    if recommendation is None:
        raise HTTPException(status_code=404, detail="Recommendation not found")
    try:
        apply_queue_action(
            INBOX_DIR,
            dimension="proposals",
            item_id=recommendation_id,
            action=action,
            reviewer=reviewer.strip() or session_username(request) or review_username() or "",
            subject=recommendation,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return RedirectResponse(url="/queues/commercial_position", status_code=303)


@app.post("/signals/{signal_id}/alert-decision")
def signal_alert_decision(
    request: Request,
    signal_id: str,
    action: str = Form(...),
    reviewer: str = Form(""),
) -> RedirectResponse:
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Signal-alert decisions are only available in authoring mode")
    signal = signal_by_id(signal_id)
    if signal is None:
        raise HTTPException(status_code=404, detail="Signal not found")
    try:
        apply_queue_action(
            INBOX_DIR,
            dimension="signals",
            item_id=signal_id,
            action=action,
            reviewer=reviewer.strip() or session_username(request) or review_username() or "",
            subject=signal,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return RedirectResponse(url="/queues/monitoring#alerts", status_code=303)


@app.get("/strategic-questions", response_class=HTMLResponse)
def strategic_question_list_page(request: Request) -> HTMLResponse:
    """Strategic Question + Decision Workspace V1's browse surface --
    real linked-object counts per question, no synthesized readiness or
    confidence score."""
    questions = load_strategic_questions()
    rows = present_strategic_question_index(
        questions=questions,
        published_evidence=published_evidence(),
        facts=all_facts(),
        signals=all_signals(),
        assessments=all_assessments(),
        recommendations=all_recommendations(),
        berry_labels=BERRIES,
    )
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    response = templates.TemplateResponse(
        request=request,
        name="strategic_question_list.html",
        context={"questions": rows, "authoring_mode": AUTHORING_MODE, "ui_context": ui},
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.get("/strategic-questions/{sq_id}", response_class=HTMLResponse)
def strategic_question_detail_page(request: Request, sq_id: str) -> HTMLResponse:
    entities = entity_index()
    sq = present_strategic_question_detail(
        sq_id,
        questions=load_strategic_questions(),
        entities=entities,
        published_evidence=published_evidence(),
        facts=all_facts(),
        signals=all_signals(),
        assessments=all_assessments(),
        recommendations=all_recommendations(),
        berry_labels=BERRIES,
    )
    if sq is None:
        raise HTTPException(status_code=404, detail="Strategic question not found")
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    response = templates.TemplateResponse(
        request=request,
        name="strategic_question_detail.html",
        context={
            "sq": sq,
            "authoring_mode": AUTHORING_MODE,
            "ui_context": ui,
            "is_watched": is_watched(INBOX_DIR, "strategic_question", sq_id),
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.get("/geographies", response_class=HTMLResponse)
def geography_index_page(request: Request) -> HTMLResponse:
    """Geography / Market Intelligence V1's browse surface -- registered as
    its own literal path, same as /landscapes, so it never collides with
    the generic /entities/{entity_type}/{entity_id} catch-all (a geography
    detail lives at /geographies/{id}, a different top-level path
    entirely)."""
    entities = entity_index()
    rows = geography_index(
        entities=entities,
        published_evidence=published_evidence(),
        relationships=all_relationships(),
        signals=all_signals(),
        berry_labels=BERRIES,
    )
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    response = templates.TemplateResponse(
        request=request,
        name="geography_index.html",
        context={
            "geographies": rows,
            "berries": BERRIES,
            "authoring_mode": AUTHORING_MODE,
            "ui_context": ui,
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.get("/geographies/{geography_id}", response_class=HTMLResponse)
def geography_detail_page(request: Request, geography_id: str) -> HTMLResponse:
    entities = entity_index()
    evidence_idx = {r["id"]: r for r in all_evidence() if r.get("id")}
    geo = geography_detail(
        geography_id,
        entities=entities,
        relationships=all_relationships(),
        published_evidence=published_evidence(),
        signals=all_signals(),
        assessments=all_assessments(),
        berry_labels=BERRIES,
        strategic_questions=load_strategic_questions(),
        entity_facts=facts_for_entity(geography_id),
        entity_relationships=relationships_for_entity(geography_id, all_relationships()),
        evidence_idx=evidence_idx,
    )
    if geo is None:
        raise HTTPException(status_code=404, detail="Geography record not found")
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    response = templates.TemplateResponse(
        request=request,
        name="geography_detail.html",
        context={
            "geo": geo,
            "entity": {"id": geography_id, "name": geo.get("name"), "entity_type": "geography"},
            "intelligence_timeline": geo.get("intelligence_timeline") or {},
            "berry_label": berry_label,
            "berries": BERRIES,
            "authoring_mode": AUTHORING_MODE,
            "ui_context": ui,
            "is_watched": is_watched(INBOX_DIR, "geography", geography_id),
            "static_build": False,
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response




@app.get("/competitors", response_class=HTMLResponse)
def competitor_landscape(request: Request) -> HTMLResponse:
    """Competitor Landscape V1 — filterable stakeholder universe.

    Roster/classification come from the canonical registry while monitoring
    facets are resolved from current sources and local operational state.
    This read path does not invent relationships or mutate company truth.
    """
    # Preserve old bookmarks and their exact multi-value filter context.
    return RedirectResponse('/global-watchlist' + ('?' + request.url.query if request.url.query else ''), status_code=307)

@app.get("/landscapes", response_class=HTMLResponse)
def landscape_all(request: Request) -> HTMLResponse:
    """Landscape V2's ALL BERRIES executive overview -- registered as its
    own literal path, not a "/landscapes/{berry_slug}" catch-all, so it
    never risks being swallowed by or swallowing the existing per-berry
    route."""
    view = str(request.query_params.get("view") or "").strip().lower()
    if view not in {"feed", "legacy"}:
        from app.landscape_routes import landscape_page
        return landscape_page(request)
    if view == "feed":
        from app.services.feed_first import landscapes_model
        from app.services.feed_first_live import cached_live_records

        world = _feed_first_world()
        model = landscapes_model(
            state=world["state"],
            entities=world["entities"],
            counts=world["counts"],
            live_records=cached_live_records(INBOX_DIR),
        )
        return templates.TemplateResponse(
            request=request,
            name="feed_first_landscapes.html",
            context={
                **model,
                "nav": world["nav"],
                "active_href": "/landscapes",
                "counts": world["counts"],
                "authoring_mode": AUTHORING_MODE,
                "static_build": False,
            },
        )
    context = _cached_landscape_context_all()
    world = _feed_first_world()
    return templates.TemplateResponse(
        request=request,
        name="landscape_all.html",
        context={
            **context,
            "nav": world["nav"],
            "active_href": "/landscapes",
            "counts": world["counts"],
            "authoring_mode": AUTHORING_MODE,
        },
    )


@app.get("/landscapes/berries/{berry_slug}", response_class=HTMLResponse)
def landscape_berry(
    request: Request, berry_slug: str, region: str = "global", intelligence_state: str = "all"
) -> HTMLResponse:
    berry_id = f"berry-{berry_slug}"
    if berry_id not in BERRIES:
        raise HTTPException(status_code=404, detail="Unknown berry")
    world = _feed_first_world()
    return templates.TemplateResponse(
        request=request,
        name="landscape.html",
        context={
            **_cached_landscape_context(berry_id, region, intelligence_state),
            "global_berry_landscape_href": f"/landscapes/global/{berry_slug}",
            "nav": world["nav"],
            "active_href": "/landscapes",
            "counts": world["counts"],
            "authoring_mode": AUTHORING_MODE,
        },
    )


@app.get("/readout", response_class=HTMLResponse)
def executive_readout(request: Request, present: str = "") -> HTMLResponse:
    """Executive Intelligence Readout V1 -- what are the most important
    trusted developments and analyst interpretations to communicate
    upward. Distinct from Morning Brief (per-analyst triage) and
    Landscape (captured-competitive-environment coverage); reuses
    Landscape's own cross-berry Actors to Watch rather than recomputing
    it. `?present=1` renders the lightweight, minimal-chrome
    presentation/screen-share mode for the manager demo."""
    context = _cached_readout_context()
    return templates.TemplateResponse(
        request=request,
        name="executive_readout.html",
        context={
            **context,
            "authoring_mode": AUTHORING_MODE,
            "presentation_mode": present in ("1", "true", "yes"),
        },
    )


def _csv_ids(value: str) -> list[str]:
    return [part.strip() for part in value.split(",") if part.strip()]


def _cached_brief_pack(
    *, title: str, context_note: str, berry_id: str, days: int, companies: str, varieties: str, signals: str, assessments: str, concepts: str
) -> dict[str, Any]:
    """Manager Brief Pack V1's composition is deterministic given the exact
    same selection -- and a brief pack's whole point is to be reloaded and
    re-shared at the same URL, so caching by (trusted-data signature,
    exact selection) is a direct win for the real usage pattern, not just
    an optimization. Without this, every reload re-paid the full
    all_facts()/published_evidence()/all_evidence() cost uncached (~1.5s)
    on top of Landscape's own cache-key computation -- found via live
    profiling during this mission (all_facts() alone measured ~635ms)."""
    key = _landscape_cache_key()
    cache_key = (key, "brief_pack", title, context_note, berry_id, days, companies, varieties, signals, assessments, concepts)
    if _LANDSCAPE_CACHE["key"] != key:
        _LANDSCAPE_CACHE["key"] = key
        _LANDSCAPE_CACHE["value"] = {}
    if cache_key in _LANDSCAPE_CACHE["value"]:
        return _LANDSCAPE_CACHE["value"][cache_key]

    entities = entity_index()
    relationships = all_relationships()
    evidence = published_evidence()
    facts = all_facts()
    evidence_by_id = {r["id"]: r for r in all_evidence() if r.get("id")}
    signals_all = all_signals()
    assessments_all = all_assessments()
    recommendations = all_recommendations()

    if berry_id:
        berry_context = _cached_landscape_context(berry_id, "global", "all")
        landscape_snapshot = {
            "scope": "berry",
            "berry_label": berry_context["berry_label"],
            "header_stats": berry_context["header_stats"],
            "actors_to_watch": berry_context["actors_to_watch"][:5],
            "href": f"/landscapes/berries/{berry_id.removeprefix('berry-')}",
        }
    else:
        all_context = _cached_landscape_context_all()
        landscape_snapshot = {
            "scope": "all",
            "berry_label": "All berries",
            "header_stats": all_context["header_stats"],
            "actors_to_watch": all_context["actors_to_watch"][:5],
            "href": "/landscapes",
        }

    pack = compose_brief_pack(
        title=title or "Manager Brief",
        context_note=context_note,
        berry_id=berry_id or None,
        window_days=days,
        company_ids=_csv_ids(companies),
        variety_ids=_csv_ids(varieties),
        signal_ids=_csv_ids(signals),
        assessment_ids=_csv_ids(assessments),
        concept_slugs=_csv_ids(concepts),
        entities=entities,
        relationships=relationships,
        published_evidence=evidence,
        facts=facts,
        evidence_by_id=evidence_by_id,
        signals=signals_all,
        assessments=assessments_all,
        recommendations=recommendations,
        landscape_snapshot=landscape_snapshot,
    )
    _LANDSCAPE_CACHE["value"][cache_key] = pack
    return pack


@app.get("/brief-pack", response_class=HTMLResponse)
def brief_pack(
    request: Request,
    title: str = "",
    context_note: str = "",
    berry: str = "",
    days: int = 14,
    companies: str = "",
    varieties: str = "",
    signals: str = "",
    assessments: str = "",
    concepts: str = "",
    present: str = "",
    pack_id: str = "",
) -> HTMLResponse:
    """Manager Brief Pack V1 -- a presentation/composition surface, not a
    new trust object. The query string IS the pack (V1 persistence model:
    URL-state only, no server-side pack storage -- see
    app/services/brief_pack.py's module docstring and docs/v2/
    MANAGER-BRIEF-PACK-V1.md for the documented tradeoff). Reopening the
    same URL reproduces the same pack, resolved live against current
    trusted data. Saved Brief Packs V1 (app/services/saved_brief_packs.py)
    adds an optional pack_id on top of this unchanged pipeline -- when
    present, it only looks up that pack's own metadata (title/updated_at)
    for the "LIVE BRIEF" banner and Save-changes wiring; it never changes
    how the pack itself is composed, and every /brief-pack?... URL that
    worked before still works identically without a pack_id."""
    berry_id = berry if berry in BERRIES else ""
    pack = _cached_brief_pack(
        title=title,
        context_note=context_note,
        berry_id=berry_id,
        days=max(1, min(days, 90)),
        companies=companies,
        varieties=varieties,
        signals=signals,
        assessments=assessments,
        concepts=concepts,
    )
    saved_pack = load_pack(INBOX_DIR, pack_id) if pack_id else None
    return templates.TemplateResponse(
        request=request,
        name="brief_pack.html",
        context={
            **pack,
            "berries": BERRIES,
            "learn_concepts": learn_all_concepts(),
            "raw_params": {
                "title": title,
                "context_note": context_note,
                "berry": berry,
                "days": days,
                "companies": companies,
                "varieties": varieties,
                "signals": signals,
                "assessments": assessments,
                "concepts": concepts,
                **({"pack_id": pack_id} if pack_id else {}),
            },
            "saved_pack": saved_pack,
            "authoring_mode": AUTHORING_MODE,
            "presentation_mode": present in ("1", "true", "yes"),
        },
    )


@app.get("/brief-packs", response_class=HTMLResponse)
def saved_brief_packs_page(request: Request, status: str = "active") -> HTMLResponse:
    status = status if status in ("active", "archived") else "active"
    rows = [present_pack_row(p) for p in list_packs(INBOX_DIR, status=status)]
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    response = templates.TemplateResponse(
        request=request,
        name="saved_brief_packs.html",
        context={
            "packs": rows,
            "status": status,
            "berries": BERRIES,
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "ui_context": ui,
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.post("/brief-packs/save")
def save_brief_pack_route(
    title: str = Form(""),
    context_note: str = Form(""),
    berry: str = Form(""),
    days: int = Form(14),
    companies: str = Form(""),
    varieties: str = Form(""),
    signals: str = Form(""),
    assessments: str = Form(""),
    concepts: str = Form(""),
    pack_id: str = Form(""),
    save_mode: str = Form("new"),
) -> RedirectResponse:
    """Save As (save_mode=new, or no pack_id) creates a new saved pack;
    Save Changes (save_mode=update with a pack_id) updates that pack's
    selection in place. Either way this never stores resolved
    intelligence content -- only the same ids /brief-pack already reads
    from the query string."""
    berry_id = berry if berry in BERRIES else ""
    target_pack_id = pack_id if (save_mode == "update" and pack_id) else ""
    try:
        record = save_pack(
            INBOX_DIR,
            pack_id=target_pack_id,
            title=title,
            context_note=context_note,
            berry_id=berry_id,
            window_days=max(1, min(int(days or 14), 90)),
            company_ids=_csv_ids(companies),
            variety_ids=_csv_ids(varieties),
            signal_ids=_csv_ids(signals),
            assessment_ids=_csv_ids(assessments),
            concept_slugs=_csv_ids(concepts),
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return RedirectResponse(url=f"/brief-pack?{pack_query_string(record)}", status_code=303)


@app.post("/brief-packs/{pack_id}/duplicate")
def duplicate_brief_pack_route(pack_id: str) -> RedirectResponse:
    record = duplicate_pack(INBOX_DIR, pack_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Saved brief pack not found")
    return RedirectResponse(url="/brief-packs", status_code=303)


@app.post("/brief-packs/{pack_id}/archive")
def archive_brief_pack_route(pack_id: str) -> RedirectResponse:
    record = archive_pack(INBOX_DIR, pack_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Saved brief pack not found")
    return RedirectResponse(url="/brief-packs", status_code=303)


@app.post("/brief-packs/{pack_id}/unarchive")
def unarchive_brief_pack_route(pack_id: str) -> RedirectResponse:
    record = unarchive_pack(INBOX_DIR, pack_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Saved brief pack not found")
    return RedirectResponse(url="/brief-packs", status_code=303)


# --- AI-Assisted Report Builder V1 --------------------------------------
# Private/live-only throughout: never registered in scripts/build_static.py
# (same posture as Brief Pack, Saved Brief Packs, Watchlist -- see
# AGENTS.md). Report prose is REPORT OUTPUT, never canonical intelligence:
# nothing here writes Evidence/Signal/Assessment/Strategic Question/
# trusted Variety data.


def _report_scope_context(scope: ResolvedScope) -> dict[str, Any]:
    return {
        "report_type": scope.report_type,
        "berry_id": scope.berry_id,
        "geography_ids": list(scope.geography_ids),
        "company_ids": list(scope.company_ids),
        "variety_ids": list(scope.variety_ids),
        "strategic_question_id": scope.strategic_question_id,
        "date_window_days": scope.date_window_days,
        "focus_notes": scope.focus_notes,
        "research_query": scope.research_query,
        "source_scope": scope.source_scope,
        "use_original_query": scope.use_original_query,
    }


def _scope_from_form(
    *,
    report_type: str,
    berry: str,
    geography_ids: str | list[str],
    company_ids: str | list[str],
    variety_ids: str | list[str],
    strategic_question_id: str,
    date_window_days: str,
    focus_notes: str,
) -> ResolvedScope:
    def selections(value: str | list[str]) -> tuple[str, ...]:
        values = [value] if isinstance(value, str) else value
        return tuple(dict.fromkeys(item for raw in values for item in _csv_ids(raw)))

    return ResolvedScope(
        report_type=report_type if report_type in REPORT_TYPES else "market_landscape",
        berry_id=berry or None,
        geography_ids=selections(geography_ids),
        company_ids=selections(company_ids),
        variety_ids=selections(variety_ids),
        strategic_question_id=strategic_question_id or None,
        date_window_days=int(date_window_days) if str(date_window_days).strip().isdigit() else None,
        focus_notes=focus_notes or "",
    )


def _decision_memo_coverage(packet: dict[str, Any]) -> dict[str, Any]:
    """Minimal coverage shape for report_workspace.html's generic
    counts/gaps rendering -- decision_memo's packet isn't the generic
    Company/Variety/Evidence shape report_coverage() expects, so this is
    a small, honest adapter rather than forcing packet-shape
    compatibility onto a differently-sourced report type."""
    counts = {
        "what_changed_count": len(packet.get("what_changed") or []),
        "competitive_move_count": len(packet.get("competitive_moves") or []),
        "market_reality_count": len(packet.get("market_reality") or []),
        "coverage_gap_count": len(packet.get("coverage_unknown") or []),
    }
    gaps = [row["text"] for row in (packet.get("coverage_unknown") or [])]
    return {"counts": counts, "gaps": gaps, "dimensions": []}


def _report_display_packet(packet: dict[str, Any]) -> dict[str, Any]:
    names = {row["id"]: row.get("name") or row["id"] for row in living_catalog()}
    records = {row["id"]: row for row in unified_information()}
    return {**packet, "display_names": {**names, **BERRIES}, "source_trace": [
        {**row, "source_url": row.get("source_url") or records.get(row["id"], {}).get("source_url") or "",
         "date_label": row.get("date_label") or "Date basis not recorded",
         **({"published_date": records[row["id"]].get("published_date") or "",
             "date_label": dated_label(records[row["id"]])} if row["id"] in records else {})}
        for row in packet.get("source_trace") or []
    ]}


def _build_packet_and_coverage(scope: ResolvedScope) -> tuple[dict[str, Any], dict[str, Any]]:
    if scope.report_type == "decision_memo":
        packet = build_decision_memo_packet(
            scope,
            inbox_dir=INBOX_DIR,
            entities=entity_index(),
            relationships=all_relationships(),
            published_evidence=unified_information(),
            facts=all_facts(),
            signals=all_signals(),
            assessments=all_assessments(),
            strategic_questions=load_strategic_questions(),
            berry_labels=BERRIES,
            identity_redirects=identity_redirects(),
            market_repo=get_repositories(DATA_DIR, SCHEMAS_DIR).market_observations,
            completer=None,
        )
        return _report_display_packet(packet), _decision_memo_coverage(packet)
    entities = entity_index()
    _varieties, visible_candidates, _corpus_report = variety_candidate_universe()
    packet = build_report_packet(
        scope,
        load_record=_load_intelligence_record,
        pending_publications=[],
        entities=entities,
        relationships=all_relationships(),
        published_evidence=unified_information(),
        facts=all_facts(),
        signals=all_signals(),
        assessments=all_assessments(),
        strategic_questions=load_strategic_questions(),
        recommendations=all_recommendations(),
        variety_candidates=visible_candidates,
        berry_labels=BERRIES,
    )
    from app.services.report_builder.topic_report import attach_topic_research
    packet = attach_topic_research(packet, scope, entities=entities, inbox_dir=INBOX_DIR, data_dir=DATA_DIR)
    coverage = report_coverage(
        packet,
        berry_label=BERRIES.get(scope.berry_id or "", ""),
        geography_labels=tuple(
            entities[g]["name"] for g in scope.geography_ids if g in entities and entities[g].get("name")
        ),
    )
    return _report_display_packet(packet), coverage


def _generate_sections_for(scope: ResolvedScope, packet: dict[str, Any], *, completer: Any) -> list[Any]:
    if packet.get("topic_research"):
        from app.services.report_builder.topic_report import topic_sections
        return topic_sections(packet)
    if scope.report_type == "decision_memo":
        return generate_decision_memo_sections(packet, completer=completer)
    return generate_report_sections(packet, report_type=scope.report_type, completer=completer)


def _report_library_roots() -> tuple[Path, Path]:
    return REPORT_LIBRARY_DIR, INBOX_DIR / "finished_reports"


def _cultivar_research_context() -> tuple[list[dict[str, Any]], dict[str, Any], dict[str, Any], list[dict[str, Any]]]:
    entities = entity_index()
    facts = all_facts()
    packets = cultivar_import_packets(INBOX_DIR)
    evidence = cultivar_evidence_dependencies(
        DATA_DIR, inbox_dir=INBOX_DIR, facts=facts,
        evidence_ids=cultivar_source_dependency_ids(INBOX_DIR, packets),
    )
    rows = list_cultivar_measurements(
        INBOX_DIR, facts=facts, evidence_by_id=evidence,
        entities_by_id=entities, include_private=True,
    )
    return rows, entities, evidence, packets


def _private_cultivar_research() -> None:
    # No pending research surface exists in read-only/public deployments.
    if not AUTHORING_MODE:
        raise HTTPException(404, "Planting research is available in the private authoring workspace")


@app.get("/variety-plantings", response_class=HTMLResponse)
def variety_plantings_page(request: Request, q: str = "", region: str = "", state: str = "",
                          cultivar_id: str = "", page: int = 1) -> HTMLResponse:
    _private_cultivar_research()
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    try:
        rows, entities, evidence, packets = _cultivar_research_context()
        model = cultivar_workspace(rows, q=q[:200], region=region, state=state,
                                   cultivar_id=cultivar_id, berry=ui["berry"], page=page)
        model["rows"] = [present_cultivar_measurement(row, entities=entities, evidence=evidence, packets=packets)
                         for row in model["rows"]]
        backlog = cultivar_acquisition_backlog(
            INBOX_DIR, [packet for packet in packets if ui["berry"] == "global" or packet.get("berry_id") == ui["berry"]]
        )
    except CultivarMeasurementError as exc:
        raise HTTPException(422, str(exc)) from exc
    return templates.TemplateResponse(
        request=request, name="cultivar_plantings.html",
        context={"plantings": model, "backlog": backlog, "authoring_mode": True,
                 "static_build": False, "ui_context": ui},
        headers={"Cache-Control": "private, no-store", "X-Robots-Tag": "noindex"},
    )


@app.get("/variety-plantings/imports/{batch_id}/artifacts/{digest}")
def variety_planting_source_capture(batch_id: str, digest: str) -> FileResponse:
    _private_cultivar_research()
    try:
        path, filename = cultivar_source_artifact(INBOX_DIR, batch_id, digest)
    except CultivarMeasurementError as exc:
        raise HTTPException(404, str(exc)) from exc
    # Original HTML is a download, never an executable in-app source reader.
    return FileResponse(path, filename=filename, media_type="application/octet-stream",
                        headers={"Cache-Control": "private, no-store", "X-Robots-Tag": "noindex",
                                 "X-Content-Type-Options": "nosniff", "Content-Security-Policy": "sandbox"})


@app.get("/variety-plantings/{measurement_id}", response_class=HTMLResponse)
def variety_planting_detail(request: Request, measurement_id: str) -> HTMLResponse:
    _private_cultivar_research()
    rows, entities, evidence, packets = _cultivar_research_context()
    stored = next((row for row in rows if row["id"] == measurement_id), None)
    if stored is None:
        raise HTTPException(404, "Planting research record not found")
    stored["superseding_ids"] = [row["id"] for row in rows if row.get("supersedes") == measurement_id]
    return templates.TemplateResponse(
        request=request, name="cultivar_planting_detail.html",
        context={"measurement": present_cultivar_measurement(stored, entities=entities, evidence=evidence, packets=packets),
                 "authoring_mode": True, "static_build": False,
                 "reviewer": session_username(request) or review_username() or "",
                 "decision": request.query_params.get("decision", ""),
                 "ui_context": read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)},
        headers={"Cache-Control": "private, no-store", "X-Robots-Tag": "noindex"},
    )


@app.post("/variety-plantings/{measurement_id}/review")
def variety_planting_review(request: Request, measurement_id: str, action: str = Form(...),
                           content_sha256: str = Form(...), reviewer: str = Form(""),
                           classification: str = Form("claim"), confidence: str = Form("medium"),
                           source_id: str = Form(""), source_version_confirmed: bool = Form(False),
                           source_confirmation_note: str = Form(""), notes: str = Form(""),
                           confirm_individual_review: bool = Form(False)) -> RedirectResponse:
    if not AUTHORING_MODE:
        raise HTTPException(403, "Claim review is only available in authoring mode")
    actor = session_username(request) or reviewer.strip()
    if not actor or not confirm_individual_review:
        raise HTTPException(400, "A reviewer and an explicit individual review confirmation are required")
    try:
        result = review_cultivar_measurement(
            INBOX_DIR, measurement_id, action=action, reviewer=actor,
            review_publish_service=_review_publish_service(), repos=get_repositories(DATA_DIR, SCHEMAS_DIR),
            expected_content_sha256=content_sha256, classification=classification, confidence=confidence,
            source_id=source_id or None, source_version_confirmed=source_version_confirmed,
            source_confirmation_note=source_confirmation_note, notes=notes,
        )
    except CultivarMeasurementError as exc:
        raise HTTPException(400, str(exc)) from exc
    if not result["ok"]:
        raise HTTPException(409, "; ".join(result.get("errors") or ["Review could not be saved"]))
    return RedirectResponse(f"/variety-plantings/{measurement_id}?decision={result['review_state']}", status_code=303)


@app.post("/variety-plantings/{measurement_id}/identity")
def variety_planting_identity_review(request: Request, measurement_id: str,
                                    selected_entity_id: str = Form(...), content_sha256: str = Form(...),
                                    reviewer: str = Form(""), notes: str = Form(""),
                                    confirm_individual_review: bool = Form(False)) -> RedirectResponse:
    if not AUTHORING_MODE:
        raise HTTPException(403, "Identity review is only available in authoring mode")
    actor = session_username(request) or reviewer.strip()
    if not actor or not confirm_individual_review or not notes.strip():
        raise HTTPException(400, "A reviewer, source-backed mapping note and individual confirmation are required")
    from app.services.cultivar_measurements import resolve_measurement_identity
    try:
        result = resolve_measurement_identity(
            INBOX_DIR, measurement_id, selected_entity_id=selected_entity_id, reviewer=actor,
            expected_content_sha256=content_sha256, notes=notes,
            repos=get_repositories(DATA_DIR, SCHEMAS_DIR),
        )
    except CultivarMeasurementError as exc:
        raise HTTPException(400, str(exc)) from exc
    if not result["ok"]:
        raise HTTPException(409, "; ".join(result.get("errors") or ["Identity mapping could not be saved"]))
    return RedirectResponse(f"/variety-plantings/{result['id']}?decision=identity", status_code=303)


@app.get("/reports", response_class=HTMLResponse)
def reports_index_page(request: Request, status: str = "working") -> HTMLResponse:
    if status not in {"working", "draft", "active", "archived", "all"}:
        raise HTTPException(422, "Unknown report status")
    records = list_reports(INBOX_DIR, status=None if status in {"working", "all"} else status)
    rows = [present_report_row(r) for r in records if status != "working" or r.get("status", "draft") != "archived"]
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    response = templates.TemplateResponse(
        request=request,
        name="reports_index.html",
        context={
            "reports": rows,
            "finished_reports": list_combined_finished_reports(_report_library_roots()),
            "berry_labels": BERRIES,
            "status": status,
            "report_type_labels": REPORT_TYPE_LABELS,
            "authoring_mode": AUTHORING_MODE,
            "ui_context": ui,
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


def _finished_report_or_404(report_id: str) -> dict[str, Any]:
    record = get_combined_finished_report(_report_library_roots(), report_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Report not found")
    return record


@app.get("/reports/library/{report_id}", response_class=HTMLResponse)
def finished_report_page(request: Request, report_id: str) -> HTMLResponse:
    record = _finished_report_or_404(report_id)
    from app.services.report_builder.company_report_reader import load_company_report_reader, select_company_reader
    reader = load_company_report_reader(record["files"].get("reader"))
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    return templates.TemplateResponse(
        request=request,
        name="report_company_reader.html" if reader else "report_library_detail.html",
        context={
            "report": record,
            "reader": reader,
            "company_view": select_company_reader(reader, request.query_params.get("company")) if reader else None,
            "working_review": False,
            "berry_labels": BERRIES,
            "authoring_mode": AUTHORING_MODE,
            "ui_context": ui,
        },
        headers={"Cache-Control": "private, no-store"},
    )


@app.get("/reports/library/{report_id}/document")
def finished_report_document(report_id: str) -> FileResponse:
    record = _finished_report_or_404(report_id)
    return FileResponse(
        record["files"]["html"],
        media_type="text/html",
        headers={
            "Cache-Control": "private, no-cache",
            "X-Content-Type-Options": "nosniff",
            "Content-Security-Policy": (
                "default-src 'none'; img-src data:; font-src data:; style-src 'unsafe-inline'; "
                "base-uri 'none'; frame-ancestors 'self'; form-action 'none'"
            ),
        },
    )


@app.get("/reports/library/{report_id}/coverage")
def finished_report_coverage(report_id: str) -> FileResponse:
    record = _finished_report_or_404(report_id)
    path = record["files"].get("coverage")
    if path is None:
        raise HTTPException(404, "Coverage review not available")
    script_source = "'sha256-" + record["coverage_script_sha256"] + "'" if record.get("coverage_script_sha256") else "'none'"
    return FileResponse(path, media_type="text/html", headers={
        "Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff",
        "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; script-src " + script_source + "; img-src data:; base-uri 'none'; frame-ancestors 'none'; form-action 'none'",
    })


@app.get("/reports/library/{report_id}/coverage.xlsx")
def finished_report_coverage_workbook(report_id: str) -> FileResponse:
    record = _finished_report_or_404(report_id)
    path = record["files"].get("coverage_xlsx")
    if path is None:
        raise HTTPException(404, "Coverage workbook not available")
    return FileResponse(path, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", filename=path.name,
        headers={"Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff"})


@app.get("/reports/library/{report_id}/download.pdf")
def finished_report_download(report_id: str) -> FileResponse:
    record = _finished_report_or_404(report_id)
    path = record["files"]["pdf"]
    return FileResponse(
        path,
        media_type="application/pdf",
        filename=path.name,
        headers={"Cache-Control": "private, no-cache", "X-Content-Type-Options": "nosniff"},
    )


@app.get("/reports/library/{report_id}/download.xlsx")
def finished_report_workbook_download(report_id: str) -> FileResponse:
    record = _finished_report_or_404(report_id)
    path = record["files"].get("xlsx")
    if path is None:
        raise HTTPException(status_code=404, detail="Workbook not available")
    return FileResponse(
        path,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=path.name,
        headers={"Cache-Control": "private, no-cache", "X-Content-Type-Options": "nosniff"},
    )


@app.get("/briefings", response_class=HTMLResponse)
def briefings_home(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request=request, name="briefings_home.html", context={"berries": BERRIES, "authoring_mode": AUTHORING_MODE})


def _explorer_context(request, countries, berry, sections=None):
    from app.services.global_explorer import IntelligenceQuery, snapshot_model, SECTIONS
    entities = entity_index()
    # Native checkbox forms send repeated berry values; URLs may use CSV.
    berry = ','.join(request.query_params.getlist('berry')) or berry
    try:
        query = IntelligenceQuery.parse(countries, berry, entities, BERRIES)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    from dataclasses import replace
    from app.services.feed_first import load_state, empty_state
    view = request.query_params.get("view", "all")
    if view not in {"all", "trusted", "unreviewed"}:
        raise HTTPException(status_code=422, detail="Unknown intelligence view")
    query = replace(query, view="all")
    records = unified_information(include_private=AUTHORING_MODE)
    if sections is None and AUTHORING_MODE:
        from app.services.feed_first_reader import attach_capture_previews
        records = list(attach_capture_previews({row['id']: row for row in records}, INBOX_DIR).values())
    args = (query, records, entities, all_relationships(), BERRIES)
    trust = {"facts": all_facts(), "state": load_state(INBOX_DIR) if AUTHORING_MODE else empty_state()}
    if sections is None:
        model = {}
    else:
        included = [key for key in sections.split(',') if key in SECTIONS]
        metric_ids = request.query_params.get("metrics")
        try:
            from app.services.map_workspace import snapshot_regions, SNAPSHOT_SCOPE_KEYS
            location_options = snapshot_regions(query, entities, args[3], records, trust["state"], request.query_params,
                                                 inbox_dir=INBOX_DIR, authoring=AUTHORING_MODE)
            model = snapshot_model(*args, included, **trust, metric_ids=None if metric_ids is None else [key for key in metric_ids.split(',') if key],
                                   location_options=location_options, location_ids=[key for key in request.query_params.get("locations", "").split(',') if key],
                                   news_params=dict(request.query_params), inbox_dir=INBOX_DIR, authoring=AUTHORING_MODE)
            model["snapshot_scope"] = {key: request.query_params.get(key, "") for key in SNAPSHOT_SCOPE_KEYS if request.query_params.get(key)}
            model["explorer_href"] = "/explorer?" + urlencode({**query.params(), **model["snapshot_scope"]})
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
    from app.services.feed_first import NAV
    # Keep the originating News filters on return; map geography/berries win.
    from urllib.parse import parse_qsl
    return_value = str(request.query_params.get("news_return") or "")
    try:
        return_parts = urlsplit(return_value)
    except ValueError:
        return_parts = urlsplit("")
    origin = dict(parse_qsl(return_parts.query)) if not return_parts.scheme and not return_parts.netloc and return_parts.path in {"/today", "/news"} else {}
    origin = {key: value for key, value in origin.items() if key in {"q", "company", "list", "tier", "favorites", "window", "start", "end", "tz"}}
    if sections is None:
        from app.services.map_workspace import model as map_model
        params = {**origin, **dict(request.query_params)}
        try:
            model = map_model(query=query, records=records, entities=entities, relationships=args[3], berries=BERRIES,
                              facts=trust["facts"], state=trust["state"], params=params, inbox_dir=INBOX_DIR, authoring=AUTHORING_MODE)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
        origin = {key: model["filters"][key] for key in ("q", "company", "list", "tier", "favorites", "window", "start", "end", "tz") if model["filters"][key]}
        values = {**model["filters"], "layer": model["layer"], "region_status": model["region_status"], "activity": model["activity"], "region_entity": model["region_entity"], "region_asof": model["region_asof"]}
        model["snapshot_href"] = "/explorer/snapshot?" + urlencode(values)
        model["review_urls"] = {"all": "/explorer?" + urlencode({**values, "view": "all"})}
        model["pagination"] = {number: "/explorer?" + urlencode({**values, "page": number}) for number in (model["page"]-1, model["page"]+1)}
    model["news_href"] = "/today?" + urlencode({**origin, **query.params()})
    model["news_return"] = "/today?" + urlencode(origin) if origin else ""
    model["statistics_review_href"] = "/explorer/statistics?" + urlencode({"return_to": request.url.path + ("?" + request.url.query if request.url.query else "")})
    return model | {"ui_context": read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR),
                    "nav": NAV, "active_href": "/explorer", "authoring_mode": AUTHORING_MODE}


@app.get("/explorer", response_class=HTMLResponse)
def global_explorer_page(request: Request, countries: str = "", berry: str = "", page: int = 1):
    model = _explorer_context(request, countries, berry)
    return templates.TemplateResponse(request=request, name="global_explorer.html", context=model)


@app.get("/explorer/snapshot", response_class=HTMLResponse)
def global_snapshot_page(request: Request, countries: str = "", berry: str = "",
                         sections: str = "overview,developments,companies,varieties"):
    return templates.TemplateResponse(request=request, name="global_snapshot.html",
        context=_explorer_context(request, countries, berry, sections))


@app.get("/explorer/snapshot.pdf")
def global_snapshot_pdf(request: Request, countries: str = "", berry: str = "",
                        sections: str = "overview,developments,companies,varieties"):
    model = _explorer_context(request, countries, berry, sections)
    content = render_report_pdf(model["report"], model["packet"], model["coverage"],
                                confidentiality="Internal / Confidential · includes unreviewed annotations" if model["has_private_locations"] else "Public-source intelligence")
    return Response(content=content, media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="market-snapshot.pdf"'})


def _report_scope_choices() -> dict[str, list[dict[str, str]]]:
    """Named catalog choices; selections still use the original stable IDs."""
    catalog = living_catalog()
    return {
        field: sorted(
            [{"id": row["id"], "name": row.get("name") or row["id"]}
             for row in catalog if row.get("entity_type") == kind],
            key=lambda row: row["name"].casefold(),
        )
        for field, kind in (("company_ids", "company"), ("geography_ids", "geography"), ("variety_ids", "variety"))
    }


@app.get("/reports/new", response_class=HTMLResponse)
def report_new_page(request: Request) -> HTMLResponse:
    if request.query_params.get("report_type") == "company_news_review":
        from app.company_news_routes import start_page
        return start_page(request)
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    example_key = str(request.query_params.get("example") or "").strip().lower()
    example_request = ""
    for row in REPORT_EXAMPLE_PROMPTS:
        if example_key and example_key in row["label"].casefold().replace(" ", ""):
            example_request = row["text"]
            break
    aliases = {
        "europe": REPORT_EXAMPLE_PROMPTS[0]["text"],
        "planasa": REPORT_EXAMPLE_PROMPTS[1]["text"],
        "sekoya": REPORT_EXAMPLE_PROMPTS[2]["text"],
    }
    example_request = aliases.get(example_key, example_request)
    example_request = str(request.query_params.get("q") or example_request)
    # Morning Intelligence Edition V1's "Create leadership brief" handoff
    # (front_page.py's brief_handoff_query_string()) passes the edition's
    # own top-story entities this way -- prefilling the manual-scope form
    # rather than the natural-language box, since the caller already has a
    # curated, real scope and shouldn't have to describe it in prose.
    handoff_berry = str(request.query_params.get("berry") or "").strip()
    handoff_berry_id = handoff_berry if not handoff_berry or handoff_berry.startswith("berry-") else f"berry-{handoff_berry}"
    # Strategy War Room's "Create Decision Memo" handoff (compose_war_room()'s
    # create_decision_memo_href) additionally carries report_type + a
    # focus_notes summary of the session scope -- validated against
    # REPORT_TYPES the same way the manual-scope form field already is.
    handoff_report_type_raw = str(request.query_params.get("report_type") or "").strip()
    handoff_report_type = handoff_report_type_raw if handoff_report_type_raw in REPORT_TYPES else ""
    handoff_focus_notes = str(request.query_params.get("focus_notes") or "").strip()
    handoff_date_window_days = str(request.query_params.get("date_window_days") or "").strip()
    response = templates.TemplateResponse(
        request=request,
        name="report_new.html",
        context={
            "step": "start",
            "report_types": REPORT_TYPES,
            "report_type_labels": REPORT_TYPE_LABELS,
            "berries": BERRIES,
            "authoring_mode": AUTHORING_MODE,
            "ui_context": ui,
            "example_request": example_request,
            "report_examples": REPORT_EXAMPLE_PROMPTS,
            "scope_choices": _report_scope_choices(),
            "handoff_berry_id": handoff_berry_id,
            "handoff_geography_ids_csv": str(request.query_params.get("geography_ids") or ""),
            "handoff_company_ids_csv": str(request.query_params.get("company_ids") or ""),
            "handoff_variety_ids_csv": str(request.query_params.get("variety_ids") or ""),
            "handoff_report_type": handoff_report_type,
            "handoff_origin": str(request.query_params.get("origin") or ""),
            "handoff_focus_notes": handoff_focus_notes,
            "handoff_date_window_days": handoff_date_window_days,
            "handoff_company_names": [entity_index()[cid]["name"] for cid in str(request.query_params.get("company_ids") or "").split(",")
                                      if cid in entity_index()] if request.query_params.get("origin") == "company" else [],
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.post("/reports/new", response_class=HTMLResponse)
def report_new_submit(
    request: Request,
    step: str = Form("interpret"),
    request_text: str = Form(""),
    research_query: str = Form(""),
    source_scope: str = Form("combined"),
    use_original_query: bool = Form(False),
    report_type: str = Form("market_landscape"),
    berry: str = Form(""),
    geography_ids: list[str] = Form([]),
    company_ids: list[str] = Form([]),
    variety_ids: list[str] = Form([]),
    strategic_question_id: str = Form(""),
    date_window_days: str = Form(""),
    focus_notes: str = Form(""),
    title: str = Form(""),
) -> HTMLResponse:
    """Handles all three scope steps on one page:
    - step="interpret": natural-language request -> AI-or-fallback
      proposal -> deterministic entity resolution -> confirm screen.
    - step="preview": analyst-edited scope fields -> re-resolve ->
      refreshed coverage/gaps, no AI call.
    - step="generate": confirmed scope -> packet -> section synthesis ->
      persist -> redirect to the new report's workspace."""
    from app.services.topic_retrieval import plan_query
    query = request_text.strip() if step == "interpret" else research_query.strip()
    try:
        query_plan = plan_query(query, use_original=use_original_query)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    entities_list = living_catalog()
    questions = load_strategic_questions()

    if step == "interpret":
        proposal = interpret_scope_text(
            request_text,
            berries=BERRIES,
            completer=None if query_plan.cane_type else maybe_untrusted_completer(),
            entities=entities_list,
        )
        scope = resolve_scope(proposal, entities=entities_list, berries=BERRIES, questions=questions, relationships=all_relationships())
    else:
        scope = _scope_from_form(
            report_type=report_type,
            berry=berry,
            geography_ids=geography_ids,
            company_ids=company_ids,
            variety_ids=variety_ids,
            strategic_question_id=strategic_question_id,
            date_window_days=date_window_days,
            focus_notes=focus_notes,
        )

    # A topic request remains distinct from editorial focus notes. Existing
    # selected-material/workspace reporting paths never enter this branch.
    if query:
        scope = replace(scope, research_query=query, source_scope="combined" if source_scope == "combined" else "archive", use_original_query=use_original_query)
        if step == "interpret":
            # A negated region must not become an inclusion filter merely
            # because the general scope parser recognized its public name.
            scope = replace(scope, geography_ids=tuple(g for g in scope.geography_ids if not re.search(r"\boutside\s+(?:the\s+)?" + re.escape(str(entity_index().get(g, {}).get("name") or g)), query, re.I)))

    if step == "generate":
        packet, _coverage = _build_packet_and_coverage(scope)
        completer = maybe_untrusted_completer()
        drafts = _generate_sections_for(scope, packet, completer=completer)
        sections = [
            {
                "section_id": d.section_id,
                "title": d.title,
                "generated_prose": d.prose,
                "edited_prose": None,
                "citation_ids": list(d.citation_ids),
                "status": d.status,
                "provider": d.provider,
                "model": d.model,
            }
            for d in drafts
        ]
        company_names = ", ".join(row["name"] for row in packet.get("companies") or [] if row.get("name")) if scope.company_ids else ""
        report_title = title.strip() or f"{REPORT_TYPE_LABELS.get(scope.report_type, scope.report_type)} — {company_names or BERRIES.get(scope.berry_id or '', scope.berry_id or 'multi-scope')}"
        record = create_report(
            INBOX_DIR,
            title=report_title,
            report_type=scope.report_type,
            scope={**_report_scope_context(scope), "research_snapshot": packet.get("topic_research")},
            sections=sections,
        )
        return RedirectResponse(url=f"/reports/{record['id']}", status_code=303)

    packet, coverage = _build_packet_and_coverage(scope)
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    response = templates.TemplateResponse(
        request=request,
        name="report_new.html",
        context={
            "step": "confirm",
            "scope_choices": _report_scope_choices(),
            "scope": scope,
            "request_text": request_text,
            "packet": packet,
            "coverage": coverage,
            "report_types": REPORT_TYPES,
            "report_type_labels": REPORT_TYPE_LABELS,
            "berries": BERRIES,
            "geography_ids_csv": ",".join(scope.geography_ids),
            "company_ids_csv": ",".join(scope.company_ids),
            "variety_ids_csv": ",".join(scope.variety_ids),
            "authoring_mode": AUTHORING_MODE,
            "ui_context": ui,
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.post("/reports/{report_id}/topic-source/{source_id}/save")
def save_topic_source(request: Request, report_id: str, source_id: str) -> RedirectResponse:
    from app.living_workspace_routes import context
    _main, store, actor = context(request, True)
    report = _load_report_or_404(report_id)
    research = (report.get("scope") or {}).get("research_snapshot") or {}
    row = next((r for r in [*(research.get("local") or []), *(research.get("web") or [])] if r.get("id") == source_id), None)
    if not row or not row.get("passage"):
        raise HTTPException(404, "An inspected source excerpt is required")
    from app.services.research_source_holds import source_quote_hold
    if source_quote_hold(row) or row.get('support_status') in {'scope_unverified','source_review_hold'}:
        raise HTTPException(422, 'This source quotation requires scope or claim verification')
    source = store.snapshot(row, row["passage"], "excerpt_only")
    try:
        store.capture({"token": f"topic:{report_id}:{source_id}", "kind": "article", "page_id": "wp-inbox", "text": row.get("title") or "Source excerpt", "quote": row["passage"], "locator": {"start": 0, "passage": row.get("passage_locator") or ""}, "entity_ids": []}, source, actor, entity_index())
        store.flush()
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    return RedirectResponse("/workspaces/wp-inbox", status_code=303)


def _load_report_or_404(report_id: str) -> dict[str, Any]:
    record = load_report(INBOX_DIR, report_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Report not found")
    return record


def _scope_from_record(record: dict[str, Any]) -> ResolvedScope:
    scope = record.get("scope") or {}
    return ResolvedScope(
        report_type=scope.get("report_type") or "market_landscape",
        berry_id=scope.get("berry_id"),
        research_query=scope.get("research_query") or "",
        source_scope=scope.get("source_scope") or "archive",
        research_snapshot=scope.get("research_snapshot"),
        use_original_query=bool(scope.get("use_original_query")),
        geography_ids=tuple(scope.get("geography_ids") or []),
        company_ids=tuple(scope.get("company_ids") or []),
        variety_ids=tuple(scope.get("variety_ids") or []),
        strategic_question_id=scope.get("strategic_question_id"),
        date_window_days=scope.get("date_window_days"),
        focus_notes=scope.get("focus_notes") or "",
    )


@app.get("/reports/{report_id}", response_class=HTMLResponse)
def report_workspace_page(request: Request, report_id: str) -> HTMLResponse:
    record = _load_report_or_404(report_id)
    if record.get("report_type") == "company_news_review":
        from app.company_news_routes import workspace_page
        return workspace_page(request, record)
    scope = _scope_from_record(record)
    packet, coverage = _build_packet_and_coverage(scope)
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    response = templates.TemplateResponse(
        request=request,
        name="report_workspace.html",
        context={
            "report": record,
            "display_sections": report_display_sections(record, packet),
            "reference_labels": {row["id"]: f"Source {index + 1}" for index, row in enumerate(report_sources(packet)) if row.get("id")},
            "report_sources": report_sources(packet),
            "packet": packet,
            "coverage": coverage,
            "report_type_labels": REPORT_TYPE_LABELS,
            "authoring_mode": AUTHORING_MODE,
            "ui_context": ui,
        },
    )
    apply_ui_cookies(response, berry=ui["berry"], feed_view=ui["feed_view"])
    return response


@app.post("/reports/{report_id}/save")
def report_save_route(
    request: Request,
    report_id: str,
    title: str = Form(""),
    section_ids: list[str] = Form(default=[]),
    section_texts: list[str] = Form(default=[]),
) -> RedirectResponse:
    record = _load_report_or_404(report_id)
    if record.get("report_type") == "company_news_review":
        raise HTTPException(422, "Review and edit the individual findings in this company review")
    edited_by_id = dict(zip(section_ids, section_texts))
    packet, _coverage = _build_packet_and_coverage(_scope_from_record(record))
    sections = record.get("sections") or []
    for section in sections:
        sid = section.get("section_id")
        if sid in edited_by_id:
            new_text = edited_by_id[sid]
            if new_text != report_section_text(section, packet):
                section["edited_prose"] = new_text
    save_report_edits(INBOX_DIR, report_id, title=title, sections=sections, status="active")
    return RedirectResponse(url=f"/reports/{report_id}", status_code=303)


@app.post("/reports/{report_id}/section/{section_id}/regenerate")
def report_regenerate_section_route(report_id: str, section_id: str) -> RedirectResponse:
    record = _load_report_or_404(report_id)
    if record.get("report_type") == "company_news_review":
        raise HTTPException(422, "Refresh the company review as a new version")
    scope = _scope_from_record(record)
    packet, _coverage = _build_packet_and_coverage(scope)
    completer = maybe_untrusted_completer()
    drafts = _generate_sections_for(scope, packet, completer=completer)
    match = next((d for d in drafts if d.section_id == section_id), None)
    if match is None:
        raise HTTPException(status_code=404, detail="Unknown section id")
    updated = replace_section(
        INBOX_DIR,
        report_id,
        section_id,
        generated_prose=match.prose,
        citation_ids=list(match.citation_ids),
        status=match.status,
        provider=match.provider,
        model=match.model,
    )
    if updated is None:
        raise HTTPException(status_code=404, detail="Report not found")
    return RedirectResponse(url=f"/reports/{report_id}", status_code=303)


def _public_scope_labels(scope: ResolvedScope, entities: dict[str, dict[str, Any]]) -> dict[str, Any]:
    return {
        "berry_label": BERRIES.get(scope.berry_id or "", ""),
        "geography_labels": tuple(
            entities[g]["name"] for g in scope.geography_ids if g in entities and entities[g].get("name")
        ),
        "company_names": tuple(
            entities[c]["name"] for c in scope.company_ids if c in entities and entities[c].get("name")
        ),
        "variety_names": tuple(
            entities[v]["name"] for v in scope.variety_ids if v in entities and entities[v].get("name")
        ),
    }


@app.post("/reports/{report_id}/research-gaps")
def report_research_gaps_route(
    report_id: str,
    gap_keys: list[str] = Form(default=[]),
) -> RedirectResponse:
    """Explicit analyst opt-in only, one deterministic coverage gap at a
    time -- the analyst selects which MISSING/PARTIAL, researchable
    dimensions (from the coverage shown on the workspace page) to send.
    Each selected dimension's fixed research question is sent with ONLY
    public berry/geography/company/variety labels -- never Evidence/
    Assessment/Signal content or report prose (see
    app.services.report_builder.perplexity_gap_research's module
    docstring for the enforced boundary). An empty selection is a no-op:
    nothing is ever sent without an explicit analyst choice. Always
    appends a new research batch -- re-running this (e.g. an explicit
    'Research again') never overwrites or silently refreshes a prior
    batch."""
    record = _load_report_or_404(report_id)
    if record.get("report_type") == "company_news_review":
        raise HTTPException(422, "Use the company review research controls; refresh creates a new version.")
    scope = _scope_from_record(record)
    entities = entity_index()
    _packet, coverage = _build_packet_and_coverage(scope)
    dimensions_by_key = {d["key"]: d for d in coverage.get("dimensions") or []}
    labels = _public_scope_labels(scope, entities)

    selected = [key for key in gap_keys if dimensions_by_key.get(key, {}).get("researchable")]
    if not selected:
        return RedirectResponse(url=f"/reports/{report_id}", status_code=303)

    def _factory() -> PerplexityResearchClient:
        return PerplexityResearchClient(api_key=resolve_perplexity_api_key())

    try:
        resolve_perplexity_api_key()
        factory = _factory
    except Exception:
        factory = None

    all_entries: list[dict[str, Any]] = []
    status_messages: dict[str, str] = {}
    for key in selected:
        dim = dimensions_by_key[key]
        context = PublicQueryContext(
            berry_label=labels["berry_label"],
            geography_labels=labels["geography_labels"],
            company_names=labels["company_names"],
            variety_names=labels["variety_names"],
            question=dim.get("research_question") or "",
        )
        proposals, status_message = research_public_gaps(
            context,
            research_client_factory=factory,
            gap_key=key,
            gap_label=dim.get("label") or key,
        )
        status_messages[key] = status_message
        all_entries.extend(
            {
                "title": p.title,
                "url": p.url,
                "snippet": p.snippet,
                "source": p.source,
                "provider": p.provider,
                "retrieved_at": p.retrieved_at,
                "publication_date": p.publication_date,
                "gap_key": p.gap_key,
                "gap_label": p.gap_label,
            }
            for p in proposals
        )
    append_research_batch(
        INBOX_DIR,
        report_id,
        gap_keys=selected,
        entries=all_entries,
        status_messages=status_messages,
    )
    return RedirectResponse(url=f"/reports/{report_id}", status_code=303)


@app.post("/reports/{report_id}/research/{finding_id}/state")
def report_research_finding_state_route(
    report_id: str,
    finding_id: str,
    reviewed: str = Form(""),
    included_in_report: str = Form(""),
) -> RedirectResponse:
    """Analyst review/selection of one external finding -- toggles are
    independent and never affect any other finding or the report's own
    sections. `included_in_report` controls only whether this finding
    appears in the PDF's External Public Research section; it never
    merges the finding into `sections` or makes it citable grounding."""
    record = _load_report_or_404(report_id)
    finding = find_research_finding(record, finding_id)
    if finding is None:
        raise HTTPException(status_code=404, detail="Research finding not found")
    update_research_finding(
        INBOX_DIR,
        report_id,
        finding_id,
        reviewed=reviewed == "true",
        included_in_report=included_in_report == "true",
    )
    return RedirectResponse(url=f"/reports/{report_id}", status_code=303)


@app.post("/reports/{report_id}/research/{finding_id}/send-to-review")
def report_research_send_to_review_route(report_id: str, finding_id: str) -> RedirectResponse:
    """Preferred long-term trust path: promote a reviewed external
    finding into the SAME Evidence draft/review queue every other public
    source (CPVO, patents, trade statistics) already uses -- no new
    review machinery, and the finding itself remains an unreviewed
    proposal in this report until a human analyst independently trusts
    the resulting Evidence draft at /review/{draft_id}/publish."""
    record = _load_report_or_404(report_id)
    finding = find_research_finding(record, finding_id)
    if finding is None:
        raise HTTPException(status_code=404, detail="Research finding not found")
    if finding.get("sent_to_review_draft_id"):
        return RedirectResponse(url=f"/reports/{report_id}", status_code=303)
    scope = _scope_from_record(record)
    draft = build_perplexity_research_draft(
        finding,
        berry_id=scope.berry_id,
        geography_ids=scope.geography_ids,
        entity_ids=scope.company_ids + scope.variety_ids,
        captured_date=date.today().isoformat(),
    )
    save_draft(draft)
    update_research_finding(INBOX_DIR, report_id, finding_id, sent_to_review_draft_id=draft["id"])
    return RedirectResponse(url=f"/reports/{report_id}", status_code=303)


@app.post("/reports/{report_id}/archive")
def report_archive_route(report_id: str, request: Request) -> RedirectResponse:
    from app.services.report_builder import company_news_jobs
    existing = _load_report_or_404(report_id)
    if existing.get("report_type") == "company_news_review":
        from app.personal_digest_routes import require_edit
        require_edit(request)
        def archive_review(record, snapshot):
            record["status"] = "archived"
            record.setdefault("company_news_job", {})["cancel_requested"] = True
        company_news_jobs.mutate_review(INBOX_DIR, report_id, archive_review)
        return RedirectResponse(url="/reports", status_code=303)
    record = archive_report_record(INBOX_DIR, report_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Report not found")
    return RedirectResponse(url="/reports", status_code=303)


@app.get("/reports/{report_id}/export.pdf")
def report_export_pdf_route(report_id: str) -> Response:
    record = _load_report_or_404(report_id)
    if not _social_eligible_outputs([record]):
        raise HTTPException(status_code=409, detail="This report cites a deleted source. Regenerate it before exporting.")
    if record.get("report_type") == "company_news_review":
        from app.company_news_routes import ensure_output_allowed
        ensure_output_allowed(record)
        from app.services.report_builder.company_news_export import render_company_news_pdf
        try:
            pdf_bytes = render_company_news_pdf(record["scope"]["company_news_review"], title=record["title"])
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
        return Response(pdf_bytes, media_type="application/pdf", headers={
            "Content-Disposition": f'attachment; filename="{record["id"]}.pdf"',
            "Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff"})
    scope = _scope_from_record(record)
    packet, coverage = _build_packet_and_coverage(scope)
    pdf_bytes = render_report_pdf(record, packet, coverage)
    filename = f"{record['id']}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.get("/signals", response_class=HTMLResponse)
def signal_list(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="signal_list.html",
        context={"signals": all_signals(), "authoring_mode": AUTHORING_MODE},
    )


@app.get("/signals/review", response_class=HTMLResponse)
def signal_candidate_review(request: Request) -> HTMLResponse:
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Signal review requires the analyst workspace")
    presented = present_candidates(
        INBOX_DIR,
        evidence_by_id=_evidence_index(),
        entities=entity_index(),
    )
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    presented = [row for row in presented if matches_berry_context(row, ui["berry"])]
    return templates.TemplateResponse(
        request=request,
        name="signal_candidate_review.html",
        context={
            "triage": triage_groups(presented),
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "reviewer": session_username(request) or review_username() or "",
        },
    )


@app.get("/signals/candidates/{candidate_id}", response_class=HTMLResponse)
def signal_candidate_page(request: Request, candidate_id: str) -> HTMLResponse:
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Signal review requires the analyst workspace")
    candidate, location = lookup_candidate(INBOX_DIR, candidate_id)
    if candidate is None:
        raise HTTPException(status_code=404, detail="Signal candidate not found")
    if location == "audit":
        return templates.TemplateResponse(
            request=request,
            name="signal_candidate_gone.html",
            context={
                "candidate_id": candidate_id,
                "status": candidate.get("status") or "",
                "reviewer": candidate.get("reviewer") or "",
                "reviewed_at": candidate.get("reviewed_at") or "",
                "review_notes": candidate.get("review_notes") or "",
                "authoring_mode": AUTHORING_MODE,
            },
            status_code=410,
        )
    evidence_by_id = _evidence_index()
    review = present_review(
        candidate,
        evidence_by_id=evidence_by_id,
        entities=entity_index(),
        extra_records=list(evidence_by_id.values()),
    )
    return templates.TemplateResponse(
        request=request,
        name="signal_candidate.html",
        context={
            "review": review,
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "reviewer": session_username(request) or review_username() or "",
            "return_to": request.query_params.get("return_to") or "/brief#emerging-signals",
        },
    )


@app.post("/signals/candidates/{candidate_id}/decision")
def signal_candidate_decision(
    request: Request,
    candidate_id: str,
    decision: str = Form(...),
    reviewer: str = Form(""),
    notes: str = Form(""),
    return_to: str = Form("/brief#emerging-signals"),
) -> RedirectResponse:
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Signal-candidate decisions are only available in authoring mode")
    from app.personal_digest_routes import require_edit
    require_edit(request)
    candidate = candidate_by_id(INBOX_DIR, candidate_id)
    if candidate is None:
        _archived, location = lookup_candidate(INBOX_DIR, candidate_id)
        if location == "audit":
            raise HTTPException(
                status_code=410,
                detail="This candidate is no longer in the live review set. The prior decision was preserved and was not applied to any regenerated candidate.",
            )
        raise HTTPException(status_code=404, detail="Signal candidate not found")
    actor = reviewer.strip() or session_username(request) or review_username() or ""
    try:
        apply_and_persist_decision(
            candidate,
            decision=decision,
            reviewer=actor,
            notes=notes,
            inbox_dir=INBOX_DIR,
            expected_id=candidate_id,
        )
    except StaleSignalCandidateError as exc:
        raise HTTPException(status_code=410, detail=str(exc)) from exc
    except SignalCandidateError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    target = safe_next_path(return_to)
    return RedirectResponse(url=target, status_code=303)


def intelligence_reference_catalog() -> dict[str, Any]:
    if not AUTHORING_MODE:
        return {}
    from app.services.intelligence_authoring import reference_catalog
    return reference_catalog(
        evidence=published_evidence(), facts=all_facts(), signals=all_signals(),
        assessments=all_assessments(), entities=entity_index().values(),
        questions=load_strategic_questions(),
    )


templates.env.globals["intelligence_reference_catalog"] = intelligence_reference_catalog


def _default_signal_values() -> dict[str, Any]:
    return {
        "title": "",
        "description": "",
        "direction": SIGNAL_DIRECTIONS[0],
        "strength": "medium",
        "confidence": "medium",
        "status": "active",
        "evidence_ids": "",
        "fact_ids": "",
        "entity_ids": "",
        "strategic_question_ids": "",
        "first_seen": date.today().isoformat(),
        "last_updated": date.today().isoformat(),
        "reviewer": "",
    }


@app.get("/signals/new", response_class=HTMLResponse)
def signal_new(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="signal_form.html",
        context={
            "values": _default_signal_values(),
            "directions": SIGNAL_DIRECTIONS,
            "strengths": SIGNAL_STRENGTHS,
            "statuses": SIGNAL_STATUSES,
            "error": None,
            "authoring_mode": AUTHORING_MODE,
        },
    )


@app.post("/signals", response_model=None)
def signal_create(
    request: Request,
    title: str = Form(""),
    description: str = Form(""),
    direction: str = Form(""),
    strength: str = Form(""),
    confidence: str = Form(""),
    status: str = Form("active"),
    evidence_ids: str = Form(""),
    fact_ids: str = Form(""),
    entity_ids: str = Form(""),
    strategic_question_ids: str = Form(""),
    first_seen: str = Form(""),
    last_updated: str = Form(""),
    reviewer: str = Form(""),
) -> HTMLResponse | RedirectResponse:
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Creating signals is only available in authoring mode")
    from app.personal_digest_routes import require_edit
    require_edit(request)

    values = {
        "title": title,
        "description": description,
        "direction": direction or SIGNAL_DIRECTIONS[0],
        "strength": strength or "medium",
        "confidence": confidence or "medium",
        "status": status or "active",
        "evidence_ids": evidence_ids,
        "fact_ids": fact_ids,
        "entity_ids": entity_ids,
        "strategic_question_ids": strategic_question_ids,
        "first_seen": first_seen.strip() or date.today().isoformat(),
        "last_updated": last_updated.strip() or date.today().isoformat(),
        "reviewer": reviewer,
    }

    evidence_id_list = split_list(evidence_ids)
    fact_id_list = split_list(fact_ids)
    entity_id_list = split_list(entity_ids)

    published_ids = {r["id"] for r in published_evidence()}
    fact_ids_known = {f["id"] for f in all_facts()}
    entity_ids_known = set(entity_index().keys())

    errors: list[str] = []
    if not title.strip():
        errors.append("Title is required.")
    if not reviewer.strip():
        errors.append("Reviewer is required.")
    if not evidence_id_list:
        errors.append("At least one supporting evidence id is required.")
    unknown_evidence = [e for e in evidence_id_list if e not in published_ids]
    if unknown_evidence:
        errors.append(f"Unknown published evidence id(s): {', '.join(unknown_evidence)}.")
    unknown_facts = [f for f in fact_id_list if f not in fact_ids_known]
    if unknown_facts:
        errors.append(f"Unknown fact id(s): {', '.join(unknown_facts)}.")
    unknown_entities = [e for e in entity_id_list if e not in entity_ids_known]
    if unknown_entities:
        errors.append(f"Unknown entity id(s): {', '.join(unknown_entities)}.")

    if errors:
        return templates.TemplateResponse(
            request=request,
            name="signal_form.html",
            context={
                "values": values,
                "directions": SIGNAL_DIRECTIONS,
                "strengths": SIGNAL_STRENGTHS,
                "statuses": SIGNAL_STATUSES,
                "error": " ".join(errors),
                "authoring_mode": AUTHORING_MODE,
            },
            status_code=400,
        )

    strategic_questions = load_strategic_questions()
    sq_ids: list[str] = []
    for text in split_list(strategic_question_ids):
        needle = text.strip().lower()
        for sq in strategic_questions:
            if sq.get("id", "").lower() == needle or sq.get("title", "").lower() == needle:
                sq_ids.append(sq["id"])
                break

    signal_id = new_signal_id(title)
    record = {
        "id": signal_id,
        "record_type": "signal",
        "title": title.strip(),
        "description": description.strip(),
        "direction": values["direction"],
        "strength": values["strength"],
        "confidence": values["confidence"],
        "status": values["status"],
        "evidence_ids": evidence_id_list,
        "fact_ids": fact_id_list,
        "entity_ids": entity_id_list,
        "strategic_question_ids": sq_ids,
        "first_seen": values["first_seen"],
        "last_updated": values["last_updated"],
        "reviewer": reviewer.strip(),
    }

    schema_errors = [e.message for e in get_validator("signal.schema.json").iter_errors(record)]
    if schema_errors:
        return templates.TemplateResponse(
            request=request,
            name="signal_form.html",
            context={
                "values": values,
                "directions": SIGNAL_DIRECTIONS,
                "strengths": SIGNAL_STRENGTHS,
                "statuses": SIGNAL_STATUSES,
                "error": "This signal could not be saved: " + "; ".join(schema_errors),
                "authoring_mode": AUTHORING_MODE,
            },
            status_code=400,
        )

    save_signal(record)
    return RedirectResponse(url=f"/signals/{signal_id}", status_code=303)


@app.get("/signals/{signal_id}", response_class=HTMLResponse)
def signal_detail(request: Request, signal_id: str) -> HTMLResponse:
    signal = signal_by_id(signal_id)
    if signal is None:
        raise HTTPException(status_code=404, detail="Signal not found")
    entities = entity_index()
    lineage = get_query_services(DATA_DIR, SCHEMAS_DIR).lineage
    return templates.TemplateResponse(
        request=request,
        name="signal_detail.html",
        context={
            "signal": signal,
            "linked_evidence": lineage.resolve_linked_evidence(signal.get("evidence_ids")),
            "linked_facts": lineage.resolve_linked_facts(signal.get("fact_ids")),
            "linked_entities": lineage.resolve_linked_entities(signal.get("entity_ids"), entities),
            "linked_strategic_questions": lineage.resolve_linked_strategic_questions(
                signal.get("strategic_question_ids")
            ),
            "citing_assessments": lineage.resolve_assessments_citing_signal(signal_id),
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "alert_state": signal_alert_state(signal_id, load_analyst_queue_state(INBOX_DIR)) if AUTHORING_MODE else None,
        },
    )


@app.get("/assessments", response_class=HTMLResponse)
def assessment_list(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="assessment_list.html",
        context={
            "assessments": attach_assessment_scope(all_assessments(), BERRIES),
            "authoring_mode": AUTHORING_MODE,
        },
    )


def _join_ids(values: list[str] | None) -> str:
    return ", ".join(item for item in (values or []) if item)


def _default_assessment_values() -> dict[str, Any]:
    return {
        "title": "",
        "rationale": "",
        "status": "active",
        "confidence": "medium",
        "fact_ids": "",
        "signal_ids": "",
        "evidence_ids": "",
        "entity_ids": "",
        "strategic_question_ids": "",
        "counterevidence_ids": "",
        "reviewer": "",
        "market_ids": [],
    }


def _assessment_values_from_record(record: dict[str, Any]) -> dict[str, Any]:
    return {
        "title": record.get("title") or "",
        "rationale": record.get("rationale") or "",
        "status": record.get("status") or "active",
        "confidence": record.get("confidence") or "medium",
        "fact_ids": _join_ids(record.get("fact_ids")),
        "signal_ids": _join_ids(record.get("signal_ids")),
        "evidence_ids": _join_ids(record.get("evidence_ids")),
        "entity_ids": _join_ids(record.get("entity_ids")),
        "strategic_question_ids": _join_ids(record.get("strategic_question_ids")),
        "counterevidence_ids": _join_ids(record.get("counterevidence_ids")),
        "reviewer": record.get("reviewer") or "",
        "market_ids": assessment_market_berry_ids(record),
    }


def _assessment_form_response(
    request: Request,
    *,
    values: dict[str, Any],
    error: str | None = None,
    status_code: int = 200,
    form_action: str = "/assessments",
    form_title: str = "New Assessment",
) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="assessment_form.html",
        context={
            "values": values,
            "statuses": INTELLIGENCE_RECORD_STATUSES,
            "confidence_levels": FACT_CONFIDENCE_LEVELS,
            "error": error,
            "authoring_mode": AUTHORING_MODE,
            "form_action": form_action,
            "form_title": form_title,
            "berries": BERRIES,
        },
        status_code=status_code,
    )


def _assessment_form_errors(values: dict[str, Any]) -> str | None:
    fact_id_list = split_list(values.get("fact_ids") or "")
    signal_id_list = split_list(values.get("signal_ids") or "")
    evidence_id_list = split_list(values.get("evidence_ids") or "")
    entity_id_list = split_list(values.get("entity_ids") or "")
    counterevidence_id_list = split_list(values.get("counterevidence_ids") or "")

    known_facts = {f["id"] for f in all_facts()}
    known_signals = {s["id"] for s in all_signals()}
    published_ids = {r["id"] for r in published_evidence()}
    entity_ids_known = set(entity_index().keys())

    errors: list[str] = []
    if not str(values.get("title") or "").strip():
        errors.append("Title is required.")
    if not str(values.get("rationale") or "").strip():
        errors.append("Rationale is required.")
    if not str(values.get("reviewer") or "").strip():
        errors.append("Reviewer is required.")
    if not fact_id_list:
        errors.append("At least one supporting fact id is required.")
    unknown_facts = [item for item in fact_id_list if item not in known_facts]
    if unknown_facts:
        errors.append(f"Unknown fact id(s): {', '.join(unknown_facts)}.")
    unknown_signals = [item for item in signal_id_list if item not in known_signals]
    if unknown_signals:
        errors.append(f"Unknown signal id(s): {', '.join(unknown_signals)}.")
    unknown_evidence = [item for item in evidence_id_list if item not in published_ids]
    if unknown_evidence:
        errors.append(f"Unknown published evidence id(s): {', '.join(unknown_evidence)}.")
    unknown_entities = [item for item in entity_id_list if item not in entity_ids_known]
    if unknown_entities:
        errors.append(f"Unknown entity id(s): {', '.join(unknown_entities)}.")
    unknown_counterevidence = [
        item for item in counterevidence_id_list if item not in known_facts and item not in published_ids
    ]
    if unknown_counterevidence:
        errors.append(f"Unknown counterevidence id(s): {', '.join(unknown_counterevidence)}.")
    return " ".join(errors) if errors else None


def _assessment_record_from_values(
    values: dict[str, Any],
    *,
    assessment_id: str,
    existing: dict[str, Any] | None = None,
) -> dict[str, Any]:
    record: dict[str, Any] = dict(existing or {})
    record.update(
        {
            "id": assessment_id,
            "record_type": "assessment",
            "title": str(values.get("title") or "").strip(),
            "rationale": str(values.get("rationale") or "").strip(),
            "status": values.get("status") or "active",
            "confidence": values.get("confidence") or "medium",
            "fact_ids": split_list(values.get("fact_ids") or ""),
            "signal_ids": split_list(values.get("signal_ids") or ""),
            "evidence_ids": split_list(values.get("evidence_ids") or ""),
            "entity_ids": split_list(values.get("entity_ids") or ""),
            "strategic_question_ids": resolve_strategic_question_ids(values.get("strategic_question_ids") or ""),
            "counterevidence_ids": split_list(values.get("counterevidence_ids") or ""),
            "reviewer": str(values.get("reviewer") or "").strip(),
        }
    )
    market_ids = parse_assessment_market_ids(values.get("market_ids") or [])
    if market_ids:
        record["market_ids"] = market_ids
    else:
        record.pop("market_ids", None)
    if existing is None:
        record["created_at"] = date.today().isoformat()
        record.pop("updated_at", None)
    else:
        record["created_at"] = existing.get("created_at") or date.today().isoformat()
        record["updated_at"] = date.today().isoformat()
    return record


def _assessment_schema_error(record: dict[str, Any]) -> str | None:
    schema_errors = [error.message for error in get_validator("assessment.schema.json").iter_errors(record)]
    if not schema_errors:
        return None
    return "This assessment could not be saved: " + "; ".join(schema_errors)


@app.get("/assessments/new", response_class=HTMLResponse)
def assessment_new(request: Request) -> HTMLResponse:
    return _assessment_form_response(request, values=_default_assessment_values())


@app.post("/assessments", response_model=None)
def assessment_create(
    request: Request,
    title: str = Form(""),
    rationale: str = Form(""),
    status: str = Form("active"),
    confidence: str = Form(""),
    fact_ids: str = Form(""),
    signal_ids: str = Form(""),
    evidence_ids: str = Form(""),
    entity_ids: str = Form(""),
    strategic_question_ids: str = Form(""),
    counterevidence_ids: str = Form(""),
    reviewer: str = Form(""),
    market_ids: list[str] = Form(default=[]),
) -> HTMLResponse | RedirectResponse:
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Creating assessments is only available in authoring mode")
    from app.personal_digest_routes import require_edit
    require_edit(request)

    values = {
        "title": title,
        "rationale": rationale,
        "status": status or "active",
        "confidence": confidence or "medium",
        "fact_ids": fact_ids,
        "signal_ids": signal_ids,
        "evidence_ids": evidence_ids,
        "entity_ids": entity_ids,
        "strategic_question_ids": strategic_question_ids,
        "counterevidence_ids": counterevidence_ids,
        "reviewer": reviewer,
        "market_ids": parse_assessment_market_ids(market_ids),
    }
    error = _assessment_form_errors(values)
    if error:
        return _assessment_form_response(request, values=values, error=error, status_code=400)

    assessment_id = new_assessment_id(title)
    record = _assessment_record_from_values(values, assessment_id=assessment_id)
    schema_error = _assessment_schema_error(record)
    if schema_error:
        return _assessment_form_response(request, values=values, error=schema_error, status_code=400)

    save_assessment(record)
    return RedirectResponse(url=f"/assessments/{assessment_id}", status_code=303)


@app.get("/assessments/{assessment_id}/edit", response_class=HTMLResponse)
def assessment_edit(request: Request, assessment_id: str) -> HTMLResponse:
    assessment = assessment_by_id(assessment_id)
    if assessment is None:
        raise HTTPException(status_code=404, detail="Assessment not found")
    return _assessment_form_response(
        request,
        values=_assessment_values_from_record(assessment),
        form_action=f"/assessments/{assessment_id}",
        form_title="Edit Assessment",
    )


@app.post("/assessments/{assessment_id}", response_model=None)
def assessment_update(
    request: Request,
    assessment_id: str,
    title: str = Form(""),
    rationale: str = Form(""),
    status: str = Form("active"),
    confidence: str = Form(""),
    fact_ids: str = Form(""),
    signal_ids: str = Form(""),
    evidence_ids: str = Form(""),
    entity_ids: str = Form(""),
    strategic_question_ids: str = Form(""),
    counterevidence_ids: str = Form(""),
    reviewer: str = Form(""),
    market_ids: list[str] = Form(default=[]),
) -> HTMLResponse | RedirectResponse:
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Editing assessments is only available in authoring mode")
    from app.personal_digest_routes import require_edit
    require_edit(request)
    existing = assessment_by_id(assessment_id)
    if existing is None:
        raise HTTPException(status_code=404, detail="Assessment not found")

    values = {
        "title": title,
        "rationale": rationale,
        "status": status or "active",
        "confidence": confidence or "medium",
        "fact_ids": fact_ids,
        "signal_ids": signal_ids,
        "evidence_ids": evidence_ids,
        "entity_ids": entity_ids,
        "strategic_question_ids": strategic_question_ids,
        "counterevidence_ids": counterevidence_ids,
        "reviewer": reviewer,
        "market_ids": parse_assessment_market_ids(market_ids),
    }
    form_action = f"/assessments/{assessment_id}"
    error = _assessment_form_errors(values)
    if error:
        return _assessment_form_response(
            request,
            values=values,
            error=error,
            status_code=400,
            form_action=form_action,
            form_title="Edit Assessment",
        )

    record = _assessment_record_from_values(values, assessment_id=assessment_id, existing=existing)
    schema_error = _assessment_schema_error(record)
    if schema_error:
        return _assessment_form_response(
            request,
            values=values,
            error=schema_error,
            status_code=400,
            form_action=form_action,
            form_title="Edit Assessment",
        )

    update_assessment(record)
    return RedirectResponse(url=f"/assessments/{assessment_id}", status_code=303)


@app.get("/assessments/{assessment_id}", response_class=HTMLResponse)
def assessment_detail(request: Request, assessment_id: str) -> HTMLResponse:
    assessment = assessment_by_id(assessment_id)
    if assessment is None:
        raise HTTPException(status_code=404, detail="Assessment not found")
    entities = entity_index()
    lineage = get_query_services(DATA_DIR, SCHEMAS_DIR).lineage
    return templates.TemplateResponse(
        request=request,
        name="assessment_detail.html",
        context={
            "assessment": assessment,
            "berry_scope": assessment_berry_scope(assessment, BERRIES),
            "linked_facts": lineage.resolve_linked_facts(assessment.get("fact_ids")),
            "linked_signals": lineage.resolve_linked_signals(assessment.get("signal_ids")),
            "linked_evidence": lineage.resolve_linked_evidence(assessment.get("evidence_ids")),
            "linked_entities": lineage.resolve_linked_entities(assessment.get("entity_ids"), entities),
            "linked_strategic_questions": lineage.resolve_linked_strategic_questions(
                assessment.get("strategic_question_ids")
            ),
            "counterevidence": lineage.resolve_linked_facts(assessment.get("counterevidence_ids")),
            "counterevidence_sources": lineage.resolve_linked_evidence(assessment.get("counterevidence_ids")),
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
        },
    )


@app.get("/recommendations", response_class=HTMLResponse)
def recommendation_list(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="recommendation_list.html",
        context={"recommendations": all_recommendations(), "authoring_mode": AUTHORING_MODE},
    )


def _default_recommendation_values() -> dict[str, Any]:
    return {
        "title": "",
        "rationale": "",
        "action_type": "",
        "status": "active",
        "priority": "medium",
        "assessment_ids": "",
        "signal_ids": "",
        "fact_ids": "",
        "evidence_ids": "",
        "entity_ids": "",
        "strategic_question_ids": "",
        "reviewer": "",
    }


@app.get("/recommendations/new", response_class=HTMLResponse)
def recommendation_new(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="recommendation_form.html",
        context={
            "values": _default_recommendation_values(),
            "statuses": INTELLIGENCE_RECORD_STATUSES,
            "priorities": RECOMMENDATION_PRIORITIES,
            "error": None,
            "authoring_mode": AUTHORING_MODE,
        },
    )


@app.post("/recommendations", response_model=None)
def recommendation_create(
    request: Request,
    title: str = Form(""),
    rationale: str = Form(""),
    action_type: str = Form(""),
    status: str = Form("active"),
    priority: str = Form(""),
    assessment_ids: str = Form(""),
    signal_ids: str = Form(""),
    fact_ids: str = Form(""),
    evidence_ids: str = Form(""),
    entity_ids: str = Form(""),
    strategic_question_ids: str = Form(""),
    reviewer: str = Form(""),
) -> HTMLResponse | RedirectResponse:
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Creating recommendations is only available in authoring mode")
    from app.personal_digest_routes import require_edit
    require_edit(request)

    values = {
        "title": title,
        "rationale": rationale,
        "action_type": action_type,
        "status": status or "active",
        "priority": priority or "medium",
        "assessment_ids": assessment_ids,
        "signal_ids": signal_ids,
        "fact_ids": fact_ids,
        "evidence_ids": evidence_ids,
        "entity_ids": entity_ids,
        "strategic_question_ids": strategic_question_ids,
        "reviewer": reviewer,
    }

    assessment_id_list = split_list(assessment_ids)
    signal_id_list = split_list(signal_ids)
    fact_id_list = split_list(fact_ids)
    evidence_id_list = split_list(evidence_ids)
    entity_id_list = split_list(entity_ids)

    known_assessments = {a["id"] for a in all_assessments()}
    known_signals = {s["id"] for s in all_signals()}
    known_facts = {f["id"] for f in all_facts()}
    published_ids = {r["id"] for r in published_evidence()}
    entity_ids_known = set(entity_index().keys())

    errors: list[str] = []
    if not title.strip():
        errors.append("Title is required.")
    if not rationale.strip():
        errors.append("Rationale is required.")
    if not action_type.strip():
        errors.append("Action type is required.")
    if not reviewer.strip():
        errors.append("Reviewer is required.")
    if not assessment_id_list and not signal_id_list:
        errors.append("At least one linked assessment id or signal id is required.")
    unknown_assessments = [a for a in assessment_id_list if a not in known_assessments]
    if unknown_assessments:
        errors.append(f"Unknown assessment id(s): {', '.join(unknown_assessments)}.")
    unknown_signals = [s for s in signal_id_list if s not in known_signals]
    if unknown_signals:
        errors.append(f"Unknown signal id(s): {', '.join(unknown_signals)}.")
    unknown_facts = [f for f in fact_id_list if f not in known_facts]
    if unknown_facts:
        errors.append(f"Unknown fact id(s): {', '.join(unknown_facts)}.")
    unknown_evidence = [e for e in evidence_id_list if e not in published_ids]
    if unknown_evidence:
        errors.append(f"Unknown published evidence id(s): {', '.join(unknown_evidence)}.")
    unknown_entities = [e for e in entity_id_list if e not in entity_ids_known]
    if unknown_entities:
        errors.append(f"Unknown entity id(s): {', '.join(unknown_entities)}.")

    if errors:
        return templates.TemplateResponse(
            request=request,
            name="recommendation_form.html",
            context={
                "values": values,
                "statuses": INTELLIGENCE_RECORD_STATUSES,
                "priorities": RECOMMENDATION_PRIORITIES,
                "error": " ".join(errors),
                "authoring_mode": AUTHORING_MODE,
            },
            status_code=400,
        )

    recommendation_id = new_recommendation_id(title)
    record = {
        "id": recommendation_id,
        "record_type": "recommendation",
        "title": title.strip(),
        "rationale": rationale.strip(),
        "action_type": action_type.strip(),
        "status": values["status"],
        "priority": values["priority"],
        "assessment_ids": assessment_id_list,
        "signal_ids": signal_id_list,
        "fact_ids": fact_id_list,
        "evidence_ids": evidence_id_list,
        "entity_ids": entity_id_list,
        "strategic_question_ids": resolve_strategic_question_ids(strategic_question_ids),
        "reviewer": reviewer.strip(),
        "created_at": date.today().isoformat(),
    }

    schema_errors = [e.message for e in get_validator("recommendation.schema.json").iter_errors(record)]
    if schema_errors:
        return templates.TemplateResponse(
            request=request,
            name="recommendation_form.html",
            context={
                "values": values,
                "statuses": INTELLIGENCE_RECORD_STATUSES,
                "priorities": RECOMMENDATION_PRIORITIES,
                "error": "This recommendation could not be saved: " + "; ".join(schema_errors),
                "authoring_mode": AUTHORING_MODE,
            },
            status_code=400,
        )

    save_recommendation(record)
    return RedirectResponse(url=f"/recommendations/{recommendation_id}", status_code=303)


@app.get("/recommendations/{recommendation_id}", response_class=HTMLResponse)
def recommendation_detail(request: Request, recommendation_id: str) -> HTMLResponse:
    recommendation = recommendation_by_id(recommendation_id)
    if recommendation is None:
        raise HTTPException(status_code=404, detail="Recommendation not found")
    entities = entity_index()
    lineage = get_query_services(DATA_DIR, SCHEMAS_DIR).lineage
    return templates.TemplateResponse(
        request=request,
        name="recommendation_detail.html",
        context={
            "recommendation": recommendation,
            "linked_assessments": lineage.resolve_linked_assessments(recommendation.get("assessment_ids")),
            "linked_signals": lineage.resolve_linked_signals(recommendation.get("signal_ids")),
            "linked_facts": lineage.resolve_linked_facts(recommendation.get("fact_ids")),
            "linked_evidence": lineage.resolve_linked_evidence(recommendation.get("evidence_ids")),
            "linked_entities": lineage.resolve_linked_entities(recommendation.get("entity_ids"), entities),
            "linked_strategic_questions": lineage.resolve_linked_strategic_questions(
                recommendation.get("strategic_question_ids")
            ),
            "authoring_mode": AUTHORING_MODE,
            "proposal_state": proposal_state(recommendation_id, load_analyst_queue_state(INBOX_DIR)) if AUTHORING_MODE else None,
        },
    )


def sources_page_context(
    entity_type: str | None,
    berry: str | None,
    region: str | None,
    priority: str | None,
    view: str | None,
    group_by: str,
    error: str | None,
) -> dict[str, Any]:
    all_sources = load_sources()
    filtered = filter_sources(all_sources, entity_type=entity_type, berry=berry, region=region, priority=priority, view=view)
    companies = sorted(
        ({"id": e["id"], "name": e["name"]} for e in all_entities() if e.get("entity_type") == "company"),
        key=lambda c: c["name"],
    )
    # Cadence-aware automated-discovery freshness, distinct from the
    # human-review last_checked_at/next_check_due above -- "no new stories"
    # (CURRENT/DUE) is a different fact from "we haven't successfully
    # checked this source lately" (STALE/FAILING), and an analyst needs to
    # tell them apart. Cheap: reads small per-source JSON state files, no
    # network calls or per-item orchestration dry-run.
    discovered_items = list_discovered_items(INBOX_DIR)
    published = published_evidence()
    latest_by_source = index_latest_item_dates(discovered_items=discovered_items, published_evidence=published)
    discovery_states = {source["id"]: read_source_discovery_state(INBOX_DIR, source["id"]) for source in all_sources if source.get("id")}
    retry_hints = retry_hints_by_source(INBOX_DIR)

    def _freshness_for(source: dict[str, Any]) -> dict[str, Any]:
        published_at, captured_at = latest_by_source.get(source["id"], (None, None))
        return classify_source_freshness(
            source,
            discovery_state=discovery_states.get(source["id"]),
            latest_item_published_at=published_at,
            latest_item_captured_at=captured_at,
        ).as_dict()

    freshness_by_source = {source["id"]: _freshness_for(source) for source in all_sources if source.get("id")}
    execution_by_source = {
        source["id"]: source_execution_status(
            source,
            discovery_state=discovery_states.get(source["id"]),
            retry_hint=retry_hints.get(source["id"]),
        )
        for source in all_sources if source.get("id")
    }
    acquisition_by_source = {
        source["id"]: source_acquisition_summary(INBOX_DIR, source["id"])
        for source in all_sources if source.get("id")
    }
    health_rows = present_source_health_rows(
        filtered,
        freshness_by_source=freshness_by_source,
        entity_type_labels=SOURCE_ENTITY_TYPES,
        berry_labels=BERRIES,
        region_labels=SOURCE_REGIONS,
        cadence_labels=SOURCE_CADENCES,
        retry_hints=retry_hints,
        execution_by_source=execution_by_source,
        acquisition_by_source=acquisition_by_source,
    )
    return {
        "sources": filtered,
        "total_count": len(all_sources),
        "grouped_sources": group_sources(filtered, group_by),
        "health_groups": group_source_health(health_rows),
        "gaps_count": len([s for s in all_sources if source_has_coverage_gap(s)]),
        "due_count": len([s for s in all_sources if source_is_due(s)]),
        "freshness_by_source": freshness_by_source,
        "source_coverage": aggregate_source_coverage(freshness_by_source),
        "source_execution": aggregate_source_execution(execution_by_source),
        "source_acquisition": aggregate_acquisition_summaries(acquisition_by_source),
        "freshness_states": FRESHNESS_LABELS,
        "source_types": SOURCE_TYPES,
        "source_entity_types": SOURCE_ENTITY_TYPES,
        "source_regions": SOURCE_REGIONS,
        "source_priorities": SOURCE_PRIORITIES,
        "source_cadences": SOURCE_CADENCES,
        "berries": BERRIES,
        "companies": companies,
        "next_check_due": next_check_due,
        "source_is_due": source_is_due,
        "source_has_coverage_gap": source_has_coverage_gap,
        "blocked_domains": load_blocked_domains(),
        "filters": {
            "entity_type": entity_type or "",
            "berry": berry or "",
            "region": region or "",
            "priority": priority or "",
            "view": view or "",
            "group_by": group_by,
        },
        "poll_interval_minutes": SOURCE_POLL_INTERVAL_SECONDS // 60,
        "source_polling_enabled": SOURCE_POLLING_ENABLED,
        "error": error,
        "authoring_mode": AUTHORING_MODE,
    }


@app.get("/sources", response_class=HTMLResponse)
def sources_list(
    request: Request,
    entity_type: str | None = None,
    berry: str | None = None,
    region: str | None = None,
    priority: str | None = None,
    view: str | None = None,
    group_by: str = "entity_type",
    error: str | None = None,
) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="sources.html",
        context=sources_page_context(entity_type, berry, region, priority, view, group_by, error),
    )


@app.post("/sources", response_model=None)
def sources_add(
    request: Request,
    type: str = Form(...),
    label: str = Form(""),
    value: str = Form(""),
    url: str = Form(""),
    why_it_matters: str = Form(""),
    monitoring_priority: str = Form(""),
    update_cadence: str = Form(""),
    entity_types: list[str] = Form([]),
    berry_ids: list[str] = Form([]),
    region_coverage: list[str] = Form([]),
    linked_competitor_ids: list[str] = Form([]),
) -> HTMLResponse | RedirectResponse:
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Adding sources is only available in authoring mode")
    if type not in SOURCE_TYPES or not label.strip() or not value.strip():
        return templates.TemplateResponse(
            request=request,
            name="sources.html",
            context=sources_page_context(
                None, None, None, None, None, "entity_type",
                "Type, label, and value (feed URL or search term) are all required.",
            ),
            status_code=400,
        )
    sources = load_sources()
    sources.append(
        {
            "id": new_source_id(label),
            "type": type,
            "label": label.strip(),
            "value": value.strip(),
            "url": url.strip(),
            "why_it_matters": why_it_matters.strip(),
            "entity_types": [t for t in entity_types if t in SOURCE_ENTITY_TYPES],
            "berry_ids": [b for b in berry_ids if b in BERRIES],
            "region_coverage": [r for r in region_coverage if r in SOURCE_REGIONS],
            "monitoring_priority": monitoring_priority if monitoring_priority in SOURCE_PRIORITIES else None,
            "update_cadence": update_cadence if update_cadence in SOURCE_CADENCES else None,
            "linked_competitor_ids": linked_competitor_ids,
            "enabled": True,
            "created_at": date.today().isoformat(),
            "last_checked_at": None,
            "last_status": None,
        }
    )
    save_sources(sources)
    return RedirectResponse(url="/sources", status_code=303)


@app.post("/sources/{source_id}/toggle")
def sources_toggle(source_id: str) -> RedirectResponse:
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Managing sources is only available in authoring mode")
    sources = load_sources()
    for source in sources:
        if source["id"] == source_id:
            source["enabled"] = not source.get("enabled", True)
            break
    else:
        raise HTTPException(status_code=404, detail="Source not found")
    save_sources(sources)
    return RedirectResponse(url="/sources", status_code=303)


@app.post("/sources/{source_id}/delete")
def sources_delete(source_id: str) -> RedirectResponse:
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Managing sources is only available in authoring mode")
    sources = [s for s in load_sources() if s["id"] != source_id]
    save_sources(sources)
    return RedirectResponse(url="/sources", status_code=303)


@app.post("/sources/{source_id}/check-now")
def sources_check_now(source_id: str) -> RedirectResponse:
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Managing sources is only available in authoring mode")
    sources = load_sources()
    for source in sources:
        if source["id"] == source_id:
            seen_urls = existing_evidence_source_urls()
            source["last_checked_at"] = datetime.now().isoformat(timespec="seconds")
            try:
                written = check_source(source, seen_urls)
                source["last_status"] = f"ok: {written} new item(s)" if written else "ok: no new items"
            except Exception as exc:                    # noqa: BLE001
                source["last_status"] = f"error: {exc}"
            break
    else:
        raise HTTPException(status_code=404, detail="Source not found")
    save_sources(sources)
    return RedirectResponse(url="/sources", status_code=303)


@app.post("/sources/{source_id}/mark-checked")
def sources_mark_checked(source_id: str) -> RedirectResponse:
    """For reference-type sources: record that a human reviewed it, since
    there's nothing to auto-fetch. Distinct from /check-now, which actually
    fetches and writes evidence for rss/keyword sources."""
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Managing sources is only available in authoring mode")
    sources = load_sources()
    for source in sources:
        if source["id"] == source_id:
            source["last_checked_at"] = datetime.now().isoformat(timespec="seconds")
            source["last_status"] = "reviewed"
            break
    else:
        raise HTTPException(status_code=404, detail="Source not found")
    save_sources(sources)
    return RedirectResponse(url="/sources", status_code=303)


@app.post("/sources/blocked-domains/{domain}/remove")
def sources_unblock_domain(domain: str) -> RedirectResponse:
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Managing sources is only available in authoring mode")
    save_blocked_domains([d for d in load_blocked_domains() if d != domain])
    return RedirectResponse(url="/sources", status_code=303)


@app.get("/intake", response_class=HTMLResponse)
def intake_form(
    request: Request,
    type: str = "article_or_url",
    created: str | None = None,
    catalog_candidate: str = "",
) -> HTMLResponse:
    if type not in INTAKE_TYPES:
        type = "article_or_url"
    preparation = None
    form_values = None
    if catalog_candidate:
        candidate, varieties = _catalog_intake_candidate(catalog_candidate)
        plan = _variety_catalog_handoff(candidate, varieties)
        if not plan["ready"]:
            raise HTTPException(409, plan["reason"])
        type = "article_or_url"
        preparation = {"candidate": candidate, **plan}
        form_values = {"title": f"Catalog source review: {candidate['candidate_name']}",
                       "source_url": plan["source_choices"][0]["url"] if plan["source_choices"] else "",
                       "source_name": candidate.get("source_label") or "", "summary": "",
                       "published_date": "", "suggested_varieties": candidate["candidate_name"],
                       "suggested_competitors": "", "why_it_matters": "",
                       "submitted_by": session_username(request) or review_username() or ""}
    return templates.TemplateResponse(
        request=request,
        name="intake.html",
        context={
            "intake_types": INTAKE_TYPES,
            "active_type": type,
            "drafts": list_drafts(),
            "created_id": created,
            "error": None,
            "form_values": form_values,
            "catalog_preparation": preparation,
            "authoring_mode": AUTHORING_MODE,
        },
    )


@app.post("/intake", response_model=None)
def intake_submit(
    request: Request,
    intake_type: str = Form(...),
    title: str = Form(""),
    source_url: str = Form(""),
    source_name: str = Form(""),
    published_date: str = Form(""),
    captured_date: str = Form(""),
    summary: str = Form(""),
    why_it_matters: str = Form(""),
    submitted_by: str = Form(""),
    suggested_competitors: str = Form(""),
    suggested_varieties: str = Form(""),
    catalog_candidate: str = Form(""),
    catalog_decision_digest: str = Form(""),
    attachment: UploadFile | None = File(None),
) -> HTMLResponse | RedirectResponse:
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Intake is only available in authoring mode")

    preparation = None
    if catalog_candidate:
        from app.personal_digest_routes import require_edit
        from app.services.variety_catalog_handoff import validate_handoff
        require_edit(request)
        candidate, varieties = _catalog_intake_candidate(catalog_candidate)
        try:
            plan = validate_handoff(candidate, varieties, catalog_decision_digest)
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from exc
        preparation = {"candidate": candidate, **plan}
        if intake_type != "article_or_url" or split_list(suggested_varieties) != [candidate["candidate_name"]]:
            raise HTTPException(400, "Keep this source review scoped to the reviewed variety name")
        from app.services.map_regions import public_source_url
        if not public_source_url(source_url):
            raise HTTPException(400, "Provide a public source URL for this variety")

    if intake_type not in INTAKE_TYPES:
        intake_type = "article_or_url"

    errors: list[str] = []
    if not title.strip():
        errors.append("Title is required.")
    if not summary.strip():
        errors.append("Summary / notes is required.")
    if not submitted_by.strip():
        errors.append("Submitted by is required.")
    if intake_type == "article_or_url" and not source_url.strip():
        errors.append("Source URL is required for an article or URL submission.")
    if intake_type == "uploaded_report" and (attachment is None or not attachment.filename):
        errors.append("A file attachment is required for an uploaded report.")

    if errors:
        return templates.TemplateResponse(
            request=request,
            name="intake.html",
            context={
                "intake_types": INTAKE_TYPES,
                "active_type": intake_type,
                "drafts": list_drafts(),
                "created_id": None,
                "error": " ".join(errors),
                "authoring_mode": AUTHORING_MODE,
                "catalog_preparation": preparation,
                "form_values": {
                    "title": title,
                    "source_url": source_url,
                    "source_name": source_name,
                    "published_date": published_date,
                    "summary": summary,
                    "why_it_matters": why_it_matters,
                    "submitted_by": submitted_by,
                    "suggested_competitors": suggested_competitors,
                    "suggested_varieties": suggested_varieties,
                    "why_it_matters": why_it_matters,
                },
            },
            status_code=400,
        )

    draft_id = new_draft_id(title)
    attachments = []
    if attachment is not None and attachment.filename:
        attachments.append(save_attachment(draft_id, attachment))

    record = {
        "id": draft_id,
        "record_type": "evidence",
        "status": "draft",
        "intake_type": intake_type,
        "source_type": INTAKE_SOURCE_TYPES[intake_type],
        "title": title.strip(),
        "source_name": source_name.strip(),
        "source_url": source_url.strip(),
        "published_date": published_date.strip() or None,
        "captured_date": captured_date.strip() or date.today().isoformat(),
        "summary": summary.strip(),
        "why_it_matters": why_it_matters.strip(),
        "submitted_by": submitted_by.strip(),
        "suggested_competitors": split_list(suggested_competitors),
        "suggested_varieties": split_list(suggested_varieties),
        "attachments": attachments,
        "berry_ids": [],
        "entity_ids": [],
        "fact_ids": [],
        "relationship_ids": [],
        "strategic_question_ids": [],
        "tags": [],
        "priority": None,
    }
    if preparation:
        record.update({"evidence_role": "publication_artifact", "berry_ids": [candidate["berry_id"]],
                       "catalog_handoff": {"candidate_id": catalog_candidate, "decision_digest": catalog_decision_digest}})
    save_draft(record)
    if preparation:
        return RedirectResponse(url=f"/review/{draft_id}", status_code=303)
    return RedirectResponse(url=f"/intake?type={intake_type}&created={draft_id}", status_code=303)


@app.get("/intake/{draft_id}", response_class=HTMLResponse)
def intake_detail(request: Request, draft_id: str) -> HTMLResponse:
    draft = get_draft(draft_id)
    if draft is None:
        raise HTTPException(status_code=404, detail="Draft not found")
    return templates.TemplateResponse(request=request, name="intake_detail.html", context={"draft": draft})


@app.get("/intake/{draft_id}/attachments/{filename}")
def intake_attachment(draft_id: str, filename: str) -> FileResponse:
    from app.services.information_storage import assets_dir
    if not AUTHORING_MODE and _load_intelligence_record(draft_id) is None:
        raise HTTPException(status_code=404, detail="Attachment not found")
    directory = (assets_dir(inbox_dir=INBOX_DIR) / draft_id).resolve()
    target = (directory / filename).resolve()
    if not target.is_file() or not target.is_relative_to(directory):
        raise HTTPException(status_code=404, detail="Attachment not found")
    return FileResponse(target)


def _safe_review_return(value: str | None, *, fallback: str = "/review") -> str:
    if not value:
        return fallback
    parsed = urlsplit(value)
    if parsed.scheme or parsed.netloc:
        return fallback
    path = parsed.path or ""
    if not path.startswith("/") or ".." in path or path.startswith("//"):
        return fallback
    parts = [segment for segment in path.split("/") if segment]
    allowed = False
    if path == "/review" or path.startswith("/review/"):
        allowed = len(parts) <= 3
    elif path == "/work-queue":
        allowed = True
    elif path.startswith("/intelligence/") or path.startswith("/evidence/"):
        allowed = len(parts) == 2
    elif path == "/review-ops" or path.startswith("/review-ops/"):
        allowed = len(parts) <= 3
    elif path == "/variety-plantings":
        allowed = True
    elif re.fullmatch(r"/variety-plantings/cm-[a-z0-9-]+-[a-f0-9]{16}", path):
        allowed = True
    if not allowed:
        return fallback
    return path + (f"?{parsed.query}" if parsed.query else "")


def _review_publish_service() -> ReviewPublishService:
    return ReviewPublishService(
        repositories=get_repositories(DATA_DIR, SCHEMAS_DIR),
        unit_of_work_factory=lambda: get_unit_of_work(
            DATA_DIR, SCHEMAS_DIR, "entities", "facts", "relationships", "evidence"
        ),
        get_validator=get_validator,
        unique_entity_id=unique_entity_id,
        append_unique=append_unique,
        move_draft_attachments=move_draft_attachments,
        restore_draft_attachments=restore_draft_attachments,
        delete_draft=delete_draft,
        review_events_inbox=INBOX_DIR,
        identity_redirects=identity_redirects(),
    )


@app.get("/review/batch/{parent_id}")
def review_atomic_batch(parent_id: str) -> RedirectResponse:
    """Durable source-batch deep link into the existing Atomic review queue."""
    return RedirectResponse(url=f"/review?kind=atomic&parent={quote(parent_id)}", status_code=302)


@app.get("/review", response_class=HTMLResponse)
def review_queue(
    request: Request,
    kind: str | None = None,
    state: str | None = None,
    source: str | None = None,
    parent: str | None = None,
    media_format: str | None = None,
    berry: str | None = None,
    geography: str | None = None,
    model: str | None = None,
    version: str | None = None,
    sort: str | None = None,
    enrichment: str | None = None,
    current: str | None = None,
) -> HTMLResponse:
    repositories = get_repositories(DATA_DIR, SCHEMAS_DIR)
    drafts = list_drafts()
    filters = {
        "kind": kind,
        "state": state,
        "source": source,
        "parent": parent,
        "media_format": media_format,
        "berry": berry,
        "geography": geography,
        "model": model,
        "version": version,
        "sort": sort,
        "enrichment": enrichment,
    }
    workbench = build_review_workbench(
        drafts=drafts,
        evidence=repositories.evidence.list(),
        sources=repositories.sources.list(),
        entities=repositories.entities.list(),
        berry_labels=BERRIES,
        publication_transcript_readiness=load_publication_transcript_readiness(INBOX_DIR),
        filters=filters,
    )
    stable_params = {
        key: value for key, value in workbench["filters"].items()
        if value and not (key == "state" and value == "pending")
    }
    for group in workbench["groups"]:
        pending_cards = [card for card in group["cards"] if card["state"] == "pending"]
        for index, card in enumerate(pending_cards):
            return_params = {**stable_params, "parent": group["parent_id"]}
            if index + 1 < len(pending_cards):
                return_params["current"] = pending_cards[index + 1]["record"]["id"]
            card["return_to"] = "/review?" + urlencode(return_params)
            card["edit_url"] = f"/review/{card['record']['id']}?return_to={quote(card['return_to'], safe='')}"
    session_return = request.query_params.get("return_to")
    if is_session_return(session_return):
        for group in workbench["groups"]:
            for card in group["cards"]:
                card["return_to"] = CONTINUE_PATH
                card["edit_url"] = f"/review/{card['record']['id']}?return_to={quote(CONTINUE_PATH, safe='')}"

    entities = {record["id"]: record for record in repositories.entities.list() if record.get("id")}
    return templates.TemplateResponse(
        request=request,
        name="review_queue.html",
        context={
            "drafts": workbench["generic_drafts"],
            "workbench": workbench,
            "current_id": current,
            "rejection_categories": REJECTION_CATEGORIES,
            "unvalidated_evidence": unvalidated_auto_captured_evidence(),
            "entities": entities,
            "scanner": build_scanner_summary(
                inbox_dir=INBOX_DIR,
                drafts=drafts,
                published=repositories.evidence.list(),
                transcript_readiness=load_publication_transcript_readiness(INBOX_DIR),
            ),
            "authoring_mode": AUTHORING_MODE,
            "return_to": request.query_params.get("return_to") or "",
        },
    )


def _default_review_values(draft: dict[str, Any]) -> dict[str, Any]:
    enrichment = draft.get("ai_enrichment") or {}
    concise = (enrichment.get("concise_summary") or "").strip()
    why = (draft.get("why_it_matters") or enrichment.get("why_it_matters") or "").strip()
    summary = (draft.get("summary") or "").strip()
    publisher = (draft.get("publisher_description") or "").strip()
    if concise and (not summary or summary == publisher):
        summary = concise
    tags = list(draft.get("tags") or [])
    for tag in enrichment.get("suggested_tags") or []:
        if tag and tag not in tags:
            tags.append(tag)
    berries = list(draft.get("berry_ids") or [])
    for berry_id in ([] if draft.get("catalog_handoff") else enrichment.get("suggested_berry_ids") or []):
        if berry_id and berry_id not in berries:
            berries.append(berry_id)
    saved_values = draft.get("publication_review_values") or {}
    saved_varieties = saved_values.get("varieties") if isinstance(saved_values, dict) else None
    return {
        "title": decode_html_text(draft.get("title", "")),
        "source_type": draft.get("source_type", ""),
        "source_name": draft.get("source_name", ""),
        "source_url": draft.get("source_url", ""),
        "published_date": draft.get("published_date") or "",
        "captured_date": draft.get("captured_date", ""),
        "summary": decode_html_text(summary),
        "why_it_matters": decode_html_text(why),
        "tags": ", ".join(tags),
        "companies": ", ".join(draft.get("suggested_competitors", [])),
        "varieties": saved_varieties if isinstance(saved_varieties, str) else ", ".join(draft.get("suggested_varieties", [])),
        "varieties_reviewed": isinstance(saved_varieties, str),
        "retailers": ", ".join(draft.get("suggested_retailers", [])),
        "geographies": ", ".join(draft.get("suggested_geographies", [])),
        "berries": berries,
        "strategic_questions": "",
        "reviewer": "",
        "facts": [{"statement": "", "classification": "fact", "confidence": "medium"} for _ in range(NUM_FACT_ROWS)],
        "relationships": [
            {"subject": "", "predicate": RELATIONSHIP_PREDICATES[0], "object": "", "effective_date": ""}
            for _ in range(NUM_RELATIONSHIP_ROWS)
        ],
        "priority": {dim: {"level": "none", "rationale": ""} for dim in PRIORITY_DIMENSIONS},
    }


def _review_context(
    draft: dict[str, Any],
    values: dict[str, Any],
    error: str | None,
    *,
    return_to: str = "/review",
    publish_outcome: str | None = None,
    conflicts: list[str] | None = None,
) -> dict[str, Any]:
    repositories = get_repositories(DATA_DIR, SCHEMAS_DIR)
    parent = repositories.evidence.get(draft.get("parent_evidence_id")) if draft.get("parent_evidence_id") else None
    entities = {record["id"]: record for record in repositories.entities.list() if record.get("id")}
    if draft.get("evidence_role") == "atomic_evidence":
        field_by_type = {
            "company": "companies",
            "variety": "varieties",
            "retailer": "retailers",
            "geography": "geographies",
        }
        linked_by_field: dict[str, list[str]] = {value: [] for value in field_by_type.values()}
        for entity_id in draft.get("entity_ids") or []:
            entity = entities.get(entity_id) or {}
            field_name = field_by_type.get(entity.get("entity_type"))
            if field_name:
                linked_by_field[field_name].append(entity.get("name", entity_id))
        for field_name, names in linked_by_field.items():
            if names and not values.get(field_name):
                values[field_name] = ", ".join(names)
    elif draft.get("evidence_role") == "publication_artifact":
        def _names(ids: list[str], entity_type: str | None = None) -> list[str]:
            names: list[str] = []
            for entity_id in ids:
                entity = entities.get(entity_id) or {}
                if entity_type and entity.get("entity_type") != entity_type:
                    continue
                name = entity.get("name")
                if name and name not in names:
                    names.append(name)
            return names

        if not values.get("companies"):
            values["companies"] = ", ".join(_names(list(draft.get("entity_ids") or []), "company"))
        if not values.get("geographies"):
            values["geographies"] = ", ".join(
                _names(list(draft.get("geography_ids") or []) + list(draft.get("entity_ids") or []), "geography")
            )
        if not values.get("varieties") and not values.get("varieties_reviewed"):
            values["varieties"] = ", ".join(_names(list(draft.get("entity_ids") or []), "variety"))
        if not values.get("retailers"):
            values["retailers"] = ", ".join(_names(list(draft.get("entity_ids") or []), "retailer"))
    transcript_readiness = None
    if draft.get("evidence_role") == "publication_artifact":
        transcript_readiness = load_publication_transcript_readiness(INBOX_DIR).get(
            draft["id"], unknown_transcript_readiness()
        )
        transcript_readiness["analyst_label"] = analyst_transcript_label(transcript_readiness)
    trusted_existing = None
    if draft.get("id"):
        trusted_existing = repositories.evidence.get(draft["id"])
    publication_card = None
    publication_dossier = None
    if draft.get("evidence_role") == "publication_artifact":
        presentation = deepcopy(draft)
        presentation["transcript_readiness"] = transcript_readiness or unknown_transcript_readiness()
        attach_publication_card(presentation, entities=entities, berry_labels=BERRIES)
        publication_card = presentation.get("card")
        publication_dossier = build_publication_review_dossier(
            draft,
            entities=entities,
            berry_labels=BERRIES,
            sources=load_sources(),
        )
        checked_scope = {key: deepcopy(values.get(key)) for key in ("berries", "varieties")} if draft.get("catalog_handoff") else None
        values = apply_dossier_prefill(values, publication_dossier)
        if checked_scope is not None:
            values.update(checked_scope)
    return {
        "draft": draft,
        "parent": parent,
        "linked_entities": [entities[value] for value in (draft.get("entity_ids") or []) if value in entities],
        "locator_label": format_locator(draft.get("artifact_locator")),
        "duplicates": find_possible_duplicates(values["title"] or draft.get("title", ""), exclude_id=draft["id"]),
        "berries": BERRIES,
        "predicates": RELATIONSHIP_PREDICATES,
        "fact_classifications": FACT_CLASSIFICATIONS,
        "fact_confidence_levels": FACT_CONFIDENCE_LEVELS,
        "num_fact_rows": NUM_FACT_ROWS,
        "num_relationship_rows": NUM_RELATIONSHIP_ROWS,
        "priority_dimensions": PRIORITY_DIMENSIONS,
        "priority_levels": PRIORITY_LEVELS,
        "values": values,
        "error": error,
        "authoring_mode": AUTHORING_MODE,
        "return_to": _safe_review_return(return_to),
        "rejection_categories": REJECTION_CATEGORIES,
        "transcript_readiness": transcript_readiness,
        "publish_outcome": publish_outcome,
        "conflicts": conflicts or [],
        "trusted_existing": trusted_existing,
        "publication_card": publication_card,
        "publication_dossier": publication_dossier,
        "next_draft_id": adjacent_publication_draft_id(draft.get("id") or ""),
        "prev_draft_id": adjacent_publication_draft_id(draft.get("id") or "", step=-1),
    }


@app.get("/review/{draft_id}", response_class=HTMLResponse)
def review_form(request: Request, draft_id: str) -> Response:
    draft = get_draft(draft_id)
    if draft is None:
        if get_repositories(DATA_DIR, SCHEMAS_DIR).evidence.get(draft_id) is not None:
            return RedirectResponse(url=f"/evidence/{quote(draft_id, safe='')}", status_code=302)
        raise HTTPException(status_code=404, detail="Draft not found")
    return templates.TemplateResponse(
        request=request,
        name="review.html",
        context=_review_context(
            draft,
            _default_review_values(draft),
            None,
            return_to=request.query_params.get("return_to", "/review"),
        ),
    )


@app.post("/review/{draft_id}/publish", response_model=None)
async def review_publish(request: Request, draft_id: str) -> HTMLResponse | RedirectResponse:
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Publishing is only available in authoring mode")

    draft = get_draft(draft_id)
    if draft is None:
        raise HTTPException(status_code=404, detail="Draft not found")
    if draft.get("status") == "rejected":
        raise HTTPException(status_code=400, detail="Rejected drafts cannot be published")

    form = await request.form()

    if draft.get("catalog_handoff"):
        from app.personal_digest_routes import require_edit
        from app.services.variety_catalog_handoff import validate_handoff
        require_edit(request)
        handoff = draft["catalog_handoff"]
        candidate, varieties_current = _catalog_intake_candidate(handoff["candidate_id"])
        try:
            validate_handoff(candidate, varieties_current, handoff["decision_digest"])
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from exc

    def field(name: str, default: str = "") -> str:
        value = form.get(name, default)
        return value if isinstance(value, str) else default

    title = field("title").strip()
    source_type = field("source_type").strip() or draft.get("source_type", "article")
    source_name = field("source_name").strip()
    source_url = field("source_url").strip()
    published_date = field("published_date").strip() or None
    captured_date = field("captured_date").strip() or draft.get("captured_date", date.today().isoformat())
    summary = field("summary").strip()
    why_it_matters = field("why_it_matters").strip()
    tags = split_list(field("tags"))
    companies = split_list(field("companies"))
    varieties = split_list(field("varieties"))
    retailers = split_list(field("retailers"))
    geographies = split_list(field("geographies"))
    strategic_question_text = split_list(field("strategic_questions"))
    reviewer = field("reviewer").strip()
    return_to = _safe_review_return(field("return_to"), fallback="")
    selected_berries = [b for b in form.getlist("berries") if isinstance(b, str)]
    if draft.get("catalog_handoff"):
        from app.services.map_regions import public_source_url
        if varieties != [candidate["candidate_name"]] or selected_berries != [candidate["berry_id"]]:
            raise HTTPException(400, "Keep this review scoped to the checked variety name and berry. Return to identity review to change them.")
        if not public_source_url(source_url):
            raise HTTPException(400, "Provide a public source URL for this variety")
    if draft.get("evidence_role") == "atomic_evidence" and summary:
        title = summary[:160]
        # Reviewers may edit the proposed statement and supported links, but
        # the publication/transcript lineage is not form-editable.
        source_type = draft.get("source_type", source_type)
        source_name = draft.get("source_name", source_name)
        source_url = draft.get("source_url", source_url)
        published_date = draft.get("published_date")
        captured_date = draft.get("captured_date", captured_date)
        why_it_matters = draft.get("why_it_matters", "")
        tags = list(draft.get("tags") or [])

    facts_input = []
    for i in range(1, NUM_FACT_ROWS + 1):
        statement = field(f"fact_statement_{i}").strip()
        if statement:
            facts_input.append(
                {
                    "statement": statement,
                    "classification": field(f"fact_classification_{i}", "fact"),
                    "confidence": field(f"fact_confidence_{i}", "medium"),
                }
            )

    relationships_input = []
    for i in range(1, NUM_RELATIONSHIP_ROWS + 1):
        subject = field(f"rel_subject_{i}").strip()
        obj = field(f"rel_object_{i}").strip()
        if subject and obj:
            relationships_input.append(
                {
                    "subject": subject,
                    "predicate": field(f"rel_predicate_{i}", RELATIONSHIP_PREDICATES[0]),
                    "object": obj,
                    "effective_date": field(f"rel_effective_date_{i}").strip() or None,
                }
            )

    priority = {
        dim: {
            "level": field(f"priority_{dim}_level", "none"),
            "rationale": field(f"priority_{dim}_rationale").strip(),
        }
        for dim in PRIORITY_DIMENSIONS
    }
    if draft.get("evidence_role") == "atomic_evidence":
        priority = deepcopy(draft.get("priority") or priority)

    values = {
        "title": title,
        "source_type": source_type,
        "source_name": source_name,
        "source_url": source_url,
        "published_date": published_date or "",
        "captured_date": captured_date,
        "summary": summary,
        "why_it_matters": why_it_matters,
        "tags": field("tags"),
        "companies": field("companies"),
        "varieties": field("varieties"),
        "varieties_reviewed": True,
        "retailers": field("retailers"),
        "geographies": field("geographies"),
        "berries": selected_berries,
        "strategic_questions": field("strategic_questions"),
        "reviewer": reviewer,
        "facts": [
            {
                "statement": field(f"fact_statement_{i}"),
                "classification": field(f"fact_classification_{i}", "fact"),
                "confidence": field(f"fact_confidence_{i}", "medium"),
            }
            for i in range(1, NUM_FACT_ROWS + 1)
        ],
        "relationships": [
            {
                "subject": field(f"rel_subject_{i}"),
                "predicate": field(f"rel_predicate_{i}", RELATIONSHIP_PREDICATES[0]),
                "object": field(f"rel_object_{i}"),
                "effective_date": field(f"rel_effective_date_{i}"),
            }
            for i in range(1, NUM_RELATIONSHIP_ROWS + 1)
        ],
        "priority": priority,
    }

    errors: list[str] = []
    if not title:
        errors.append("Title is required.")
    if not summary:
        errors.append("Summary is required.")
    if not reviewer:
        errors.append("Reviewer is required.")
    for dim in PRIORITY_DIMENSIONS:
        if priority[dim]["level"] != "none" and not priority[dim]["rationale"]:
            errors.append(f"A rationale is required for {dim.replace('_', ' ')} priority.")

    all_entity_names_by_type = {
        "company": companies,
        "variety": varieties,
        "retailer": retailers,
        "geography": geographies,
    }
    linked_names = {name for names in all_entity_names_by_type.values() for name in names}
    for rel in relationships_input:
        if rel["subject"] not in linked_names:
            errors.append(f"Relationship subject '{rel['subject']}' must match a linked company, variety, retailer, or geography name above.")
        if rel["object"] not in linked_names:
            errors.append(f"Relationship object '{rel['object']}' must match a linked company, variety, retailer, or geography name above.")

    if errors:
        return templates.TemplateResponse(
            request=request,
            name="review.html",
            context=_review_context(draft, values, " ".join(errors), return_to=return_to or "/review"),
            status_code=400,
        )

    # Persistence orchestration (entity match/create/update, Facts,
    # Relationships, Evidence, the transactional boundary, and the
    # Draft-success handoff) lives in ReviewPublishService, not here -- see
    # app/services/review_publish.py. This route stays limited to HTTP
    # concerns: parsing the form (above) and turning the service's result
    # into a response (below).
    service = _review_publish_service()
    editable_entity_types = {"company", "variety", "retailer", "geography"}
    entity_index_for_preservation = {
        entity["id"]: entity for entity in get_repositories(DATA_DIR, SCHEMAS_DIR).entities.list()
        if entity.get("id")
    }
    preserved_entity_ids = [
        entity_id for entity_id in (draft.get("entity_ids") or [])
        if (entity_index_for_preservation.get(entity_id) or {}).get("entity_type") not in editable_entity_types
    ]
    try:
        result = service.publish(
            PublishRequest(
                draft=draft,
                draft_id=draft_id,
                title=title,
                source_type=source_type,
                source_name=source_name,
                source_url=source_url,
                published_date=published_date,
                captured_date=captured_date,
                summary=summary,
                why_it_matters=why_it_matters,
                tags=tags,
                selected_berries=selected_berries,
                all_entity_names_by_type=all_entity_names_by_type,
                facts_input=facts_input,
                relationships_input=relationships_input,
                priority=priority,
                strategic_question_text=strategic_question_text,
                reviewer=reviewer,
                existing_entity_ids=preserved_entity_ids,
                catalog_variety_scope=(candidate["candidate_name"], candidate["berry_id"]) if draft.get("catalog_handoff") else None,
            )
        )
    except DuplicateRecord:
        return templates.TemplateResponse(
            request=request,
            name="review.html",
            context=_review_context(
                draft,
                values,
                "This id already exists as a trusted publication. The trusted record was not changed.",
                return_to=return_to or "/review",
                publish_outcome="conflict",
                conflicts=[f"a trusted record with id {draft_id!r} already exists"],
            ),
            status_code=409,
        )

    advance = field("advance").strip() == "next" and not is_session_return(return_to)
    next_id = adjacent_publication_draft_id(draft_id) if advance else None

    if result.outcome == "conflict":
        return templates.TemplateResponse(
            request=request,
            name="review.html",
            context=_review_context(
                draft,
                values,
                "This id already exists as a trusted publication with conflicting identity fields. The trusted record was not changed.",
                return_to=return_to or "/review",
                publish_outcome="conflict",
                conflicts=result.conflicts,
            ),
            status_code=409,
        )

    if result.outcome == "already_published":
        if next_id:
            return RedirectResponse(url=f"/review/{next_id}", status_code=303)
        remaining = get_draft(draft_id)
        if remaining is None:
            return RedirectResponse(url=return_to or f"/evidence/{result.evidence_id}", status_code=303)
        return templates.TemplateResponse(
            request=request,
            name="review.html",
            context=_review_context(
                remaining,
                values,
                None,
                return_to=return_to or "/review",
                publish_outcome="already_published",
            ),
            status_code=200,
        )

    if not result.ok:
        return templates.TemplateResponse(
            request=request,
            name="review.html",
            context=_review_context(
                draft,
                values,
                "This record could not be published: " + "; ".join(result.schema_errors),
                return_to=return_to or "/review",
            ),
            status_code=400,
        )

    # Trusted Evidence Semantics Repair V1: an ordinary Publication that
    # published with no analyst-supplied Facts is an APPROVED SOURCE, not
    # yet TRUSTED EVIDENCE -- send the analyst straight to the second,
    # distinct claim-approval decision rather than silently treating
    # "source approved" as "claim approved". Takes priority over the
    # advance-to-next-draft convenience; the claim-review screen has its
    # own return_to plumbing back into that flow. Publications where the
    # analyst already supplied Facts via the advanced form (facts_input
    # non-empty) already satisfy the claim requirement -- no extra stop.
    if draft.get("evidence_role") == "publication_artifact" and not facts_input:
        # Source approval is the first gate. Return this source-bound research
        # handoff to its explicit structured claim review, without creating a
        # summary-derived Fact or weakening the separate proposition decision.
        if return_to and urlsplit(return_to).path.startswith("/variety-plantings/"):
            return RedirectResponse(url=_safe_review_return(return_to), status_code=303)
        claim_return = f"/review/{next_id}" if next_id else (return_to or "/pending")
        return RedirectResponse(
            url=f"/review/{result.evidence_id}/claim?return_to={quote(claim_return, safe='')}",
            status_code=303,
        )

    if next_id:
        return RedirectResponse(url=f"/review/{next_id}", status_code=303)
    return RedirectResponse(url=return_to or f"/evidence/{result.evidence_id}", status_code=303)


@app.get("/review/{evidence_id}/claim", response_class=HTMLResponse)
def review_claim_form(request: Request, evidence_id: str) -> HTMLResponse:
    """Trusted Evidence Semantics Repair V1 -- the second, distinct trust
    decision, kept separate from Publication approval. GET never mutates:
    shows the machine-prepared candidate proposition (built from the
    source draft before it was deleted -- see review_publish.py) beside
    the approved-source excerpt, for an explicit Approve / Edit & Approve
    / Reject."""
    repos = get_repositories(DATA_DIR, SCHEMAS_DIR)
    evidence = repos.evidence.get(evidence_id)
    if evidence is None:
        raise HTTPException(status_code=404, detail="Evidence record not found")
    if evidence.get("evidence_role") != "publication_artifact":
        raise HTTPException(status_code=400, detail="Claim review only applies to Publication-derived Evidence")
    pending_claim = evidence.get("pending_claim") or {}
    reviewer = session_username(request) or review_username() or ""
    return templates.TemplateResponse(
        request=request,
        name="claim_review.html",
        context={
            "evidence": evidence,
            "candidate_statement": pending_claim.get("candidate_statement", ""),
            "origin": pending_claim.get("origin", ORIGIN_PUBLICATION_PROSE),
            "trust_tier": evidence_trust_tier(evidence),
            "trust_tier_label": trust_tier_label(evidence),
            "reviewer": reviewer,
            "authoring_mode": AUTHORING_MODE,
            "static_build": False,
            "return_to": request.query_params.get("return_to", "/pending"),
        },
    )


@app.post("/review/{evidence_id}/claim/approve")
def review_claim_approve(
    evidence_id: str,
    statement: str = Form(...),
    proposed_statement: str = Form(""),
    classification: str = Form("fact"),
    confidence: str = Form("medium"),
    reviewer: str = Form(""),
    origin: str = Form(ORIGIN_PUBLICATION_PROSE),
    return_to: str = Form("/pending"),
) -> RedirectResponse:
    """Creates the explicit, analyst-approved factual Fact this Publication
    was missing -- the only action that moves a record from APPROVED
    SOURCE to TRUSTED EVIDENCE. Reuses the Fact schema and review_events
    audit trail unchanged; never creates a second Evidence record."""
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Claim approval is only available in authoring mode")
    if not statement.strip() or not reviewer.strip():
        raise HTTPException(status_code=400, detail="A factual statement and reviewer are required")
    result = _review_publish_service().approve_claim(
        ApproveClaimRequest(
            evidence_id=evidence_id,
            statement=statement.strip(),
            proposed_statement=proposed_statement,
            classification=classification if classification in FACT_CLASSIFICATIONS else "fact",
            confidence=confidence if confidence in FACT_CONFIDENCE_LEVELS else "medium",
            reviewer=reviewer.strip(),
            origin=origin or ORIGIN_PUBLICATION_PROSE,
        )
    )
    if not result.ok:
        raise HTTPException(status_code=400, detail="Claim could not be approved: " + "; ".join(result.schema_errors))
    return RedirectResponse(url=_safe_review_return(return_to), status_code=303)


@app.post("/review/{evidence_id}/claim/reject")
def review_claim_reject(
    evidence_id: str,
    reviewer: str = Form(""),
    reason: str = Form("No distinct factual claim approved"),
    return_to: str = Form("/pending"),
) -> RedirectResponse:
    """Records that no claim was approved this pass -- the source stays a
    published, APPROVED SOURCE Publication; it simply never becomes
    TRUSTED EVIDENCE without a later claim approval. Never rejects or
    deletes the source Publication itself."""
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Claim review is only available in authoring mode")
    if not reviewer.strip():
        raise HTTPException(status_code=400, detail="Reviewer is required")
    repos = get_repositories(DATA_DIR, SCHEMAS_DIR)
    if repos.evidence.get(evidence_id) is None:
        raise HTTPException(status_code=404, detail="Evidence record not found")
    _review_publish_service().reject_claim(evidence_id=evidence_id, reviewer=reviewer.strip(), reason=reason.strip())
    return RedirectResponse(url=_safe_review_return(return_to), status_code=303)


@app.post("/review/{draft_id}/approve-atomic")
def review_approve_atomic(
    draft_id: str,
    reviewer: str = Form(""),
    confirm_individual_review: bool = Form(False),
    return_to: str = Form("/review"),
) -> RedirectResponse:
    """Compact approval action that reuses the normal publish transaction."""
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Publishing is only available in authoring mode")
    draft = get_draft(draft_id)
    if draft is None:
        raise HTTPException(status_code=404, detail="Draft not found")
    if draft.get("evidence_role") != "atomic_evidence" or draft.get("status") == "rejected":
        raise HTTPException(status_code=400, detail="Compact approval is only available for pending atomic Evidence")
    if not reviewer.strip() or not confirm_individual_review:
        raise HTTPException(status_code=400, detail="Reviewer and individual-review confirmation are required")
    priority = draft.get("priority") or {
        dimension: {"level": "none", "rationale": ""} for dimension in PRIORITY_DIMENSIONS
    }
    result = _review_publish_service().publish(
        PublishRequest(
            draft=draft,
            draft_id=draft_id,
            title=(draft.get("summary") or draft.get("title") or "")[:160],
            source_type=draft.get("source_type", ""),
            source_name=draft.get("source_name", ""),
            source_url=draft.get("source_url", ""),
            published_date=draft.get("published_date"),
            captured_date=draft.get("captured_date") or date.today().isoformat(),
            summary=draft.get("summary") or draft.get("title") or "",
            why_it_matters=draft.get("why_it_matters", ""),
            tags=list(draft.get("tags") or []),
            selected_berries=list(draft.get("berry_ids") or []),
            all_entity_names_by_type={},
            facts_input=[],
            relationships_input=[],
            priority=priority,
            strategic_question_text=[],
            reviewer=reviewer.strip(),
            existing_entity_ids=list(dict.fromkeys(draft.get("entity_ids") or [])),
        )
    )
    if not result.ok:
        raise HTTPException(status_code=400, detail="Atomic Evidence could not be published: " + "; ".join(result.schema_errors))
    return RedirectResponse(url=_safe_review_return(return_to), status_code=303)


@app.post("/review/{draft_id}/save", response_model=None)
async def review_save(request: Request, draft_id: str) -> HTMLResponse | RedirectResponse:
    """Persist reviewer edits on the untrusted draft without publishing."""

    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Saving drafts is only available in authoring mode")
    draft = get_draft(draft_id)
    if draft is None:
        raise HTTPException(status_code=404, detail="Draft not found")
    if draft.get("status") == "rejected":
        raise HTTPException(status_code=400, detail="Rejected drafts cannot be edited")
    form = await request.form()

    def field(name: str, default: str = "") -> str:
        value = form.get(name, default)
        return value if isinstance(value, str) else default

    draft["title"] = field("title").strip() or draft.get("title")
    draft["summary"] = field("summary").strip() or draft.get("summary")
    draft["why_it_matters"] = field("why_it_matters").strip()
    draft["tags"] = split_list(field("tags"))
    if draft.get("evidence_role") != "atomic_evidence" and "varieties" in form:
        saved_values = draft.get("publication_review_values")
        saved_values = dict(saved_values) if isinstance(saved_values, dict) else {}
        saved_values["varieties"] = field("varieties").strip()
        draft["publication_review_values"] = saved_values
    berries = [value for value in form.getlist("berries") if isinstance(value, str)]
    if berries:
        draft["berry_ids"] = berries
    save_draft(draft, review_update=True)
    return_to = _safe_review_return(field("return_to"), fallback=f"/review/{draft_id}")
    if is_session_return(return_to):
        return RedirectResponse(
            url=f"/review/{draft_id}?return_to={quote(CONTINUE_PATH, safe='')}",
            status_code=303,
        )
    if field("advance").strip() == "next":
        next_id = adjacent_publication_draft_id(draft_id)
        if next_id:
            return RedirectResponse(url=f"/review/{next_id}", status_code=303)
    return RedirectResponse(url=return_to, status_code=303)


@app.post("/review/{draft_id}/reject")
def review_reject(
    draft_id: str,
    reviewer: str = Form(""),
    rejection_reason: str = Form(""),
    rejection_category: str = Form("other"),
    return_to: str = Form("/review"),
    advance: str = Form(""),
) -> RedirectResponse:
    """Record an independent human rejection without publishing Evidence.

    Rejected proposals stay in inbox as audit material but leave the active
    queue. No parent artifact, sibling proposal, Entity, Fact, or trusted
    Evidence record is changed.
    """
    if not AUTHORING_MODE:
        raise HTTPException(status_code=403, detail="Rejecting drafts is only available in authoring mode")
    draft = get_draft(draft_id)
    if draft is None:
        raise HTTPException(status_code=404, detail="Draft not found")
    if not reviewer.strip() or not rejection_reason.strip():
        raise HTTPException(status_code=400, detail="Reviewer and rejection reason are required")
    if rejection_category not in REJECTION_CATEGORIES:
        raise HTTPException(status_code=400, detail="Rejection category is invalid")
    if draft.get("review_state") == "rejected" or draft.get("status") == "rejected":
        return RedirectResponse(url=_safe_review_return(return_to), status_code=303)
    repositories = get_repositories(DATA_DIR, SCHEMAS_DIR)
    source = repositories.sources.get(draft.get("source_id")) if draft.get("source_id") else None
    event = append_review_event(
        INBOX_DIR, workflow="publication_review", object_id=draft_id,
        object_type="publication_draft", action="reject",
        prior_state=str(draft.get("review_state") or draft.get("status") or "pending"),
        new_state="rejected", actor=reviewer.strip(), subject=draft, source=source,
        reason_category=rejection_category,
    )
    draft.update(
        {
            "status": "rejected",
            "review_state": "rejected",
            "reviewed_by": reviewer.strip(),
            "reviewed_at": str(event.event["occurred_at"])[:10],
            "rejection_reason": rejection_reason.strip(),
            "rejection_category": rejection_category,
            "review_outcome": {
                "decision": "rejected",
                "edited_before_approval": False,
                "original_normalized_statement": draft.get("summary") or draft.get("title") or "",
            },
        }
    )
    try:
        save_draft(draft, review_update=True)
    except Exception:
        remove_created_event(event)
        raise
    safe_return = _safe_review_return(return_to)
    if is_session_return(safe_return):
        return RedirectResponse(url=safe_return, status_code=303)
    if advance.strip() == "next":
        next_id = adjacent_publication_draft_id(draft_id)
        if next_id:
            return RedirectResponse(url=f"/review/{next_id}", status_code=303)
    return RedirectResponse(url=safe_return, status_code=303)


@app.get("/api/feed")
def api_feed(
    q: str | None = None,
    berry: str | None = None,
    source: str | None = None,
    priority: str | None = None,
    competitor: str | None = None,
    geography: str | None = None,
    region: str | None = None,
    media_format: str | None = None,
) -> list[dict[str, Any]]:
    return filter_evidence(
        unified_information(),
        q=q, berry=berry, source=source, priority=priority,
        competitor=competitor, geography=geography, region=region,
        media_format=media_format,
    )


@app.get("/api/entities/{entity_type}/{entity_id}")
def api_entity_detail(entity_type: str, entity_id: str) -> dict[str, Any]:
    for entity in all_entities():
        if entity.get("id") == entity_id and entity.get("entity_type") == entity_type:
            return entity
    raise HTTPException(status_code=404, detail="Entity record not found")


@app.get("/api/search")
def api_search(q: str = "") -> dict[str, Any]:
    needle = q.strip().lower()
    evidence_matches = filter_evidence(unified_information(), q=needle) if needle else []
    entity_matches = [
        e
        for e in all_entities()
        if needle
        and text_matches(
            needle,
            " ".join([e.get("name", ""), " ".join(e.get("aliases", [])), e.get("description", "")]),
        )
    ]
    return {"evidence": evidence_matches, "entities": entity_matches}


def _search_index_key(*, include_private: bool) -> tuple[Any, ...]:
    parts: list[Any] = [
        include_private,
        _json_folder_sig(DATA_DIR / "evidence"),
        _json_folder_sig(DATA_DIR / "signals"),
        _json_folder_sig(DATA_DIR / "assessments"),
        _json_folder_sig(DATA_DIR / "strategic-questions"),
        _path_sig(DATA_DIR / "configuration" / "sources.json"),
        _json_tree_sig(DATA_DIR / "entities"),
        _json_tree_sig(DATA_DIR / "relationships"),
        _json_folder_sig(DATA_DIR / "learn" / "concepts"),
    ]
    if include_private:
        parts.extend(
            [
                _json_folder_sig(INBOX_DIR / "evidence"),
                _json_folder_sig(INBOX_DIR / "signal_candidates"),
                _json_folder_sig(INBOX_DIR / "feed_first_live"),
                _json_folder_sig(INBOX_DIR / "news_packets" / "captures"),
            ]
        )
    return tuple(parts)


def _search_pools(*, include_private: bool) -> SearchPools:
    inventory = unified_information(include_private=include_private)
    return SearchPools(
        evidence=inventory,
        entities=all_entities(),
        relationships=all_relationships(),
        sources=load_sources(),
        signals=all_signals(),
        assessments=all_assessments(),
        strategic_questions=load_strategic_questions(),
        pending_drafts=[row for row in inventory if row.get("_catalog_origin") == "inbox"] if include_private else [],
        signal_candidates=load_candidates(INBOX_DIR) if include_private else [],
        identity_redirects=identity_redirects(),
        learn_concepts=learn_all_concepts(),
    )


def _cached_search_documents(*, include_private: bool):
    key = _search_index_key(include_private=include_private)
    cached = _SEARCH_DOC_CACHE.copy()
    if cached["key"] == key and cached["docs"] is not None:
        return cached["docs"]
    docs = build_search_documents(
        _search_pools(include_private=include_private),
        include_private=include_private,
    )
    _SEARCH_DOC_CACHE.update(key=key, docs=docs)
    return docs


def run_global_search(
    query: str,
    *,
    berry: str = "global",
    include_private: bool = False,
    include_global: bool = True,
    limit_per_group: int = GROUP_CAP_DEFAULT,
    sort: str = "newest",
) -> dict[str, Any]:
    started = time.perf_counter()
    include_private = include_private and AUTHORING_MODE
    payload = search_documents(
        _cached_search_documents(include_private=include_private),
        query,
        berry=berry,
        include_private=include_private,
        include_global=include_global,
        limit_per_group=limit_per_group,
        sort=sort,
    )
    payload["elapsed_ms"] = round((time.perf_counter() - started) * 1000, 2)
    return payload


@app.get("/search", response_class=HTMLResponse)
def global_search_page(
    request: Request,
    q: str = "",
    berry: str | None = None,
    include_global: str | None = None,
    sort: str = "relevance",
) -> HTMLResponse:
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    berry_id = parse_berry(berry or ui.get("berry"), BERRIES)
    broaden = str(include_global or "1").strip() not in {"0", "false", "no"}
    sort_mode = sort if sort in {"newest", "relevance"} else "relevance"
    results = run_global_search(
        q,
        berry=berry_id,
        include_private=True,
        include_global=broaden,
        limit_per_group=25,
        sort=sort_mode,
    )
    from app.services.topic_retrieval import plan_query
    from app.services.variety_season import season_preview, season_query_crop

    season_crop = None
    season_rows = []
    if not results.get("error"):
        plan = plan_query(q)
        season_crop = season_query_crop(plan, berry_id)
        if results.get("blackberry_season"):
            season_rows = season_preview(DATA_DIR, plan)
    return templates.TemplateResponse(
        request=request,
        name="search.html",
        context={
            "search_query": q,
            "search_results": results,
            "search_season_rows": season_rows,
            "search_season_crop": season_crop,
            "search_season_crop_label": BERRIES.get(season_crop, ""),
            "search_berry": berry_id,
            "search_berry_label": BERRIES.get(berry_id, ""),
            "search_include_global": broaden,
            "search_sort": sort_mode,
            "authoring_mode": AUTHORING_MODE,
        },
    )


@app.get("/api/search/global")
def api_global_search(
    request: Request,
    q: str = "",
    berry: str = "",
    include_global: str = "1",
    include_private: str = "1",
    limit: int = GROUP_CAP_DEFAULT,
    sort: str = "newest",
) -> dict[str, Any]:
    ui = read_ui_context(request, BERRIES, inbox_dir=INBOX_DIR)
    berry_id = parse_berry(berry or ui.get("berry"), BERRIES)
    private = str(include_private).strip() not in {"0", "false", "no"}
    broaden = str(include_global).strip() not in {"0", "false", "no"}
    cap = max(1, min(int(limit or GROUP_CAP_DEFAULT), 25))
    sort_mode = sort if sort in {"newest", "relevance"} else "newest"
    return run_global_search(
        q,
        berry=berry_id,
        include_private=private,
        include_global=broaden,
        limit_per_group=cap,
        sort=sort_mode,
    )

# Consolidated private reading workspace; legacy queue routes remain compatible.
from app.personal_digest_routes import router as personal_digest_router
app.include_router(personal_digest_router)
from app.viewer_export_routes import router as viewer_export_router
app.include_router(viewer_export_router)
from app.company_news_routes import router as company_news_router
app.include_router(company_news_router)
from app.news_packet_routes import router as news_packet_router
app.include_router(news_packet_router)
from app.variety_seed_routes import router as variety_seed_router
app.include_router(variety_seed_router)
from app.news_workspace_routes import router as news_workspace_router
app.include_router(news_workspace_router)
from app.map_statistics_routes import router as map_statistics_router
app.include_router(map_statistics_router)
from app.map_market_research_routes import router as map_market_research_router
app.include_router(map_market_research_router)

from app.map_region_routes import router as map_region_router
app.include_router(map_region_router)
from app.company_routes import router as company_router
app.include_router(company_router)
from app.company_report_routes import router as company_report_router
app.include_router(company_report_router)
from app.variety_photo_routes import router as variety_photo_router
app.include_router(variety_photo_router)
from app.variety_catalog_routes import router as variety_catalog_router
app.include_router(variety_catalog_router)
from app.landscape_routes import router as landscape_router
app.include_router(landscape_router)
from app.landscape_explorer_routes import router as landscape_explorer_router
app.include_router(landscape_explorer_router)
from app.berry_landscape_routes import router as berry_landscape_router
app.include_router(berry_landscape_router)
from app.berry_strategy_routes import router as berry_strategy_router
app.include_router(berry_strategy_router)
from app.social_routes import router as social_router
app.include_router(social_router)
from app.brand_media_routes import router as brand_media_router
app.include_router(brand_media_router)
from app.learn_routes import router as learn_router
app.include_router(learn_router)
from app.monitor_routes import router as monitor_router
app.include_router(monitor_router)

from app.living_workspace_routes import router as living_workspace_router
app.include_router(living_workspace_router)
from app.competitive_routes import router as competitive_router
app.include_router(competitive_router)
from app.global_watchlist_routes import router as global_watchlist_router
app.include_router(global_watchlist_router)
from app.variety_research_routes import router as variety_research_router
app.include_router(variety_research_router)
from app.experience_routes import router as experience_router
app.include_router(experience_router)
from app.investigation_routes import router as investigation_router
app.include_router(investigation_router)
from app.copilot_gateway import router as copilot_gateway_router
app.include_router(copilot_gateway_router)
from app.investigation_export_routes import router as investigation_export_router
app.include_router(investigation_export_router)
from app.experience_learning_routes import router as experience_learning_router
app.include_router(experience_learning_router)
