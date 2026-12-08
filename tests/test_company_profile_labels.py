from copy import deepcopy
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from app.services.entity_dossier import build_dossier


def test_role_codes_remain_in_metadata_but_display_as_readable_profile_labels():
    entity = {"id": "company-fixture", "name": "Example", "entity_type": "company", "roles": ["nursery", "genetics_licensor", "plant_producer", "competitor"]}
    before = deepcopy(entity)
    model = build_dossier(entity_id=entity["id"], entity=entity, profile=None, state={})
    role = next(row for row in model["questions"] if row["id"] == "entity.activity.berry_roles")
    assert "genetics_licensor" in role["answer"]
    assert "genetics licensor" in role["display_answer"]
    templates = Path(__file__).resolve().parents[1] / "app/templates"
    environment = Environment(loader=FileSystemLoader(templates), autoescape=select_autoescape())
    html = environment.get_template("_company_dossier_sections.html").render(dossier=model, entity=entity, name=entity["name"], profile=None, aliases=[], crops=[], status="active", verification_label="Catalog record", official_website="")
    assert "genetics licensor" in html and "plant producer" in html
    assert "genetics_licensor" not in html and "plant_producer" not in html
    assert entity == before
