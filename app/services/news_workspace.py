"""Pure News selection over retained source metadata, not a new trust store."""
from datetime import UTC, datetime, timedelta
from functools import lru_cache
import re
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from urllib.parse import urlsplit

from app.services import feed_first, personal_digest, news_tags
from app.services.chronology import parse_stamp
from app.services.geography_hierarchy import record_geography_ids, resolve_geography_scope
from app.services.global_explorer import IntelligenceQuery
from app.services.berries.landscape import SEED_FIXTURE_EVIDENCE_IDS
from app.services.industry_pulse.models import DiscoveryHit
from app.services.industry_pulse.qualify import QualificationIndex, is_qualifying_hit
from app.services import company_source_scope
from app.services.company_source_scope import source_reviewed
from app.services.industry_pulse.specialist_feeds import requested_sustainability_record
from app.services.gene_editing import classify, topic_selection
from app.services.crop_name_context import blackberry_company_noise
from app.services.industry_pulse.regional_news import regional_crop_ids

NEWS_TYPES = {
    "news_search", "trade_press", "web_article", "company_press_release", "company_website",
    "brand_website", "industry_association_report", "industry_association_profile",
    "research_program_publication", "private_equity_press_release", "press_release",
    "news_article", "newsletter", "industry_report", "blog", "industry_blog",
    "government_document",
}
MEDIA_CHOICES = {'': 'All media', 'article': 'Articles', 'blog': 'Blogs', 'video': 'Videos / webinars', 'podcast': 'Podcasts'}


def media_kind(record):
    """Classify the publication format, never the truth of its claims."""
    media = record.get('media_format')
    if media in {'video', 'conference_video'}:
        return 'video'
    if media == 'podcast' or record.get('source_type') == 'industry_podcast':
        return 'podcast'
    path = urlsplit(str(record.get('source_url') or '')).path.casefold()
    if (record.get('source_type') in {'blog', 'industry_blog'}
            or re.search(r'\bblogs?\b', str(record.get('source_name') or ''), re.IGNORECASE)
            or any(
                part in {'blog', 'blogs', 'blog-posts'} for part in path.split('/'))):
        return 'blog'
    return 'article'
PAGE_SIZE = 36


def retained_source_links(record):
    """Expose retained URLs without fetching or asserting source independence."""
    from app.services.article_dedup import normalize_canonical_url
    from app.services.feed_first_reader import is_public_http_url
    from app.services.industry_pulse.canonical_urls import is_wrapper
    values = record.get('discovery_urls')
    if not isinstance(values, list):
        return []
    seen = {normalize_canonical_url(str(record.get('source_url') or ''))}
    links = []
    for value in values[:128]:
        if not isinstance(value, str) or len(value) > 4096 or not is_public_http_url(value):
            continue
        key = normalize_canonical_url(value)
        if key in seen:
            continue
        seen.add(key)
        links.append({'url': value, 'label': (urlsplit(value).hostname or '').removeprefix('www.'),
                      'kind': 'Index link · publisher URL unresolved' if is_wrapper(value) else 'Publisher link'})
        if len(links) == 16:
            break
    return links


@lru_cache(maxsize=8)
def _qualification_index(company_names, variety_names):
    return QualificationIndex.compile(company_names=company_names, variety_names=variety_names)


@lru_cache(maxsize=8192)
def _qualifying_news(title, snippet, url, published_date, company_names, variety_names):
    # Cache this deterministic metadata decision only. Review decisions, dates,
    # filters, saved marks and current entity assignments are applied every time.
    hit = DiscoveryHit(title=title, snippet=snippet, url=url, source_domain="", published_date=published_date,
                       query_id="news-workspace", query_text="", geography="", berry=None, topic=None, provider="stored-source")
    return is_qualifying_hit(hit, index=_qualification_index(company_names, variety_names))


def _berry_identity(record, berry_companies):
    """Require source wording, never inferred crop IDs or incidental cultivar aliases."""
    title = str(record.get('original_title') or record.get('title') or '')
    text = title + ' ' + str(record.get('original_summary') or record.get('summary') or '')
    if blackberry_company_noise(text):
        return False
    if regional_crop_ids(text) or re.search(r'\b(?:berries|berry|soft fruit|fruits rouges|frutos rojos)\b', text, re.I):
        return True
    index = _qualification_index(berry_companies, ())
    # A broad institution or a company mentioned incidentally in the summary
    # cannot supply the missing crop subject (e.g. UF citrus research).
    return bool(index.company_re and index.company_re.search(title.replace('’', "'")))


