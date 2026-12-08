"""Seed roster repair, reconcile, and competitor-count rules."""

from __future__ import annotations

import json
from pathlib import Path

from app.services.seed_roster import (
    build_roster,
    default_seed_path,
    filter_roster,
    following_model,
    is_http_url,
    merge_entities_for_matching,
    normalize_name,
    official_social_channels,
    related_from_seed_note,
    repair_row,
    roster_counts,
    seed_profile,
    seed_track_id,
)


def _raw(**overrides):
    base = {
        "entity_id": "ORG-0004",
        "competitor_name": "Fall Creek Farm & Nursery",
        "aliases_legacy_names": "Fall Creek",
        "country_hq": "United States",
        "entity_type": "private company",
        "monitoring_status": "Active",
        "website": "https://www.fallcreeknursery.com/",
        "resolved_website": "https://www.fallcreeknursery.com/",
        "strawberry": False,
        "blueberry": True,
        "raspberry": False,
        "blackberry": False,
        "commercial_sales": True,
        "marketing": True,
        "technology": False,
        "genetics": True,
        "breeding": True,
        "monitoring_tier": "Tier 2",
        "verification_status": "Verified-secondary",
        "evidence_url": "https://example.test/evidence",
        "evidence_summary": "Nursery history page.",
        "logo_image_url": "https://www.fallcreeknursery.com/favicon.ico",
    }
    base.update(overrides)
    return base


def test_ambiguous_exact_alias_is_order_independent_and_shared_site_is_only_candidate(tmp_path):
    rows = [{"id": "company-a", "name": "Group A", "aliases": ["Shared breeder"], "entity_type": "company", "website": "https://shared.example.org"},
            {"id": "program-b", "name": "Program B", "aliases": ["Shared breeder"], "entity_type": "breeding_program", "website": "https://shared.example.org"}]
    path = tmp_path / "seed.json"
    path.write_text(json.dumps([_raw(entity_id="ORG-TEST", competitor_name="Shared breeder", aliases_legacy_names="", website="https://shared.example.org")]), encoding="utf-8")
    first = build_roster(rows, seed_path=path, redirects=[])[0]
    second = build_roster(list(reversed(rows)), seed_path=path, redirects=[])[0]
    assert first == second
    assert first["id"] == "seed-org-test" and first["identity_candidates"] == ["company-a", "program-b"]
    path.write_text(json.dumps([_raw(entity_id="ORG-TEST", competitor_name="Separate nursery", aliases_legacy_names="", website="https://shared.example.org")]), encoding="utf-8")
    candidate = build_roster(rows, seed_path=path, redirects=[])[0]
    assert candidate["id"] == "seed-org-test" and not candidate["trusted_entity_id"]
    assert candidate["identity_match"] == "website_candidate"


def test_explicit_seed_decision_preserves_original_alias_and_verification(tmp_path):
    path = tmp_path / "seed.json"
    raw = _raw(entity_id="ORG-TEST", competitor_name="Original exact seed name", aliases_legacy_names="Older name", verification_status="Candidate-review")
    path.write_text(json.dumps([raw]), encoding="utf-8")
    result = build_roster([{"id": "company-a", "name": "Canonical name", "entity_type": "company"}], seed_path=path, redirects=[{"retired_id": "seed-org-test", "surviving_id": "company-a"}])[0]
    assert result["id"] == "company-a" and result["seed_id"] == "ORG-TEST"
    assert result["canonical_name"] == "Original exact seed name" and result["aliases"] == ["Older name"]
    assert result["verification_status"] == "candidate-review" and result["status"] == "unverified"
    assert json.loads(path.read_text(encoding="utf-8")) == [raw]


def test_roster_projection_keeps_all_exact_names_after_shared_identity():
    from app.services.seed_roster import tracked_entities, official_host_map
    first = repair_row(_raw(entity_id="ORG-TEST", competitor_name="Earlier imported name", aliases_legacy_names="Exact alias one"))
    second = repair_row(_raw(entity_id="ORG-OTHER", competitor_name="Later imported name", aliases_legacy_names="Exact alias two"))
    first["id"] = second["id"] = "company-a"
    rows = tracked_entities([first, second])
    assert len(rows) == 1
    assert {"Exact alias one", "Exact alias two", "Later imported name"} <= set(rows[0]["aliases"])
    separate = {**second, "id": "program-b"}
    assert official_host_map([first, separate]) == official_host_map([separate, first]) == {}


def test_reviewed_fnm_seed_identity_keeps_candidate_provenance():
    from app.runtime_config import resolve_data_dir
    from app.services.entity_identity import load_identity_redirects
    from app.services.seed_roster import reconcile_row
    entity = json.loads((resolve_data_dir() / "entities/companies/company-fresas-nuevos-materiales.json").read_text(encoding="utf-8"))
    seed_bytes = default_seed_path().read_bytes()
    raw = next(row for row in json.loads(seed_bytes) if row["entity_id"] == "ORG-0027")
    reconciled = reconcile_row(repair_row(raw), by_name={}, by_host={}, redirects=load_identity_redirects(resolve_data_dir()), existing_ids={entity["id"]})
    assert reconciled["id"] == entity["id"]
    assert reconciled["verification_status"] == "candidate-review" and reconciled["status"] == "unverified"
    roster = build_roster([entity])
    imported = next(row for row in roster if row.get("seed_id") == "ORG-0027")
    assert imported["id"] == "company-fresas-nuevos-materiales"
    assert imported["identity_match"] == "explicit_decision"
    assert "Fresas Nuevos Materiales (FNM)" in imported["aliases"]
    assert default_seed_path().read_bytes() == seed_bytes


