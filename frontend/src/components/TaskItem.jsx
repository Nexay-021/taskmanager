import { useState } from "react";

function TaskItem({ task, updateTaskStatus, renameTask }) {
    const [isUpdating, setIsUpdating] = useState(false);
    const [updateError, setUpdateError] = useState(false);
    const [isEditing, setIsEditing] = useState(false);
    const [editedTitle, setEditedTitle] = useState("");
    const [isSaving, setIsSaving] = useState(false);
    const [renameError, setRenameError] = useState(false);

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

    function handleRename() {
        setEditedTitle(task.title);
        setIsEditing(true);
    }

    function handleCancel() {
        setIsEditing(false);
        setRenameError(false);
    }

    async function handleSave() {
        const cleanTitle = editedTitle.trim();
        if (cleanTitle === "" || cleanTitle.length > 30) {
            return;
        }
        try {
            setRenameError(false);
            setIsSaving(true);

            const result = await renameTask(
                task.id,
                cleanTitle,
                task.completed,
            );
            if (result === true) {
                setIsEditing(false);
            } else {
                setRenameError(true);
            }
        } finally {
            setIsSaving(false);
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
                {renameError && (
                    <p role="alert">Failed to rename task. Please try again.</p>
                )}

                <input
                    type="checkbox"
                    className="check-finished"
                    checked={task.completed}
                    disabled={isUpdating || isEditing}
                    onChange={(event) => handleStatusChange(event)}
                />
                {isEditing ? (
                    <input
                        type="text"
                        className="editing-title"
                        maxLength={30}
                        value={editedTitle}
                        onChange={(event) => setEditedTitle(event.target.value)}
                        disabled={isSaving}
                    />
                ) : (
                    <span className="task-title">{task.title}</span>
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
                            disabled={isUpdating}
                        >
                            Rename
                        </button>
                        <button className="delete-button" type="button">
                            Delete
                        </button>
                    </>
                )}
            </div>
        </li>
    );
}

export default TaskItem;
