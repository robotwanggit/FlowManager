# Data Model: Generalized IC Flow Manager

## FlowDefinition

Represents a reusable flow graph.

**Fields**
- `id`: Stable identifier.
- `name`: Human-readable flow name.
- `description`: Optional purpose or notes.
- `version`: Revision identifier for reuse and run traceability.
- `nodes`: Collection of NodeDefinition records.
- `dependencyRules`: Collection of DependencyRule records.
- `loopRules`: Collection of LoopRule records.
- `subflowInstances`: Collection of SubflowInstance records.
- `validationStatus`: One of `DRAFT`, `VALID`, `INVALID`.
- `createdAt`, `updatedAt`: Audit timestamps.

**Relationships**
- Has many NodeDefinition records.
- Has many DependencyRule records.
- Has many LoopRule records.
- May be referenced by many SubflowInstance records.
- Has many FlowRun records.

**Validation Rules**
- Node identifiers must be unique within a flow definition.
- Dependency rules must reference existing nodes.
- Cycles are invalid unless represented by an explicit LoopRule.
- Subflow references must point to existing valid flow definitions.
- Every executable node must define the fixed lifecycle actions.

## NodeDefinition

Represents a reusable unit inside a flow definition.

**Fields**
- `id`: Stable identifier unique within the flow definition.
- `flowDefinitionId`: Owning flow definition.
- `name`: Human-readable node name.
- `kind`: `ACTION` or `SUBFLOW`.
- `description`: Optional purpose or notes.
- `lifecycleActions`: Fixed ordered list: `setup`, `prepare`, `fire`, `report`, `teardown`.
- `subflowDefinitionId`: Required when `kind` is `SUBFLOW`.
- `metadata`: Non-sensitive IC-flow metadata for display and filtering.

**Relationships**
- Belongs to one FlowDefinition.
- May have parent/child links through DependencyRule.
- May reference one nested FlowDefinition through SubflowInstance.
- Has many NodeRun records through FlowRun.

**Validation Rules**
- Lifecycle action list must include exactly setup, prepare, fire, report, and
  teardown in order.
- `SUBFLOW` nodes must reference a valid FlowDefinition.
- `ACTION` nodes must not require a subflow reference.

## DependencyRule

Represents logical eligibility from parent nodes to a child node.

**Fields**
- `id`: Stable identifier.
- `flowDefinitionId`: Owning flow definition.
- `parentNodeIds`: One or more parent node identifiers.
- `childNodeId`: Child node identifier.
- `condition`: `ANY`, `ALL`, or `AT_LEAST_N`.
- `eligibleParentStatuses`: Parent node statuses that satisfy the rule; defaults to `COMPLETED`.
- `requiredParentCount`: Required when `condition` is `AT_LEAST_N`.
- `description`: Optional user-facing explanation.

**Relationships**
- Belongs to one FlowDefinition.
- References one or more parent NodeDefinition records.
- References one child NodeDefinition.

**Validation Rules**
- Parent and child nodes must exist in the same flow definition.
- Parent list must not be empty.
- Child node must not also be a parent in the same rule.
- Rules creating cycles must be backed by a LoopRule.

## LoopRule

Represents an explicit loop or reentrant path.

**Fields**
- `id`: Stable identifier.
- `flowDefinitionId`: Owning flow definition.
- `sourceNodeId`: Node where the loop path begins.
- `targetNodeId`: Node reentered by the loop.
- `repeatCondition`: Human-readable or structured condition controlling repeat.
- `maxIterations`: Optional safeguard.
- `onLimitReached`: `BLOCK`, `FAIL`, or `REQUIRE_OPERATOR_DECISION`.

**Relationships**
- Belongs to one FlowDefinition.
- References source and target NodeDefinition records.

**Validation Rules**
- Source and target nodes must exist.
- Repeat condition must be present.
- A loop without `maxIterations` must require operator intervention or a clearly
  bounded condition.

