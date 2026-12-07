"""Company directory entry point for explicitly requested global research."""
from uuid import uuid4
import os

from fastapi import APIRouter, BackgroundTasks, HTTPException, Request
from fastapi.responses import RedirectResponse
from starlette.concurrency import run_in_threadpool

from app.personal_digest_routes import require_edit
from app.services import company_deep_reports as research
from app.services import company_deep_report_artifacts as artifacts

router = APIRouter()


def context(entity_id):
    from app.company_routes import context as company_context
    main, entities, _, _, rows = company_context()
    from app.services.entity_identity import canonical_entity_id
    entity_id = canonical_entity_id(entity_id, entities=entities, redirects=main.identity_redirects())
    if not main.AUTHORING_MODE or entity_id not in rows:
        raise HTTPException(404, "Company research is unavailable")
    return main, entities, rows[entity_id]


def client_factory(configuration):
    from app import main
    from app.services.company_report_settings import credits_allowed
    from app.services.ai_gateway.credentials import MissingCredentialError, resolve_perplexity_api_key
    from app.services.ai_gateway.perplexity_deep_research import DeepResearchClient, ResearchError
    try:
        # This opt-in is confined to the company-report feature. Never mutate
        # os.environ or enable the platform's other paid research/command lanes.
        env = None
        if credits_allowed(main.INBOX_DIR):
            env = {"PERPLEXITY_API_KEY": os.environ.get("PERPLEXITY_API_KEY", ""), "BIOS_RESEARCH_CREDIT_FREE_ONLY": "0"}
        return DeepResearchClient(resolve_perplexity_api_key(env), configuration=configuration)
    except MissingCredentialError as exc:
        raise ResearchError("Company research is not connected in this workspace. No provider request was sent.") from exc


def availability(inbox_dir):
    from app.services.ai_gateway.credentials import credit_free_research_enabled
    from app.services.company_report_settings import credits_allowed
    if credit_free_research_enabled() and not credits_allowed(inbox_dir):
        return False, "Company deep research is paused under this workspace's credit-free setting. Saved reports remain available."
    if not (os.environ.get("PERPLEXITY_API_KEY") or "").strip():
        return False, "The company research service is not connected. Saved reports remain available."
    return True, ""


def location(entity_id):
    return "/companies/" + entity_id + "/reports"


def submit_and_save(inbox_dir, key):
    job = research.submit(inbox_dir, key, client_factory)
    ready = research.view(job)
    if ready["status"] in {"ready", "partial"} and ready.get("report_sections"):
        artifacts.publish(inbox_dir, ready)


@router.get("/companies/{entity_id}/reports")
def company_reports(request: Request, entity_id: str):
    main, entities, company = context(entity_id)
    if company["id"] != entity_id:
        query = str(request.url.query)
        return RedirectResponse(location(company["id"]) + ("?" + query if query else ""), status_code=303)
    from app.services.company_identity import alias_groups
    family = set(alias_groups(entities, main.identity_redirects()).get(entity_id, (entity_id,)))
    from app.services.report_library import list_combined_finished_reports
    try:
        jobs = research.jobs_for_company(main.INBOX_DIR, entity_id, company_ids=family)
    except ValueError as exc:
        raise HTTPException(409, str(exc)) from exc
    reports = [r for r in list_combined_finished_reports(main._report_library_roots()) if family.intersection(r.get("company_ids") or [])]
    can_generate, research_notice = availability(main.INBOX_DIR)
    return main.templates.TemplateResponse(request=request, name="company_deep_reports.html", context={
        "company": company, "jobs": [research.view(j) for j in jobs], "token": uuid4().hex,
        "finished_reports": reports, "authoring_mode": True,
        "can_generate": can_generate, "research_notice": research_notice,
    })


@router.post("/companies/{entity_id}/reports/start")
async def company_report_start(request: Request, entity_id: str, background_tasks: BackgroundTasks):
    require_edit(request)
    main, entities, company = context(entity_id)
    entity_id = company["id"]
    enabled, notice = availability(main.INBOX_DIR)
    if not enabled:
        raise HTTPException(503, notice)
    form = await request.form()
    try:
        job, created = research.reserve(main.INBOX_DIR, entities, entity_id, str(form.get("token") or ""), redirects=main.identity_redirects())
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    if created:
        background_tasks.add_task(submit_and_save, main.INBOX_DIR, job["id"])
    return RedirectResponse(location(entity_id) + "#" + job["id"], status_code=303)


@router.post("/companies/{entity_id}/reports/{key}/{action}")
async def company_report_action(request: Request, entity_id: str, key: str, action: str, background_tasks: BackgroundTasks):
    require_edit(request)
    main, entities, company = context(entity_id)
    entity_id = company["id"]
    form = await request.form()
    try:
        job = research.load(main.INBOX_DIR)["jobs"].get(key)
        from app.services.entity_identity import canonical_entity_id
        if not job or canonical_entity_id(job["company"]["id"], entities=entities, redirects=main.identity_redirects()) != entity_id:
            raise HTTPException(404, "This company research run is unavailable")
        revision = form.get("revision")
        if str(revision) != str(job["revision"]):
            raise ValueError("Research changed in another view; reload before continuing")
        if action == "resume":
            if job["status"] != "requested":
                raise ValueError("This request has already started; check the existing run")
            background_tasks.add_task(submit_and_save, main.INBOX_DIR, key)
        elif action in {"check", "recover"}:
            job = await run_in_threadpool(research.check, main.INBOX_DIR, key, client_factory,
                revision=revision, provider_id=str(form.get("provider_id") or "") if action == "recover" else "",
                confirm_run=action == "recover" and form.get("confirm_run") == "yes")
            ready = research.view(job)
            if ready["status"] in {"ready", "partial"} and ready.get("report_sections"):
                await run_in_threadpool(artifacts.publish, main.INBOX_DIR, ready)
        elif action == "cancel":
            await run_in_threadpool(research.cancel, main.INBOX_DIR, key, client_factory, revision=revision)
        elif action == "save":
            report_id = await run_in_threadpool(artifacts.publish, main.INBOX_DIR, research.view(job))
            return RedirectResponse("/reports/library/" + report_id, status_code=303)
        else:
            raise HTTPException(404, "This report action is unavailable")
    except ValueError as exc:
        raise HTTPException(409 if "changed in another" in str(exc) else 422, str(exc)) from exc
    return RedirectResponse(location(entity_id) + "#" + key, status_code=303)
