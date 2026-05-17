# Implementation Plan: Generalized IC Flow Manager

**Branch**: `001-flow-manager-tool` | **Date**: 2026-05-16 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-flow-manager-tool/spec.md`

**Note**: This template is filled in by the `/speckit-plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

Build a generalized IC design flow manager that lets flow authors define
reusable hierarchical flow graphs with parallel branches, multi-parent logical
dependencies, explicit loop/reentrant paths, durable execution state, suspend
and restart controls, and a GUI for graph/status inspection. The implementation
uses a contract-first backend service for definitions/runs and a separate web
GUI that consumes stable flow graph and status contracts.

## Technical Context

**Language/Version**: Python 3.11+ for the execution service and TypeScript 5+
for the GUI.

**Primary Dependencies**: FastAPI-style HTTP service, Pydantic-style validation,
SQLAlchemy-style persistence mapping, React-style GUI, and a graph visualization
library suitable for interactive node-link diagrams.

**Storage**: Relational database with transaction support for durable flow
definitions, flow runs, node runs, dependency rules, loop rules, and execution
events. SQLite is acceptable for local/single-user use; PostgreSQL is the
target for shared/team deployments.

**Testing**: Python unit/integration tests for graph validation, dependency
evaluation, lifecycle transitions, persistence, suspend/restart, and contracts;
frontend component/integration tests for graph rendering and status inspection;
end-to-end quickstart validation for representative flows.

**Target Platform**: Local workstation or internal team server used by IC design
flow authors, CAD/EDA methodology engineers, and flow operators.

**Project Type**: Web application with backend execution/control service and
frontend status GUI.

**Performance Goals**: A 100-node flow status view is understandable within 10
seconds; suspend/restart restores at least 99% of node states exactly as stored;
dependency evaluation handles representative 50-100 node IC flows without
operator-visible delay.

**Constraints**: Must separate reusable flow definitions from per-run state;
must validate accidental cycles before execution; must support explicit loops;
must avoid leaking secrets in diagnostics; must preserve enough state for safe
suspend and restart.

**Scale/Scope**: Initial scope supports representative IC flows with at least 50
nodes, 10 parallel branches, 10 multi-parent dependencies, 3 loops, and 3 nested
flows. GUI scope is inspection/status visualization and nested-flow expansion,
not full graphical authoring.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **Spec and assumptions**: PASS. The spec includes prioritized user stories,
  acceptance scenarios, requirements, success criteria, assumptions, and edge
  cases. The only scope narrowing is explicit: GUI editing is limited to status
  inspection unless later requirements add graphical authoring.
- **Think before coding**: PASS. Material assumptions are documented in the
  spec and plan: successful completion is the default dependency meaning,
  accidental cycles are validation errors, and loops must be explicit.
- **Simplicity first**: PASS. The design uses one backend service, one web GUI,
  and one relational persistence model. Extra services, schedulers, distributed
  workers, and full graphical authoring are deferred until required.
- **Surgical changes**: PASS. Planned implementation is scoped to new feature
  files under `backend/`, `frontend/`, `tests/`, and `specs/001-flow-manager-tool/`.
  No unrelated repository refactor is required.
- **Goal-driven execution**: PASS. Each story has independent verification.
  Automated tests are planned for graph validation, dependency logic,
  lifecycle/state transitions, persistence, contracts, and GUI status rendering.

## Project Structure

### Documentation (this feature)

```text
specs/001-flow-manager-tool/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── api-contract.md
│   └── flow-definition-contract.md
└── tasks.md
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── flow_definitions/
│   ├── flow_runs/
│   ├── graph_validation/
│   ├── lifecycle/
│   ├── persistence/
│   └── api/
└── tests/
    ├── contract/
    ├── integration/
    └── unit/

frontend/
├── src/
│   ├── components/
│   ├── flows/
│   ├── graph/
│   └── services/
└── tests/
    ├── integration/
    └── unit/
```

**Structure Decision**: Use a web application layout because the feature
requires both persistent execution control and a GUI. Backend owns flow
definition validation, lifecycle execution, dependency evaluation, state
persistence, and public contracts. Frontend owns graph/status visualization and
nested-flow inspection.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No constitution violations are present.

## Phase 0: Research Summary

See [research.md](./research.md).

## Phase 1: Design Summary

Design artifacts generated:
- [data-model.md](./data-model.md)
- [contracts/api-contract.md](./contracts/api-contract.md)
- [contracts/flow-definition-contract.md](./contracts/flow-definition-contract.md)
- [quickstart.md](./quickstart.md)

## Post-Design Constitution Check

- **Spec and assumptions**: PASS. Design artifacts preserve spec scope and keep
  graphical authoring out of initial scope.
- **Think before coding**: PASS. Research decisions record alternatives and
  tradeoffs for graph model, dependency semantics, persistence, GUI, and API
  contracts.
- **Simplicity first**: PASS. The plan avoids distributed orchestration and uses
  a relational state model plus explicit contracts before implementation.
- **Surgical changes**: PASS. New source boundaries are explicit and do not
  require edits outside the feature implementation area except agent context.
- **Goal-driven execution**: PASS. Quickstart and contracts define verifiable
  checks for creation, validation, execution, suspend/restart, and GUI status.
