"""Storage boundary types; published events and internal receipts stay unchanged."""
from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator


class EventIngress(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    events: list[Any] = Field(min_length=1, max_length=20)


class TelemetryStorageReceipt(BaseModel):
    """Public batch accounting, returned only after storage has committed."""

    model_config = ConfigDict(extra='forbid', strict=True)
    received: int = Field(ge=0)
    stored: int = Field(ge=0)
    rejected: int = Field(ge=0)

    @model_validator(mode='after')
    def consistent_counts(self):
        if self.received != self.stored + self.rejected:
            raise ValueError('Invalid telemetry accounting')
        return self


@dataclass(frozen=True)
class ValidatedBatch:
    received: int
    events: tuple[BaseModel, ...]


@dataclass(frozen=True)
class StorageResult:
    received: int
    stored: int
    rejected: int

    def __post_init__(self):
        if min(self.received, self.stored, self.rejected) < 0 or self.received != self.stored + self.rejected:
            raise ValueError('Invalid telemetry accounting')
