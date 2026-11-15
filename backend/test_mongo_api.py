import pytest
from fastapi.testclient import TestClient
from pymongo import MongoClient

from main import app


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

            try:
                yield client, str(result.inserted_id)

            finally:
                # Teardown: delete only our test document
                collection.delete_one({
                    "_id": result.inserted_id
                })

        finally:
            db_client.close()


def test_get_mongo_tasks(mongo_client):
    client, task_id = mongo_client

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
    client, task_id = mongo_client

    response = client.get(
        f"/mongo-preview/tasks/{task_id}"
    )

    assert response.status_code == 200
    assert response.json()["id"] == task_id
    assert response.json()["title"] == "Test Mongo Task"


def test_get_invalid_mongo_task(mongo_client):
    client, _ = mongo_client

    response = client.get(
        "/mongo-preview/tasks/hello"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"