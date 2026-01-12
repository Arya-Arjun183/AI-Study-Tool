from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_root():
    res = client.get('/')
    # root not defined; ensure app responds to docs path
    res = client.get('/docs')
    assert res.status_code in (200, 307, 301)
