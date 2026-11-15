
from bson import ObjectId

def test_get_mongo_tasks(mongo_client):
    client, task_id, _ = mongo_client

    response = client.get("/mongo-preview/tasks")

    assert response.status_code == 200

    tasks = response.json()

    assert any(
        task["id"] == task_id
        and task["title"] == "Test Mongo Task"
        and task["completed"] is False
        for task in tasks
    )


def test_get_existing_mongo_task(mongo_client):
    client, task_id, _ = mongo_client

    response = client.get(
        f"/mongo-preview/tasks/{task_id}"
    )

    assert response.status_code == 200
    assert response.json()["id"] == task_id
    assert response.json()["title"] == "Test Mongo Task"


def test_get_invalid_mongo_task(mongo_client):
    client, _, _ = mongo_client

    response = client.get(
        "/mongo-preview/tasks/hello"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"

def test_create_mongo_task(mongo_client):
    client, _, created_ids = mongo_client

    response = client.post(
        "/mongo-preview/tasks",
        json={"title": "Created through API"}
    )

    assert response.status_code == 201

    data = response.json()

    # Register the created document for cleanup
    created_ids.append(ObjectId(data["id"]))

    assert data["title"] == "Created through API"
    assert data["completed"] is False

    # Verify that the document can be retrieved
    result = client.get(
        f"/mongo-preview/tasks/{data['id']}"
    )

    assert result.status_code == 200
    assert result.json()["id"] == data["id"]

def test_update_mongo_task(mongo_client):
    client, task_id, _ = mongo_client

    # Update the task
    response = client.patch(
        f"/mongo-preview/tasks/{task_id}",
        json={"completed": True}
    )

    assert response.status_code == 200
    assert response.json()["completed"] is True

    # Retrieve it again to verify persistence
    task = client.get(
        f"/mongo-preview/tasks/{task_id}"
    )

    assert task.status_code == 200
    assert task.json()["completed"] is True
    assert task.json()["title"] == "Test Mongo Task"

def test_replace_mongo_task(mongo_client):
    client, task_id, _ = mongo_client

    response = client.put(
        f"/mongo-preview/tasks/{task_id}",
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

    # Verify the replacement was persisted
    task = client.get(
        f"/mongo-preview/tasks/{task_id}"
    )

    assert task.status_code == 200
    assert task.json()["title"] == "Master MongoDB"
    assert task.json()["completed"] is True

def test_delete_mongo_task(mongo_client):
    client, task_id, _ = mongo_client

    # Delete the existing task
    response = client.delete(
        f"/mongo-preview/tasks/{task_id}"
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Task deleted successfully"

    # Verify the document no longer exists
    task = client.get(
        f"/mongo-preview/tasks/{task_id}"
    )

    assert task.status_code == 404

def test_create_mongo_task_invalid_title(mongo_client):
    client, _, _ = mongo_client

    before = client.get("/mongo-preview/tasks").json()

    response = client.post(
        "/mongo-preview/tasks",
        json={"title": "   "}
    )

    assert response.status_code == 422

    after = client.get("/mongo-preview/tasks").json()

    assert after == before

def test_update_nonexistent_mongo_task(mongo_client):
    client, _, _ = mongo_client

    response = client.patch(
        "/mongo-preview/tasks/000000000000000000000000",
        json={"completed": True}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"

def test_replace_mongo_task_missing_completed(mongo_client):
    client, task_id, _ = mongo_client

    response = client.put(
        f"/mongo-preview/tasks/{task_id}",
        json={"title": "Updated task"}
    )

    assert response.status_code == 422

    task = client.get(
        f"/mongo-preview/tasks/{task_id}"
    )

    assert task.json()["title"] == "Test Mongo Task"
    assert task.json()["completed"] is False