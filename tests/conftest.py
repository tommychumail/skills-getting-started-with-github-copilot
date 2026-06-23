import copy
import pytest
from fastapi.testclient import TestClient

from src.app import app, activities


@pytest.fixture(autouse=True)
def reset_activities():
    """
    Arrange: Save original activity state before each test.
    Reset activities to original state after each test to prevent test interference.
    """
    original = copy.deepcopy(activities)
    yield
    activities.clear()
    activities.update(original)


@pytest.fixture
def client():
    """
    Arrange: Create a test client for making API calls.
    Returns a FastAPI TestClient instance.
    """
    return TestClient(app)
