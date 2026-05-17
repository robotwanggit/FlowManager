# Tasks: Generalized IC Flow Manager

**Input**: Design documents from `/specs/001-flow-manager-tool/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: Automated tests are required for shared graph logic, dependency evaluation, persistence, contracts, suspend/restart behavior, and GUI status rendering per the constitution and plan.

**Organization**: Tasks are grouped by user story so each story can be implemented and verified independently after the shared foundation is complete.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel because it touches different files and does not depend on an incomplete task
- **[Story]**: User story label for story phases only
- Every task includes a concrete file path or directory path

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Establish the backend, frontend, and verification skeleton from the implementation plan.

- [X] T001 Create backend package directories in backend/src/flow_definitions/, backend/src/flow_runs/, backend/src/graph_validation/, backend/src/lifecycle/, backend/src/persistence/, and backend/src/api/
- [X] T002 Create backend test directories in backend/tests/unit/, backend/tests/integration/, and backend/tests/contract/
- [X] T003 Create frontend source and test directories in frontend/src/components/, frontend/src/flows/, frontend/src/graph/, frontend/src/services/, frontend/tests/unit/, and frontend/tests/integration/
- [X] T004 Initialize Python backend project metadata and dependencies in backend/pyproject.toml
- [X] T005 Initialize TypeScript frontend project metadata and dependencies in frontend/package.json
- [X] T006 [P] Configure backend lint, format, and test commands in backend/pyproject.toml
- [X] T007 [P] Configure frontend lint, format, typecheck, and test commands in frontend/package.json
- [X] T008 Document implementation assumptions and verification commands in docs/implementation-notes.md

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Build the shared contracts, persistence base, and app wiring that every user story depends on.

**CRITICAL**: No user story work should begin until this phase is complete.

- [X] T009 Define shared enum values for lifecycle actions, node status, run status, dependency conditions, and event types in backend/src/flow_definitions/enums.py
- [X] T010 Define API error response helpers and common error codes in backend/src/api/errors.py
- [X] T011 Create backend application factory and route registration shell in backend/src/api/app.py
- [X] T012 Create persistence engine, session, and migration bootstrap in backend/src/persistence/database.py
- [X] T013 Define base ORM/model utilities and timestamp mixins in backend/src/persistence/models.py
- [X] T014 Create initial database migration entrypoint for flow manager tables in backend/src/persistence/migrations/001_initial.py
- [X] T015 [P] Add contract tests for common API error shape in backend/tests/contract/test_error_contract.py
- [X] T016 [P] Add frontend API client error handling tests in frontend/tests/unit/apiClient.test.ts
- [X] T017 Implement frontend API client base and typed error handling in frontend/src/services/apiClient.ts
- [X] T018 Add root frontend application shell and route placeholder in frontend/src/flows/App.tsx

**Checkpoint**: Backend and frontend skeletons are runnable, and shared contracts can be tested before story work begins.

---

## Phase 3: User Story 1 - Define Flexible Flow Graphs (Priority: P1) MVP

**Goal**: Flow authors can define and validate reusable flow graphs with parallel branches, multi-parent dependencies, explicit loops, and nested subflows.

**Independent Test**: Create a flow containing one parent node, three parallel child branches, a downstream child depending on multiple parents, a loop back to a prior node, and a nested subflow node; verify the saved definition preserves nodes, dependency conditions, loop rules, and hierarchy.

### Tests for User Story 1

- [X] T019 [P] [US1] Add flow definition contract tests for POST/GET/validate endpoints in backend/tests/contract/test_flow_definition_contract.py
- [X] T020 [P] [US1] Add graph validation unit tests for parallel branches, multi-parent dependencies, explicit loops, subflows, and accidental cycles in backend/tests/unit/test_graph_validation.py
- [X] T021 [P] [US1] Add flow definition persistence integration tests in backend/tests/integration/test_flow_definition_persistence.py
- [X] T022 [P] [US1] Add portable flow document validation tests in backend/tests/unit/test_flow_definition_document.py

### Implementation for User Story 1

- [X] T023 [P] [US1] Implement FlowDefinition, NodeDefinition, DependencyRule, LoopRule, and SubflowInstance domain models in backend/src/flow_definitions/models.py
- [X] T024 [P] [US1] Implement flow definition document schemas matching contracts/flow-definition-contract.md in backend/src/flow_definitions/schemas.py
- [X] T025 [P] [US1] Implement ORM mappings for flow definitions, nodes, dependencies, loops, and subflows in backend/src/persistence/flow_definition_models.py
- [X] T026 [US1] Implement graph validation service for missing references, lifecycle actions, accidental cycles, explicit loop rules, and subflow resolution in backend/src/graph_validation/validator.py
- [X] T027 [US1] Implement flow definition repository for save, load, version, and validation status updates in backend/src/flow_definitions/repository.py
- [X] T028 [US1] Implement flow definition application service for create, retrieve, list, and validate operations in backend/src/flow_definitions/service.py
- [X] T029 [US1] Implement flow definition API routes for list, create, get, and validate in backend/src/api/flow_definitions.py
- [X] T030 [US1] Register flow definition routes and error handling in backend/src/api/app.py
- [X] T031 [US1] Add representative US1 fixture document with 50-node scale hooks in backend/tests/fixtures/representative_flow.json

**Checkpoint**: User Story 1 is independently functional and can validate the representative flexible flow definition.

---

## Phase 4: User Story 2 - Execute, Suspend, and Restart Flows (Priority: P2)

**Goal**: Operators can execute flows through fixed lifecycle actions, persist node/run state, suspend active runs, and restart whole flows or selected nodes according to dependency rules.

**Independent Test**: Run a flow with parallel branches and a multi-parent dependency, suspend it while nodes are in different states, restart the tool, and verify execution resumes from stored node states without rerunning completed nodes unless restart is requested.

### Tests for User Story 2

- [X] T032 [P] [US2] Add dependency evaluation unit tests for ANY_ONE, ONE_OR_MORE, and ALL completion policies in backend/tests/unit/test_dependency_evaluator.py
- [X] T033 [P] [US2] Add lifecycle state machine unit tests for setup, prepare, fire, report, and teardown order in backend/tests/unit/test_lifecycle_state_machine.py
- [X] T034 [P] [US2] Add flow run contract tests for start, get, suspend, restart, graph, and events endpoints in backend/tests/contract/test_flow_run_contract.py
- [X] T035 [P] [US2] Add suspend and restart persistence integration tests in backend/tests/integration/test_suspend_restart.py
- [X] T036 [P] [US2] Add selected-node restart downstream impact tests in backend/tests/integration/test_selected_restart_impact.py

### Implementation for User Story 2

- [X] T037 [P] [US2] Implement FlowRun, NodeRun, and ExecutionEvent domain models in backend/src/flow_runs/models.py
- [X] T038 [P] [US2] Implement flow run request and response schemas in backend/src/flow_runs/schemas.py
- [X] T039 [P] [US2] Implement ORM mappings for flow runs, node runs, and execution events in backend/src/persistence/flow_run_models.py
- [X] T040 [US2] Implement dependency eligibility evaluator using stored NodeRun outcomes in backend/src/lifecycle/dependency_evaluator.py
- [X] T041 [US2] Implement fixed lifecycle state machine for node actions and status transitions in backend/src/lifecycle/state_machine.py
- [X] T042 [US2] Implement durable execution event recording with secret-safe diagnostics in backend/src/flow_runs/events.py
- [X] T043 [US2] Implement flow run repository for run state, node state, iteration count, and event persistence in backend/src/flow_runs/repository.py
- [X] T044 [US2] Implement flow run service for start, status, suspend, restart, selected-node restart, and downstream impact reporting in backend/src/flow_runs/service.py
- [X] T045 [US2] Implement flow run API routes for POST /flow-runs, GET /flow-runs/{flowRunId}, suspend, restart, graph, and events in backend/src/api/flow_runs.py
- [X] T046 [US2] Register flow run routes in backend/src/api/app.py
- [X] T047 [US2] Add quickstart execution fixture and runner script in backend/tests/fixtures/run_representative_flow.py

**Checkpoint**: User Story 2 is independently testable with persisted run state, suspend/restart behavior, and dependency rules.

---

## Phase 5: User Story 3 - Monitor Flow Status Visually (Priority: P3)

**Goal**: Operators and reviewers can inspect flow graph relationships, dependency conditions, loop state, nested flow expansion, and node statuses in a GUI.

**Independent Test**: Open the GUI for a flow containing parallel branches, multi-parent dependencies, a loop, and a nested flow; verify statuses, dependency relationships, and hierarchy are visible and update after execution state changes.

### Tests for User Story 3

- [X] T048 [P] [US3] Add frontend service tests for graph status API mapping in frontend/tests/unit/flowGraphService.test.ts
- [X] T049 [P] [US3] Add graph rendering component tests for node statuses, dependency labels, loop edges, and subflow expansion in frontend/tests/unit/FlowGraph.test.tsx
- [X] T050 [P] [US3] Add frontend integration test for loading a flow run graph and expanding a nested flow in frontend/tests/integration/flowStatusView.test.tsx
- [X] T051 [P] [US3] Add backend graph status response tests for GUI-oriented node, edge, loop, and subflow payloads in backend/tests/contract/test_graph_status_contract.py

### Implementation for User Story 3

- [X] T052 [P] [US3] Implement typed frontend models for graph nodes, edges, dependency conditions, loop state, and subflows in frontend/src/graph/types.ts
- [X] T053 [P] [US3] Implement flow graph status API service in frontend/src/services/flowGraphService.ts
- [X] T054 [US3] Implement backend graph status assembler for GUI payloads in backend/src/flow_runs/graph_status.py
- [X] T055 [US3] Connect graph status assembler to GET /flow-runs/{flowRunId}/graph in backend/src/api/flow_runs.py
- [X] T056 [US3] Implement reusable status styling and labels for pending, ready, running, completed, failed, suspended, blocked, and skipped in frontend/src/graph/statusStyles.ts
- [X] T057 [US3] Implement flow graph visualization component with nodes, edges, loop indicators, dependency labels, and stable layout in frontend/src/graph/FlowGraph.tsx
- [X] T058 [US3] Implement nested flow expansion panel while preserving parent context in frontend/src/graph/SubflowExpansion.tsx
- [X] T059 [US3] Implement flow status page that loads graph status and renders refreshable state in frontend/src/flows/FlowStatusPage.tsx
- [X] T060 [US3] Wire flow status route into the frontend app shell in frontend/src/flows/App.tsx

**Checkpoint**: User Story 3 is independently testable through the GUI against the graph status contract.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Verify the complete feature against success criteria and remove only issues introduced by this implementation.

- [X] T061 [P] Add success-criteria scale tests for 50-node definitions and 100-node run status restoration in backend/tests/integration/test_success_criteria_scale.py
- [X] T062 [P] Add GUI usability timing check for 100-node failed, running, blocked, completed, and suspended status identification in frontend/tests/integration/statusIdentification.test.tsx
- [X] T063 Run quickstart validation steps and record results in specs/001-flow-manager-tool/quickstart-results.md
- [X] T064 Review diagnostics for secrets, credentials, license tokens, and sensitive design payloads in backend/src/flow_runs/events.py
- [X] T065 Update developer usage documentation for backend and frontend commands in README.md
- [X] T066 Remove only unused imports, unused files, and orphaned code introduced by this feature in backend/src/ and frontend/src/

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies and can start immediately.
- **Foundational (Phase 2)**: Depends on Setup completion and blocks all user stories.
- **User Story 1 (Phase 3)**: Depends on Foundational completion.
- **User Story 2 (Phase 4)**: Depends on Foundational and uses persisted definitions from User Story 1 for full integration, but its lifecycle and dependency logic can be developed against fixtures.
- **User Story 3 (Phase 5)**: Depends on Foundational and consumes graph status contracts from User Story 2.
- **Polish (Phase 6)**: Depends on all selected user stories for the release scope.

### User Story Dependencies

- **US1 - Define Flexible Flow Graphs**: Required MVP and should be completed first.
- **US2 - Execute, Suspend, and Restart Flows**: Builds on the graph definitions from US1 for end-to-end execution.
- **US3 - Monitor Flow Status Visually**: Builds on run status and graph status contracts from US2.

### Within Each User Story

- Write automated tests first and verify they fail before implementation.
- Implement models and schemas before services.
- Implement services before API routes.
- Complete the checkpoint before moving to the next priority story.

## Parallel Opportunities

- T006 and T007 can run in parallel after project metadata exists.
- T015 and T016 can run in parallel because backend and frontend error handling tests touch separate projects.
- T019, T020, T021, and T022 can run in parallel for US1 test coverage.
- T023, T024, and T025 can run in parallel for US1 model/schema/persistence work.
- T032, T033, T034, T035, and T036 can run in parallel for US2 test coverage.
- T037, T038, and T039 can run in parallel for US2 model/schema/persistence work.
- T048, T049, T050, and T051 can run in parallel for US3 test coverage.
- T052 and T053 can run in parallel with T054 once graph status contract expectations are fixed.
- T061 and T062 can run in parallel during polish because they verify backend and frontend success criteria separately.

## Parallel Example: User Story 1

```text
Task: "T019 [P] [US1] Add flow definition contract tests for POST/GET/validate endpoints in backend/tests/contract/test_flow_definition_contract.py"
Task: "T020 [P] [US1] Add graph validation unit tests for parallel branches, multi-parent dependencies, explicit loops, subflows, and accidental cycles in backend/tests/unit/test_graph_validation.py"
Task: "T021 [P] [US1] Add flow definition persistence integration tests in backend/tests/integration/test_flow_definition_persistence.py"
Task: "T022 [P] [US1] Add portable flow document validation tests in backend/tests/unit/test_flow_definition_document.py"
```

## Parallel Example: User Story 2

```text
Task: "T032 [P] [US2] Add dependency evaluation unit tests for ANY_ONE, ONE_OR_MORE, and ALL completion policies in backend/tests/unit/test_dependency_evaluator.py"
Task: "T033 [P] [US2] Add lifecycle state machine unit tests for setup, prepare, fire, report, and teardown order in backend/tests/unit/test_lifecycle_state_machine.py"
Task: "T034 [P] [US2] Add flow run contract tests for start, get, suspend, restart, graph, and events endpoints in backend/tests/contract/test_flow_run_contract.py"
Task: "T035 [P] [US2] Add suspend and restart persistence integration tests in backend/tests/integration/test_suspend_restart.py"
```

## Parallel Example: User Story 3

```text
Task: "T048 [P] [US3] Add frontend service tests for graph status API mapping in frontend/tests/unit/flowGraphService.test.ts"
Task: "T049 [P] [US3] Add graph rendering component tests for node statuses, dependency labels, loop edges, and subflow expansion in frontend/tests/unit/FlowGraph.test.tsx"
Task: "T050 [P] [US3] Add frontend integration test for loading a flow run graph and expanding a nested flow in frontend/tests/integration/flowStatusView.test.tsx"
Task: "T051 [P] [US3] Add backend graph status response tests for GUI-oriented node, edge, loop, and subflow payloads in backend/tests/contract/test_graph_status_contract.py"
```

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1 setup.
2. Complete Phase 2 foundation.
3. Complete Phase 3 User Story 1.
4. Stop and validate the representative flexible flow definition independently.

### Incremental Delivery

1. Deliver US1 to define and validate reusable flow graphs.
2. Add US2 to execute, suspend, restart, and persist flow runs.
3. Add US3 to inspect graph and run status in the GUI.
4. Run Phase 6 polish checks against the measurable success criteria.

### Verification Commands

```powershell
pytest backend/tests
npm --prefix frontend test
npm --prefix frontend run typecheck
```

## Notes

- Keep flow definition concerns separate from per-run execution state.
- Treat successful completion as the default dependency outcome unless explicitly configured otherwise.
- Reject accidental cycles unless represented by LoopRule.
- Do not add full graphical flow authoring in this feature; GUI scope is inspection and status visibility.
- Keep diagnostics non-sensitive and avoid logging credentials, license tokens, or design payloads.
