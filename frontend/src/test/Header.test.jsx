import { test, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import Header from "../components/Header";

test("creates a task and clears the input", async () => {
    const user = userEvent.setup();
    const createTask = vi.fn().mockResolvedValue(true);

    render(<Header createTask={createTask} loading={false} error={null} />);

    const input = screen.getByRole("textbox", { name: "Add task" });
    const button = screen.getByRole("button", { name: "+ Add Task" });

    await user.type(input, "  Learn React  ");
    await user.click(button);

    expect(createTask).toHaveBeenCalledTimes(1);
    expect(createTask).toHaveBeenCalledWith("Learn React");
    expect(input).toHaveValue("");
});

test("rejects a whitespace-only title", async () => {
    const user = userEvent.setup();
    const createTask = vi.fn();

    render(<Header createTask={createTask} loading={false} error={null} />);

    const input = screen.getByRole("textbox", { name: "Add task" });
    const button = screen.getByRole("button", { name: "+ Add Task" });

    await user.type(input, "   ");
    await user.click(button);

    expect(createTask).not.toHaveBeenCalled();
    expect(screen.getByRole("alert")).toBeInTheDocument();
});

test("preserves the input when task creation fails", async () => {
    const user = userEvent.setup();
    const createTask = vi.fn().mockResolvedValue(false);

    render(<Header createTask={createTask} loading={false} error={null} />);

    const input = screen.getByRole("textbox", { name: "Add task" });
    const button = screen.getByRole("button", { name: "+ Add Task" });

    await user.type(input, "Learn React");
    await user.click(button);

    expect(input).toHaveValue("Learn React");
    expect(screen.getByRole("alert")).toHaveTextContent(
        "Failed to create task",
    );
    expect(button).toBeEnabled();
});
