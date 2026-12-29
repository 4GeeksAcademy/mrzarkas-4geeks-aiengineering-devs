"""HTTP transport adapter for the pipeline entry points under data/pipelines."""
from fastapi import HTTPException

from healthcore_business_performance import requests as pipeline


async def _http(operation, *args, **kwargs):
    try:
        return await operation(*args, **kwargs)
    except pipeline.PipelineRequestError as error:
        raise HTTPException(error.status_code, error.detail) from None


async def monthly_pack(factory, environment, month_start):
    return await _http(pipeline.monthly_pack, factory, environment, month_start)


async def submit(factory, environment, actor, key, payload):
    return await _http(pipeline.submit, factory, environment, actor, key, payload)


async def run_status(factory, environment, countries, *, run_id=None, country=None):
    return await _http(pipeline.run_status, factory, environment, countries, run_id=run_id, country=country)
