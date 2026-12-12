import { useState } from "react";
import Header from "./components/Header.jsx";
import TaskList from "./components/TaskList.jsx";
import Footer from "./components/Footer.jsx";

function App() {
    const [tasks, setTasks] = useState([
        {
            id: 1,
            title: "Learning PostgreSQL",
            completed: false,
        },
        {
            id: 2,
            title: "Learning FastAPI",
            completed: true,
        },
        {
            id: 3,
            title: "Learning Python",
            completed: false,
        },
    ]);
    const [statusFilter, setStatusFilter] = useState("all");

    return (
        <div className="wrapper">
            <Header />
            <TaskList tasks={tasks} statusFilter={statusFilter} />
            <Footer tasks={tasks} setStatusFilter={setStatusFilter} />
        </div>
    );
}

export default App;
