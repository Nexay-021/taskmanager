from fastapi.testclient import TestClient
from main import app
import pytest
import storage

client = TestClient(app)

@pytest.fixture(autouse=True)
def reset_data():
    storage.tasks.clear()
    storage.tasks.extend([
    {"id": 1, "title": "Learn FastAPI", "completed": False},
    {"id": 2, "title": "Build Task Manager", "completed": False}
])
    
    storage.next_id = 3

def test_delete_task():
    response = client.delete("/tasks/1")
    assert response.status_code == 200

    task = client.get("/tasks/1")
    assert task.status_code == 404

def test_get_task_after_reset():
    response = client.get("/tasks/1")
    assert response.status_code == 200
    assert response.json()["id"] == 1
    assert response.json()["title"] == "Learn FastAPI"

def test_get_tasks():
    response = client.get("/tasks")

    assert response.status_code == 200

    assert isinstance(response.json(), list)

def test_get_nonexistent_task():
    response = client.get("/tasks/999")

    assert response.status_code == 404

def test_create_task():
    response = client.post("/tasks", json={"title": "Go to gym"})

    assert response.status_code == 201
    assert response.json()["id"] == 3
    assert response.json()["completed"] is False

    task = client.get("/tasks/3")

    assert task.status_code == 200
    assert task.json()["title"] == "Go to gym"

@pytest.mark.parametrize("invalid_title", ["", "   ", 123, "x" * 31])
def test_create_task_invalid_title(invalid_title):
    response = client.post("/tasks", json={"title": invalid_title})

    assert response.status_code == 422
    tasks = client.get("/tasks")
    assert len(tasks.json()) == 2

def test_update_task_status():
    response = client.patch("/tasks/1", json={"completed": True})

    assert response.status_code == 200

    task = client.get("/tasks/1")
    assert task.status_code == 200
    assert task.json()["completed"] == True
    assert task.json()["title"] == "Learn FastAPI"

def test_update_nonexistent_task():
    response = client.patch("/tasks/999", json={"completed": True})

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"

def test_update_task_invalid_status():
    response = client.patch("/tasks/1", json={"completed": "not-a-boolean"})

    assert response.status_code == 422

    task = client.get("/tasks/1")
    assert task.status_code == 200
    assert task.json()["completed"] is False  

def test_replace_task():
    response = client.put("/tasks/1", json={"title": "Master FastAPI", "completed": True})

    assert response.status_code == 200

    task = client.get("/tasks/1")
    assert task.status_code == 200
    assert task.json()["title"] == "Master FastAPI"
    assert task.json()["completed"] is True
    assert task.json()["id"] == 1

def test_replace_nonexistent_task():
    response = client.put("/tasks/999", json={"title": "Learn Databases", "completed": True})

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"

def test_replace_task_invalid_title():
    response = client.put("/tasks/1", json={"title": "   ", "completed": True})

    assert response.status_code == 422

    task = client.get("/tasks/1")
    assert task.status_code == 200
    assert task.json()["title"] == "Learn FastAPI"
    assert task.json()["completed"] is False

def test_delete_nonexistent_task():
    response = client.delete("/tasks/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"

    tasks = client.get("/tasks")

    assert len(tasks.json()) == 2

def test_create_task_missing_title():
    response = client.post("/tasks", json={})

    assert response.status_code == 422

def test_replace_task_missing_completed():
    response = client.put("/tasks/1", json={"title": "Updated task"})
    assert response.status_code == 422
    task = client.get("/tasks/1")
    assert task.json()["title"] == "Learn FastAPI"

def test_create_task_title_trimming():
    response = client.post("/tasks", json={"title": "   Learn Python   "})
    assert response.status_code == 201
    task = client.get("/tasks/3")
    assert task.json()["title"] == "Learn Python"
    




  