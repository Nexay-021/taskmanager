import { test, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import TaskList from "../components/TaskList";

const tasks = [
    { id: 1, title: "Learn React", completed: false },
    { id: 2, title: "Learn SQL", completed: true },
    { id: 3, title: "Build API", completed: false },
];

function createProps(statusFilter = "all") {
    return {
        tasks,
        statusFilter,
        updateTaskStatus: vi.fn(),
        renameTask: vi.fn(),
        deleteTask: vi.fn(),
        pendingOperations: {},
        taskErrors: {},
        clearTaskError: vi.fn(),
    };
}

test("searches tasks regardless of capitalization", async () => {
    const user = userEvent.setup();

    render(<TaskList {...createProps()} />);

    const search = screen.getByRole("searchbox", {
        name: "Search tasks",
    });

    await user.type(search, "REACT");

    expect(screen.getByText("Learn React")).toBeInTheDocument();
    expect(screen.queryByText("Learn SQL")).not.toBeInTheDocument();
    expect(screen.queryByText("Build API")).not.toBeInTheDocument();
});

test("displays only completed tasks", () => {
    render(<TaskList {...createProps("completed")} />);

    expect(screen.getByText("Learn SQL")).toBeInTheDocument();

    expect(screen.queryByText("Learn React")).not.toBeInTheDocument();
    expect(screen.queryByText("Build API")).not.toBeInTheDocument();
});

test("combines status filtering with search", async () => {
    const user = userEvent.setup();

    render(<TaskList {...createProps("active")} />);

    await user.type(
        screen.getByRole("searchbox", { name: "Search tasks" }),
        "API",
    );

    expect(screen.getByText("Build API")).toBeInTheDocument();

    expect(screen.queryByText("Learn React")).not.toBeInTheDocument();
    expect(screen.queryByText("Learn SQL")).not.toBeInTheDocument();
});
