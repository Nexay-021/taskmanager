import { useState, useEffect } from "react";
import Header from "./components/Header.jsx";
import TaskList from "./components/TaskList.jsx";
import Footer from "./components/Footer.jsx";

function App() {
    const [tasks, setTasks] = useState([]);
    const [statusFilter, setStatusFilter] = useState("all");
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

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

    return (
        <div className="wrapper">
            <Header />
            {loading && <p role="status">Loading...</p>}
            {!loading && error && <p role="alert">{error}</p>}
            {!loading && !error && (
                <TaskList tasks={tasks} statusFilter={statusFilter} />
            )}
            <Footer tasks={tasks} setStatusFilter={setStatusFilter} />
        </div>
    );
}

export default App;
