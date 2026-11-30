import json
import os
import pytest

from app import company_report_routes as routes
from app.services import company_report_settings as settings
from app.services.ai_gateway.credentials import credit_free_research_enabled, MissingCredentialError, resolve_perplexity_api_key
from app.services.ai_gateway.perplexity_deep_research import CONFIG, ResearchError


@pytest.mark.parametrize("body", [None, "{}", "[]", "bad", '{"version":1,"allow_research_credits":"yes"}', '{"version":2,"allow_research_credits":true}'])
def test_company_credits_require_explicit_scoped_boolean(tmp_path, body):
    if body is not None:
        (tmp_path / settings.FILENAME).write_text(body, encoding="utf8")
    assert settings.credits_allowed(tmp_path) is False


def test_company_allowance_does_not_change_global_credit_free_policy(tmp_path, monkeypatch):
    from app import main
    monkeypatch.setattr(main, "INBOX_DIR", tmp_path)
    monkeypatch.setenv("BIOS_RESEARCH_CREDIT_FREE_ONLY", "1")
    monkeypatch.setenv("PERPLEXITY_API_KEY", "fixture-key-not-real")
    before = dict(os.environ)
    assert routes.availability(tmp_path)[0] is False
    with pytest.raises(ResearchError):
        routes.client_factory(CONFIG)
    (tmp_path / settings.FILENAME).write_text(json.dumps({"version": 1, "allow_research_credits": True}), encoding="utf8")
    assert routes.availability(tmp_path) == (True, "")
    assert routes.client_factory(CONFIG).api_key == "fixture-key-not-real"
    assert credit_free_research_enabled() is True and dict(os.environ) == before
    with pytest.raises(MissingCredentialError):
        resolve_perplexity_api_key()
