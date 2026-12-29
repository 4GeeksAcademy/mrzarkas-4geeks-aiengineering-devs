"""Closed public reporting contracts and exact numeric JSON serialization."""
import json
from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, WithJsonSchema, field_validator, model_validator
import re
from starlette.responses import Response

from healthcore_business_performance.metrics import decimal_text

Cost = Annotated[Decimal, WithJsonSchema({'type':'number'},mode='serialization')]
Country = Literal['US','UK']


class ClosedModel(BaseModel):
    model_config = ConfigDict(extra='forbid')


class ClinicPerformance(ClosedModel):
    clinic_id: str
    country: Country
    total_supply_cost: Cost
    supply_consumption_count: int = Field(ge=0)
    critical_stockout_count: int = Field(ge=0)
    expiry_risk_count: int = Field(ge=0)
    currency: Literal['USD','GBP']


class MonthlyReport(ClosedModel):
    month_start: date
    clinics: list[ClinicPerformance]


class RunRequest(ClosedModel):
    month_start: date
    month_end: date | None = None
    country: Country
    mode: Literal['manual','backfill'] = 'manual'

    @field_validator('month_start','month_end',mode='before')
    @classmethod
    def iso_date(cls,value):
        if value is not None and not isinstance(value,date) and (not isinstance(value,str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',value)):
            raise ValueError('Expected ISO calendar date')
        return value

    @model_validator(mode='after')
    def window(self):
        start = self.month_start
        end = date(start.year+1,1,1) if start.month==12 else date(start.year,start.month+1,1)
        if start.day != 1 or self.month_end is not None and self.month_end != end:
            raise ValueError('Only one complete calendar month is supported')
        self.month_end = end
        return self


class SubmissionReceipt(ClosedModel):
    run_id: UUID
    status: Literal['Pending'] = 'Pending'
    status_url: str


class RunStatus(ClosedModel):
    run_id: UUID
    status: Literal['Pending','Running','Completed','Incomplete','Failed']
    started_at: datetime | None
    finished_at: datetime | None
    window_start: date
    window_end: date
    records_processed: int = Field(ge=0)
    records_loaded: int = Field(ge=0)
    calculation_version: str | None
    error_code: Literal['RUN_FAILED','BACKFILL_CONTROL_MISSING','SOURCE_INCOMPLETE',
        'SOURCE_OR_WINDOW_CONFLICT','STORAGE_UNAVAILABLE','RETRIES_EXHAUSTED'] | None


class ReportingError(ClosedModel):
    detail: str


def exact_json(value):
    if isinstance(value,Decimal):
        if not value.is_finite():
            raise ValueError('Invalid numeric output')
        return decimal_text(value)
    if isinstance(value,dict):
        return '{'+','.join(json.dumps(key)+':'+exact_json(item) for key,item in value.items())+'}'
    if isinstance(value,(list,tuple)):
        return '['+','.join(exact_json(item) for item in value)+']'
    if isinstance(value,(date,datetime,UUID)):
        value = value.isoformat() if isinstance(value,(date,datetime)) else str(value)
    return json.dumps(value,allow_nan=False,ensure_ascii=False,separators=(',',':'))


class ExactJSONResponse(Response):
    media_type = 'application/json'

    def render(self,content):
        return exact_json(content).encode('utf-8')
