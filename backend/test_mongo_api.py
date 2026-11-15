
from bson import ObjectId
import pytest

def test_get_tasks(mongo_client):
    client, task_id, _ = mongo_client

    response = client.get("/tasks")

    assert response.status_code == 200

    tasks = response.json()

    assert any(
        task["id"] == task_id
        and task["title"] == "Test Mongo Task"
        and task["completed"] is False
        for task in tasks
    )


def test_get_existing_task(mongo_client):
    client, task_id, _ = mongo_client

    response = client.get(
        f"/tasks/{task_id}"
    )

    assert response.status_code == 200
    assert response.json()["id"] == task_id
    assert response.json()["title"] == "Test Mongo Task"


def test_get_invalid_task(mongo_client):
    client, _, _ = mongo_client

    response = client.get(
        "/tasks/hello"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"

def test_create_task(mongo_client):
    client, _, created_ids = mongo_client

    response = client.post(
        "/tasks",
        json={"title": "Created through API"}
    )

    assert response.status_code == 201

    data = response.json()

    created_ids.append(ObjectId(data["id"]))

    assert data["title"] == "Created through API"
    assert data["completed"] is False

    result = client.get(
        f"/tasks/{data['id']}"
    )

    assert result.status_code == 200
    assert result.json()["id"] == data["id"]

def test_update_task(mongo_client):
    client, task_id, _ = mongo_client

    response = client.patch(
        f"/tasks/{task_id}",
        json={"completed": True}
    )

    assert response.status_code == 200
    assert response.json()["completed"] is True

    task = client.get(
        f"/tasks/{task_id}"
    )

    assert task.status_code == 200
    assert task.json()["completed"] is True
    assert task.json()["title"] == "Test Mongo Task"

def test_replace_task(mongo_client):
    client, task_id, _ = mongo_client

    response = client.put(
        f"/tasks/{task_id}",
        json={
            "title": "Master MongoDB",
            "completed": True
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == task_id
    assert data["title"] == "Master MongoDB"
    assert data["completed"] is True

    task = client.get(
        f"/tasks/{task_id}"
    )

    assert task.status_code == 200
    assert task.json()["title"] == "Master MongoDB"
    assert task.json()["completed"] is True

def test_delete_task(mongo_client):
    client, task_id, _ = mongo_client

    response = client.delete(
        f"/tasks/{task_id}"
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Task deleted successfully"

    task = client.get(
        f"/tasks/{task_id}"
    )

    assert task.status_code == 404

@pytest.mark.parametrize(
    "invalid_title",
    ["", "   ", 123, "x" * 31]
)
def test_create_task_invalid_title(mongo_client, invalid_title):
    client, _, _ = mongo_client

    before = client.get("/tasks").json()

    response = client.post(
        "/tasks",
        json={"title": invalid_title}
    )

    assert response.status_code == 422

    after = client.get("/tasks").json()

    assert after == before

def test_update_nonexistent_task(mongo_client):
    client, _, _ = mongo_client

    response = client.patch(
        "/tasks/000000000000000000000000",
        json={"completed": True}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"

def test_replace_task_missing_completed(mongo_client):
    client, task_id, _ = mongo_client

    response = client.put(
        f"/tasks/{task_id}",
        json={"title": "Updated task"}
    )

    assert response.status_code == 422

    task = client.get(
        f"/tasks/{task_id}"
    )

    assert task.json()["title"] == "Test Mongo Task"
    assert task.json()["completed"] is False

def test_get_nonexistent_task(mongo_client):
    client, _, _ = mongo_client

    response = client.get(
        "/tasks/000000000000000000000000"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"

def test_delete_nonexistent_task(mongo_client):
    client, _, _ = mongo_client

    response = client.delete(
        "/tasks/000000000000000000000000"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"

def test_update_task_invalid_status(mongo_client):
    client, task_id, _ = mongo_client

    response = client.patch(
        f"/tasks/{task_id}",
        json={"completed": "not-a-boolean"}
    )

    assert response.status_code == 422

    task = client.get(f"/tasks/{task_id}")

    assert task.status_code == 200
    assert task.json()["completed"] is False

def test_create_task_title_trimming(mongo_client):
    client, _, created_ids = mongo_client

    response = client.post(
        "/tasks",
        json={"title": "   Learn Python   "}
    )

    assert response.status_code == 201

    data = response.json()
    created_ids.append(ObjectId(data["id"]))

    assert data["title"] == "Learn Python"

def test_create_task_missing_title(mongo_client):
    client, _, _ = mongo_client

    response = client.post("/tasks", json={})

    assert response.status_code == 422

def test_replace_nonexistent_task(mongo_client):
    client, _, _ = mongo_client

    response = client.put(
        "/tasks/000000000000000000000000",
        json={
            "title": "Learn Databases",
            "completed": True
        }
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"

def test_replace_task_invalid_title(mongo_client):
    client, task_id, _ = mongo_client

    response = client.put(
        f"/tasks/{task_id}",
        json={
            "title": "   ",
            "completed": True
        }
    )

    assert response.status_code == 422

    task = client.get(f"/tasks/{task_id}")

    assert task.status_code == 200
    assert task.json()["title"] == "Test Mongo Task"
    assert task.json()["completed"] is False