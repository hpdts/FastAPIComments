import sys
import os
import pytest
from fastapi.testclient import TestClient

# Add project root to PYTHONPATH
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from main import app, CommentStatus

client = TestClient(app)

@pytest.fixture(autouse=True)
def reset_db():
    app.state.comments_db.clear()
    app.state.comment_counter = 0
    yield

def test_root():
    res = client.get("/")
    assert res.status_code == 200
    assert "create_comment" in res.json()["endpoints"]

def test_create_comment():
    payload = {"author": "John", "content": "Hello", "post_id": 1}
    res = client.post("/comments", json=payload)
    assert res.status_code == 201
    data = res.json()
    assert data["id"] == 1
    assert data["author"] == "John"

def test_get_comment_by_id():
    client.post("/comments", json={"author": "A", "content": "Test"})
    res = client.get("/comments/1")
    assert res.status_code == 200
    assert res.json()["id"] == 1

def test_update_comment_content():
    client.post("/comments", json={"author": "John", "content": "Old"})
    res = client.put("/comments/1", json={"content": "New"})
    assert res.status_code == 200
    assert res.json()["content"] == "New"

def test_update_comment_status():
    client.post("/comments", json={"author": "John", "content": "Hello"})
    res = client.put("/comments/1", json={"status": "flagged"})
    assert res.status_code == 200
    assert res.json()["status"] == "flagged"

def test_delete_comment():
    client.post("/comments", json={"author": "John", "content": "delete me"})
    res = client.delete("/comments/1")
    assert res.status_code == 204
    res2 = client.get("/comments/1")
    assert res2.status_code == 404

def test_like_comment():
    client.post("/comments", json={"author": "John", "content": "like me"})
    res = client.post("/comments/1/like")
    assert res.status_code == 200
    assert res.json()["likes"] == 1

def test_stats():
    client.post("/comments", json={"author": "A", "content": "First"})
    client.post("/comments", json={"author": "B", "content": "Second"})
    client.post("/comments/1/like")
    client.post("/comments/1/like")
    res = client.get("/stats")
    data = res.json()
    assert data["total_comments"] == 2
    assert data["active_comments"] == 2
    assert data["total_likes"] == 2

def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"
