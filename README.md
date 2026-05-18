# FlowManager

FlowManager is a generalized IC design flow manager for defining reusable flow
graphs, executing flow runs, and inspecting graph status.

## Product Status Model

Node runs expose both lifecycle phase and status. Lifecycle phase tracks the
current action within setup, prepare, fire, report, and teardown. Status values
are `PENDING`, `READY`, `RUNNING`, `COMPLETED`, `FAILED`, `INCOMPLETE`, and
`SUSPENDED`.

## Backend

```powershell
$env:PYTHONPATH="$PWD\backend\src"
uvx pytest backend/tests
```

The backend code is under `backend/src/` and uses dependency-light Python
modules for the initial implementation. API modules expose route metadata and
callable handlers that can be mounted by a web framework later.

To run the backend quickstart fixture from the repository root:

```powershell
$env:PYTHONPATH="$PWD\backend\src"
python backend/tests/fixtures/run_representative_flow.py
```

This creates a representative flow definition, starts a flow run, and prints the
run state as JSON.

## Frontend

Install dependencies once:

```powershell
npm --prefix frontend install
```

Launch the FlowManager GUI:

```powershell
npm --prefix frontend run dev
```

Open the URL printed by Vite, normally `http://127.0.0.1:5173/`. The GUI loads
`flowRunId=run-demo` by default and falls back to built-in demo graph data until
a live backend HTTP adapter is mounted.

To open a specific run ID:

```text
http://127.0.0.1:5173/?flowRunId=run-123
```

Validate the frontend:

```powershell
npm --prefix frontend test
npm --prefix frontend run typecheck
```

The frontend code is under `frontend/src/` and provides typed graph/status
components and services for a React-based GUI.
