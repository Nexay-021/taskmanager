import { useState } from "react";

function TaskItem({ task, updateTaskStatus }) {
    const [isUpdating, setIsUpdating] = useState(false);
    const [updateError, setUpdateError] = useState(false);

    async function handleStatusChange(event) {
        try {
            setUpdateError(false);
            setIsUpdating(true);
            const result = await updateTaskStatus(
                task.id,
                event.target.checked,
            );

            if (result === false) {
                setUpdateError(true);
            }
        } finally {
            setIsUpdating(false);
        }
    }
    return (
        <li className="task">
            <div className="task-wrapper">
                {updateError && (
                    <p role="alert">
                        Failed to update task status. Please try again.{" "}
                    </p>
                )}

                <input
                    type="checkbox"
                    className="check-finished"
                    checked={task.completed}
                    disabled={isUpdating}
                    onChange={(event) => handleStatusChange(event)}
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
