function Footer({ tasks, setStatusFilter, statusFilter }) {
    return (
        <footer className="footer">
            <div className="filter-buttons-wrapper">
                <button
                    type="button"
                    className={`all-button ${statusFilter === "all" ? "selected" : ""}`}
                    onClick={() => setStatusFilter("all")}
                >
                    <span className="counter">{tasks.length}</span>
                    <span className="filters">All</span>
                </button>
                <button
                    type="button"
                    className={`active-button ${statusFilter === "active" ? "selected" : ""}`}
                    onClick={() => setStatusFilter("active")}
                >
                    <span className="counter">
                        {tasks.filter((task) => !task.completed).length}
                    </span>
                    <span className="filters">Active</span>
                </button>
                <button
                    type="button"
                    className={`completed-button ${statusFilter === "completed" ? "selected" : ""}`}
                    onClick={() => setStatusFilter("completed")}
                >
                    <span className="counter">
                        {tasks.filter((task) => task.completed).length}
                    </span>
                    <span className="filters">Completed</span>
                </button>
            </div>
        </footer>
    );
}

export default Footer;
