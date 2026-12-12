function Header() {
    return (
        <header className="header">
            <h1>TaskManager</h1>
            <form className="form">
                <input
                    aria-label="Add task"
                    className="add-task"
                    type="text"
                    placeholder="Enter your task..."
                    required
                    maxLength={30}
                />
                <button type="submit">+ Add Task</button>
            </form>
        </header>
    );
}

export default Header;
