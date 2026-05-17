# Research: Generalized IC Flow Manager

## Decision: Represent flow definitions as typed directed graphs with explicit loop edges

**Rationale**: The spec requires parallel branches, multi-parent dependencies,
hierarchical subflows, and loop/reentrant behavior. A typed graph model supports
all of these while allowing validation to distinguish accidental cycles from
intentional loop edges. Nodes, dependency rules, loop rules, and subflow
instances remain first-class concepts instead of being hidden inside scripts.

**Alternatives considered**:
- Pure DAG model: rejected because loops and reentrants are first-class
  requirements.
- Free-form script flow definitions: rejected because validation, GUI display,
  suspend/restart, and dependency inspection would be unreliable.
- External workflow engine first: deferred because initial scope needs a clear
  domain model and contract before introducing engine-specific behavior.

## Decision: Use explicit dependency policies for ANY, ALL, and AT_LEAST_N

**Rationale**: The user requested logical dependency conditions such as one or
more or all dependent nodes complete. Named policies make authoring, validation,
testing, and GUI display unambiguous. `eligibleParentStatuses` defines which
parent statuses count, and `requiredParentCount` defines the threshold for
`AT_LEAST_N`.

**Alternatives considered**:
- Arbitrary boolean expressions: deferred because it expands scope and makes GUI
  explanation harder for the initial version.
- Hard-coded all-parents dependency: rejected because it would not support
  parallel branch convergence flexibility.

## Decision: Model every node run as a lifecycle state machine

**Rationale**: Each node has fixed actions: setup, prepare, fire, report, and
teardown. Treating those as ordered lifecycle phases makes execution status,
suspend behavior, restart behavior, and diagnostics testable. Node run state can
record both the high-level status and current lifecycle action.

**Alternatives considered**:
- Store only node-level status: rejected because suspend between lifecycle
  actions would be ambiguous.
- Allow arbitrary lifecycle action lists: rejected because the spec requires a
  fixed action set.

## Decision: Persist definitions separately from runs and events

**Rationale**: The spec requires reusable definitions and durable suspend/restart
of specific executions. Separating Flow Definition from Flow Run lets one
definition be reused across many runs while each run keeps its own node states,
iteration counts, diagnostics, and event history.

**Alternatives considered**:
- Store mutable state directly on definitions: rejected because it prevents safe
  reuse and obscures historical run results.
- File-only persistence: acceptable for prototypes but deferred for the main
  plan because robust suspend/restart benefits from transactional state.

## Decision: Use a web GUI for status inspection and nested-flow expansion

**Rationale**: The requested GUI must show node statuses and relationships.
Status inspection, dependency conditions, loop paths, and nested-flow expansion
map naturally to an interactive graph view. Authoring remains out of initial
scope to keep the first implementation focused.

**Alternatives considered**:
- CLI-only output: rejected because the spec explicitly requires a GUI.
- Full graphical flow editor: deferred because the spec only requires status and
  relationship visibility.

## Decision: Define public contracts before implementation

**Rationale**: Flow definition format, run control, status reporting, and GUI
data shape are public interfaces. Contract-first design reduces coupling and
allows backend and frontend work to proceed independently. Contracts include
consistent error semantics and additive evolution.

**Alternatives considered**:
- Infer contracts from implementation later: rejected because observable API and
  JSON behavior would become accidental commitments.
- Separate incompatible contract versions: rejected for initial scope; additive
  fields are preferred.
