"""Warm Reader reuse keeps the full legacy attribution and fresh-input behavior."""
from copy import deepcopy

import pytest

from app.services import draft_attribution as attribution


def entities():
    return {
        'variety-ruby': {'id': 'variety-ruby', 'name': 'Ruby', 'entity_type': 'variety', 'aliases': []},
        'variety-garnet': {'id': 'variety-garnet', 'name': 'Garnet', 'entity_type': 'variety', 'aliases': []},
        'company-orchard': {'id': 'company-orchard', 'name': 'Orchard Group', 'entity_type': 'company',
                            'aliases': ['Orchard Alias'], 'also_known_as': ['Example Orchard']},
    }


def test_unchanged_reader_inputs_reuse_legacy_work_and_isolate_returned_mutation(monkeypatch):
    catalog = entities()
    record = {'id': 'reader-reuse-fixture', 'title': 'Ruby and Garnet', 'summary': 'Example Orchard research.'}
    original = attribution.attribute_draft
    expected = original(record, catalog, sources={})
    calls = []
    def tracked(*args, **kwargs):
        calls.append(1)
        return original(*args, **kwargs)
    monkeypatch.setattr(attribution, 'attribute_draft', tracked)
    result = attribution.reader_attribution(record, catalog, sources={})
    assert result == expected
    result['primary']['name'] = 'Caller mutation'
    result['hits'].clear()
    assert attribution.reader_attribution(deepcopy(record), deepcopy(catalog), sources={}) == expected
    assert calls == [1]


def test_entity_inventory_order_remains_part_of_primary_and_suggestion_identity():
    catalog = entities()
    record = {'id': 'reader-order-fixture', 'title': 'Garnet and Ruby'}
    first = attribution.reader_attribution(record, catalog)
    reversed_catalog = dict(reversed(list(catalog.items())))
    second = attribution.reader_attribution(record, reversed_catalog)
    assert first == attribution.attribute_draft(record, catalog)
    assert second == attribution.attribute_draft(record, reversed_catalog)
    assert first['primary']['id'] == 'variety-ruby'
    assert second['primary']['id'] == 'variety-garnet'


@pytest.mark.parametrize('name,title', [
    ('Straße', 'Straße'), ('İstanbul', 'İstanbul'), ('ıııı', 'IIII'),
    ('Prime-Ark® 45', 'Prime-Ark® 45 trial'), ('F.C.M. 12-097', '(F.C.M. 12-097)'),
    ('苗木試験', '苗木試験'), ('A_Berry', 'A_Berry versus A_BerryX'),
])
def test_unicode_punctuation_and_word_boundaries_remain_the_legacy_regex(name, title):
    catalog = {'fixture': {'id': 'fixture', 'name': name, 'entity_type': 'company'}}
    record = {'id': 'reader-unicode-fixture', 'title': title}
    assert attribution.reader_attribution(record, catalog) == attribution.attribute_draft(record, catalog)
    assert attribution.reader_attribution(record, catalog) == attribution.attribute_draft(record, catalog)


def test_record_entity_alias_visibility_projection_and_source_edits_are_immediate():
    catalog = entities()
    record = {'id': 'reader-edit-fixture', 'title': 'Future Alias', 'summary': '', 'source_id': 'source-one'}
    sources = {'source-one': {'id': 'source-one', 'label': 'Independent Journal', 'linked_competitor_ids': []}}
    def current():
        expected = attribution.attribute_draft(record, catalog, sources=sources)
        assert attribution.reader_attribution(record, catalog, sources=sources) == expected
        return expected
    assert current()['primary'] is None
    catalog['company-orchard']['aliases'].append('Future Alias')
    assert current()['primary']['id'] == 'company-orchard'
    catalog['company-orchard']['name'] = 'Renamed Orchard'
    assert current()['primary']['name'] == 'Renamed Orchard'
    catalog['company-orchard']['aliases'] = []
    catalog['company-orchard']['also_known_as'].append('Future Alias')
    assert current()['primary']['id'] == 'company-orchard'
    record['title'] = 'Unrelated title'
    assert current()['primary'] is None
    sources['source-one']['linked_competitor_ids'] = ['company-orchard']
    assert current()['primary']['id'] == 'company-orchard'
    sources['source-one']['linked_competitor_ids'] = []
    sources['source-one']['label'] = 'Renamed Orchard'
    assert current()['primary']['id'] == 'company-orchard'
    del catalog['company-orchard']  # A fresh public projection can exclude a workspace entity.
    assert current()['primary'] is None
    record.update(title='Ruby', summary='Garnet', entity_ids=['variety-garnet'])
    assert current()['primary']['id'] == 'variety-ruby'
    record.update(title='Unrelated', summary='', entity_ids=[], tags=['market'])
    current()


def test_source_link_order_and_caller_owned_inputs_remain_unchanged():
    catalog = {key: {'id': key, 'name': key, 'entity_type': 'company'} for key in ('company-first', 'company-second')}
    record = {'id': 'reader-source-order-fixture', 'title': 'Season update', 'source_id': 'source-one'}
    sources = {'source-one': {'linked_competitor_ids': list(catalog)}}
    snapshot = deepcopy((record, catalog, sources))
    first = attribution.reader_attribution(record, catalog, sources=sources)
    assert first == attribution.attribute_draft(record, catalog, sources=sources)
    assert (record, catalog, sources) == snapshot
    sources['source-one']['linked_competitor_ids'].reverse()
    second = attribution.reader_attribution(record, catalog, sources=sources)
    assert second == attribution.attribute_draft(record, catalog, sources=sources)
    assert first['primary']['id'] != second['primary']['id']


def test_precomputed_attribution_preserves_the_existing_bypass_and_current_object():
    precomputed = {'primary': {'id': 'already-prepared'}, 'hits': []}
    record = {'title': 'Ruby', '_pending_attribution': precomputed}
    assert attribution.reader_attribution(record, entities()) is precomputed
    precomputed['primary']['id'] = 'fresh-prepared-value'
    assert attribution.reader_attribution(record, entities())['primary']['id'] == 'fresh-prepared-value'


def test_only_the_current_source_enters_the_memo_while_its_edits_still_refresh(monkeypatch):
    catalog = entities()
    record = {'id': 'reader-active-source-fixture', 'title': 'Season update', 'source_id': 'active'}
    sources = {'active': {'label': 'Independent journal'}, 'unrelated': {'label': 'Other publisher'}}
    original = attribution.attribute_draft
    calls = []
    def tracked(*args, **kwargs):
        calls.append(1)
        return original(*args, **kwargs)
    monkeypatch.setattr(attribution, 'attribute_draft', tracked)
    first = attribution.reader_attribution(record, catalog, sources=sources)
    sources['unrelated']['label'] = 'Changed unrelated publisher'
    assert attribution.reader_attribution(record, catalog, sources=sources) == first
    assert calls == [1]
    sources['active']['linked_competitor_ids'] = ['company-orchard']
    changed = attribution.reader_attribution(record, catalog, sources=sources)
    assert changed == original(record, catalog, sources=sources)
    assert changed['primary']['id'] == 'company-orchard'
    assert calls == [1, 1]
