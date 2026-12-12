import { useState } from "react";
import TaskItem from "./TaskItem.jsx";

function TaskList({ tasks, statusFilter }) {
    const [searchQuery, setSearchQuery] = useState("");

    let filteredTasks;

    if (statusFilter === "completed") {
        filteredTasks = tasks.filter((task) => task.completed);
    } else if (statusFilter === "active") {
        filteredTasks = tasks.filter((task) => !task.completed);
    } else {
        filteredTasks = tasks;
    }

    const normalizedQuery = searchQuery.trim().toLowerCase();

    filteredTasks = filteredTasks.filter((task) => {
        return task.title.toLowerCase().includes(normalizedQuery);
    });

    return (
        <main className="main">
            <input
                aria-label="Search tasks"
                id="search-task"
                type="search"
                value={searchQuery}
                onChange={(event) => setSearchQuery(event.target.value)}
                placeholder="Search your task..."
            />
            <ul className="task-container">
                {filteredTasks.map((task) => (
                    <TaskItem key={task.id} task={task} />
                ))}
            </ul>
        </main>
    );
}

export default TaskList;
