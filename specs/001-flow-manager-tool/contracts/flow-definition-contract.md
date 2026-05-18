# Flow Definition Contract

Flow definitions are portable YAML documents that describe reusable flow
structure. The flow YAML is the canonical source of truth for nodes,
dependencies, adapter references, loop behavior, and nested flows. It does not
store per-run execution state.

## Top-Level Shape

```yaml
name: Example IC Flow
description: Representative synthesis to signoff flow
nodes: []
dependencyRules: []
loopRules: []
subflowInstances: []
```

## Node

```yaml
id: synthesis
name: Synthesis
kind: ACTION
lifecycleActions:
  - setup
  - prepare
  - fire
  - report
  - teardown
adapterName: genus-synthesis
adapterVersion: "2026.1"
parameters:
  constraintMode: nominal
  effort: high
inputBindings:
  rtlManifest: artifacts/rtl/manifest.yml
  constraints: artifacts/constraints/top.sdc
outputDeclarations:
  netlist: artifacts/synthesis/top.v
  timingReport: reports/synthesis/timing.rpt
completionSignals:
  - kind: EXIT_CODE
    required: true
    config:
      successCodes: [0]
  - kind: OUTPUT_EXISTS
    required: true
    config:
      outputName: netlist
metadata:
  stage: implementation
```

`kind` is `ACTION` or `SUBFLOW`. `SUBFLOW` nodes must have a matching
SubflowInstance.
`completionSignals` is a list of `{ kind, required, config }` objects. Signal
kind/config enum parsing happens when the flow document is loaded; graph
validation also rejects duplicate signal kinds on one node.

## Dependency Rule

```yaml
id: route-after-merge
parentNodeIds:
  - floorplan
  - power-plan
  - clock-plan
childNodeId: route
condition: AT_LEAST_N
requiredParentCount: 2
eligibleParentStatuses:
  - COMPLETED
  - INCOMPLETE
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

```yaml
id: timing-closure-loop
sourceNodeId: timing-analysis
targetNodeId: optimization
repeatCondition: timing violations remain
maxIterations: 5
checkpointPolicy:
  checkpointNodeId: timing-analysis
  restoreStrategy: LATEST_SUCCESSFUL_ITERATION
iterationParameterGenerator:
  strategy: FROM_PREVIOUS_REPORT
  parameterMap:
    optimizationTargets: reports/timing/violations.json
onLimitReached: REQUIRE_OPERATOR_DECISION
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
- Adapter references must include both `adapterName` and `adapterVersion` when
  either field is present.
- Completion signal kinds must be unique per node.
- Accidental cycles are invalid unless represented by a LoopRule.
- Nested flow references must resolve to valid flow definitions.
- Definitions must not include secrets, credentials, license tokens, or
  sensitive design payloads.
