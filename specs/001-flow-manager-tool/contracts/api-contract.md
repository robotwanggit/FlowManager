# API Contract: Generalized IC Flow Manager

This contract defines the stable backend surface consumed by the GUI and by
automation clients. Field names use camelCase. Enum values use UPPER_SNAKE.
Responses may add optional fields over time, but existing fields must not change
meaning.

## Error Shape

All failed requests return the same structure:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Flow definition is invalid",
    "details": {}
  }
}
```

Common codes: `VALIDATION_ERROR`, `NOT_FOUND`, `CONFLICT`, `INVALID_STATE`,
`EXECUTION_FAILED`, `INTERNAL_ERROR`.

## Flow Definitions

### List Flow Definitions

`GET /flow-definitions?page={page}&pageSize={pageSize}&status={status}`

Returns paginated flow definitions.

### Create Flow Definition

`POST /flow-definitions`

Request body follows [flow-definition-contract.md](./flow-definition-contract.md).

Successful response returns the created FlowDefinition with assigned identifiers,
version, validation status, and timestamps.

### Get Flow Definition

`GET /flow-definitions/{flowDefinitionId}`

Returns one FlowDefinition including nodes, dependency rules, loop rules, and
subflow instances.

### Validate Flow Definition

`POST /flow-definitions/{flowDefinitionId}/validate`

Returns validation findings:

```json
{
  "validationStatus": "VALID",
  "findings": []
}
```

Invalid definitions return `validationStatus: "INVALID"` with findings that
identify the affected node, dependency rule, loop rule, or subflow instance.

## Flow Runs

Flow-run operations are actor-neutral: GUI users, automation clients, schedulers,
and service integrations call the same endpoints. Requests that change execution
state include `actorMetadata` so audit logs can attribute the operation without
changing endpoint semantics by actor type.

### Start Flow Run

`POST /flow-runs`

```json
{
  "flowDefinitionId": "flow-123",
  "definitionVersion": "1",
  "runName": "nightly-place-route"
}
```

Returns the created FlowRun and initial NodeRun states.

### Get Flow Run

`GET /flow-runs/{flowRunId}`

Returns run status, node statuses, dependency condition states, loop iteration
state, and nested-flow status summaries.

### Suspend Flow Run

`POST /flow-runs/{flowRunId}/suspend`

```json
{
  "reason": "planned maintenance",
  "actorMetadata": {
    "actorId": "user-123",
    "actorType": "HUMAN",
    "displayName": "Implementation Lead",
    "source": "GUI"
  }
}
```

Requests a safe suspend. Returns the persisted FlowRun state and a list of nodes
that were pending, ready, running, completed, failed, incomplete, or suspended.

### Restart Flow Run

`POST /flow-runs/{flowRunId}/restart`

```json
{
  "mode": "WHOLE_FLOW",
  "reason": "resume after maintenance",
  "actorMetadata": {
    "actorId": "scheduler-nightly",
    "actorType": "AUTOMATION",
    "displayName": "Nightly Scheduler",
    "source": "API"
  }
}
```

`mode` is `WHOLE_FLOW` or `SELECTED_NODES`.

For selected nodes:

```json
{
  "mode": "SELECTED_NODES",
  "nodeRunIds": ["node-run-1"],
  "reason": "rerun failed routing stage",
  "approval": {
    "approvalId": "approval-456",
    "approvedBy": "user-123",
    "approvedAt": "2026-05-18T09:30:00Z",
    "decision": "APPROVED",
    "comment": "Rerun route and dependent signoff nodes"
  },
  "actorMetadata": {
    "actorId": "user-123",
    "actorType": "HUMAN",
    "displayName": "Implementation Lead",
    "source": "GUI"
  }
}
```

Successful response includes selected restart impact before execution resumes:

```json
{
  "flowRunId": "run-123",
  "mode": "SELECTED_NODES",
  "restartImpact": {
    "selectedNodeRunIds": ["node-run-1"],
    "resetNodeRunIds": ["node-run-1", "node-run-2"],
    "preservedNodeRunIds": ["node-run-0"],
    "downstreamNodeRunIds": ["node-run-2"],
    "requiresApproval": true
  },
  "actorMetadata": {
    "actorId": "user-123",
    "actorType": "HUMAN",
    "displayName": "Implementation Lead",
    "source": "GUI"
  },
  "approval": {
    "approvalId": "approval-456",
    "decision": "APPROVED"
  },
  "status": "ACCEPTED"
}
```

## Graph Status View

### Get Flow Graph Status

`GET /flow-runs/{flowRunId}/graph`

Returns a GUI-oriented graph:

```json
{
  "flowRunId": "run-123",
  "nodes": [
    {
      "id": "node-a",
      "label": "Synthesis",
      "kind": "ACTION",
      "status": "COMPLETED",
      "currentAction": "teardown",
      "iteration": 0,
      "isExpandable": false
    }
  ],
  "edges": [
    {
      "id": "edge-a-b",
      "sourceNodeId": "node-a",
      "targetNodeId": "node-b",
      "condition": "ALL",
      "isLoop": false,
      "mergeRule": {
        "parentNodeIds": ["node-a"],
        "condition": "ALL",
        "requiredParentCount": null,
        "eligibleParentStatuses": ["COMPLETED"]
      },
      "requiredParentCount": null,
      "eligibleParentStatuses": ["COMPLETED"]
    }
  ],
  "subflows": [
    {
      "nodeId": "subflow-node",
      "childFlowRunId": "run-child",
      "status": "RUNNING"
    }
  ]
}
```

Dependency edges include the `mergeRule` metadata used by the executor:
`parentNodeIds` lists the parents considered by the rule; `condition` identifies
the merge condition;
`requiredParentCount` is populated for `AT_LEAST_N` rules and null otherwise;
`eligibleParentStatuses` lists the parent statuses that satisfy the edge. The
flat `condition`, `requiredParentCount`, and `eligibleParentStatuses` fields are
preserved for compatibility. Loop-only edges use `condition: "LOOP"`,
`requiredParentCount: null`, and an empty `eligibleParentStatuses` list.

## Execution Events

### List Events

`GET /flow-runs/{flowRunId}/events?page={page}&pageSize={pageSize}&nodeRunId={nodeRunId}`

Returns paginated non-sensitive execution events for troubleshooting.
