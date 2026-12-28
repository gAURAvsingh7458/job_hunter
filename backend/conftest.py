import os
import tempfile
from sqlmodel import SQLModel, create_engine, Session
from backend.database import engine as _real_engine  # noqa: F401  (kept for reference)

_TEST_DB_PATH = os.path.join(tempfile.gettempdir(), "careerpilot_test.db")
_TEST_CACHE_DIR = os.path.join(tempfile.gettempdir(), "careerpilot_test_cache")

_TEST_ENGINE = create_engine(f"sqlite:///{_TEST_DB_PATH}", echo=False)


def pytest_configure(config):
    """Point the app's database engine and cache directory at temp files."""
    import backend.database as db_module
    import backend.ingest as ingest_module

    db_module.engine = _TEST_ENGINE
    ingest_module.CACHE_DIR = _TEST_CACHE_DIR


def pytest_sessionfinish(session, exitstatus):
    """Clean up temp test database after the session."""
    try:
        os.remove(_TEST_DB_PATH)
    except OSError:
        pass
