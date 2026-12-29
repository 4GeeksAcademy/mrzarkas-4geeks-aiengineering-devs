"""Owner-ratified synthetic revisions; no patient fields or source mutations."""
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation, localcontext
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class SourceReplacement(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True)
    timestamp: datetime | None = None
    clinic_id: UUID | None = None
    department: str | None = None
    unit_cost: Decimal | None = None
    total_cost: Decimal | None = None

    @field_validator('unit_cost', 'total_cost', mode='before')
    @classmethod
    def exact_money(cls, value, info):
        if value is None:
            return None
        if isinstance(value, (float, bool)) or not isinstance(value, (str, int, Decimal)):
            raise ValueError('Exact revision money required')
        try:
            parsed = Decimal(value)
        except InvalidOperation:
            raise ValueError('Exact revision money required') from None
        if not parsed.is_finite() or parsed < 0:
            raise ValueError('Nonnegative revision money required')
        precision = 18 if info.field_name == 'unit_cost' else 38
        with localcontext() as arithmetic:
            arithmetic.prec = 60
            if parsed >= Decimal(10) ** (precision - 6) or parsed != parsed.quantize(Decimal('0.000001')):
                raise ValueError('Inventory revision precision required')
        return parsed

    @field_validator('timestamp')
    @classmethod
    def aware(cls, value):
        if value is not None and (value.tzinfo is None or value.astimezone(UTC).year != 2027):
            raise ValueError('Supported aware revision date required')
        return value.astimezone(UTC) if value is not None else None

    @field_validator('department')
    @classmethod
    def department_known(cls, value):
        if value is not None and value not in {'general_consultation', 'chronic_care'}:
            raise ValueError('Known revision department required')
        return value

    @model_validator(mode='after')
    def nonempty(self):
        if not self.model_dump(exclude_none=True):
            raise ValueError('Explicit source replacement required')
        return self


class ApprovedSourceRevision(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True)
    source_run_id: UUID
    semantic_key: str
    from_hash: str = Field(pattern=r'^[0-9a-f]{64}$')
    evidence_digest: str = Field(pattern=r'^[0-9a-f]{64}$')
    replacement: SourceReplacement

    @field_validator('semantic_key')
    @classmethod
    def supply_identity(cls, value):
        parts = value.split('|')
        if parts[0] in {'inbound_order_created', 'outbound_order_created', 'stock_threshold_triggered'} and len(parts) == 2:
            UUID(parts[1])
        elif parts[0] == 'supply_expiry_flagged' and len(parts) == 5:
            for part in parts[1:4]:
                UUID(part)
            parsed = datetime.strptime(parts[4], '%Y-%m')
            if parsed.strftime('%Y-%m') != parts[4]:
                raise ValueError('Canonical revision month required')
        else:
            raise ValueError('Canonical supply revision identity required')
        return value
