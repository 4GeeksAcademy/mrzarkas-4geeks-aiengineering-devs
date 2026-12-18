"""Closed server-only supply catalogue1.4.0; published browser1.3.0 stays unchanged."""
from datetime import date, datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, create_model, field_validator


class SupplyProperties(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True, allow_inf_nan=False)
    jurisdiction: Literal['US', 'UK']
    environment: Literal['development', 'test']
    clinic_id: UUID
    country: Literal['US', 'UK']
    product_id: UUID
    product_category: Literal['medication', 'ppe', 'consumable', 'equipment'] | None
    quantity: int = Field(ge=0)
    unit: str = Field(min_length=1, max_length=80)
    lot_id: UUID | None = None
    expiry_date: date | None = None


class InboundProperties(SupplyProperties):
    movement_id: UUID
    unit_cost: Decimal | None
    total_cost: Decimal | None
    currency: Literal['USD', 'GBP'] | None
    vendor_id: UUID | None


class OutboundProperties(SupplyProperties):
    movement_id: UUID
    department: Literal['general_consultation', 'chronic_care'] | None


class ThresholdProperties(SupplyProperties):
    episode_id: UUID
    reorder_point: int = Field(gt=0)


class RejectedProperties(SupplyProperties):
    channel: Literal['api'] = 'api'


class ExpiryProperties(SupplyProperties):
    window_days: Literal[30] = 30


class SupplyEvent(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    eventId: UUID
    timestamp: datetime
    sessionId: None = None
    userId: None = None
    requestId: None = None
    schemaVersion: Literal['1.4.0'] = '1.4.0'
    event_type: Literal['inbound_order_created', 'outbound_order_created',
                        'stock_threshold_triggered', 'direct_stock_edit_rejected', 'supply_expiry_flagged']
    properties: SupplyProperties

    @field_validator('timestamp')
    @classmethod
    def aware_timestamp(cls, value):
        if value.tzinfo is None:
            raise ValueError('Supply timestamp requires timezone')
        return value


PROPERTIES = {'inbound_order_created': InboundProperties, 'outbound_order_created': OutboundProperties,
              'stock_threshold_triggered': ThresholdProperties, 'direct_stock_edit_rejected': RejectedProperties,
              'supply_expiry_flagged': ExpiryProperties}
SUPPLY_MODELS = {name: create_model('Supply' + ''.join(part.title() for part in name.split('_')),
    __base__=SupplyEvent, event_type=(Literal[name], ...), properties=(properties, ...))
    for name, properties in PROPERTIES.items()}


def supply_event(identity: UUID, at: datetime, event_type: str, properties: dict) -> SupplyEvent:
    parsed = PROPERTIES[event_type].model_validate(properties)
    return SUPPLY_MODELS[event_type](eventId=identity, timestamp=at, event_type=event_type, properties=parsed)
