import pytest
from fastapi.testclient import TestClient
from pymongo import MongoClient

from main import app


@pytest.fixture
def mongo_client(monkeypatch):
    monkeypatch.setenv(
        "MONGODB_DATABASE",
        "task_manager_test"
    )

    with TestClient(app) as client:
        assert (
            app.state.mongo_tasks.database.name
            == "task_manager_test"
        )

        db_client = MongoClient(
            "mongodb://localhost:27017"
        )

        try:
            collection = db_client["task_manager_test"]["tasks"]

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