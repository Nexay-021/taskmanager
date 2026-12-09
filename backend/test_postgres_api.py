import os

import psycopg
import pytest


def test_get_empty_tasks(postgres_client):
    response = postgres_client.get("/tasks")

    assert response.status_code == 200
    assert response.json() == []


def test_get_tasks(postgres_client):
    response1 = postgres_client.post("/tasks", json={"title": "First Task"})
    response2 = postgres_client.post("/tasks", json={"title": "Second Task"})

    assert response1.status_code == 201
    assert response2.status_code == 201

    result = postgres_client.get("/tasks")
    assert result.status_code == 200

    tasks = result.json()

    assert len(tasks) == 2

    assert tasks[0]["title"] == "First Task"
    assert tasks[0]["completed"] is False
    assert tasks[1]["title"] == "Second Task"
    assert tasks[1]["completed"] is False


def test_get_existing_task(postgres_client):
    response = postgres_client.post("/tasks", json={"title": "Learn PostgreSQL"})

    assert response.status_code == 201
    task_id = response.json()["id"]

    result = postgres_client.get(f"/tasks/{task_id}")
    assert result.status_code == 200

    task = result.json()

    assert task["id"] == task_id
    assert task["title"] == "Learn PostgreSQL"
    assert task["completed"] is False


def test_get_nonexistent_task(postgres_client):
    response = postgres_client.get("/tasks/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


def test_get_invalid_task_id(postgres_client):
    response = postgres_client.get("/tasks/hello")

    assert response.status_code == 422


def test_create_task(postgres_client):
    response = postgres_client.post("/tasks", json={"title": "Learn FastAPI"})
    assert response.status_code == 201

    task = response.json()
    task_id = task["id"]

    assert isinstance(task_id, int)
    assert task["title"] == "Learn FastAPI"
    assert task["completed"] is False

    result = postgres_client.get(f"/tasks/{task_id}")

    assert result.status_code == 200
    assert result.json() == task


def test_create_task_title_trimming(postgres_client):
    response = postgres_client.post("/tasks", json={"title": "   Learn Python   "})
    assert response.status_code == 201

    task_id = response.json()["id"]
    assert response.json()["title"] == "Learn Python"

    result = postgres_client.get(f"/tasks/{task_id}")
    assert result.status_code == 200
    assert result.json() == response.json()


@pytest.mark.parametrize("invalid_title", ["", "   ", 123, "x" * 31])
def test_create_task_invalid_title(postgres_client, invalid_title):
    response = postgres_client.post("/tasks", json={"title": invalid_title})
    assert response.status_code == 422

    result = postgres_client.get("/tasks")
    assert result.status_code == 200
    assert result.json() == []


def test_create_task_missing_title(postgres_client):
    response = postgres_client.post("/tasks", json={})
    assert response.status_code == 422

    result = postgres_client.get("/tasks")
    assert result.status_code == 200
    assert result.json() == []


def test_update_task(postgres_client):
    response = postgres_client.post("/tasks", json={"title": "Learn SQL"})
    assert response.status_code == 201
    task_id = response.json()["id"]

    result = postgres_client.patch(f"/tasks/{task_id}", json={"completed": True})
    assert result.status_code == 200

    task = result.json()
    assert task["id"] == task_id
    assert task["title"] == "Learn SQL"
    assert task["completed"] is True

    get_result = postgres_client.get(f"/tasks/{task_id}")
    assert get_result.status_code == 200
    assert get_result.json() == task


def test_update_nonexistent_task(postgres_client):
    response = postgres_client.patch("/tasks/999", json={"completed": True})
    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"

    result = postgres_client.get("/tasks")
    assert result.status_code == 200
    assert result.json() == []


def test_update_task_invalid_status(postgres_client):
    response = postgres_client.post("/tasks", json={"title": "Learn Python"})
    assert response.status_code == 201

    task = response.json()
    task_id = task["id"]

    result = postgres_client.patch(
        f"/tasks/{task_id}", json={"completed": "not-a-boolean"}
    )
    assert result.status_code == 422

    get_result = postgres_client.get(f"/tasks/{task_id}")
    assert get_result.status_code == 200
    assert get_result.json() == task


def test_replace_task(postgres_client):
    response = postgres_client.post("/tasks", json={"title": "Learn Python"})
    assert response.status_code == 201
    task_id = response.json()["id"]

    result = postgres_client.put(
        f"/tasks/{task_id}", json={"title": "Master PostgreSQL", "completed": True}
    )
    assert result.status_code == 200
    put_task = result.json()
    assert task_id == put_task["id"]
    assert put_task["title"] == "Master PostgreSQL"
    assert put_task["completed"] is True

    get_result = postgres_client.get(f"/tasks/{task_id}")
    assert get_result.status_code == 200
    assert get_result.json() == put_task


def test_replace_nonexistent_task(postgres_client):
    response = postgres_client.put(
        "/tasks/999", json={"title": "Learn PostgreSQL", "completed": True}
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"

    result = postgres_client.get("/tasks")
    assert result.status_code == 200
    assert result.json() == []


def test_replace_task_missing_completed(postgres_client):
    response = postgres_client.post("/tasks", json={"title": "Learn Python"})
    assert response.status_code == 201
    task_id = response.json()["id"]

    result = postgres_client.put(
        f"/tasks/{task_id}", json={"title": "Learn PostgreSQL"}
    )
    assert result.status_code == 422

    get_result = postgres_client.get(f"/tasks/{task_id}")
    assert get_result.status_code == 200
    assert get_result.json() == response.json()


def test_replace_task_invalid_title(postgres_client):
    response = postgres_client.post("/tasks", json={"title": "Learn Python"})
    assert response.status_code == 201
    task_id = response.json()["id"]

    result = postgres_client.put(
        f"/tasks/{task_id}", json={"title": "   ", "completed": True}
    )
    assert result.status_code == 422

    get_result = postgres_client.get(f"/tasks/{task_id}")
    assert get_result.status_code == 200
    assert get_result.json() == response.json()


def test_delete_task(postgres_client):
    response = postgres_client.post("/tasks", json={"title": "Learn Python"})
    assert response.status_code == 201
    task_id = response.json()["id"]

    result = postgres_client.delete(f"/tasks/{task_id}")
    assert result.status_code == 200
    assert result.json()["message"] == "Task deleted successfully"

    get_result = postgres_client.get(f"/tasks/{task_id}")
    assert get_result.status_code == 404

    get_results = postgres_client.get("/tasks")
    assert get_results.status_code == 200
    assert get_results.json() == []


def test_delete_nonexistent_task(postgres_client):
    response = postgres_client.delete("/tasks/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"

    get_results = postgres_client.get("/tasks")
    assert get_results.status_code == 200
    assert get_results.json() == []


def test_task_database_persistence(postgres_client):
    response = postgres_client.post("/tasks", json={"title": "   Learn Python   "})
    assert response.status_code == 201
    task_id = response.json()["id"]

    test_database_url = os.getenv("TEST_DATABASE_URL")

    with psycopg.connect(test_database_url) as conn:
        cursor = conn.execute(
            "SELECT id, title, completed FROM tasks where id = %s", (task_id,)
        )
        result = cursor.fetchone()

        assert result == (task_id, "Learn Python", False)
