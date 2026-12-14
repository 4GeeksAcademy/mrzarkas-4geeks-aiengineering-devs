"""Contract projection tests use synthetic examples for all published types."""
import copy
from datetime import UTC, datetime
from decimal import Decimal
from uuid import uuid4

import pytest

from app.telemetry.mapping import EVENT_TAG_FIELDS, map_event
from app.telemetry.schemas import CONTRACT, EVENT_MODELS
from app.telemetry.validation import EVENT_ADAPTER, validate_events
from test_telemetry import sample


def example(name='navigation_viewed'):
    properties = CONTRACT['definitions'][name]['allOf'][1]['properties']['properties']['properties']
    return dict(eventId=str(uuid4()), timestamp='2026-12-09T12:30:00+02:00', sessionId=None,
                userId=None, event_type=name, schemaVersion='1.3.0', requestId=str(uuid4()),
                properties={key: sample(value) for key, value in properties.items()})


@pytest.mark.parametrize('name', sorted(EVENT_MODELS))
def test_mapping_preserves_only_contract_dimensions_and_minimal_metadata(name):
    raw = example(name)
    raw['sessionId'] = str(uuid4())
    raw['userId'] = 'ps_' + 'a' * 64
    row = map_event(EVENT_ADAPTER.validate_python(raw))
    assert row['timestamp'] == datetime(2026, 12, 9, 10, 30, tzinfo=UTC)
    assert row['service'] == 'backoffice' and row['level'] == 'info' and row['message'] is None
    assert row['event_type'] == name
    fields = set(raw['properties']) - ({'value'} if name == 'frontend_timing_measured' else set())
    assert set(EVENT_TAG_FIELDS[name]) == fields
    assert set(row['tags']) == fields | {'eventId', 'schemaVersion'}
    assert {key: row['tags'][key] for key in fields} == {key: raw['properties'][key] for key in fields}
    assert not {'userId', 'sessionId', 'requestId'} & row['tags'].keys()
    internal = map_event(EVENT_ADAPTER.validate_python(raw), include_request_id=True)
    assert internal['tags']['requestId'] == raw['requestId']
    if name == 'frontend_timing_measured':
        assert row['value'] == Decimal(str(raw['properties']['value']))
    else:
        assert row['value'] is None


def test_timing_decimal_and_unit_kept_without_duplicate_value():
    raw = example('frontend_timing_measured')
    raw['properties'].update(metric='cls', value=0.125)
    row = map_event(EVENT_ADAPTER.validate_python(raw))
    assert row['value'] == Decimal('0.125')
    assert row['tags']['metric'] == 'cls' and 'value' not in row['tags']


@pytest.mark.parametrize('raw', [None, 1, 'synthetic', [], {}, {'event_type': 'unknown'},
                               {'properties': {'password': 'synthetic-private-marker'}}])
def test_invalid_elements_are_rejected_independently(raw):
    valid = example()
    result = validate_events([valid, raw, valid])
    assert result.received == 3 and len(result.events) == 2


@pytest.mark.parametrize('mutation', ['extra', 'secret', 'nested', 'huge', 'version', 'date', 'offset', 'nan', 'infinity'])
def test_unknown_secrets_nesting_size_dates_version_and_nonfinite_are_rejected(mutation):
    raw = example('frontend_timing_measured')
    if mutation == 'extra': raw['unknown'] = 'synthetic-private-marker'
    if mutation == 'secret': raw['properties']['password'] = 'synthetic-private-marker'
    if mutation == 'nested': raw['properties']['view'] = {'nested': {'payload': 'synthetic-private-marker'}}
    if mutation == 'huge': raw['properties']['view'] = 'x' * 2049
    if mutation == 'version': raw['schemaVersion'] = '1.2.0'
    if mutation == 'date': raw['timestamp'] = '2026-02-30T00:00:00Z'
    if mutation == 'offset': raw['timestamp'] = '2026-12-09T00:00:00'
    if mutation == 'nan': raw['properties']['value'] = float('nan')
    if mutation == 'infinity': raw['properties']['value'] = float('inf')
    assert validate_events([raw]).events == ()
    assert validate_events([example(), copy.deepcopy(raw)]).received == 2


def test_allowlist_is_complete_and_pinned_to_current_contract():
    assert set(EVENT_TAG_FIELDS) == set(EVENT_MODELS)
