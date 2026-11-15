from fastapi import FastAPI, HTTPException, Request
from models import TaskCreate, TaskStatusUpdate, TaskReplace 
from storage import tasks, generate_id

from contextlib import asynccontextmanager
from pymongo import AsyncMongoClient
from bson import ObjectId

import os


@asynccontextmanager
async def lifespan(app: FastAPI):
    client = AsyncMongoClient("mongodb://localhost:27017")

    try:
        await client.admin.command("ping")

        database_name = os.getenv("MONGODB_DATABASE", "task_manager")

        db = client[database_name]
        app.state.mongo_tasks = db["tasks"]

        print(f"Connected to MongoDB database: {database_name}")

        print("MongoDB connected")
        yield

    finally:
        await client.close()
        print("MongoDB disconnected")


app = FastAPI(lifespan=lifespan)


@app.get("/mongo-preview/tasks/{task_id}")
async def get_mongo_task(task_id: str, request: Request):
    if not ObjectId.is_valid(task_id):
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    collection = request.app.state.mongo_tasks

    task = await collection.find_one({
        "_id": ObjectId(task_id)
    })

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return {
        "id": str(task["_id"]),
        "title": task["title"],
        "completed": task["completed"]
    }

@app.get("/tasks")
def get_tasks():
    return tasks

@app.get("/mongo-preview/tasks")
async def get_mongo_tasks(request: Request):
    collection = request.app.state.mongo_tasks

    cursor = collection.find({})
    results = []

    async for task in cursor:
        results.append({
            "id": str(task["_id"]),
            "title": task["title"],
            "completed": task["completed"]
        })

    return results

@app.get("/tasks/{id}")
def get_task(id: int):
    for task in tasks:
        if task["id"] == id:
            return task

    raise HTTPException(status_code=404, detail="Task not found")

@app.post("/tasks", status_code=201)
def create_task(task: TaskCreate):

    new_task = {
        "id": generate_id(),
        "title": task.title,
        "completed": False
    }

    tasks.append(new_task)
    return new_task

@app.patch("/tasks/{id}")
def update_task_status(id: int, update: TaskStatusUpdate):
    for task in tasks:
        if task["id"] == id:
            task["completed"] = update.completed

            return task

    raise HTTPException(status_code=404, detail="Task not found")

@app.put("/tasks/{id}")
def replace_task(id: int, replacement: TaskReplace):
    for task in tasks:
        if task["id"] == id:
            task["completed"] = replacement.completed
            task["title"] = replacement.title

            return task

    raise HTTPException(status_code=404, detail="Task not found")

@app.delete("/tasks/{id}")
def delete_task(id: int):

    message = "Task deleted successfully"
    for task in tasks:
        if task["id"] == id:
            tasks.remove(task)

            return {"message": message}

    raise HTTPException(status_code=404, detail="Task not found")