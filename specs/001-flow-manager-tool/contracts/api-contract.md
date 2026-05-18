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
and service integrations call the same endpoints without actor-specific payload
fields.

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
  "reason": "planned maintenance"
}
```

Requests a safe suspend. Returns the persisted FlowRun state and a list of nodes
that were pending, ready, running, completed, failed, incomplete, or suspended.

### Restart Flow Run

`POST /flow-runs/{flowRunId}/restart`

```json
{
  "mode": "WHOLE_FLOW",
  "reason": "resume after maintenance"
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
    "approved": true,
    "actor": "cad.owner",
    "comment": "Rerun route and dependent signoff nodes"
  }
}
```

When approval is supplied, the response returns the updated flow-run document
before execution resumes. Selected nodes are reset to `READY`; affected
downstream nodes are reset to `PENDING`.

```json
{
  "id": "run-123",
  "status": "RUNNING",
  "nodeRuns": [
    {
      "id": "node-run-1",
      "nodeDefinitionId": "route",
      "status": "READY"
    },
    {
      "id": "node-run-2",
      "nodeDefinitionId": "signoff",
      "status": "PENDING"
    }
  ],
  "approvalRequired": false,
  "affectedDownstreamNodes": [
    {
      "nodeRunId": "node-run-2",
      "nodeDefinitionId": "signoff",
      "status": "PENDING",
      "invalidatedArtifacts": ["timing-report.json"],
      "reason": "completed descendant depends on restarted node"
    }
  ]
}
```

When approval is required but not supplied, FlowManager returns the current
flow-run document without applying the reset. `approvalRequired` is `true`, and
`affectedDownstreamNodes` describes the completed downstream work that would be
invalidated.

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
