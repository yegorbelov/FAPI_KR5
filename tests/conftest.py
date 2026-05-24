import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.room_manager import room_manager
from app.storage import storage


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture(autouse=True)
def clear_storage():
    storage.clear()
    room_manager.clear()
    yield
    storage.clear()
    room_manager.clear()
