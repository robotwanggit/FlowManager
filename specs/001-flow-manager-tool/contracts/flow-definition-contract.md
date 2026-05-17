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
  "completionOutcome": "SUCCESS"
}
```

`condition` is:
- `ANY_ONE`: child is eligible when any listed parent completes successfully.
- `ONE_OR_MORE`: child is eligible when at least one listed parent completes
  successfully; other parents may still be running or have terminal outcomes
  according to future explicit policy.
- `ALL`: child is eligible only when every listed parent completes successfully.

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
