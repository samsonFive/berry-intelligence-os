"""Read-only company profile projection over existing typed records.

Identity decisions affect matching, never the underlying records or review state.
The source inventory and company history include unreviewed material, with each
source's original review state and object type kept visible.
"""
from __future__ import annotations

from urllib.parse import quote

from app.queries.timeline import entity_intelligence_timeline
from app.services.company_identity import explicit_mapping
from app.services.entity_identity import canonical_entity_id
from app.services import company_source_scope
from app.services.source_body import reader_content
from app.services.map_regions import public_source_url
from app.services.assessment_scope import attach_assessment_scope


def project_records(rows, *, entities, redirects):
    """Keep every record and its provenance while resolving explicit aliases."""
    mapping = explicit_mapping(entities, redirects)
    resolve = lambda value: canonical_entity_id(str(value or ""), entities=entities, redirects=mapping)
    result = []
    for original in rows:
        row = dict(original)
        for field in ("entity_ids", "company_ids"):
            if field in row:
                row[field] = list(dict.fromkeys(resolve(value) for value in row[field] or [] if value))
        for field in ("subject_id", "object_id", "primary_entity_id"):
            if row.get(field):
                row[field] = resolve(row[field])
        result.append(row)
    return result


def build_profile_review_work(entity_id, *, entities, redirects, candidates):
    """Reuse existing candidate presentation and review destinations, read-only."""
    from app.services.signal_review import open_signals_for_entity

    return {"signals": open_signals_for_entity(
        entity_id, project_records(candidates, entities=entities, redirects=redirects)),
        "moves_href": f"/moves/{quote(entity_id, safe='')}",
        "pulse_href": f"/pulse/company/{quote(entity_id, safe='')}",
        "report_href": "/reports/new?origin=company&report_type=competitive_landscape&company_ids="
                       + quote(entity_id, safe="") + "&date_window_days=90"}


def build_profile_intelligence(entity_id, *, entities, redirects, sources, facts,
                               relationships, signals, assessments, recommendations=(),
                               strategic_questions=(), berry_labels=None):
    """Assemble existing analysis, history and source detail without inventing it."""
    redirects = explicit_mapping(entities, redirects)
    subject = entities.get(entity_id) or {"id": entity_id, "name": entity_id}
    scoped_sources = []
    inactive = {"rejected", "archived", "withdrawn", "deleted"}
    for record in sources:
        if not record.get("id") or record.get("status") in inactive or record.get("review_state") in inactive:
            continue
        linked, mentions = company_source_scope.links(record, [subject], entities=entities, redirects=redirects)
        if entity_id not in linked:
            continue
        content = reader_content(record)
        scoped_sources.append({
            **record,
            "source_url": public_source_url(record.get("source_url")),
            "reader_href": "/intelligence/" + quote(str(record.get("id") or ""), safe=""),
            "source_summary": content.get("summary") or "",
            "review_label": "Human reviewed" if company_source_scope.source_reviewed(record) else "Unreviewed",
            "match_basis": "Reviewed source mention" if any(row["id"] == entity_id for row in mentions) else "Recorded association",
        })
    scoped_sources.sort(key=lambda row: (str(row.get("published_date") or ""), str(row.get("title") or "")), reverse=True)
    projected = {key: project_records(rows, entities=entities, redirects=redirects) for key, rows in (
        ("facts", facts), ("relationships", relationships), ("signals", signals),
        ("assessments", assessments), ("recommendations", recommendations))}
    linked = lambda rows: [row for row in rows if entity_id in (row.get("entity_ids") or [])]
    entity_facts, entity_signals = linked(projected["facts"]), linked(projected["signals"])
    entity_assessments = attach_assessment_scope(linked(projected["assessments"]), berry_labels)
    entity_relationships = [row for row in projected["relationships"] if entity_id in (row.get("subject_id"), row.get("object_id"))]
    timeline = entity_intelligence_timeline(
        entity_id=entity_id, entities=entities, linked_evidence=scoped_sources,
        entity_facts=entity_facts, entity_relationships=entity_relationships,
        entity_signals=entity_signals, entity_assessments=entity_assessments,
        evidence_idx={str(row["id"]): row for row in sources if row.get("id")},
    )
    source_index = {str(row["id"]): row for row in scoped_sources}
    def present_history_row(row):
        source = source_index.get(str(row.get("id") or "")) if row.get("kind") in {"evidence", "rights", "commercial"} else None
        if source:
            row.update(source_review_label=source["review_label"], source_status=source.get("status") or "",
                       source_review_state=source.get("review_state") or "", source_confidence=source.get("confidence") or "",
                       source_record_type=source.get("record_type") or "source", trust_label=source["review_label"],
                       reader_href=source["reader_href"], evidence_href=source["reader_href"])
        # Cached/private sources use the shared Reader, including provenance
        # links on typed records. Do not assume a canonical /evidence object.
        for reference in row.get("lineage") or []:
            reference["href"] = "/intelligence/" + quote(str(reference["id"]), safe="")
        for child in row.get("derived_items") or []:
            present_history_row(child)
    for row in [*timeline["dated"], *timeline["undated"]]:
        present_history_row(row)
    timeline.update(
        company_source_inventory=True,
        intro="Chronological history from eligible captured sources, Facts, Relationships, Signals and Assessments. Sources include unreviewed material; each record keeps its own type and review state. Real-world dates are preferred, with recorded-date fallbacks identified.",
        undated_intro="Sources and typed records without a meaningful real-world date stay here rather than receiving an invented date.",
        empty_label="No linked sources or typed intelligence records are currently available.",
    )
    question_ids = {qid for row in [*scoped_sources, *entity_facts, *entity_signals, *entity_assessments]
                    for qid in row.get("strategic_question_ids") or []}
    related = []
    for row in entity_relationships:
        incoming = row.get("object_id") == entity_id
        other = entities.get(row.get("subject_id") if incoming else row.get("object_id")) or {}
        if other.get("entity_type") not in {"company", "brand", "breeding_program"} or other.get("id") == entity_id:
            continue
        related.append({**row, "other": other, "incoming": incoming,
                        "href": f"/entities/{other['entity_type']}/{other['id']}"})
    return {"sources": scoped_sources, "facts": entity_facts, "signals": entity_signals,
            "assessments": entity_assessments, "recommendations": linked(projected["recommendations"]),
            "strategic_questions": [row for row in strategic_questions if row.get("id") in question_ids],
            "related": related, "timeline": timeline}
