from typing import Literal
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.auth.router import router as auth_router
from app.catalogs.router import router as catalogs_router
from app.compliance.router import router as compliance_router
from app.core.config import get_settings
from app.incidents.router import router as incidents_router
from app.management.router import router as management_router
from app.inventory.router import router as inventory_router
from app.db.session import engine
from app.telemetry.router import router as telemetry_router
from app.telemetry.audit_completion import AuditCompletionMiddleware
from app.telemetry.request_completion import RequestCompletionMiddleware
from app.telemetry.security_completion import SecurityCompletionMiddleware
from app.telemetry.health_completion import HealthCompletionMiddleware
from app.telemetry.diagnostic_completion import DiagnosticCompletionMiddleware
from app.telemetry.health_cache_producer import mark_health
from app.telemetry.request_producer import mark_general_request
from app.telemetry.inventory_view_completion import InventoryViewCompletionMiddleware
from app.telemetry.inventory_flow_router import router as inventory_flow_router
from app.knowledge.router import router as knowledge_router
from app.reporting.router import router as reporting_router
from app.reporting.privacy import ReportingAccessFilter
from app.knowledge.privacy import KnowledgePrivacyMiddleware, KnowledgeAccessFilter, PRIVATE_HEADERS
from fastapi.exceptions import RequestValidationError
from fastapi.exception_handlers import request_validation_exception_handler
import logging


class HealthResponse(BaseModel):
    status: Literal["ok"]


class StatusConnectedResponse(BaseModel):
    status: Literal["ok"]
    database: Literal["connected"]


class StatusUnavailableResponse(BaseModel):
    status: Literal["error"]
    database: Literal["unavailable"]


@asynccontextmanager
async def lifespan(app):
    from app.telemetry import incident_producer
    from app.telemetry.integrity_producer import capture_startup_integrity
    from app.telemetry import inventory_abandonment_producer as abandonment
    service = incident_producer.start()
    capture_startup_integrity(service)
    abandonment_task = abandonment.start(service)
    from app.telemetry import supply_outbox
    outbox_task = supply_outbox.start(service)
    from healthcore_business_performance import jobs as reporting_jobs
    reporting_task = reporting_jobs.start()
    try:
        yield
    finally:
        await reporting_jobs.stop(reporting_task)
        await supply_outbox.stop(outbox_task)
        await abandonment.stop(abandonment_task)
        await incident_producer.stop()


app = FastAPI(title="HealthCore API", lifespan=lifespan)
app.add_middleware(InventoryViewCompletionMiddleware)
app.add_middleware(AuditCompletionMiddleware)
app.add_middleware(SecurityCompletionMiddleware)
app.add_middleware(HealthCompletionMiddleware)
app.add_middleware(DiagnosticCompletionMiddleware)
app.add_middleware(RequestCompletionMiddleware)
app.add_middleware(KnowledgePrivacyMiddleware)
logging.getLogger("uvicorn.access").addFilter(KnowledgeAccessFilter())
logging.getLogger("uvicorn.access").addFilter(ReportingAccessFilter())
settings = get_settings()
if settings.app_environment in {"development", "test"}:
    # Local static backoffice only. Shared environments should serve the UI
    # through a same-origin reverse proxy with an explicitly reviewed policy.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:8080",
            "http://127.0.0.1:8080",
            "http://localhost:3001",
            "http://127.0.0.1:3001",
        ],
        allow_methods=["GET", "POST", "PATCH"],
        allow_headers=["Authorization", "Content-Type", "X-Telemetry-Context"],
    )
app.include_router(inventory_router)
app.include_router(auth_router)
app.include_router(catalogs_router)
app.include_router(compliance_router)
app.include_router(incidents_router)
app.include_router(management_router)
app.include_router(telemetry_router)
app.include_router(inventory_flow_router)
app.include_router(knowledge_router)
app.include_router(reporting_router)


@app.exception_handler(RequestValidationError)
async def scoped_validation_error(request, error):
    if request.url.path == "/knowledge/query":
        return JSONResponse(status_code=422,content={"detail":"Invalid knowledge question"},headers=PRIVATE_HEADERS)
    return await request_validation_exception_handler(request,error)


@app.get("/health", response_model=HealthResponse)
def health(request: Request = None) -> HealthResponse:
    mark_general_request(request, "health")
    mark_health(request, "liveness", "ok")
    return HealthResponse(status="ok")


@app.get(
    "/status",
    response_model=StatusConnectedResponse,
    responses={
        503: {
            "model": StatusUnavailableResponse,
            "description": "Database unavailable",
        }
    },
)
async def status(request: Request = None) -> StatusConnectedResponse | JSONResponse:
    """Check connectivity without reading or creating application data."""
    mark_general_request(request, "status")
    if engine is None:
        mark_health(request, "database", "failed")
        return JSONResponse(status_code=503, content={"status": "error", "database": "unavailable"})
    try:
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
    except (SQLAlchemyError, OSError, TimeoutError) as error:
        mark_health(request, "database", "timeout" if isinstance(error, TimeoutError) else "failed")
        return JSONResponse(status_code=503, content={"status": "error", "database": "unavailable"})
    mark_health(request, "database", "ok")
    return StatusConnectedResponse(status="ok", database="connected")
