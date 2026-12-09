import { useState } from "react";
import Header from "./components/Header.jsx";
import TaskList from "./components/TaskList.jsx";
import Footer from "./components/Footer.jsx";

function App() {
    const [tasks, setTasks] = useState([]);
    const [statusFilter, setStatusFilter] = useState("all");

    return (
        <>
            <Header />
            <TaskList />
            <Footer />
        </>
    );
}

export default App;
