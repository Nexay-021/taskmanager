import { useState } from "react";
function Header({ createTask, loading, error }) {
    const [taskTitle, setTaskTitle] = useState("");
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [creationError, setCreationError] = useState(false);
    const [validationError, setValidationError] = useState(false);

    async function handleSubmit(event) {
        event.preventDefault();
        setValidationError(false);
        setCreationError(false);

        const cleanTitle = taskTitle.trim();

        if (cleanTitle.length > 30 || cleanTitle === "") {
            setValidationError(true);
            return;
        }

        setIsSubmitting(true);
        try {
            const success = await createTask(cleanTitle);
            if (success) {
                setTaskTitle("");
            } else {
                setCreationError(true);
            }
        } finally {
            setIsSubmitting(false);
        }
    }

    return (
        <header className="header">
            <h1 className="main-heading">TaskManager</h1>
            <form className="form" onSubmit={handleSubmit}>
                <input
                    aria-label="Add task"
                    className="add-task"
                    type="text"
                    value={taskTitle}
                    onChange={(event) => {
                        setTaskTitle(event.target.value);
                        setValidationError(false);
                    }}
                    placeholder="Enter your task..."
                    required
                    maxLength={30}
                    disabled={loading || isSubmitting || error !== null}
                />
                <button
                    type="submit"
                    disabled={loading || isSubmitting || error !== null}
                >
                    {isSubmitting ? "Adding..." : "+ Add Task"}
                </button>
            </form>
            {validationError && (
                <p className="error-message" role="alert">
                    Enter a valid title between 1 and 30 characters.
                </p>
            )}
            {creationError && (
                <p className="error-message" role="alert">
                    Failed to create task. Please try again.
                </p>
            )}
        </header>
    );
}

export default Header;
