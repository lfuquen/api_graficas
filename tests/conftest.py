import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture(scope="session")
def cliente():
    # El bloque "with" ejecuta el lifespan: verifica recursos, registra fuentes y precarga capas
    with TestClient(app) as c:
        yield c
