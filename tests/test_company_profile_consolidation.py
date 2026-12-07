from copy import deepcopy

from starlette.requests import Request

from app.services.company_profile_intelligence import build_profile_intelligence, build_profile_review_work, project_records


ENTITIES = {
    "company-new": {"id": "company-new", "name": "New Berries", "entity_type": "company"},
    "company-old": {"id": "company-old", "name": "Old Berries", "entity_type": "company"},
    "brand-related": {"id": "brand-related", "name": "Sweet Brand", "entity_type": "brand"},
}
REDIRECTS = {"company-old": "company-new"}


def _model(**kwargs):
    defaults = dict(entities=ENTITIES, redirects=REDIRECTS, sources=[], facts=[],
                    relationships=[], signals=[], assessments=[])
    return build_profile_intelligence("company-new", **{**defaults, **kwargs})


def test_profile_preserves_typed_records_and_provenance_across_explicit_aliases():
    sources = [
        {"id": "reviewed", "title": "Reviewed launch", "status": "published", "source_type": "company_press_release",
         "entity_ids": ["company-old"], "published_date": "2026-10-01", "source_name": "Company newsroom"},
        {"id": "candidate", "title": "Unreviewed interview", "status": "unreviewed", "source_type": "industry_podcast",
         "company_ids": ["company-old"], "published_date": "2026-11-01", "confidence": "low", "record_type": "publication_draft"},
        {"id": "excluded", "title": "Excluded association", "status": "published", "entity_ids": ["company-old"],
         "association_corrections": [{"field": "entity_ids", "entity_id": "company-old", "action": "exclude"}]},
        *[{"id": state, "status": state, "entity_ids": ["company-old"]} for state in ["archived", "rejected"]],
        {"id": "review-rejected", "status": "published", "review_state": "rejected", "entity_ids": ["company-old"]},
    ]
    relationships = [{"id": "rel-1", "subject_id": "company-old", "object_id": "brand-related", "predicate": "markets",
                      "status": "historical", "confidence": "low", "evidence_ids": ["reviewed"]},
                     {"id": "rel-2", "subject_id": "company-new", "object_id": "brand-related", "predicate": "markets",
                      "status": "disputed", "confidence": "medium", "evidence_ids": ["candidate"]}]
    facts = [{"id": "fact-1", "entity_ids": ["company-old"], "statement": "A recorded claim", "classification": "claim",
              "confidence": "low", "status": "disputed", "evidence_ids": ["reviewed"]}]
    signals = [{"id": "signal-1", "entity_ids": ["company-old"], "title": "A proposed signal", "status": "proposed"}]
    assessments = [{"id": "assessment-1", "entity_ids": ["company-old"], "title": "AI interpretation", "ai_proposed": True,
                    "confidence": "low", "created_at": "2026-11-03"}]
    before = deepcopy((sources, relationships, facts, signals, assessments))
    model = _model(sources=sources, relationships=relationships, facts=facts, signals=signals, assessments=assessments)
    assert [row["id"] for row in model["sources"]] == ["candidate", "reviewed"]
    assert model["sources"][0]["review_label"] == "Unreviewed"
    assert model["sources"][0]["source_type"] == "industry_podcast"
    assert model["sources"][1]["review_label"] == "Human reviewed"
    timeline = [*model["timeline"]["dated"], *model["timeline"]["undated"]]
    assert any(row["id"] == "reviewed" for row in timeline)
    candidate = next(row for row in timeline if row["id"] == "candidate")
    assert candidate["source_review_label"] == "Unreviewed" and candidate["source_status"] == "unreviewed"
    assert candidate["source_confidence"] == "low" and candidate["trust_label"] == "Unreviewed"
    assert candidate["source_record_type"] == "publication_draft"
    assert candidate["date"] == "2026-11-01" and candidate["date_basis"] == "published_date"
    assert candidate["reader_href"] == "/intelligence/candidate" and candidate["evidence_href"] == "/intelligence/candidate"
    assert {row["id"] for row in timeline}.isdisjoint({"excluded", "archived", "rejected", "review-rejected"})
    assert candidate["derived_items"][0]["relationship_status"] == "disputed"
    assert model["facts"][0]["classification"] == "claim"
    assert model["facts"][0]["status"] == "disputed"
    assert model["signals"][0]["status"] == "proposed"
    assert model["assessments"][0]["ai_proposed"] is True
    assert [(row["id"], row["status"], row["evidence_ids"]) for row in model["related"]] == [
        ("rel-1", "historical", ["reviewed"]), ("rel-2", "disputed", ["candidate"])]
    assert before == (sources, relationships, facts, signals, assessments)


