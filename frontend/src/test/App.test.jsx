import { afterEach, test, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import App from "../App";
import userEvent from "@testing-library/user-event";

afterEach(() => {
    vi.unstubAllGlobals();
});

test("loads and displays tasks from the API", async () => {
    const mockTasks = [
        { id: 1, title: "Learn React", completed: false },
        { id: 2, title: "Learn SQL", completed: true },
    ];

    const fetchMock = vi.fn().mockResolvedValue({
        ok: true,
        json: async () => mockTasks,
    });

    vi.stubGlobal("fetch", fetchMock);

    render(<App />);

    expect(await screen.findByText("Learn React")).toBeInTheDocument();

    expect(screen.getByText("Learn SQL")).toBeInTheDocument();

    expect(fetchMock).toHaveBeenCalledWith("http://localhost:8000/tasks");
});

test("creates a task and displays it", async () => {
    const user = userEvent.setup();

    const fetchMock = vi
        .fn()
        .mockResolvedValueOnce({
            ok: true,
            json: async () => [],
        })
        .mockResolvedValueOnce({
            ok: true,
            json: async () => ({
                id: 1,
                title: "Learn Testing",
                completed: false,
            }),
        });

    vi.stubGlobal("fetch", fetchMock);

    render(<App />);

    const input = await screen.findByRole("textbox", {
        name: "Add task",
    });

    await screen.findByText("No tasks yet. Add your first task!");

    await user.type(input, "Learn Testing");
    await user.click(
        screen.getByRole("button", {
            name: "+ Add Task",
        }),
    );

    expect(await screen.findByText("Learn Testing")).toBeInTheDocument();

    expect(fetchMock).toHaveBeenLastCalledWith(
        "http://localhost:8000/tasks",
        expect.objectContaining({
            method: "POST",
            body: JSON.stringify({ title: "Learn Testing" }),
        }),
    );
});

test("displays an error and allows retrying after API failure", async () => {
    const user = userEvent.setup();

    const fetchMock = vi
        .fn()
        .mockRejectedValueOnce(new Error("Network error"))
        .mockResolvedValueOnce({
            ok: true,
            json: async () => [
                { id: 1, title: "Learn React", completed: false },
            ],
        });

    vi.stubGlobal("fetch", fetchMock);

    // Expected network failure; keep test output clean.
    const consoleSpy = vi.spyOn(console, "error").mockImplementation(() => {});

    try {
        render(<App />);

        expect(await screen.findByRole("alert")).toHaveTextContent(
            "Failed to load tasks",
        );

        await user.click(screen.getByRole("button", { name: "Retry" }));

        expect(await screen.findByText("Learn React")).toBeInTheDocument();

        expect(fetchMock).toHaveBeenCalledTimes(2);
    } finally {
        consoleSpy.mockRestore();
    }
});
