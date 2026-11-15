import pytest
from fastapi.testclient import TestClient
from pymongo import MongoClient

from main import app
from bson import ObjectId


@pytest.fixture
def mongo_client(monkeypatch):

    # Select the dedicated test database
    monkeypatch.setenv(
        "MONGODB_DATABASE",
        "task_manager_test"
    )

    with TestClient(app) as client:

        # Safety check before modifying any data
        assert (
            app.state.mongo_tasks.database.name
            == "task_manager_test"
        )

        db_client = MongoClient(
            "mongodb://localhost:27017"
        )

        try:
            collection = db_client["task_manager_test"]["tasks"]

            # Setup: create a known test document
            result = collection.insert_one({
                "title": "Test Mongo Task",
                "completed": False
            })

            created_ids = [result.inserted_id]

            try:
                yield client, str(result.inserted_id), created_ids

            finally:
                for document_id in created_ids:
                    collection.delete_one({"_id": document_id})

        finally:
            db_client.close()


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