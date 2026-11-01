
tasks = [
    {"id": 1, "title": "Learn FastAPI", "completed": False},
    {"id": 2, "title": "Build Task Manager", "completed": False}
]

next_id = 3

def generate_id():
    global next_id
    
    assigned_id = next_id
    next_id += 1
    return assigned_id