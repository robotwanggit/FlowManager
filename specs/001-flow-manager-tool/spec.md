# Feature Specification: Generalized IC Flow Manager

**Feature Branch**: `001-flow-manager-tool`

**Created**: 2026-05-16

**Status**: Draft

**Input**: User description: "design a flow manager tool for used in IC design flow in a more generalization way in order to support very flexible flow defination. It should support (1) create several parallel branched nodes from the parent nodes (2) create a child node depends on one or more parent nodes. The depency should support logical conditions such as one or more or all of the dependent nodes completes. (3) supoort loop or reentrants of a node (4) support hierachical flow, namely a flow can be instances as a node in another flow. Each nodes should have fixed actions include setup, prepare, fire, report and teardown. The states of each nodes should stored and support suspends and  restarts. THere should be a GUI to show the status of nodes and the relationship between nodes."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Define Flexible Flow Graphs (Priority: P1)

As a flow author, I want to define an IC design flow as a graph of nodes with
parallel branches, multi-parent dependencies, loops, and reusable subflows so
that complex design processes can be represented without rewriting the flow
manager for each project.

**Why this priority**: Flow definition is the core value of the tool. Without a
general graph model, execution, persistence, and visualization cannot support
the requested flexibility.

**Independent Test**: Create a flow containing one parent node, three parallel
child branches, a downstream child that depends on multiple parents, a loop back
to a prior node, and a nested subflow node. Verify the saved flow preserves all
nodes, dependency conditions, loop rules, and hierarchy.

**Acceptance Scenarios**:

1. **Given** a parent node in a flow, **When** the author adds multiple child
   nodes from it, **Then** the flow shows each child as a parallel branch from
   the parent.
2. **Given** two or more parent nodes, **When** the author creates a child node
   depending on them, **Then** the author can choose whether one, one or more,
   or all parent nodes must complete before the child becomes eligible to run.
3. **Given** an existing flow, **When** the author inserts a loop or reentrant
   node with an explicit repeat condition, **Then** the flow accepts the loop
   and records the condition controlling repeated execution.
4. **Given** a reusable flow, **When** the author places it inside another flow,
   **Then** the nested flow appears and behaves as a single node at the parent
   level while retaining its internal structure.

---

### User Story 2 - Execute, Suspend, and Restart Flows (Priority: P2)

As a flow operator, I want each node to run through a consistent lifecycle and
store its state so that long IC design flows can be suspended, resumed, or
restarted without losing progress.

**Why this priority**: IC design flows are long-running and expensive. Operators
need predictable lifecycle behavior and durable state before the tool is useful
for real execution.

**Independent Test**: Run a flow with parallel branches and a multi-parent
dependency, suspend it while nodes are in different states, restart the tool,
and verify execution resumes from stored node states without rerunning completed
nodes unless a restart is requested.

**Acceptance Scenarios**:

1. **Given** a runnable node, **When** it executes, **Then** it progresses
   through setup, prepare, fire, report, and teardown in that order.
2. **Given** multiple parent nodes for a child, **When** the configured logical
   completion condition is satisfied, **Then** the child becomes eligible to run.
3. **Given** an active flow, **When** the operator suspends execution, **Then**
   node states and relationship status are stored before execution stops.
4. **Given** a suspended or interrupted flow, **When** the operator restarts it,
   **Then** the flow resumes from the stored states and reports which nodes are
   completed, active, pending, failed, incomplete, or suspended.

---

### User Story 3 - Monitor Flow Status Visually (Priority: P3)

As a flow operator or reviewer, I want a GUI that displays node status and
relationships so that I can understand progress, dependencies, loops, and nested
flows at a glance.

**Why this priority**: Visualization improves operation and review, but it
depends on the flow model and stored execution states from higher-priority
stories.

**Independent Test**: Open the GUI for a flow containing parallel branches,
multi-parent dependencies, a loop, and a nested flow. Verify node statuses,
dependency relationships, and hierarchy are visible and update after execution
state changes.

**Acceptance Scenarios**:

1. **Given** a saved flow, **When** the user opens it in the GUI, **Then** all
   nodes and dependencies are visible with clear status indicators.
2. **Given** a node inside a nested flow, **When** the user expands the subflow,
   **Then** the GUI shows the internal nodes and their relationships.
3. **Given** a flow with loop or reentrant behavior, **When** the GUI displays
   it, **Then** the repeated path and current iteration state are distinguishable.
4. **Given** execution state changes, **When** the user refreshes or observes the
   GUI, **Then** the displayed node statuses match the stored flow state.

### Edge Cases

- A child node has no parent nodes and is treated as an entry node.
- A dependency condition references a parent node that was removed or renamed.
- A loop repeat condition never becomes false and requires a configured stop
  limit or operator intervention.
- A nested flow fails internally while the parent flow sees it as a single node.
- A suspend request happens while a node is between lifecycle actions.
- A restart is requested for a completed node that has dependent completed
  children.
- Multiple parent nodes complete in different orders, including mixed success
  and failure outcomes.
