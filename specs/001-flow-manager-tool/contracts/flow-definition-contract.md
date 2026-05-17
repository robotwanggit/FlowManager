# Flow Definition Contract

Flow definitions are portable documents that describe reusable flow structure.
They do not store per-run execution state.

## Top-Level Shape

```json
{
  "name": "Example IC Flow",
  "description": "Representative synthesis to signoff flow",
  "nodes": [],
  "dependencyRules": [],
  "loopRules": [],
  "subflowInstances": []
}
```

## Node

```json
{
  "id": "synthesis",
  "name": "Synthesis",
  "kind": "ACTION",
  "lifecycleActions": ["setup", "prepare", "fire", "report", "teardown"],
  "metadata": {
    "stage": "implementation"
  }
}
```

`kind` is `ACTION` or `SUBFLOW`. `SUBFLOW` nodes must have a matching
SubflowInstance.

## Dependency Rule

```json
{
  "id": "route-after-floorplan-and-power",
  "parentNodeIds": ["floorplan", "power-plan"],
  "childNodeId": "route",
  "condition": "ALL",
  "eligibleParentStatuses": ["COMPLETED"]
}
```

`condition` is:
- `ANY`: child is eligible when any listed parent has an eligible status.
- `ALL`: child is eligible only when every listed parent has an eligible status.
- `AT_LEAST_N`: child is eligible when at least `requiredParentCount` parents
  have eligible statuses.

`eligibleParentStatuses` defaults to `["COMPLETED"]` when omitted.
`requiredParentCount` is required for `AT_LEAST_N` and must be between 1 and
the number of listed parents.

## Loop Rule

```json
{
  "id": "timing-closure-loop",
  "sourceNodeId": "timing-analysis",
  "targetNodeId": "optimization",
  "repeatCondition": "timing violations remain",
  "maxIterations": 5,
  "onLimitReached": "REQUIRE_OPERATOR_DECISION"
}
```

Loop rules are the only accepted way to represent cycles or reentrant paths.

## Subflow Instance

```json
{
  "id": "signoff-subflow-instance",
  "nodeDefinitionId": "signoff",
  "childFlowDefinitionId": "signoff-flow",
  "displayMode": "COLLAPSED"
}
```

The parent flow sees the subflow as one node. The GUI may expand it to inspect
internal nodes without changing parent-flow context.

## Validation Requirements

- All identifiers must be unique within their collection.
- All dependency, loop, and subflow references must resolve.
- Every node must list exactly setup, prepare, fire, report, and teardown.
- Accidental cycles are invalid unless represented by a LoopRule.
- Nested flow references must resolve to valid flow definitions.
- Definitions must not include secrets, credentials, license tokens, or
  sensitive design payloads.
