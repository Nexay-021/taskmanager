import { useState } from "react";

function TaskItem({
    task,
    updateTaskStatus,
    renameTask,
    deleteTask,
    pendingOperation,
    taskError,
    clearTaskError,
}) {
    const [isEditing, setIsEditing] = useState(false);
    const [editedTitle, setEditedTitle] = useState("");
    const [validationError, setValidationError] = useState(false);

    const isUpdating = pendingOperation === "updating";
    const isSaving = pendingOperation === "saving";
    const isDeleting = pendingOperation === "deleting";

    async function handleStatusChange(event) {
        await updateTaskStatus(task.id, event.target.checked);
    }

    function handleRename() {
        setValidationError(false);
        setEditedTitle(task.title);
        setIsEditing(true);
        clearTaskError(task.id);
    }

    function handleCancel() {
        setValidationError(false);
        setIsEditing(false);
        clearTaskError(task.id);
    }

    async function handleSave() {
        setValidationError(false);
        clearTaskError(task.id);
        const cleanTitle = editedTitle.trim();
        if (cleanTitle === "" || cleanTitle.length > 30) {
            setValidationError(true);
            return;
        }

        const result = await renameTask(task.id, cleanTitle, task.completed);
        if (result === true) {
            setIsEditing(false);
        }
    }

    async function handleDelete() {
        const confirm = window.confirm("Are you sure");
        if (confirm === false) {
            return;
        }

        await deleteTask(task.id);
    }

    const isBusy = isSaving || isUpdating || isDeleting;

    return (
        <li className="task">
            <div className="task-wrapper">
                {taskError && (
                    <p className="error-message" role="alert">
                        {taskError}
                    </p>
                )}
                {validationError && (
                    <p className="error-message" role="alert">
                        Enter a valid title between 1 and 30 characters.
                    </p>
                )}

                <input
                    aria-label={`Checkbox for ${task.title}`}
                    type="checkbox"
                    className="check-finished"
                    checked={task.completed}
                    disabled={isBusy || isEditing}
                    onChange={(event) => handleStatusChange(event)}
                />
                {isEditing ? (
                    <input
                        aria-label="Edit Title"
                        type="text"
                        className="editing-title"
                        maxLength={30}
                        value={editedTitle}
                        onChange={(event) => {
                            setEditedTitle(event.target.value);
                            setValidationError(false);
                        }}
                        disabled={isSaving}
                    />
                ) : (
                    <span
                        className={`task-title ${task.completed ? "task-title-completed" : ""}`}
                    >
                        {task.title}
                    </span>
                )}
            </div>
            <div className="task-buttons">
                {isEditing ? (
                    <>
                        <button
                            className="rename-button"
                            type="button"
                            onClick={handleSave}
                            disabled={isSaving}
                        >
                            {isSaving ? "Saving..." : "Save"}
                        </button>
                        <button
                            className="delete-button"
                            type="button"
                            onClick={handleCancel}
                            disabled={isSaving}
                        >
                            Cancel
                        </button>
                    </>
                ) : (
                    <>
                        <button
                            className="rename-button"
                            type="button"
                            onClick={handleRename}
                            disabled={isBusy}
                        >
                            Rename
                        </button>
                        <button
                            className="delete-button"
                            type="button"
                            onClick={handleDelete}
                            disabled={isBusy}
                        >
                            {isDeleting ? "Deleting..." : "Delete"}
                        </button>
                    </>
                )}
            </div>
        </li>
    );
}
export default TaskItem;
