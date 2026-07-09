import os
from pathlib import Path
import sys

import pytest
from fastapi.testclient import TestClient


PROJECT_ROOT = Path(__file__).resolve().parent.parent
TEST_DB = PROJECT_ROOT / "tests" / "test_db.sqlite"
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB.as_posix()}"
os.environ["JWT_SECRET"] = "test-secret"
os.environ["JWT_ALGORITHM"] = "HS256"
os.environ["JWT_EXPIRES_MINUTES"] = "120"
os.environ["RATE_LIMIT_PER_MINUTE"] = "1000"

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.main import app
from seed import seed_data


@pytest.fixture(autouse=True, scope="session")
def prepare_test_db():
    if TEST_DB.exists():
        TEST_DB.unlink()
    seed_data()
    yield

@pytest.fixture()
def client():
    return TestClient(app)