def escalations(facts):
    result = {}
    for fact in facts:
        if fact.get("status") != "active":
            continue
        for source_id in fact.get("evidence_ids") or []:
            result.setdefault(str(source_id), []).append(fact)
    return result


def parameters(params):
    """Retain bookmarked feed/map scope, while normalizing to one News vocabulary."""
    values = {key: str(params.get(key) or "").strip() for key in
              ("q", "view", "berry", "countries", "company", "list", "tier", "favorites", "window", "start", "end", "tz", "source", "adjacent", "media")}
    if values['media'] not in MEDIA_CHOICES:
        raise ValueError('Choose a supported media format')
    values['topic'] = str(params.get('tag') if 'tag' in params else params.get('topic') or '').strip()
    values['tag'] = values['topic']
    values['tag_mode'] = str(params.get('tag_mode') or 'all')
    if values['tag_mode'] not in {'all', 'any'}:
        raise ValueError('Choose All or Any selected tags')
    if values['adjacent'] not in {'', '1'}:
        raise ValueError('Choose a supported adjacent-crop toggle')
    # Keep old bookmarks usable while all source states share one inventory.
    if values["view"] not in {"", "all", "trusted", "unreviewed"}:
        raise ValueError("Choose All news")
    values["view"] = "all"
    if not values["berry"]:
        values["berry"] = str(params.get("crop") or "")
    values["berry"] = ",".join(dict.fromkeys(
        key if key.startswith("berry-") else "berry-" + key
        for key in values["berry"].split(",") if key))
    values["countries"] = values["countries"] or str(params.get("country") or params.get("geography") or "")
    values["company"] = values["company"] or str(params.get("entity") or "")
    if values["window"] not in {"", "today", "7d", "30d", "ytd", "custom", "undated"}:
        raise ValueError("Choose a supported date range")
    if values["tier"] not in {"", "tier1", "tier2", "tier3", "untiered", "watch", "muted"}:
        raise ValueError("Choose a supported company tier")
    if values["favorites"] not in {"", "1"}:
        raise ValueError("Choose a supported favorites filter")
    return values


