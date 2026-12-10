from fastapi.testclient import TestClient
from geovision.api import app
from geovision.db import init_db

def test_health():
    init_db()
    client=TestClient(app)
    assert client.get("/health").json()=={"status":"ok"}
