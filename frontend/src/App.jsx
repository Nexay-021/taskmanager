import { useState, useEffect } from "react";
import Header from "./components/Header.jsx";
import TaskList from "./components/TaskList.jsx";
import Footer from "./components/Footer.jsx";

function App() {
    const [tasks, setTasks] = useState([]);
    const [statusFilter, setStatusFilter] = useState("all");
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [creationError, setCreationError] = useState(null);

    useEffect(() => {
        async function getTasks() {
            try {
                setLoading(true);
                setError(null);
                const response = await fetch("http://localhost:8000/tasks");
                if (!response.ok) {
                    throw new Error(`HTTP ${response.status}`);
                }
                const data = await response.json();
                if (!Array.isArray(data)) {
                    throw new Error("Invalid tasks data");
                }
                console.log(data);
                setTasks(data);
            } catch (err) {
                console.log(err);
                setError(err.message);
            } finally {
                setLoading(false);
            }
        }
        getTasks();
    }, []);

    async function createTask(title) {
        try {
            setCreationError(null);
            const response = await fetch("http://localhost:8000/tasks", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    title: title,
                }),
            });
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}`);
            }
            const data = await response.json();
            setTasks((prev) => [...prev, data]);
            console.log(data);
            return true;
        } catch (err) {
            console.log(err);
            setCreationError(err.message);
            return false;
        }
    }

    async function updateTaskStatus(taskId, completed) {
        try {
            const response = await fetch(
                `http://localhost:8000/tasks/${taskId}`,
                {
                    method: "PATCH",
                    headers: {
                        "Content-Type": "application/json",
                    },
                    body: JSON.stringify({
                        completed: completed,
                    }),
                },
            );
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}`);
            }
            const data = await response.json();
            setTasks((prev) =>
                prev.map((task) => {
                    if (data.id === task.id) {
                        task = data;
                    }
                    return task;
                }),
            );
            console.log(data);
            return true;
        } catch (err) {
            console.log(err);
            return false;
        }
    }

    async function renameTask(taskId, title, completed) {
        try {
            const response = await fetch(
                `http://localhost:8000/tasks/${taskId}`,
                {
                    method: "PUT",
                    headers: {
                        "Content-Type": "application/json",
                    },
                    body: JSON.stringify({
                        title: title,
                        completed: completed,
                    }),
                },
            );
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}`);
            }
            const data = await response.json();
            setTasks((prev) =>
                prev.map((task) => {
                    if (data.id === task.id) {
                        task = data;
                    }
                    return task;
                }),
            );
            console.log(data);
            return true;
        } catch (err) {
            console.log(err);
            return false;
        }
    }

    async function deleteTask(taskId) {
        try {
            const response = await fetch(
                `http://localhost:8000/tasks/${taskId}`,
                {
                    method: "DELETE",
                },
            );
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}`);
            }
            setTasks((prev) => prev.filter((task) => task.id !== taskId));
            return true;
        } catch (err) {
            console.log(err);
            return false;
        }
    }

    return (
        <div className="wrapper">
            <Header createTask={createTask} creationError={creationError} />
            {loading && <p role="status">Loading...</p>}
            {!loading && error && <p role="alert">{error}</p>}
            {!loading && !error && (
                <TaskList
                    tasks={tasks}
                    statusFilter={statusFilter}
                    updateTaskStatus={updateTaskStatus}
                    renameTask={renameTask}
                    deleteTask={deleteTask}
                />
            )}
            <Footer tasks={tasks} setStatusFilter={setStatusFilter} />
        </div>
    );
}

export default App;