def model(*, records, entities, relationships, facts, state, params, now=None, tags=None, tag_assignments=None,
          body_for=None, redirects=None):
    from app.services.company_identity import canonical_ids, project_state
    from app.services.company_identity_context import presentation_context, tier_matches
    context = presentation_context(entities, state, redirects)
    redirects = context["redirects"]
    state = project_state(state, entities=entities, redirects=redirects)
    filters = parameters(params)
    if filters["company"]:
        filters["company"] = canonical_ids([filters["company"]], entities=entities, redirects=redirects)[0]
    term = filters["q"].casefold()
    tags = tags if tags is not None else [dict(id=k, name=v[0], description=v[1], version=1) for k,v in news_tags.SEEDS.items()]
    selected_tags = set(filter(None, filters['tag'].split(',')))
    if selected_tags - {t['id'] for t in tags}:
        raise ValueError('Tag is unavailable')
    effective = ({key: news_tags.effective(record, tags, *(tag_assignments or (None, None))) for key,record in records.items()}
                 if selected_tags else {})
    try:
        zone = ZoneInfo(filters["tz"] or "UTC")
    except (ZoneInfoNotFoundError, ValueError):
        raise ValueError("Choose a valid timezone") from None
    filters["tz"] = zone.key
    instant = now or datetime.now(UTC)
    day = instant.astimezone(zone).date()
    starts = {"today": day, "7d": day - timedelta(days=6), "30d": day - timedelta(days=29), "ytd": day.replace(month=1, day=1)}
    start, end = starts.get(filters["window"]), day
    if filters["window"] == "custom":
        from datetime import date
        try:
            start = date.fromisoformat(filters["start"]) if filters["start"] else None
            end = date.fromisoformat(filters["end"]) if filters["end"] else day
        except ValueError:
            raise ValueError("Choose valid start and end dates") from None
        if start and start > end:
            raise ValueError("Start date must come before end date")
    query = IntelligenceQuery.parse(filters["countries"], filters["berry"], entities,
                                    {"berry-" + key: label for key, label in feed_first.CROP_LABELS.items()})
    from dataclasses import replace
    query = replace(query, view=filters["view"])
    filters["countries"], filters["berry"] = query.params()["countries"], query.params()["berry"]
    scope = set()
    for key in query.geography_ids:
        scope.update(resolve_geography_scope(key, relationships=relationships).all_ids)
    lists = personal_digest.company_lists(state)
    selected_list = next((row for row in lists if row["id"] == filters["list"]), None)
    if filters["list"] and selected_list is None:
        raise ValueError("Company list is unavailable")
    if filters["company"] and filters["company"] not in entities:
        raise ValueError("Company is unavailable")
    subjects = company_source_scope.candidates(entities, state, filters, redirects=redirects)
    support = escalations(facts)
    company_names = tuple(name for row in entities.values() if row.get("entity_type") == "company"
                          for name in [row.get("name", ""), *(row.get("aliases") or [])])
    variety_names = tuple(row.get("name", "") for row in entities.values() if row.get("entity_type") == "variety")
    berry_companies = tuple(name.replace('’', "'") for row in entities.values()
        if row.get('entity_type') == 'company' and set(row.get('berry_ids') or []).intersection(
            {'berry-blueberry', 'berry-strawberry', 'berry-raspberry', 'berry-blackberry'})
        and not re.search(r'\b(?:university|institute|department|research|extension)\b', row.get('name', ''), re.I)
        for name in [row.get('name', ''), *(row.get('aliases') or [])]
        if len(name.strip()) >= 8)
    counts = {"trusted": 0, "unreviewed": 0}
    matched = []
    scoped_sources = set()
    exclusions = {}
    for record in records.values():
        key = str(record.get('id') or '')
        if record.get('evidence_role') == 'atomic_evidence':
            exclusions[key] = 'Individual claim; its parent publication appears in News'
            continue
        if record.get('workspace_capture'):
            exclusions[key] = 'Saved passage or analyst capture; original publication remains in News'
            continue
        if record.get('status') in {'rejected', 'archived'} or record.get('review_state') in {'rejected', 'archived'}:
            exclusions[key] = 'Rejected or archived publication'
            continue
        classification = classify(record)
        if selected_tags:
            assigned = set(effective[record['id']])
            if not (selected_tags <= assigned if filters['tag_mode'] == 'all' else selected_tags.intersection(assigned)):
                exclusions[key] = 'Outside selected tags'
                continue
            if 'tag' not in params and selected_tags <= {'gene-editing', 'advanced-breeding'} and not filters['adjacent'] and not classification['berry_related']:
                exclusions[key] = 'Adjacent crop excluded'
                continue
        key = str(record.get("id") or "")
        if key in SEED_FIXTURE_EVIDENCE_IDS or not feed_first.SAFE_ID_RE.fullmatch(key):
            exclusions[key] = 'Example or invalid identity'
            continue
        publication_capture = (record.get("source_type") == "discovered_media"
                               and record.get("media_format") in {'web_article', 'podcast', 'video', 'conference_video'})
        spoken = record.get('source_type') == 'industry_podcast' or record.get('media_format') in {'podcast', 'video', 'conference_video'}
        if (record.get("source_type") not in NEWS_TYPES and not publication_capture and not spoken) or "structural" in (record.get("tags") or []):
            exclusions[key] = 'Outside publication formats'
            continue
        if filters['media'] and media_kind(record) != filters['media']:
            exclusions[key] = 'Outside selected media format'
            continue
        # An explicit company scope can rule out unrelated records before the
        # expensive general-news screen. Reuse the same conservative link/
        # reviewed-source mention rules and retain the original error path for
        # malformed legacy rows that the news screen may itself exclude.
        early_company_links = None
        if filters["company"]:
            try:
                candidate_links = company_source_scope.links(record, subjects, entities=entities, redirects=redirects)
                in_company_scope = filters["company"] in candidate_links[0]
            except (AttributeError, TypeError, ValueError):
                pass
            else:
                if not in_company_scope:
                    exclusions[key] = 'Outside selected company'
                    continue
                early_company_links = candidate_links
        adjacent = filters['adjacent'] == '1' and (
            (filters['topic'] and classification['topics']) or requested_sustainability_record(record))
        if not adjacent and not _berry_identity(record, berry_companies):
            exclusions[key] = 'No demonstrated berry-industry subject in source metadata'
            continue
        if not adjacent and not _qualifying_news(str(record.get('original_title') or record.get("title") or ""),
                                str(record.get('original_summary') or record.get("summary") or ""),
                                str(record.get("source_url") or ""), str(record.get("published_date") or ""), company_names, variety_names):
            exclusions[key] = 'Metadata relevance screen excluded'
            continue
        stamp = parse_stamp(record.get("published_date"))
        # Publication dates, never capture dates. Undated items have their own view.
        published_day = (stamp.date() if len(str(record.get("published_date"))) == 10
                         else stamp.astimezone(zone).date()) if stamp else None
        if filters["window"] == "undated":
            if stamp:
                exclusions[key] = 'Dated item excluded from undated view'
                continue
        elif (not stamp or published_day > day or (len(str(record.get("published_date"))) > 10 and stamp > instant)
              or (start and published_day < start) or (end and published_day > end)):
            exclusions[key] = 'Missing, future or outside selected publication dates'
            continue
        if query.commodities() and not set(query.commodities()).intersection(record.get("berry_ids") or []):
            exclusions[key] = 'Outside selected berries or berry unassigned'
            continue
        if (query.country_codes and not scope) or (scope and not scope.intersection(record_geography_ids(record))):
            exclusions[key] = 'Outside selected geography or geography unassigned'
            continue
        linked, mentions = (early_company_links if early_company_links is not None
                            else company_source_scope.links(record, subjects, entities=entities, redirects=redirects))
        if filters["favorites"] == "1" and not any((state.get("entity_favorites") or {}).get(key) for key in linked):
            exclusions[key] = 'Outside favorite companies'
            continue
        if filters["company"] and filters["company"] not in linked:
            exclusions[key] = 'Outside selected company'
            continue
        if selected_list and not linked.intersection(selected_list.get("company_ids") or []):
            exclusions[key] = 'Outside selected company list'
            continue
        company_ids = {key for key in linked if (entities.get(key) or {}).get("entity_type") == "company"}
        tiers = {str((state.get("entity_tiers") or {}).get(key) or "untiered") for key in company_ids}
        if filters["tier"] and not any(tier_matches(key, state, filters["tier"]) for key in company_ids):
            exclusions[key] = 'Outside selected company tier'
            continue
        if filters["tier"] != "muted" and company_ids and all(tier == "muted" for tier in tiers):
            exclusions[key] = 'Company muted'
            continue
        haystack = " ".join(str(record.get(field) or "") for field in ("title", "summary", "source_name"))
        if term not in haystack.casefold() and (body_for is None or term not in body_for(record).casefold()):
            exclusions[key] = 'Outside text search'
            continue
        if record.get('source_name'):
            scoped_sources.add(record['source_name'])
        if filters['source'] and filters['source'] != record.get('source_name'):
            exclusions[key] = 'Outside selected publisher'
            continue
        trusted = source_reviewed(record) and key in support
        counts["unreviewed"] += 1  # Raw source lane includes reviewed sources, labeled separately.
        counts["trusted"] += int(trusted)
        matched.append((record, stamp, trusted, mentions))
    matched.sort(key=lambda row: (row[1] or datetime.min.replace(tzinfo=UTC), row[0]["id"]), reverse=True)
    pages = max(1, (len(matched) + PAGE_SIZE - 1) // PAGE_SIZE)
    try:
        page = min(pages, max(1, int(params.get("page") or 1)))
    except ValueError:
        page = 1
    cards = []
    # Only metadata is presented; the selected Reader alone hydrates capture text.
    for record, _, trusted, mentions in matched[(page - 1) * PAGE_SIZE:page * PAGE_SIZE]:
        preview = {key: value for key, value in record.items() if key not in
                   {"article", "transcript", "transcript_excerpt", "images", "reader_capture"}}
        preview["article"] = {"image_url": feed_first.safe_image_url(record)}
        card = feed_first.present_item(preview, entities_by_id=entities, state=state, filters=feed_first.parse_filters({}), redirects=redirects, identity_context=context)
        from app.services.source_body import looks_like_interstitial
        if looks_like_interstitial(card["deck"]):
            card["deck"] = "Article summary unavailable. Open the story for source links."
        from app.services.feed_first_reader import is_public_http_url
        card["source_url"] = card["source_url"] if is_public_http_url(card["source_url"]) else ""
        from app.services.information_catalog import information_flags
        card.update(trusted=trusted, source_reviewed=source_reviewed(record),
                    information=information_flags(record), escalated_count=len(support.get(card["id"], [])))
        kind = media_kind(record)
        transcript = record.get('transcript') if isinstance(record.get('transcript'), dict) else {}
        transcript_status = record.get('transcript_status') or transcript.get('status')
        card.update(media_kind=kind, media_label=MEDIA_CHOICES[kind],
                    media_note=('Stored transcript reference · open Reader to inspect' if transcript_status == 'stored' else
                                'Transcript state: ' + transcript_status if transcript_status in {'ready', 'partial', 'available', 'captured'} else
                                'Description only · transcript ' + (transcript_status or 'unspecified'))
                    if kind in {'podcast', 'video'} else '')
        if kind in {'podcast', 'video'}:
            card['source_link_label'] = 'Listen at source' if kind == 'podcast' else 'Watch at source'
            card['source_link_url'] = (record.get('media_url') if is_public_http_url(record.get('media_url') or '') else '') or card['source_url']
        card["company_mentions"] = mentions
        card['retained_source_links'] = retained_source_links(record)
        card['topic_match'] = classify(record)
        if record['id'] not in effective:
            effective[record['id']] = news_tags.effective(record, tags, *(tag_assignments or (None, None)))
        card['assigned_tags'] = [tag for tag in tags if tag['id'] in effective[record['id']]]
        card["entities"] = [row for row in card["entities"] if (entities.get(row["id"]) or {}).get("entity_type") in {"company", "brand", "breeding_program", "research_program"}]
        cards.append(card)
    from app.services.news_visuals import diversify
    diversify(cards)
    date_label = {'': 'All dated news', 'today': 'Today', '7d': 'Past 7 days', '30d': 'Past 30 days',
                  'ytd': 'Year to date', 'undated': 'Publication date unavailable'}.get(filters['window'])
    if filters['window'] == 'custom':
        date_label = (filters['start'] or 'Earliest recorded') + ' through ' + (filters['end'] or 'Today')
    filter_summary = [date_label + ' / ' + filters['tz']]
    if filters['media']:
        filter_summary.append(MEDIA_CHOICES[filters['media']])
    if filters['company']:
        filter_summary.append(entities[filters['company']].get('name') or 'Selected company')
    if filters['berry']:
        filter_summary.append(', '.join(feed_first.CROP_LABELS[key.removeprefix('berry-')] for key in query.commodities()))
    if query.geography_ids:
        filter_summary.append(', '.join(entities[key].get('name') or 'Selected country' for key in query.geography_ids))
    if query.country_codes:
        from app.services.global_explorer import boundary_countries
        filter_summary.append(', '.join(boundary_countries()[code] for code in query.country_codes))
    if filters['list']:
        filter_summary.append(next(row.get('name') or 'Selected list' for row in lists if row['id'] == filters['list']))
    if filters['tier']:
        from app.services.company_directory import TIERS
        filter_summary.append(TIERS[filters['tier']])
    if filters['favorites']:
        filter_summary.append('Favorite companies')
    if filters['q']:
        filter_summary.append('Search: ' + filters['q'])
    if filters['topic']:
        filter_summary.extend(tag['name'] for tag in tags if tag['id'] in selected_tags)
        filter_summary.append('All selected tags' if filters['tag_mode'] == 'all' else 'Any selected tag')
    return {"cards": cards, "matching": len(matched), "matching_ids": [r[0]["id"] for r in matched], "counts": counts, "filters": filters,
            "filter_summary": filter_summary, "tags": tags, "media_choices": MEDIA_CHOICES, 'exclusions': exclusions,
            "page": page, "pages": pages, "lists": lists, "query": query,
            "source_choices": sorted(scoped_sources)}
