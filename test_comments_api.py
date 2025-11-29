import tempfile
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from db import Base, get_db
from main import app

# Create a temporary SQLite file for tests
tmp_db_file = tempfile.NamedTemporaryFile(suffix=".db")
SQLALCHEMY_TEST_DATABASE_URL = f"sqlite:///{tmp_db_file.name}"

engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Override FastAPI dependency
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

@pytest.fixture(autouse=True)
def reset_db():
    # Drop all tables and recreate before each test
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    
@pytest.fixture(autouse=True, scope="module")
def setup_database():
    # Create tables once
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    tmp_db_file.close()  # Clean up temporary DB file


def test_root():
    res = client.get("/")
    assert res.status_code == 200
    assert "Welcome to the Comments API" in res.json()["message"]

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
    res_create = client.post("/comments", json={"author": "John", "content": "like me"})
    assert res_create.status_code == 201  # <-- must succeed

    comment_id = res_create.json()["id"]

    res_like = client.post(f"/comments/{comment_id}/like")
    assert res_like.status_code == 200
    assert res_like.json()["likes"] == 1

def test_stats():
    res1 = client.post("/comments", json={"author": "A", "content": "First"})
    id1 = res1.json()["id"]

    res2 = client.post("/comments", json={"author": "B", "content": "Second"})
    id2 = res2.json()["id"]

    client.post(f"/comments/{id1}/like")
    client.post(f"/comments/{id1}/like")

    res_stats = client.get("/stats")
    data = res_stats.json()
    assert data["total_comments"] == 2
    assert data["active_comments"] == 2
    assert data["total_likes"] == 2

def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"