- A flow definition contains a dependency cycle that is not explicitly declared
  as a loop or reentrant path.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST allow users to define a flow as nodes connected by
  directed relationships.
- **FR-002**: System MUST allow one parent node to create or connect to multiple
  child nodes that can run as parallel branches when their conditions are met.
- **FR-003**: System MUST allow a child node to depend on one or more parent
  nodes.
- **FR-004**: System MUST support dependency conditions where a child becomes
  eligible after any one parent completes, after one or more parents complete,
  or after all parents complete.
- **FR-005**: System MUST distinguish successful completion from failed,
  incomplete, and suspended node outcomes when evaluating dependencies, with
  dependency, policy, validation, and approval details determining readiness.
- **FR-006**: System MUST support explicit loop or reentrant paths for nodes,
  including the condition that controls repeated execution.
- **FR-007**: System MUST prevent accidental dependency cycles unless the user
  explicitly defines them as loop or reentrant behavior.
- **FR-008**: System MUST allow a flow to be reused as a node inside another
  flow.
- **FR-009**: System MUST preserve the internal state and structure of a nested
  flow while presenting it as a single node in the parent flow.
- **FR-010**: System MUST require every node to support the lifecycle actions
  setup, prepare, fire, report, and teardown.
- **FR-011**: System MUST track each node's current lifecycle action and
  execution state.
- **FR-012**: System MUST store flow, node, dependency, hierarchy, loop, and
  execution state durably enough to support suspend and restart.
- **FR-013**: System MUST allow an operator to suspend a running flow and later
  restart it from the stored state.
- **FR-014**: System MUST allow an operator to restart selected nodes or flows
  according to dependency rules and recorded downstream impact.
- **FR-015**: System MUST report node status using pending, ready, running,
  completed, failed, incomplete, and suspended states.
- **FR-016**: System MUST expose enough non-sensitive diagnostic context to
  troubleshoot failed, incomplete, suspended, or restarted flows.
- **FR-017**: System MUST provide a GUI that shows nodes, dependencies, logical
  dependency conditions, loops or reentrant paths, hierarchy, and current node
  statuses.
- **FR-018**: System MUST allow users to inspect a nested flow from the GUI
  without losing the parent-flow context.
- **FR-019**: System MUST validate a flow definition before execution and report
  missing actions, invalid dependencies, invalid loop rules, and unresolved
  nested flows.
- **FR-020**: System MUST keep flow definition concerns separate from execution
  state so users can reuse a definition across multiple runs.

### Key Entities *(include if feature involves data)*

- **Flow Definition**: A reusable description of nodes, relationships,
  dependency conditions, loop rules, hierarchy, and validation status.
- **Flow Run**: A specific execution instance of a flow definition, including
  run-level status, start and end times, suspend/restart history, and outcome.
- **Node Definition**: A reusable unit in a flow with a name, purpose, fixed
  lifecycle actions, dependency links, and optional nested flow reference.
- **Node Run**: The execution state of a node within a flow run, including
  lifecycle action, status, iteration count, diagnostics, and timestamps.
- **Dependency Rule**: A relationship from one or more parent nodes to a child
  node with a logical condition for eligibility.
- **Loop Rule**: A declared repeat or reentrant path with a condition and
  safeguards for stopping or operator intervention.
- **Subflow Instance**: A placement of one flow definition as a node inside
  another flow definition.
- **Lifecycle Action**: One of setup, prepare, fire, report, or teardown for a
  node.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A flow author can define and save a representative IC flow with at
  least 50 nodes, 10 parallel branches, 10 multi-parent dependencies, 3 loops,
  and 3 nested flows in under 30 minutes.
- **SC-002**: 100% of valid dependency conditions in a test suite covering any
  one, one or more, and all parent completions produce the expected child
  eligibility result.
- **SC-003**: After suspend and restart, at least 99% of node states in a flow
  run with 100 nodes are restored exactly as they were at suspend time.
- **SC-004**: A user can identify failed, running, incomplete, completed, and
  suspended nodes in the GUI within 10 seconds for a 100-node flow.
- **SC-005**: Flow validation identifies invalid dependency cycles, missing
  lifecycle actions, unresolved nested flows, and invalid loop rules before
  execution begins in 100% of validation test cases.
- **SC-006**: Restarting a selected node or suspended flow clearly reports the
  affected downstream nodes before execution resumes in 100% of restart trials.

## Assumptions

- The primary users are IC design flow authors, CAD/EDA methodology engineers,
  and operators who run or inspect design flows.
- "Completion" in dependency conditions means successful completion unless a
  flow author explicitly defines different failure or skip handling.
- Reentrant and loop behavior must be explicitly declared; accidental cycles are
  validation errors.
- Each lifecycle action may perform domain-specific work, but this feature only
  requires the flow manager to model, invoke, track, and report those actions.
- Long-running execution is expected, so state persistence is required for all
  node runs and flow runs.
- GUI editing is limited to flow inspection and status visibility unless later
  requirements explicitly add graphical flow authoring.
