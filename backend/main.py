from fastapi import FastAPI, HTTPException
from models import TaskCreate, TaskStatusUpdate, TaskReplace 

app = FastAPI()

tasks = [
    {"id": 1, "title": "Learn FastAPI", "completed": False},
    {"id": 2, "title": "Build Task Manager", "completed": False}
]

next_id = 3

@app.get("/tasks")
def get_tasks():
    return tasks

@app.get("/tasks/{id}")
def get_task(id: int):
    for task in tasks:
        if task["id"] == id:
            return task

    raise HTTPException(status_code=404, detail="Task not found")

@app.post("/tasks", status_code=201)
def create_task(task: TaskCreate):
    global next_id

    assigned_id = next_id
    next_id += 1

    new_task = {
        "id": assigned_id,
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

    raise HTTPException(status_code=404, detail="Task not foundd")

@app.delete("/tasks/{id}")
def delete_task(id: int):

    message = "Task deleted successfully"
    for task in tasks:
        if task["id"] == id:
            tasks.remove(task)

            return {"message": message}

    raise HTTPException(status_code=404, detail="Task not found")