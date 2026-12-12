import logging
import os
from contextlib import asynccontextmanager

import psycopg
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from models import (
    TaskCreate,
    TaskReplace,
    TaskResponse,
    TaskStatusUpdate,
)
from psycopg_pool import AsyncConnectionPool

load_dotenv()

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL is not configured")

    pool = AsyncConnectionPool(
        conninfo=database_url, min_size=1, max_size=3, open=False
    )
    try:
        await pool.open(wait=True)
        app.state.pg_pool = pool

        yield

    finally:
        await pool.close()


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE"],
    allow_headers=["Content-Type"],
)


@app.exception_handler(psycopg.OperationalError)
async def database_error_handler(request: Request, exc: psycopg.OperationalError):
    logger.error("Database operation failed: %s", exc)
    return JSONResponse(
        status_code=503, content={"detail": "Database temporarily unavailable"}
    )


def serialize_task(row):
    return {"id": row[0], "title": row[1], "completed": row[2]}


@app.get("/tasks", response_model=list[TaskResponse])
async def get_tasks(request: Request):
    pool = request.app.state.pg_pool

    async with pool.connection() as conn:
        cursor = await conn.execute(
            "SELECT id, title, completed FROM tasks ORDER BY id"
        )
        rows = await cursor.fetchall()

    results = []

    for task in rows:
        results.append(serialize_task(task))

    return results


@app.get("/tasks/{task_id}", response_model=TaskResponse)
async def get_task(task_id: int, request: Request):
    pool = request.app.state.pg_pool

    async with pool.connection() as conn:
        cursor = await conn.execute(
            "SELECT id, title, completed FROM tasks WHERE id = %s", (task_id,)
        )
        row = await cursor.fetchone()

        if row is None:
            raise HTTPException(status_code=404, detail="Task not found")

    return serialize_task(row)


@app.post("/tasks", status_code=201, response_model=TaskResponse)
async def create_task(task: TaskCreate, request: Request):
    pool = request.app.state.pg_pool

    async with pool.connection() as conn:
        cursor = await conn.execute(
            "INSERT INTO tasks(title) VALUES(%s) RETURNING id, title, completed",
            (task.title,),
        )
        row = await cursor.fetchone()

    return serialize_task(row)


@app.patch("/tasks/{task_id}", response_model=TaskResponse)
async def update_task(task_id: int, update: TaskStatusUpdate, request: Request):
    pool = request.app.state.pg_pool

    async with pool.connection() as conn:
        cursor = await conn.execute(
            "UPDATE tasks SET completed = %s WHERE id = %s RETURNING id, title, completed",
            (update.completed, task_id),
        )
        row = await cursor.fetchone()

        if row is None:
            raise HTTPException(status_code=404, detail="Task not found")

    return serialize_task(row)


@app.put("/tasks/{task_id}", response_model=TaskResponse)
async def replace_task(task_id: int, replacement: TaskReplace, request: Request):
    pool = request.app.state.pg_pool

    async with pool.connection() as conn:
        cursor = await conn.execute(
            "UPDATE tasks SET title = %s, completed = %s WHERE id = %s RETURNING id, title, completed",
            (replacement.title, replacement.completed, task_id),
        )
        row = await cursor.fetchone()

        if row is None:
            raise HTTPException(status_code=404, detail="Task not found")

    return serialize_task(row)


@app.delete("/tasks/{task_id}")
async def delete_task(task_id: int, request: Request):
    pool = request.app.state.pg_pool

    async with pool.connection() as conn:
        cursor = await conn.execute(
            "DELETE FROM tasks WHERE id = %s RETURNING id;", (task_id,)
        )
        row = await cursor.fetchone()

    if row is None:
        raise HTTPException(status_code=404, detail="Task not found")

    return {"message": "Task deleted successfully"}
