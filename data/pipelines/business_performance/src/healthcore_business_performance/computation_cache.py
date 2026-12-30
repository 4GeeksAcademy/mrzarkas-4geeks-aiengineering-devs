"""Content-addressed cache identity and aggregate integrity, without source writes."""
import os
import json
from decimal import Decimal
from pathlib import Path

from app.telemetry.source_closure import DEPARTMENTS, POLICY_HASH, digest
from healthcore_business_performance.metrics import CALCULATION_VERSION, MetricsInvalid, decimal_text, output_digest


def input_identity(snapshot):
    ref = snapshot['reference']
    control = ref['source_control']
    if ref['status'] != 'Extracted' or ref['policy_hash'] != POLICY_HASH:
        raise MetricsInvalid('SNAPSHOT_NOT_READY')
    return dict(source_instance=control['instance_id'], environment=ref['environment'], country=ref['country'],
        period=ref['period'], input_hash=ref['input_hash'], snapshot_hash=ref['snapshot_hash'],
        catalogue_digest=control['catalogue_digest'], policy_hash=ref['policy_hash'],
        extraction_version=ref['extraction_version'], calculation_version=CALCULATION_VERSION,
        cache_contract='clinic-supply-cache-v1')


def cache_key_fn(context, parameters):
    # run UUID, receipt time and Prefect execution IDs do not change formulas.
    # Content, coverage/catalogue and versions do: a late event cannot hit an
    # earlier result merely because its calendar month has not changed.
    return digest(parameters['identity'])


def storage_directory(identity):
    if identity['environment'] not in ('development', 'test') or identity['country'] not in ('US', 'UK'):
        raise MetricsInvalid('CACHE_SCOPE_INVALID')
    base = Path(os.environ.get('BPP_CACHE_DIRECTORY', str(Path.home()/'.cache/healthcore-business-performance')))
    if not base.is_absolute():
        raise MetricsInvalid('CACHE_DIRECTORY_INVALID')
    path = base/identity['environment']/identity['country']
    for leaf in ('keys', 'results'):
        (path/leaf).mkdir(parents=True, exist_ok=True, mode=0o700)
    return path


def needs_refresh(snapshot, identity):
    """Do not hydrate an absent/corrupt result or an unexpected storage path.

    Prefect still owns expiry and hit detection. This small aggregate preflight
    handles damaged local artifacts before its filesystem adapter raises an
    untyped ValueError, without changing source data or caching essential IO.
    """
    root = storage_directory(identity)
    index = root/'keys'/cache_key_fn(None, {'identity': identity})
    if not index.exists():
        return False
    try:
        metadata = json.loads(index.read_text())
        result = Path(metadata['storage_key'])
        if (metadata['serializer']['type'] != 'json' or not result.is_absolute()
                or not result.resolve().is_relative_to((root/'results').resolve()) or not result.is_file()):
            return True
        validate_pack(snapshot, json.loads(result.read_text()))
        return False
    except (OSError, ValueError, KeyError, TypeError):
        return True


def validate_pack(snapshot, pack):
    """Recheck cached shape, scope, arithmetic representation and output hash."""
    try:
        ref, control = snapshot['reference'], snapshot['reference']['source_control']
        if set(pack) != {'rows', 'department_counts', 'calculation_version', 'country', 'month_start',
                         'catalogue_digest', 'output_hash'}:
            raise ValueError()
        if (pack['calculation_version'] != CALCULATION_VERSION or pack['country'] != ref['country']
                or pack['month_start'] != ref['period']['from'][:10]
                or pack['catalogue_digest'] != control['catalogue_digest']):
            raise ValueError()
        clinics = {str(row['clinic_id']) for row in control['clinics']}
        if len(pack['rows']) != len(clinics) or {row['clinic_id'] for row in pack['rows']} != clinics:
            raise ValueError()
        if set(pack['department_counts']) != clinics:
            raise ValueError()
        for row in pack['rows']:
            if set(row) != {'clinic_id', 'country', 'month_start', 'total_supply_cost', 'supply_consumption_count',
                            'critical_stockout_count', 'expiry_risk_count', 'currency'}:
                raise ValueError()
            money = Decimal(row['total_supply_cost'])
            if (not money.is_finite() or money < 0 or decimal_text(money) != row['total_supply_cost']
                    or row['country'] != ref['country'] or row['month_start'] != pack['month_start']
                    or row['currency'] != ('USD' if ref['country'] == 'US' else 'GBP')):
                raise ValueError()
            for name in ('supply_consumption_count', 'critical_stockout_count', 'expiry_risk_count'):
                if type(row[name]) is not int or not 0 <= row[name] <= 2**31-1:
                    raise ValueError()
            counts = pack['department_counts'][row['clinic_id']]
            if (set(counts) != set(DEPARTMENTS) or any(type(count) is not int or count < 0 for count in counts.values())
                    or sum(counts.values()) != row['supply_consumption_count']):
                raise ValueError()
        expected = output_digest(pack['rows'], pack['department_counts'], country=ref['country'],
            month_start=pack['month_start'], catalogue_digest=control['catalogue_digest'])
        if expected != pack['output_hash']:
            raise ValueError()
    except Exception:
        raise MetricsInvalid('CACHE_RESULT_INVALID') from None
    return pack
