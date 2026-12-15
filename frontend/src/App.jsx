import { useState, useEffect } from "react";
import Header from "./components/Header.jsx";
import TaskList from "./components/TaskList.jsx";
import Footer from "./components/Footer.jsx";

const API_BASE_URL = "http://localhost:8000";

function App() {
    const [tasks, setTasks] = useState([]);
    const [statusFilter, setStatusFilter] = useState("all");
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [retryCount, setRetryCount] = useState(0);
    const [pendingOperations, setPendingOperations] = useState({});
    const [taskErrors, setTaskErrors] = useState({});

    function setTaskError(taskId, message) {
        setTaskErrors((prev) => {
            return { ...prev, [taskId]: message };
        });
    }

    function clearTaskError(taskId) {
        setTaskErrors((prev) => {
            const updatedErrors = { ...prev };
            delete updatedErrors[taskId];
            return updatedErrors;
        });
    }

    function startOperation(taskId, operation) {
        setPendingOperations((prev) => {
            return { ...prev, [taskId]: operation };
        });
    }

    function finishOperation(taskId) {
        setPendingOperations((prev) => {
            const updatedOperations = { ...prev };
            delete updatedOperations[taskId];
            return updatedOperations;
        });
    }

    useEffect(() => {
        async function getTasks() {
            try {
                setLoading(true);
                setError(null);
                const response = await fetch(`${API_BASE_URL}/tasks`);
                if (!response.ok) {
                    throw new Error(`HTTP ${response.status}`);
                }
                const data = await response.json();
                if (!Array.isArray(data)) {
                    throw new Error("Invalid tasks data");
                }

                setTasks(data);
            } catch (err) {
                console.error(err);
                setError(err.message);
            } finally {
                setLoading(false);
            }
        }
        getTasks();
    }, [retryCount]);

    async function createTask(title) {
        try {
            const response = await fetch(`${API_BASE_URL}/tasks`, {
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

            return true;
        } catch (err) {
            console.error(err);
            return false;
        }
    }

    function replaceTask(updatedTask) {
        setTasks((prev) =>
            prev.map((task) => {
                if (updatedTask.id === task.id) {
                    task = updatedTask;
                }
                return task;
            }),
        );
    }

    async function updateTaskStatus(taskId, completed) {
        try {
            startOperation(taskId, "updating");
            clearTaskError(taskId);
            const response = await fetch(`${API_BASE_URL}/tasks/${taskId}`, {
                method: "PATCH",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    completed: completed,
                }),
            });
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}`);
            }
            const data = await response.json();
            replaceTask(data);

            return true;
        } catch (err) {
            setTaskError(
                taskId,
                "Failed to update task status. Please try again.",
            );
            console.error(err);
            return false;
        } finally {
            finishOperation(taskId);
        }
    }

    async function renameTask(taskId, title, completed) {
        try {
            startOperation(taskId, "saving");
            clearTaskError(taskId);
            const response = await fetch(`${API_BASE_URL}/tasks/${taskId}`, {
                method: "PUT",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    title: title,
                    completed: completed,
                }),
            });
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}`);
            }
            const data = await response.json();
            replaceTask(data);

            return true;
        } catch (err) {
            setTaskError(taskId, "Failed to rename task. Please try again.");
            console.error(err);
            return false;
        } finally {
            finishOperation(taskId);
        }
    }

    async function deleteTask(taskId) {
        try {
            startOperation(taskId, "deleting");
            clearTaskError(taskId);
            const response = await fetch(`${API_BASE_URL}/tasks/${taskId}`, {
                method: "DELETE",
            });
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}`);
            }
            setTasks((prev) => prev.filter((task) => task.id !== taskId));
            return true;
        } catch (err) {
            setTaskError(taskId, "Failed to delete task. Please try again.");
            console.error(err);
            return false;
        } finally {
            finishOperation(taskId);
        }
    }

    return (
        <div className="wrapper">
            <Header createTask={createTask} loading={loading} error={error} />
            {loading && <p role="status">Loading...</p>}
            {!loading && error && (
                <>
                    <p className="error-message" role="alert">
                        Failed to load tasks. Please try again.
                    </p>
                    <button
                        type="button"
                        onClick={() => setRetryCount((prev) => prev + 1)}
                    >
                        Retry
                    </button>
                </>
            )}
            {!loading && !error && (
                <TaskList
                    tasks={tasks}
                    statusFilter={statusFilter}
                    updateTaskStatus={updateTaskStatus}
                    renameTask={renameTask}
                    deleteTask={deleteTask}
                    pendingOperations={pendingOperations}
                    taskErrors={taskErrors}
                    clearTaskError={clearTaskError}
                />
            )}
            <Footer
                tasks={tasks}
                setStatusFilter={setStatusFilter}
                statusFilter={statusFilter}
            />
        </div>
    );
}

export default App;
