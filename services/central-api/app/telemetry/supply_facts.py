"""Immutable supply projections shared by durable capture and legacy replay."""
from uuid import NAMESPACE_URL, uuid5
from decimal import Decimal, localcontext

from app.telemetry.supply_schemas import supply_event


def fixed_cost(value):
    if value is None:
        return None
    # Match NUMERIC(...,6) on both precommit values and later DB replays. The
    # immutable event identity must not conflict solely due to Decimal scale.
    with localcontext() as arithmetic:
        arithmetic.prec = 50
        return value.quantize(Decimal('0.000001'))


def fact_event(name, fact, at, properties):
    identity = uuid5(NAMESPACE_URL, f'healthcore|supply1.4|{properties["environment"]}|{name}|{fact}')
    return supply_event(identity, at, name, properties)


def movement_event(value, environment):
    properties = dict(jurisdiction=value.jurisdiction_key, country=value.jurisdiction_key,
        environment=environment, clinic_id=value.clinic_id, product_id=value.item_id,
        product_category=value.product_category, quantity=abs(value.delta), unit=value.unit,
        lot_id=value.lot_id, expiry_date=value.expiry_date, movement_id=value.id)
    if value.kind == 'in':
        properties.update(unit_cost=fixed_cost(value.unit_cost), total_cost=fixed_cost(value.total_cost),
                          currency=value.currency, vendor_id=value.vendor_id)
    else:
        properties['department'] = value.department
    return fact_event('inbound_order_created' if value.kind == 'in' else 'outbound_order_created',
                      value.id, value.occurred_at, properties)


def threshold_event(value, transition, environment):
    properties = dict(jurisdiction=value.jurisdiction_key, country=value.jurisdiction_key,
        environment=environment, clinic_id=value.clinic_id, product_id=value.item_id,
        product_category=value.product_category, quantity=transition.stock_quantity,
        unit=value.unit, episode_id=transition.episode_id, reorder_point=transition.threshold)
    return fact_event('stock_threshold_triggered', transition.id, transition.occurred_at, properties)
