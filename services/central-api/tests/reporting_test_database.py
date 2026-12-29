"""Create a fresh database only inside the explicitly gated synthetic QA host."""
import os
import secrets
import subprocess
import sys
import tempfile
import re
from pathlib import Path
from uuid import uuid4

from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.db import session as database
from test_telemetry_storage_integration import connection

OWNED_DATABASES = set()


async def fresh_reporting_database(monkeypatch, *, revision='head'):
    if revision not in {'head', '0023_reporting_requests'}:
        raise ValueError('Supported synthetic migration revision required')
    # connection() enforces test, loopback, exact QA database and isolation flag.
    validated, _, _ = connection(monkeypatch)
    url = validated.url
    await validated.dispose()
    admin = create_async_engine(url.set(database='postgres'), isolation_level='AUTOCOMMIT')
    name = 'bpp_validation_' + uuid4().hex
    try:
        async with admin.connect() as conn:
            await conn.execute(text('CREATE DATABASE ' + name))
    finally:
        await admin.dispose()
    target = url.set(database=name)
    api = Path(__file__).resolve().parents[1]
    env = dict(os.environ, DATABASE_URL=target.render_as_string(hide_password=False),
               APP_ENVIRONMENT='test', RAG_ENABLED='false', JWT_SECRET_KEY=secrets.token_urlsafe(48))
    code = (
        "from app.core.config import Settings; Settings.model_config['env_file']=None; "
        "from alembic.config import Config; from alembic import command; "
        f"c=Config({str(api/'alembic.ini')!r}); c.set_main_option('script_location',{str(api/'alembic')!r}); "
        f"command.upgrade(c,{revision!r}); import asyncio; "
        "from app.catalogs.seed import seed_catalogs; from app.reference_data.seed import seed_reference_data; "
        "from app.db.session import engine; "
        "exec('async def seed_all():\\n    await seed_catalogs()\\n    await seed_reference_data()\\n    await engine.dispose()'); "
        "asyncio.run(seed_all())"
    )
    result = subprocess.run([sys.executable, '-c', code], cwd=tempfile.gettempdir(), env=env,
                            capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError('Isolated reporting database preparation failed')
    engine = create_async_engine(target, pool_pre_ping=True)
    OWNED_DATABASES.add((target.host, target.port, name))
    factory = async_sessionmaker(engine, expire_on_commit=False)
    monkeypatch.setattr(database, 'SessionLocal', factory)
    # The enclosing QA tmpfs container owns cleanup; never DROP a shared database.
    return engine, factory


async def cleanup_reporting_database(engine):
    """Dispose/drop only the exact generated database registered by this helper."""
    target = engine.url
    identity = (target.host, target.port, target.database)
    if identity not in OWNED_DATABASES or target.host != '127.0.0.1' or not re.fullmatch(
            r'bpp_validation_[0-9a-f]{32}', target.database or ''):
        raise AssertionError('Cleanup refuses non-owned synthetic database')
    await engine.dispose()
    admin = create_async_engine(target.set(database='postgres'), isolation_level='AUTOCOMMIT')
    try:
        async with admin.connect() as conn:
            await conn.execute(text('DROP DATABASE ' + target.database))
        OWNED_DATABASES.remove(identity)
    finally:
        await admin.dispose()
