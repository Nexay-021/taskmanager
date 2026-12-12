function TaskItem({ task }) {
    return (
        <li className="task">
            <div className="task-wrapper">
                <input
                    type="checkbox"
                    className="check-finished"
                    checked={task.completed}
                    readOnly
                />
                <span className="task-title">{task.title}</span>
            </div>
            <div className="task-buttons">
                <button className="rename-button" type="button">
                    Rename
                </button>
                <button className="delete-button" type="button">
                    Delete
                </button>
            </div>
        </li>
    );
}

export default TaskItem;
