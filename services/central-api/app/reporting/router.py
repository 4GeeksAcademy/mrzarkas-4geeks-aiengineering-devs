"""Synthetic reporting read/status/submission endpoints, scoped and no-store."""
import re
from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute

from app.core.config import get_settings
from app.reporting import service
from app.reporting.policies import factory, require
from app.reporting.schemas import (ExactJSONResponse, MonthlyReport, ReportingError, RunRequest, RunStatus, SubmissionReceipt)

PRIVATE={'Cache-Control':'private, no-store','Vary':'Authorization'}


class ReportingRoute(APIRoute):
    def get_route_handler(self):
        handler=super().get_route_handler()
        async def guarded(request):
            try:
                if get_settings().app_environment not in ('development','test'):raise HTTPException(404,'Reporting unavailable')
                if not request.headers.get('authorization'):raise HTTPException(401,'Authentication required')
                allowed={'month_start'} if request.url.path.endswith('/monthly-clinic-supply-performance') else {'country'} if request.url.path.endswith('/latest') else set()
                if set(request.query_params)-allowed:raise HTTPException(422,'Invalid reporting query')
                if request.method=='POST':
                    if len(await request.body())>4096:raise HTTPException(413,'Reporting request too large')
                elif await request.body():raise HTTPException(422,'Reporting GET does not accept a body')
                response=await handler(request);response.headers.update(PRIVATE);return response
            except RequestValidationError:return JSONResponse({'detail':'Invalid reporting request'},status_code=422,headers=PRIVATE)
            except HTTPException as error:return JSONResponse({'detail':error.detail},status_code=error.status_code,headers=PRIVATE)
            except Exception:return JSONResponse({'detail':'Reporting unavailable'},status_code=503,headers=PRIVATE)
        return guarded


router=APIRouter(prefix='/reporting',tags=['reporting'],route_class=ReportingRoute,
    responses={code:{'model':ReportingError} for code in (401,403,404,409,413,422,503)})


@router.get('/monthly-clinic-supply-performance',response_model=MonthlyReport)
async def monthly(month_start:str|None=None,authorization=Depends(require('read'))):
    parsed=None
    if month_start is not None:
        if not re.fullmatch(r'\d{4}-\d{2}-01',month_start):raise HTTPException(422,'Invalid reporting month')
        try:parsed=date.fromisoformat(month_start)
        except ValueError:raise HTTPException(422,'Invalid reporting month') from None
    value=await service.monthly_pack(factory(),get_settings().app_environment,parsed)
    return ExactJSONResponse(MonthlyReport.model_validate(value).model_dump(mode='python'),headers=PRIVATE)


@router.get('/pipeline-runs/latest',response_model=RunStatus)
async def latest(country:str|None=None,authorization=Depends(require('status'))):
    if country is not None and country not in ('US','UK'):raise HTTPException(422,'Invalid reporting country')
    _,countries=authorization
    return await service.run_status(factory(),get_settings().app_environment,countries,country=country)


@router.post('/pipeline-runs',response_model=SubmissionReceipt,status_code=202)
async def submit(payload:RunRequest,authorization=Depends(require('run')),
                 key:str=Header(alias='Idempotency-Key')):
    actor,countries=authorization
    if payload.country not in countries:raise HTTPException(403,'Reporting scope denied')
    if payload.mode=='backfill' and actor.role!='admin':raise HTTPException(403,'Reporting backfill denied')
    if not re.fullmatch(r'[A-Za-z0-9._:-]{1,128}',key):raise HTTPException(422,'Invalid idempotency key')
    value=await service.submit(factory(),get_settings().app_environment,actor,key,payload)
    return ExactJSONResponse(SubmissionReceipt.model_validate(value).model_dump(mode='python'),status_code=202,
        headers=dict(PRIVATE,Location=value['status_url']))


@router.get('/pipeline-runs/{run_id}',response_model=RunStatus)
async def status(run_id:UUID,authorization=Depends(require('status'))):
    _,countries=authorization
    return await service.run_status(factory(),get_settings().app_environment,countries,run_id=run_id)
