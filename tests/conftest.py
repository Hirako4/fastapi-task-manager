import sys
import os
# 🔑 Добавляем корень проекта в sys.path ДО любых импортов
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.storage import storage


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture(autouse=True)
def clean_storage():
    storage.clear()
    yield
    storage.clear()