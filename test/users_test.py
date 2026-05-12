from fastapi.testclient import TestClient
from app.main2 import app

client = TestClient(app)

def test_root():
    res= client.get("/")
    assert res.json().get("message") == "Hello world !"
    assert res.status_code == 200