def test_profile_does_not_create_parent_edges_or_merge_similarly_named_companies():
    rows = [{"id": "rel", "subject_id": "company-old", "object_id": "brand-related", "predicate": "trials"}]
    projected = project_records(rows, entities=ENTITIES, redirects={})
    assert projected == rows
    model = _model(sources=[{"id": "private", "title": "New Berries update", "status": "unreviewed", "entity_ids": []}])
    assert model["sources"] == []
    assert model["related"] == []


def test_legacy_profile_links_converge_and_preserve_context(monkeypatch):
    from app import main
    monkeypatch.setattr(main, "entity_index", lambda: ENTITIES)
    monkeypatch.setattr(main, "identity_redirects", lambda: REDIRECTS)
    for view in ("legacy", "dossier"):
        request = Request({"type": "http", "method": "GET", "path": "/entities/company/company-new", "headers": [],
                           "query_string": f"view={view}&berry=strawberry&return_to=%2Ftoday".encode()})
        response = main.entity_detail(request, "company", "company-new")
        assert response.status_code == 303
        assert response.headers["location"] == "/entities/company/company-new?berry=strawberry&return_to=%2Ftoday&tab=intelligence"
    request = Request({"type": "http", "method": "GET", "path": "/entities/company/company-old/portfolio", "headers": [],
                       "query_string": b"berry=strawberry"})
    response = main.company_portfolio_page(request, "company-old")
    assert response.status_code == 303
    assert response.headers["location"] == "/entities/company/company-new/portfolio?berry=strawberry"


def test_intelligence_template_exposes_stored_analysis_and_true_review_labels():
    from app import main
    from app.services.entity_dossier import build_dossier
    model = _model(sources=[{"id": "private", "title": "New cultivar interview", "status": "unreviewed",
                            "source_type": "industry_podcast", "entity_ids": ["company-old"]}],
                   assessments=[{"id": "assessment", "title": "Existing competitive analysis", "entity_ids": ["company-old"],
                                 "ai_proposed": True, "confidence": "low"}])
    dossier = build_dossier(entity_id="company-new", entity=ENTITIES["company-new"], profile={}, state={})
    review_work = build_profile_review_work("company-new", entities=ENTITIES, redirects=REDIRECTS, candidates=[{
        "id": "candidate-confirmed", "primary_entity_id": "company-old", "status": "confirmed", "status_label": "Confirmed",
        "label": "Retained review candidate", "href": "/signals/candidates/candidate-confirmed",
        "supporting_evidence_ids": ["candidate-source"], "support_label": "1 Evidence"}])
    html = main.templates.env.get_template("_company_intelligence.html").render(
        company_intelligence=model, intelligence_timeline=model["timeline"], dossier=dossier,
        company_review_work=review_work, authoring_mode=True,
        name="New Berries", entity=ENTITIES["company-new"], entity_id="company-new", profile={},
        status="active", official_website="", crops=[], aliases=[], verification_label="Unverified",
        is_registry=False, growing_profile=None, watches=[], berries={}, static_build=False,
    )
    assert 'id="intelligence-timeline"' in html
    assert "Existing competitive analysis" in html and "AI proposed" in html
    assert "No approved competitive assessment" not in html
    assert "industry podcast" in html and "Unreviewed" in html
    assert 'href="/intelligence/private"' in html and 'data-open-reader' in html
    assert "?view=legacy" not in html and "?view=dossier" not in html
    assert "Retained review candidate" in html and "Untrusted candidate" in html
    assert "/signals/candidates/candidate-confirmed?return_to=" in html
    assert 'data-item-id="candidate-source"' in html
    assert 'href="/moves/company-new"' in html and "live / unreviewed" in html
    history = main.templates.env.get_template("_intelligence_timeline.html").render(
        intelligence_timeline=model["timeline"], entity=ENTITIES["company-new"], berries={}, static_build=False)
    assert "Sources include unreviewed material" in history
    assert "existing trusted Evidence" not in history and "Real trusted intelligence" not in history
    assert 'href="/intelligence/private"' in history and 'href="/evidence/private"' not in history
    assert "Unreviewed" in history and "Undated" in history
    from app.queries.timeline import entity_intelligence_timeline
    legacy = entity_intelligence_timeline(entity_id="company-new", entities=ENTITIES,
        linked_evidence=[{"id": "legacy-source", "title": "Reviewed archive", "status": "published", "entity_ids": ["company-new"]}],
        entity_facts=[], entity_relationships=[], entity_signals=[], entity_assessments=[], evidence_idx={})
    legacy_html = main.templates.env.get_template("_intelligence_timeline.html").render(
        intelligence_timeline=legacy, entity=ENTITIES["company-new"], berries={}, static_build=False)
    assert "existing trusted Evidence" in legacy_html and "Real trusted intelligence" in legacy_html
    assert 'class="v2-mark v2-mark-trusted">Evidence' in legacy_html


