import pytest

from routly import RoutlyApp
from routly.testing import TestClient


@pytest.fixture
def app():
    return RoutlyApp()


@pytest.fixture
def client(app):
    return TestClient(app)
