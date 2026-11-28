"""Full suite on two freshly created synthetic databases in an isolated stack.

Run inside the test image with this directory mounted read-only at /validation.
This adapter uses NullPool only in the validation process because legacy tests
create multiple asyncio.run loops. Application pooling remains unchanged.
"""
import asyncio
import os
from pathlib import Path
import subprocess
import sys
from urllib.parse import urlparse

import sqlalchemy.ext.asyncio as sa
from sqlalchemy import text
from sqlalchemy.pool import NullPool


def isolated_url(key, database):
    value = os.environ.get(key, "")
    parsed = urlparse(value)
    if (os.environ.get("HC_MONOREPO_ISOLATED") != "1"
            or parsed.hostname != "db" or parsed.path != "/" + database
            or os.environ.get("APP_ENVIRONMENT") != "test"):
        raise RuntimeError("Validation requires an explicitly isolated synthetic stack")
    return value


async def require_empty(url):
    engine = sa.create_async_engine(url, poolclass=NullPool)
    try:
        async with engine.connect() as connection:
            tables = await connection.scalar(text(
                "SELECT count(*) FROM information_schema.tables WHERE table_schema='public'"
            ))
            if tables:
                raise RuntimeError("Refusing to initialize a non-empty validation database")
    finally:
        await engine.dispose()


def main():
    urls = [isolated_url("DATABASE_URL", "telemetry_validation"),
            isolated_url("INVENTORY_TEST_DATABASE_URL", "inventory_validation_monorepo")]
    for url in urls:
        # A failed run may be resumed on these same explicitly isolated databases;
        # this flag neither clears tables nor touches another stack.
        if "--prepared" not in sys.argv:
            asyncio.run(require_empty(url))
        env = dict(os.environ, DATABASE_URL=url)
        for command in ([sys.executable, "-m", "alembic", "upgrade", "head"],
                        [sys.executable, "-m", "app.catalogs.seed"],
                        [sys.executable, "-c", "from app.reference_data.seed import main; main()"]):
            subprocess.run(command, env=env, check=True)

    original = sa.create_async_engine
    def create_engine(*args, **kwargs):
        kwargs.setdefault("poolclass", NullPool)
        return original(*args, **kwargs)
    sa.create_async_engine = create_engine
    sys.path.insert(0, str(Path.cwd()))
    sys.path.insert(0, str(Path.cwd() / "tests"))

    import pytest
    class NoSilentSkips:
        def pytest_sessionfinish(self, session, exitstatus):
            reporter = session.config.pluginmanager.getplugin("terminalreporter")
            if reporter.stats.get("skipped"):
                session.exitstatus = pytest.ExitCode.TESTS_FAILED

    return pytest.main(["-q", "-p", "no:cacheprovider", "tests",
                        "--junitxml=/evidence/backend-tests.xml"], plugins=[NoSilentSkips()])


if __name__ == "__main__":
    raise SystemExit(main())