def test_profile_conflict_choices_remain_inspectable_before_resolution():
    from app import main
    html = main.templates.env.get_template("_company_profile_conflicts.html").render(profile_override={
        "identity_conflicts": [{"field": "website", "values_by_id": {
            "company-new": "https://new.example", "company-old": "https://old.example"}},
            {"field": "socials", "values_by_id": {"company-old": [
                {"platform": "LinkedIn", "url": "https://www.linkedin.com/company/example"}]}}]})
    assert "https://new.example" in html and "https://old.example" in html
    assert "LinkedIn" in html and "https://www.linkedin.com/company/example" in html
    assert "Inspect the saved choices" in html


def test_profile_review_work_preserves_candidate_ids_states_and_existing_actions():
    candidates = [{"id": state, "primary_entity_id": "company-old", "entity_ids": ["company-old"],
                   "status": state, "status_label": state.title(), "label": f"Candidate {state}",
                   "href": f"/signals/candidates/{state}", "supporting_evidence_ids": ["source-1"]}
                  for state in ["proposed", "confirmed", "deferred", "dismissed"]]
    candidates.append({"id": "other", "primary_entity_id": "brand-related", "status": "proposed"})
    before = deepcopy(candidates)
    model = build_profile_review_work("company-new", entities=ENTITIES, redirects=REDIRECTS, candidates=candidates)
    assert [row["id"] for row in model["signals"]["emerging"]] == ["proposed"]
    assert [row["id"] for row in model["signals"]["confirmed"]] == ["confirmed"]
    assert [row["id"] for row in model["signals"]["deferred"]] == ["deferred"]
    assert model["signals"]["confirmed"][0]["href"] == "/signals/candidates/confirmed"
    assert model["signals"]["confirmed"][0]["supporting_evidence_ids"] == ["source-1"]
    assert model["moves_href"] == "/moves/company-new"
    assert candidates == before


def test_moves_task_preserves_retired_identity_moves_and_patterns(monkeypatch):
    from types import SimpleNamespace
    from app import main

    def row(company_id, identifier):
        payload = {"id": identifier, "company_id": company_id, "company_name": "Berries", "timeline": []}
        return SimpleNamespace(company_id=company_id, as_dict=lambda: deepcopy(payload))

    monkeypatch.setattr(main, "entity_index", lambda: ENTITIES)
    monkeypatch.setattr(main, "identity_redirects", lambda: REDIRECTS)
    monkeypatch.setattr(main, "compose_moves_board", lambda **kwargs: SimpleNamespace(
        moves=[row("company-new", "move-current"), row("company-old", "move-retired"), row("brand-related", "unrelated")],
        patterns=[row("company-new", "pattern-current"), row("company-old", "pattern-retired")],
        trust_label="LIVE / UNREVIEWED MOVE"))
    monkeypatch.setattr(main, "read_ui_context", lambda *args, **kwargs: {"berry": "global", "feed_view": "all"})
    monkeypatch.setattr(main, "apply_ui_cookies", lambda *args, **kwargs: None)
    monkeypatch.setattr(main.templates, "TemplateResponse", lambda **kwargs: SimpleNamespace(context=kwargs["context"]))
    request = Request({"type": "http", "method": "GET", "path": "/moves/company-new", "headers": [], "query_string": b""})
    response = main.moves_company_page(request, "company-new")
    assert [row["id"] for row in response.context["moves"]] == ["move-current", "move-retired"]
    assert [row["id"] for row in response.context["patterns"]] == ["pattern-current", "pattern-retired"]
    retired_request = Request({"type": "http", "method": "GET", "path": "/moves/company-old", "headers": [], "query_string": b"berry=strawberry"})
    redirect = main.moves_company_page(retired_request, "company-old")
    assert redirect.status_code == 303 and redirect.headers["location"] == "/moves/company-new?berry=strawberry"
