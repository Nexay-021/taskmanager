import os
from contextlib import asynccontextmanager

from bson import ObjectId
from fastapi import FastAPI, HTTPException, Request
from pymongo import AsyncMongoClient

from models import (
    TaskCreate,
    TaskStatusUpdate,
    TaskReplace,
    TaskResponse,
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    client = AsyncMongoClient("mongodb://localhost:27017")

    try:
        await client.admin.command("ping")

        database_name = os.getenv("MONGODB_DATABASE", "task_manager")

        db = client[database_name]
        app.state.mongo_tasks = db["tasks"]

        print(f"Connected to MongoDB database: {database_name}")
        yield

    finally:
        await client.close()
        print("MongoDB disconnected")


app = FastAPI(lifespan=lifespan)

def serialize_task(task: dict) -> dict:
    return {
        "id": str(task["_id"]),
        "title": task["title"],
        "completed": task["completed"]
    }

@app.get(
    "/tasks",
    response_model=list[TaskResponse]
)
async def get_tasks(request: Request):
    collection = request.app.state.mongo_tasks

    cursor = collection.find({})
    results = []

    async for task in cursor:
        results.append(serialize_task(task))

    return results

@app.get(
    "/tasks/{task_id}",
    response_model=TaskResponse
)
async def get_task(task_id: str, request: Request):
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

    return serialize_task(task)

@app.post("/tasks", status_code=201,
    response_model=TaskResponse)
async def create_task(task: TaskCreate, request: Request):
    collection = request.app.state.mongo_tasks

    new_task = {
        "title": task.title,
        "completed": False
    }

    result = await collection.insert_one(new_task)

    return {
        "id": str(result.inserted_id),
        "title": task.title,
        "completed": False
    }

@app.patch("/tasks/{task_id}",
    response_model=TaskResponse)
async def update_task(
    task_id: str,
    update: TaskStatusUpdate,
    request: Request
):
    if not ObjectId.is_valid(task_id):
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    mongo_id = ObjectId(task_id)
    collection = request.app.state.mongo_tasks

    result = await collection.update_one(
        {"_id": mongo_id},
        {"$set": {"completed": update.completed}}
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    task = await collection.find_one({"_id": mongo_id})

    return serialize_task(task)

@app.put("/tasks/{task_id}",
    response_model=TaskResponse)
async def replace_task(
    task_id: str,
    replacement: TaskReplace,
    request: Request
):
    if not ObjectId.is_valid(task_id):
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    mongo_id = ObjectId(task_id)
    collection = request.app.state.mongo_tasks

    new_document = {
        "title": replacement.title,
        "completed": replacement.completed
    }

    result = await collection.replace_one(
        {"_id": mongo_id},
        new_document
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    task = await collection.find_one({"_id": mongo_id})

    return serialize_task(task)

@app.delete("/tasks/{task_id}")
async def delete_task(task_id: str, request: Request):

    if not ObjectId.is_valid(task_id):
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    mongo_id = ObjectId(task_id)
    collection = request.app.state.mongo_tasks

    result = await collection.delete_one({
        "_id": mongo_id
    })

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return {"message": "Task deleted successfully"}