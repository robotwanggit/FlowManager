# Quickstart: Generalized IC Flow Manager

This quickstart validates the planned behavior without assuming a specific
deployment environment.

## 1. Create a Representative Flow Definition

Create a flow with:
- One entry node.
- Three parallel child branches from the entry node.
- One downstream node depending on multiple parents with `ALL`.
- One downstream node depending on multiple parents with `ANY_ONE`.
- One explicit loop rule from timing analysis back to optimization.
- One subflow node that references a reusable signoff flow.

Expected result: the definition validates successfully and records all nodes,
dependencies, loop rules, and subflow instances.

## 2. Validate Accidental Cycle Rejection

Create a dependency cycle without a LoopRule.

Expected result: validation rejects the flow and reports the cycle location.

## 3. Start a Flow Run

Start a run from the representative flow definition.

Expected result: entry nodes become ready, child nodes remain pending until
their dependency conditions are satisfied, and every node records lifecycle
action progress through setup, prepare, fire, report, and teardown.

## 4. Verify Dependency Conditions

Complete parent nodes in different orders for `ANY_ONE`, `ONE_OR_MORE`, and
`ALL` dependency rules.

Expected result: each child becomes eligible only when its configured condition
is satisfied.

## 5. Suspend and Restart

Suspend the run while some nodes are completed, some are running, and some are
pending. Restart the run.

Expected result: stored states are restored, completed nodes are not rerun by
default, and running or suspended nodes resume from the last safe lifecycle
point.

## 6. Restart Selected Node

Restart one completed or failed node.

Expected result: the system reports affected downstream nodes before execution
resumes and applies dependency rules consistently.

## 7. Inspect GUI Status

Open the graph/status GUI for the run.

Expected result: the GUI shows node status, dependency conditions, loop paths,
iteration state, and nested-flow expansion while preserving parent-flow context.