def test_default_seed_path_uses_repository_data_without_runtime(monkeypatch):
    monkeypatch.delenv("BIOS_RUNTIME_DIR", raising=False)
    monkeypatch.delenv("BIOS_DATA_DIR", raising=False)
    assert default_seed_path() == Path(__file__).parents[1] / "data" / "imports" / "berry-breeding-seed-2026-09-18" / "berry_breeding_entities.json"


def test_default_seed_path_uses_runtime_data(monkeypatch, tmp_path: Path):
    runtime = tmp_path / "runtime"
    monkeypatch.setenv("BIOS_RUNTIME_DIR", str(runtime))
    monkeypatch.delenv("BIOS_DATA_DIR", raising=False)
    assert default_seed_path() == runtime / "data" / "imports" / "berry-breeding-seed-2026-09-18" / "berry_breeding_entities.json"


def test_explicit_data_dir_overrides_runtime_data_for_seed(monkeypatch, tmp_path: Path):
    runtime = tmp_path / "runtime"
    explicit = tmp_path / "explicit-data"
    monkeypatch.setenv("BIOS_RUNTIME_DIR", str(runtime))
    monkeypatch.setenv("BIOS_DATA_DIR", str(explicit))
    assert default_seed_path() == explicit / "imports" / "berry-breeding-seed-2026-09-18" / "berry_breeding_entities.json"


def test_build_roster_loads_seed_from_runtime_data(monkeypatch, tmp_path: Path):
    runtime = tmp_path / "runtime"
    seed_path = runtime / "data" / "imports" / "berry-breeding-seed-2026-09-18" / "berry_breeding_entities.json"
    seed_path.parent.mkdir(parents=True)
    seed_path.write_text(json.dumps([_raw(entity_id="ORG-RUNTIME")]), encoding="utf-8")
    monkeypatch.setenv("BIOS_RUNTIME_DIR", str(runtime))
    monkeypatch.delenv("BIOS_DATA_DIR", raising=False)
    roster = build_roster([])
    assert len(roster) == 1
    assert roster[0]["seed_id"] == "ORG-RUNTIME"


def test_build_roster_explicit_seed_path_overrides_default(monkeypatch, tmp_path: Path):
    explicit = tmp_path / "explicit-seed.json"
    explicit.write_text(json.dumps([_raw(entity_id="ORG-EXPLICIT")]), encoding="utf-8")
    monkeypatch.setenv("BIOS_RUNTIME_DIR", str(tmp_path / "missing-runtime"))
    roster = build_roster([], seed_path=explicit)
    assert len(roster) == 1
    assert roster[0]["seed_id"] == "ORG-EXPLICIT"


def test_monitoring_status_urls_are_not_imported_as_status():
    row = repair_row(
        _raw(
            monitoring_status="https://www.openagrar.de/example.pdf",
            evidence_url="",
            verification_status="Candidate-review",
        )
    )
    assert row["monitoring_status"] == "watch"
    assert row["evidence_url"] == "https://www.openagrar.de/example.pdf"
    assert "monitoring_status_url" in row["repaired_fields"]
    assert row["candidate"] is True
    assert row["status"] == "unverified"
    assert row["verification_status"] == "candidate-review"


def test_resolved_website_is_not_official_domain():
    row = repair_row(
        _raw(
            website="",
            resolved_website="https://ars.usda.gov/program-page",
            verification_status="Candidate-review",
        )
    )
    assert row["official_website"] == ""
    assert row["resolved_website"] == "https://ars.usda.gov/program-page"
    assert "resolved_website_not_official" in row["repaired_fields"]
    assert all(watch["kind"] != "official_site" for watch in row["watches"])


def test_registries_are_excluded_from_competitor_counts():
    roster = [
        repair_row(_raw()),
        repair_row(
            _raw(
                entity_id="ORG-0147",
                competitor_name="Community Plant Variety Office (CPVO)",
                entity_type="registry/source system",
                verification_status="Verified-primary",
                website="https://cpvo.europa.eu/",
                monitoring_status="Active",
            )
        ),
    ]
    counts = roster_counts(roster)
    assert counts["seed_records"] == 2
    assert counts["tracked_companies"] == 1
    assert counts["registries"] == 1
    assert roster[1]["competitor"] is False
    assert roster[1]["is_registry"] is True
    visible = filter_roster(roster, include_registries=False)
    assert [row["canonical_name"] for row in visible] == ["Fall Creek Farm & Nursery"]


