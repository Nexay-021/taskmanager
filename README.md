# TaskManager

A full-stack task management app built with **React, FastAPI, and PostgreSQL**.

This is a guided learning project focused on CRUD operations, React state management, REST APIs, and frontend–backend integration.

## Screenshots

### Desktop

<img src="docs/screenshots/desktop.png" alt="TaskManager desktop interface" width="550">

### Mobile

<img src="docs/screenshots/mobile.png" alt="TaskManager mobile interface" width="280">

## Features

- Create, rename, complete, and delete tasks
- Search tasks and filter by All, Active, or Completed
- Live task counts
- Input validation, loading states, and error feedback
- Responsive dark-themed interface

## Tech Stack

- **Frontend:** React, Vite, CSS
- **Backend:** Python, FastAPI
- **Database:** PostgreSQL (psycopg)
- **Testing:** pytest, FastAPI TestClient, Vitest, React Testing Library

## Database Decision

TaskManager initially used MongoDB to explore NoSQL database integration.

The backend was later migrated to PostgreSQL to gain practical SQL experience and work with relational schemas and database constraints.

PostgreSQL is the final database used by the application.

## Run Locally

**Requirements:** Python, Node.js/npm, and PostgreSQL.

### 1. Set up PostgreSQL

Create a database named `task_manager`. Inside it, create the tasks table:

```sql
CREATE TABLE tasks (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title VARCHAR(30) NOT NULL,
    completed BOOLEAN NOT NULL DEFAULT FALSE,
    CHECK (LENGTH(TRIM(title)) <> 0)
);
```

Create `backend/.env` with your local PostgreSQL connection details:

```env
DATABASE_URL=postgresql://YOUR_USER:YOUR_PASSWORD@localhost:5432/task_manager
```

### 2. Start the backend

From the project root:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

On macOS/Linux, use `source .venv/bin/activate` instead of the PowerShell activation command.

API: `http://localhost:8000` · Interactive docs: `http://localhost:8000/docs`

### 3. Start the frontend

In a **new terminal**, from the project root:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

## API Endpoints

| Method   | Endpoint      | Purpose                  |
| -------- | ------------- | ------------------------ |
| `GET`    | `/tasks`      | List tasks               |
| `GET`    | `/tasks/{id}` | Get one task             |
| `POST`   | `/tasks`      | Create task              |
| `PATCH`  | `/tasks/{id}` | Update completion status |
| `PUT`    | `/tasks/{id}` | Rename/replace task      |
| `DELETE` | `/tasks/{id}` | Delete task              |

## Testing

TaskManager includes automated backend and frontend tests.

### Backend Tests

Uses pytest and FastAPI TestClient to verify API behavior
and PostgreSQL integration.

Tests require a separate PostgreSQL test database.
Never run database-reset tests against production or personal data.

```powershell
cd backend
python -m pytest -v
```

### Frontend Tests

Uses Vitest, React Testing Library, and user-event.

Tests cover:

- Task creation and validation
- Completion, renaming, and deletion
- Search and status filtering
- API loading, creation, failures, and retry behavior

```powershell
cd frontend
npm run test:run
```

Run tests interactively:

```powershell
npm test
```

Frontend tests use mocked dependencies and API responses.
They do not require a running backend or database.

**Verified:** 22 backend tests and 14 frontend tests passing.

## Limitations

- Configured for local development; the backend and PostgreSQL must be running.
- No authentication or separate user accounts.

## Possible Improvements

- Compact SVG icons for task actions on small screens
- Optional task priorities and due dates
- Deployment for access outside the local machine
