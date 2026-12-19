import { test, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import TaskItem from "../components/TaskItem";

function createProps() {
    return {
        task: {
            id: 1,
            title: "Learn React",
            completed: false,
        },
        updateTaskStatus: vi.fn().mockResolvedValue(true),
        renameTask: vi.fn().mockResolvedValue(true),
        deleteTask: vi.fn().mockResolvedValue(true),
        clearTaskError: vi.fn(),
        pendingOperation: null,
        taskError: null,
    };
}

test("requests a task completion update", async () => {
    const user = userEvent.setup();
    const props = createProps();

    const { rerender } = render(<TaskItem {...props} />);

    const checkbox = screen.getByRole("checkbox");

    expect(checkbox).not.toBeChecked();

    await user.click(checkbox);

    expect(props.updateTaskStatus).toHaveBeenCalledWith(1, true);

    rerender(<TaskItem {...props} task={{ ...props.task, completed: true }} />);

    expect(checkbox).toBeChecked();
});

test("renames a task successfully", async () => {
    const user = userEvent.setup();
    const props = createProps();

    props.renameTask.mockResolvedValue(true);

    render(<TaskItem {...props} />);

    await user.click(screen.getByRole("button", { name: "Rename" }));

    const input = screen.getByRole("textbox", { name: "Edit Title" });

    expect(input).toHaveValue("Learn React");

    await user.clear(input);
    await user.type(input, "Learn Testing");

    await user.click(screen.getByRole("button", { name: "Save" }));

    expect(props.renameTask).toHaveBeenCalledWith(1, "Learn Testing", false);

    expect(screen.queryByRole("textbox")).not.toBeInTheDocument();
});

test("deletes a task after confirmation", async () => {
    const user = userEvent.setup();
    const props = createProps();

    const confirmMock = vi.spyOn(window, "confirm").mockReturnValue(true);

    try {
        render(<TaskItem {...props} />);

        await user.click(screen.getByRole("button", { name: "Delete" }));

        expect(confirmMock).toHaveBeenCalled();
        expect(props.deleteTask).toHaveBeenCalledWith(1);
    } finally {
        confirmMock.mockRestore();
    }
});

test("does not delete a task when confirmation is cancelled", async () => {
    const user = userEvent.setup();
    const props = createProps();

    const confirmMock = vi.spyOn(window, "confirm").mockReturnValue(false);

    try {
        render(<TaskItem {...props} />);

        await user.click(screen.getByRole("button", { name: "Delete" }));

        expect(props.deleteTask).not.toHaveBeenCalled();
    } finally {
        confirmMock.mockRestore();
    }
});

test("test", async () => {
    const user = userEvent.setup();
    const props = createProps();

    render(<TaskItem {...props} />);

    await user.click(screen.getByRole("button", { name: "Rename" }));

    const input = screen.getByRole("textbox", { name: "Edit Title" });

    expect(input).toHaveValue("Learn React");

    await user.click(screen.getByRole("button", { name: "Cancel" }));

    expect(props.renameTask).not.toHaveBeenCalled();
    expect(input).not.toBeInTheDocument();
    expect(screen.getByText("Learn React")).toBeInTheDocument();
});