def test_reconcile_matches_trusted_company_and_does_not_overwrite():
    existing = [
        {
            "id": "company-fall-creek-farm-and-nursery",
            "entity_type": "company",
            "name": "Fall Creek Farm & Nursery, Inc.",
            "aliases": ["Fall Creek"],
            "status": "active",
        }
    ]
    roster = build_roster(existing, seed_path=None)
    # Use in-memory repair against the real seed file via build_roster, then find Fall Creek.
    matched = next(row for row in roster if "fall creek" in row["canonical_name"].casefold())
    assert matched["id"] == "company-fall-creek-farm-and-nursery"
    assert matched["trusted_entity_id"] == "company-fall-creek-farm-and-nursery"
    assert matched["verification_status"] in {"verified-secondary", "candidate-review"}
    # Trusted catalog identity stays on the existing id; seed does not invent a new company file.


def test_real_seed_tracks_one_hundred_plus_companies():
    roster = build_roster([])
    counts = roster_counts(roster)
    assert counts["seed_records"] == 151
    assert counts["tracked_companies"] >= 100
    assert counts["tracked_companies"] == 145
    assert counts["registries"] == 6
    assert counts["candidates"] == 61
    assert counts["monitoring_status_repaired"] == 61
    assert counts["mention_watches"] == 145
    assert all(not is_http_url(row["monitoring_status"]) for row in roster)
    candidates = [row for row in roster if row["candidate"]]
    assert candidates
    assert all(row["status"] == "unverified" for row in candidates)
    assert all(row["competitor"] is False for row in roster if row["is_registry"])


def test_following_model_and_seed_profile_use_repaired_rows():
    existing = [
        {
            "id": "company-driscolls",
            "entity_type": "company",
            "name": "Driscoll’s",
            "aliases": ["Driscolls"],
            "status": "active",
        }
    ]
    model = following_model(existing, crop="blueberry")
    assert model["counts"]["tracked_companies"] == 145
    assert all("blueberry" in row["crops"] for row in model["rows"])
    assert all(row["competitor"] for row in model["rows"])
    profile = seed_profile("company-driscolls", existing)
    assert profile is not None
    assert profile["id"] == "company-driscolls"
    seed_only = next(row for row in build_roster(existing) if not row.get("trusted_entity_id"))
    found = seed_profile(seed_only["id"], existing)
    assert found is not None
    assert found["id"] == seed_only["id"]
    assert found["id"].startswith("seed-")


def test_logo_display_url_uses_seed_then_domain_favicon():
    from app.services.seed_roster import logo_display_url

    assert (
        logo_display_url({"logo_source_url": "https://www.fallcreeknursery.com/favicon.ico"})
        == "https://www.fallcreeknursery.com/favicon.ico"
    )
    fallback = logo_display_url({"official_website": "https://www.abz-strawberry.com/"})
    assert "google.com/s2/favicons" in fallback
    assert "abz-strawberry.com" in fallback
    existing = [
        {
            "id": "company-fall-creek-farm-and-nursery",
            "entity_type": "company",
            "name": "Fall Creek Farm & Nursery, Inc.",
            "aliases": ["Fall Creek"],
            "status": "active",
            "description": "trusted",
        }
    ]
    roster = build_roster(existing)
    merged = merge_entities_for_matching(existing, roster)
    trusted = next(row for row in merged if row["id"] == "company-fall-creek-farm-and-nursery")
    assert trusted["description"] == "trusted"
    assert trusted["status"] == "active"
    assert any(row["id"].startswith("seed-") for row in merged)


def test_nan_resolved_website_is_not_promoted():
    row = repair_row(_raw(website="", resolved_website=float("nan"), crawl_status=float("nan")))
    assert row["official_website"] == ""
    assert row["resolved_website"] == ""


def test_official_social_stays_unverified_discovery():
    row = repair_row(_raw(facebook_url="https://www.facebook.com/FallCreekNursery", instagram_url=""))
    channels = official_social_channels(row)
    assert channels == [
        {
            "platform": "facebook",
            "url": "https://www.facebook.com/FallCreekNursery",
            "official_status": "unverified",
            "coverage": "provider-unavailable",
            "source": "seed-discovery",
        }
    ]


def test_parent_successor_links_only_when_another_roster_name_appears():
    fall = repair_row(_raw())
    other = repair_row(
        _raw(
            entity_id="ORG-0006",
            competitor_name="Hortifrut",
            parent_or_successor="Expanded after a Fall Creek Farm & Nursery partnership note.",
        )
    )
    linked = related_from_seed_note(other, [fall, other])
    assert [row["name"] for row in linked] == ["Fall Creek Farm & Nursery"]
    assert related_from_seed_note(fall, [fall, other]) == []


def test_normalize_name_aligns_apostrophes_and_legal_suffixes():
    assert normalize_name("Driscoll’s") == normalize_name("Driscolls")
    assert normalize_name("Fall Creek Farm & Nursery, Inc.") == normalize_name("Fall Creek Farm and Nursery")
    assert seed_track_id("ORG-0004") == "seed-org-0004"
