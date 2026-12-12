function Footer({ tasks, setStatusFilter }) {
    return (
        <footer className="footer">
            <div className="filter-buttons-wrapper">
                <button
                    type="button"
                    className="all-button"
                    onClick={() => setStatusFilter("all")}
                >
                    <span className="counter">{tasks.length}</span>
                    <span className="filters">All</span>
                </button>
                <button
                    type="button"
                    className="active-button"
                    onClick={() => setStatusFilter("active")}
                >
                    <span className="counter">
                        {tasks.filter((task) => !task.completed).length}
                    </span>
                    <span className="filters">Active</span>
                </button>
                <button
                    type="button"
                    className="completed-button"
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