## SubflowInstance

Represents a flow definition placed as a node inside another flow.

**Fields**
- `id`: Stable identifier.
- `parentFlowDefinitionId`: Flow containing the instance.
- `nodeDefinitionId`: Node representing the subflow in the parent.
- `childFlowDefinitionId`: Referenced nested flow.
- `displayMode`: `COLLAPSED` or `EXPANDED`.

**Relationships**
- Belongs to one parent FlowDefinition.
- References one NodeDefinition of kind `SUBFLOW`.
- References one child FlowDefinition.

**Validation Rules**
- Recursive subflow references must be rejected unless later requirements define
  bounded recursion.
- The subflow node must preserve parent-level status while allowing inspection
  of child flow internals.

## FlowRun

Represents one execution instance of a flow definition.

**Fields**
- `id`: Stable identifier.
- `flowDefinitionId`: Flow being executed.
- `definitionVersion`: Version of the definition used for the run.
- `status`: `PENDING`, `RUNNING`, `COMPLETED`, `FAILED`, `SUSPENDED`, `BLOCKED`, or `CANCELLED`.
- `startedAt`, `endedAt`, `suspendedAt`, `restartedAt`: Run timestamps.
- `restartPolicy`: Rules for selected-node or whole-flow restart.

**Relationships**
- Belongs to one FlowDefinition.
- Has many NodeRun records.
- Has many ExecutionEvent records.

**State Transitions**
- `PENDING` -> `RUNNING`
- `RUNNING` -> `SUSPENDED`
- `SUSPENDED` -> `RUNNING`
- `RUNNING` -> `COMPLETED`
- `RUNNING` -> `FAILED`
- `RUNNING` -> `BLOCKED`
- `BLOCKED` -> `RUNNING` after operator or dependency resolution
- Terminal states: `COMPLETED`, `FAILED`, `CANCELLED`

## NodeRun

Represents execution state for one node in one flow run.

**Fields**
- `id`: Stable identifier.
- `flowRunId`: Owning run.
- `nodeDefinitionId`: Definition being executed.
- `status`: `PENDING`, `READY`, `RUNNING`, `COMPLETED`, `FAILED`, `INCOMPLETE`, `SUSPENDED`.
- `currentAction`: `setup`, `prepare`, `fire`, `report`, `teardown`, or empty before start.
- `iteration`: Current loop iteration count.
- `startedAt`, `endedAt`, `updatedAt`: Node timestamps.
- `diagnostics`: Non-sensitive diagnostic summary.

**Relationships**
- Belongs to one FlowRun.
- References one NodeDefinition.
- Has many ExecutionEvent records.

**State Transitions**
- `PENDING` -> `READY` when dependency rules are satisfied.
- `READY` -> `RUNNING` when execution starts.
- `RUNNING` -> `COMPLETED` when all configured completion signals pass.
- `RUNNING` -> `INCOMPLETE` when execution appears to finish but configured completion validation fails.
- `RUNNING` -> `FAILED` or `SUSPENDED` on failure or suspend.
- `SUSPENDED` -> `READY` or `RUNNING` on restart depending on last safe action.
- `COMPLETED` -> `READY` only through explicit restart with downstream impact reported.

## ExecutionEvent

Records auditable, non-sensitive execution history.

**Fields**
- `id`: Stable identifier.
- `flowRunId`: Owning run.
- `nodeRunId`: Optional node run reference.
- `eventType`: `STATE_CHANGED`, `ACTION_STARTED`, `ACTION_COMPLETED`, `SUSPENDED`, `RESTARTED`, `FAILED`, or `DIAGNOSTIC`.
- `message`: Human-readable summary.
- `details`: Structured non-sensitive details.
- `createdAt`: Event timestamp.

**Relationships**
- Belongs to one FlowRun.
- May belong to one NodeRun.

**Validation Rules**
- Events must not include secrets, credentials, license tokens, or sensitive
  design data.
