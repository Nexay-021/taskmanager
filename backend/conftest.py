import asyncio
import os

import psycopg
import pytest
from fastapi.testclient import TestClient
from main import app


def reset_test_database(test_database_url):
    if not test_database_url:
        raise RuntimeError("TEST_DATABASE_URL is not configured")

    with psycopg.connect(test_database_url) as conn:
        cursor = conn.execute("SELECT current_database()")
        result = cursor.fetchone()

        if result != ("task_manager_test",):
            raise RuntimeError("Unsafe test database configuration")

        conn.execute("DELETE FROM tasks")


@pytest.fixture
def postgres_client(monkeypatch):
    test_database_url = os.getenv("TEST_DATABASE_URL")

    reset_test_database(test_database_url)

    monkeypatch.setenv("DATABASE_URL", test_database_url)

    # Psycopg async requires a compatible event loop on Windows.
    with TestClient(
        app, backend_options={"loop_factory": asyncio.SelectorEventLoop}
    ) as client:
        try:
            yield client
        finally:
            reset_test_database(test_database_url)
