import { useState } from "react";
function Header({ createTask, creationError }) {
    const [taskTitle, setTaskTitle] = useState("");
    const [isSubmitting, setIsSubmitting] = useState(false);

    async function handleSubmit(event) {
        event.preventDefault();

        const cleanTitle = taskTitle.trim();

        if (cleanTitle.length > 30 || cleanTitle === "") {
            return;
        }
        console.log(cleanTitle);
        setIsSubmitting(true);
        try {
            const success = await createTask(cleanTitle);
            if (success) {
                setTaskTitle("");
            }
        } finally {
            setIsSubmitting(false);
        }
    }

    return (
        <header className="header">
            <h1>TaskManager</h1>
            <form className="form" onSubmit={handleSubmit}>
                <input
                    aria-label="Add task"
                    className="add-task"
                    type="text"
                    value={taskTitle}
                    onChange={(event) => setTaskTitle(event.target.value)}
                    placeholder="Enter your task..."
                    required
                    maxLength={30}
                    disabled={isSubmitting}
                />
                <button type="submit" disabled={isSubmitting}>
                    {isSubmitting ? "Adding..." : "+ Add Task"}
                </button>
            </form>
            {creationError && (
                <p role="alert">Failed to create task. Please try again.</p>
            )}
        </header>
    );
}

export default Header;
