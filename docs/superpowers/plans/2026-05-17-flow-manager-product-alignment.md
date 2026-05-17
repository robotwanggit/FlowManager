# Flow Manager Product Alignment Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Align the existing FlowManager implementation with the approved graph-first product design in `specs/001-flow-manager-tool/product-design.md`.

**Architecture:** Keep the current lightweight Python backend and React/TypeScript frontend structure. Add focused domain contracts for merge dependencies, adapter capabilities, configurable completion signals, iteration context, restart approval, and graph GUI payloads without introducing a scheduler, auth system, or full visual authoring.

**Tech Stack:** Python 3.11+ dataclasses and pytest; TypeScript 5, React, Vitest; existing in-memory repositories and API route metadata.

---

## Implementation Boundaries

Create:

- `backend/src/adapters/__init__.py`: adapter package namespace.
- `backend/src/adapters/models.py`: typed adapter, runner, artifact, and completion-signal domain models.
- `backend/src/adapters/registry.py`: in-memory capability registry for approved adapter packages.
- `backend/tests/unit/test_adapter_registry.py`: tests for adapter registry behavior.
- `backend/tests/unit/test_completion_signals.py`: tests for configured completion signal evaluation.

Modify:

- `backend/src/flow_definitions/enums.py`: product status set, dependency conditions, completion signal enums, actor/action event values.
- `backend/src/flow_definitions/models.py`: dependency rule fields, node adapter fields, input/output binding fields, completion configuration, loop iteration generator.
- `backend/src/flow_definitions/schemas.py`: YAML/JSON-compatible document conversion for new fields.
- `backend/src/graph_validation/validator.py`: validate merge rules, adapter references, completion signals, and loop iteration generator configuration.
- `backend/src/lifecycle/dependency_evaluator.py`: evaluate `all`, `any`, and `at_least_n` using eligible outcomes.
- `backend/src/flow_runs/models.py`: node iteration context, outputs/artifacts, completion signal results, restart approval state, actor-aware events.
- `backend/src/flow_runs/service.py`: restart impact analysis requiring approval before invalidating completed descendants.
- `backend/src/flow_runs/graph_status.py`: add merge labels, lifecycle phase, configured signals, restart impact details, artifact references.
- `frontend/src/graph/types.ts`: align node statuses, phase labels, merge edge details, hover/side-panel detail fields.
- `frontend/src/graph/statusStyles.ts`: remove `BLOCKED`/`SKIPPED`, add `INCOMPLETE`.
- `frontend/src/graph/FlowGraph.tsx`: render compact phase label and expose node detail attributes.
- `specs/001-flow-manager-tool/contracts/flow-definition-contract.md`: document product-aligned YAML/JSON fields.
- `specs/001-flow-manager-tool/contracts/api-contract.md`: document agent/human actor-neutral action APIs and restart approval payloads.

Keep out of scope:

- Full visual graph authoring.
- Real LSF runner implementation.
- Secret-manager integration.
- Full LLM conversation capture.
- Database schema migration beyond the current lightweight persistence scaffolding.

## Task 1: Product Status Model Cleanup

**Files:**
- Modify: `backend/src/flow_definitions/enums.py`
- Modify: `frontend/src/graph/types.ts`
- Modify: `frontend/src/graph/statusStyles.ts`
- Test: `backend/tests/unit/test_status_model.py`
- Test: `frontend/tests/unit/statusStyles.test.ts`

- [ ] **Step 1: Write failing backend status test**

Create `backend/tests/unit/test_status_model.py`:

```python
from flow_definitions.enums import NodeRunStatus


def test_node_run_status_matches_product_design() -> None:
    assert [status.value for status in NodeRunStatus] == [
        "PENDING",
        "READY",
        "RUNNING",
        "COMPLETED",
        "FAILED",
        "INCOMPLETE",
        "SUSPENDED",
    ]
```

- [ ] **Step 2: Run backend status test and verify failure**

Run:

```powershell
$env:PYTHONPATH="$PWD\backend\src"
uv run pytest backend/tests/unit/test_status_model.py -v
```

Expected: FAIL because `NodeRunStatus` still includes `BLOCKED` and `SKIPPED`, and does not include `INCOMPLETE`.

- [ ] **Step 3: Update backend enum**

In `backend/src/flow_definitions/enums.py`, replace `NodeRunStatus` with:

```python
class NodeRunStatus(StrEnum):
    PENDING = "PENDING"
    READY = "READY"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    INCOMPLETE = "INCOMPLETE"
    SUSPENDED = "SUSPENDED"
```

Leave `FlowRunStatus.BLOCKED` unchanged for now only if existing flow-level tests still need it. Do not emit `BLOCKED` or `SKIPPED` as node statuses.

- [ ] **Step 4: Write failing frontend status test**

Create `frontend/tests/unit/statusStyles.test.ts`:

```typescript
import { describe, expect, it } from "vitest";
import { statusLabel, statusStyles } from "../../src/graph/statusStyles";

describe("statusStyles", () => {
  it("matches the product node status set", () => {
    expect(Object.keys(statusStyles)).toEqual([
      "PENDING",
      "READY",
      "RUNNING",
      "COMPLETED",
      "FAILED",
      "INCOMPLETE",
      "SUSPENDED",
    ]);
    expect(statusLabel("INCOMPLETE")).toBe("Incomplete");
  });
});
```

- [ ] **Step 5: Update frontend status types and styles**

In `frontend/src/graph/types.ts`, replace `NodeStatus` with:

```typescript
export type NodeStatus =
  | "PENDING"
  | "READY"
  | "RUNNING"
  | "COMPLETED"
  | "FAILED"
  | "INCOMPLETE"
  | "SUSPENDED";
```

In `frontend/src/graph/statusStyles.ts`, replace `statusStyles` with:

```typescript
export const statusStyles: Record<NodeStatus, StatusStyle> = {
  PENDING: { label: "Pending", className: "status status-pending" },
  READY: { label: "Ready", className: "status status-ready" },
  RUNNING: { label: "Running", className: "status status-running" },
  COMPLETED: { label: "Completed", className: "status status-completed" },
  FAILED: { label: "Failed", className: "status status-failed" },
  INCOMPLETE: { label: "Incomplete", className: "status status-incomplete" },
  SUSPENDED: { label: "Suspended", className: "status status-suspended" },
};
```

- [ ] **Step 6: Run status tests**

Run:

```powershell
$env:PYTHONPATH="$PWD\backend\src"
uv run pytest backend/tests/unit/test_status_model.py -v
npm --prefix frontend test -- statusStyles.test.ts
npm --prefix frontend run typecheck
```

Expected: all commands pass.

- [ ] **Step 7: Commit**

```powershell
git add backend/src/flow_definitions/enums.py backend/tests/unit/test_status_model.py frontend/src/graph/types.ts frontend/src/graph/statusStyles.ts frontend/tests/unit/statusStyles.test.ts
git commit -m "Align node status model with product design"
```

## Task 2: Merge Dependency Rules With Eligible Outcomes

**Files:**
- Modify: `backend/src/flow_definitions/enums.py`
- Modify: `backend/src/flow_definitions/models.py`
- Modify: `backend/src/flow_definitions/schemas.py`
- Modify: `backend/src/lifecycle/dependency_evaluator.py`
- Modify: `backend/tests/unit/test_dependency_evaluator.py`

- [ ] **Step 1: Replace dependency evaluator tests**

Replace `backend/tests/unit/test_dependency_evaluator.py` with:

```python
from flow_definitions.enums import DependencyCondition, NodeRunStatus
from flow_definitions.models import DependencyRule
from flow_runs.models import NodeRun
from lifecycle.dependency_evaluator import dependency_resolution, is_dependency_satisfied


def _runs() -> dict[str, NodeRun]:
    return {
        "a": NodeRun("a", status=NodeRunStatus.COMPLETED),
        "b": NodeRun("b", status=NodeRunStatus.FAILED),
        "c": NodeRun("c", status=NodeRunStatus.COMPLETED),
        "d": NodeRun("d", status=NodeRunStatus.PENDING),
    }


def test_all_requires_all_parents_to_have_eligible_outcomes() -> None:
    rule = DependencyRule("merge", ["a", "c"], "x", DependencyCondition.ALL)
    assert is_dependency_satisfied(rule, _runs())


def test_any_requires_one_parent_to_have_eligible_outcome() -> None:
    rule = DependencyRule("merge", ["a", "d"], "x", DependencyCondition.ANY)
    assert is_dependency_satisfied(rule, _runs())


def test_at_least_n_uses_threshold() -> None:
    rule = DependencyRule(
        "merge",
        ["a", "b", "c"],
        "x",
        DependencyCondition.AT_LEAST_N,
        required_parent_count=2,
    )
    assert is_dependency_satisfied(rule, _runs())


def test_eligible_outcomes_are_rule_specific() -> None:
    rule = DependencyRule(
        "cleanup",
        ["a", "b"],
        "cleanup",
        DependencyCondition.ALL,
        eligible_parent_statuses=[NodeRunStatus.COMPLETED, NodeRunStatus.FAILED],
    )
    assert is_dependency_satisfied(rule, _runs())


def test_resolution_returns_satisfied_parent_context() -> None:
    rule = DependencyRule("merge", ["a", "b", "c"], "x", DependencyCondition.AT_LEAST_N, required_parent_count=2)
    resolution = dependency_resolution(rule, _runs())
    assert resolution == {
        "satisfied": True,
        "satisfiedParentNodeIds": ["a", "c"],
        "requiredParentCount": 2,
        "eligibleStatuses": ["COMPLETED"],
    }
```

- [ ] **Step 2: Run dependency tests and verify failure**

Run:

```powershell
$env:PYTHONPATH="$PWD\backend\src"
uv run pytest backend/tests/unit/test_dependency_evaluator.py -v
```

Expected: FAIL because `DependencyCondition.ANY`, `DependencyCondition.AT_LEAST_N`, `required_parent_count`, `eligible_parent_statuses`, and `dependency_resolution` are not implemented.

- [ ] **Step 3: Update dependency enums**

In `backend/src/flow_definitions/enums.py`, replace `DependencyCondition` with:

```python
class DependencyCondition(StrEnum):
    ANY = "ANY"
    ALL = "ALL"
    AT_LEAST_N = "AT_LEAST_N"
```

- [ ] **Step 4: Update dependency model**

In `backend/src/flow_definitions/models.py`, update `DependencyRule`:

```python
@dataclass(slots=True)
class DependencyRule:
    id: str
    parent_node_ids: list[str]
    child_node_id: str
    condition: DependencyCondition = DependencyCondition.ALL
    eligible_parent_statuses: list[NodeRunStatus] = field(
        default_factory=lambda: [NodeRunStatus.COMPLETED]
    )
    required_parent_count: int | None = None
    description: str | None = None
```

Also add `NodeRunStatus` to the import list from `flow_definitions.enums`.

- [ ] **Step 5: Update document schema conversion**

In `backend/src/flow_definitions/schemas.py`, update `dependency_from_document`:

```python
def dependency_from_document(data: dict[str, Any]) -> DependencyRule:
    eligible_statuses = data.get("eligibleParentStatuses", ["COMPLETED"])
    return DependencyRule(
        id=data["id"],
        parent_node_ids=list(data["parentNodeIds"]),
        child_node_id=data["childNodeId"],
        condition=_enum(DependencyCondition, data.get("condition", DependencyCondition.ALL)),
        eligible_parent_statuses=[
            _enum(NodeRunStatus, status) for status in eligible_statuses
        ],
        required_parent_count=data.get("requiredParentCount"),
        description=data.get("description"),
    )
```

Add `NodeRunStatus` to the enum imports. In `flow_to_document`, replace the dependency object with:

```python
{
    "id": rule.id,
    "parentNodeIds": rule.parent_node_ids,
    "childNodeId": rule.child_node_id,
    "condition": rule.condition.value,
    "eligibleParentStatuses": [status.value for status in rule.eligible_parent_statuses],
    "requiredParentCount": rule.required_parent_count,
    "description": rule.description,
}
```

- [ ] **Step 6: Implement dependency evaluator**

Replace `backend/src/lifecycle/dependency_evaluator.py` with:

```python
from __future__ import annotations

from flow_definitions.enums import DependencyCondition, NodeRunStatus
from flow_definitions.models import DependencyRule
from flow_runs.models import NodeRun


def dependency_resolution(
    rule: DependencyRule,
    node_runs_by_definition_id: dict[str, NodeRun],
) -> dict:
    eligible_statuses = set(rule.eligible_parent_statuses or [NodeRunStatus.COMPLETED])
    satisfied_parent_ids = [
        parent_id
        for parent_id in rule.parent_node_ids
        if (run := node_runs_by_definition_id.get(parent_id))
        and run.status in eligible_statuses
    ]
    required_count = _required_count(rule)
    return {
        "satisfied": len(satisfied_parent_ids) >= required_count,
        "satisfiedParentNodeIds": satisfied_parent_ids,
        "requiredParentCount": required_count,
        "eligibleStatuses": [status.value for status in rule.eligible_parent_statuses],
    }


def is_dependency_satisfied(
    rule: DependencyRule,
    node_runs_by_definition_id: dict[str, NodeRun],
) -> bool:
    return bool(dependency_resolution(rule, node_runs_by_definition_id)["satisfied"])


def _required_count(rule: DependencyRule) -> int:
    if rule.condition is DependencyCondition.ALL:
        return len(rule.parent_node_ids)
    if rule.condition is DependencyCondition.ANY:
        return 1
    if rule.condition is DependencyCondition.AT_LEAST_N:
        if rule.required_parent_count is None:
            return len(rule.parent_node_ids)
        return rule.required_parent_count
    return len(rule.parent_node_ids)
```

- [ ] **Step 7: Run dependency tests**

Run:

```powershell
$env:PYTHONPATH="$PWD\backend\src"
uv run pytest backend/tests/unit/test_dependency_evaluator.py backend/tests/unit/test_flow_definition_document.py -v
```

Expected: all tests pass after updating any fixture conditions from `ANY_ONE` or `ONE_OR_MORE` to `ANY`.

- [ ] **Step 8: Commit**

```powershell
git add backend/src/flow_definitions/enums.py backend/src/flow_definitions/models.py backend/src/flow_definitions/schemas.py backend/src/lifecycle/dependency_evaluator.py backend/tests/unit/test_dependency_evaluator.py
git commit -m "Add merge dependency rules"
```

## Task 3: Adapter Capability Registry

**Files:**
- Create: `backend/src/adapters/__init__.py`
- Create: `backend/src/adapters/models.py`
- Create: `backend/src/adapters/registry.py`
- Test: `backend/tests/unit/test_adapter_registry.py`
- Modify: `backend/src/flow_definitions/models.py`
- Modify: `backend/src/flow_definitions/schemas.py`

- [ ] **Step 1: Write adapter registry tests**

Create `backend/tests/unit/test_adapter_registry.py`:

```python
from adapters.models import AdapterCapability, CompletionSignalDefinition, RunnerRequirement
from adapters.registry import AdapterRegistry


def test_registry_returns_registered_adapter() -> None:
    registry = AdapterRegistry()
    adapter = AdapterCapability(
        name="innovus.place",
        version="1.0",
        parameter_schema={"type": "object", "required": ["work_dir"]},
        runner=RunnerRequirement(kind="LOCAL"),
        completion_signals=[CompletionSignalDefinition(kind="EXIT_CODE", required=True)],
    )
    registry.register(adapter)
    assert registry.get("innovus.place", "1.0") == adapter


def test_registry_lists_capabilities_for_agents_and_humans() -> None:
    registry = AdapterRegistry()
    registry.register(
        AdapterCapability(
            name="pt.sta",
            version="2026.1",
            parameter_schema={"type": "object"},
            runner=RunnerRequirement(kind="LSF", requirements={"queue": "normal"}),
            completion_signals=[CompletionSignalDefinition(kind="FINISH_MARKER", required=True)],
            examples=[{"work_dir": "runs/sta"}],
        )
    )
    assert registry.to_document()["adapters"][0]["name"] == "pt.sta"
    assert registry.to_document()["adapters"][0]["runner"]["kind"] == "LSF"
```

- [ ] **Step 2: Run adapter tests and verify failure**

Run:

```powershell
$env:PYTHONPATH="$PWD\backend\src"
uv run pytest backend/tests/unit/test_adapter_registry.py -v
```

Expected: FAIL because `adapters` package does not exist.

- [ ] **Step 3: Add adapter models**

Create `backend/src/adapters/__init__.py`:

```python
"""Adapter capability registry for FlowManager."""
```

Create `backend/src/adapters/models.py`:

```python
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True, slots=True)
class RunnerRequirement:
    kind: str
    requirements: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class CompletionSignalDefinition:
    kind: str
    required: bool = True
    config: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class AdapterCapability:
    name: str
    version: str
    parameter_schema: dict[str, Any]
    runner: RunnerRequirement
    completion_signals: list[CompletionSignalDefinition] = field(default_factory=list)
    command_templates: dict[str, str] = field(default_factory=dict)
    working_directory_template: str | None = None
    outputs: dict[str, Any] = field(default_factory=dict)
    retry_policy: dict[str, Any] = field(default_factory=dict)
    restart_policy: dict[str, Any] = field(default_factory=dict)
    examples: list[dict[str, Any]] = field(default_factory=list)
```

- [ ] **Step 4: Add registry**

Create `backend/src/adapters/registry.py`:

```python
from __future__ import annotations

from adapters.models import AdapterCapability


class AdapterRegistry:
    def __init__(self) -> None:
        self._items: dict[tuple[str, str], AdapterCapability] = {}

    def register(self, capability: AdapterCapability) -> None:
        self._items[(capability.name, capability.version)] = capability

    def get(self, name: str, version: str) -> AdapterCapability | None:
        return self._items.get((name, version))

    def to_document(self) -> dict:
        return {
            "adapters": [
                {
                    "name": item.name,
                    "version": item.version,
                    "parameterSchema": item.parameter_schema,
                    "runner": {
                        "kind": item.runner.kind,
                        "requirements": item.runner.requirements,
                    },
                    "completionSignals": [
                        {
                            "kind": signal.kind,
                            "required": signal.required,
                            "config": signal.config,
                        }
                        for signal in item.completion_signals
                    ],
                    "commandTemplates": item.command_templates,
                    "workingDirectoryTemplate": item.working_directory_template,
                    "outputs": item.outputs,
                    "retryPolicy": item.retry_policy,
                    "restartPolicy": item.restart_policy,
                    "examples": item.examples,
                }
                for item in sorted(self._items.values(), key=lambda value: (value.name, value.version))
            ]
        }
```

- [ ] **Step 5: Add node adapter binding fields**

In `backend/src/flow_definitions/models.py`, add these fields to `NodeDefinition`:

```python
    adapter_name: str | None = None
    adapter_version: str | None = None
    parameters: dict[str, Any] = field(default_factory=dict)
    input_bindings: dict[str, str] = field(default_factory=dict)
    output_declarations: dict[str, Any] = field(default_factory=dict)
```

In `backend/src/flow_definitions/schemas.py`, map the fields in `node_from_document`:

```python
        adapter_name=data.get("adapterName"),
        adapter_version=data.get("adapterVersion"),
        parameters=dict(data.get("parameters", {})),
        input_bindings=dict(data.get("inputBindings", {})),
        output_declarations=dict(data.get("outputDeclarations", {})),
```

In `flow_to_document`, add:

```python
                "adapterName": node.adapter_name,
                "adapterVersion": node.adapter_version,
                "parameters": node.parameters,
                "inputBindings": node.input_bindings,
                "outputDeclarations": node.output_declarations,
```

- [ ] **Step 6: Run adapter tests**

Run:

```powershell
$env:PYTHONPATH="$PWD\backend\src"
uv run pytest backend/tests/unit/test_adapter_registry.py backend/tests/unit/test_flow_definition_document.py -v
```

Expected: all tests pass.

- [ ] **Step 7: Commit**

```powershell
git add backend/src/adapters backend/src/flow_definitions/models.py backend/src/flow_definitions/schemas.py backend/tests/unit/test_adapter_registry.py
git commit -m "Add adapter capability registry"
```

## Task 4: Configurable Completion Signal Evaluation

**Files:**
- Modify: `backend/src/flow_definitions/enums.py`
- Modify: `backend/src/flow_definitions/models.py`
- Modify: `backend/src/flow_definitions/schemas.py`
- Modify: `backend/src/flow_runs/models.py`
- Create: `backend/src/lifecycle/completion_signals.py`
- Test: `backend/tests/unit/test_completion_signals.py`

- [ ] **Step 1: Write completion signal tests**

Create `backend/tests/unit/test_completion_signals.py`:

```python
from flow_definitions.enums import CompletionSignalKind, NodeRunStatus
from flow_definitions.models import CompletionSignalRule
from flow_runs.models import CompletionSignalResult, NodeRun
from lifecycle.completion_signals import evaluate_completion_signals


def test_completed_when_all_configured_required_signals_pass() -> None:
    node_run = NodeRun(
        "place",
        completion_signal_results=[
            CompletionSignalResult(CompletionSignalKind.EXIT_CODE, passed=True),
            CompletionSignalResult(CompletionSignalKind.FINISH_MARKER, passed=True),
        ],
    )
    rules = [
        CompletionSignalRule(CompletionSignalKind.EXIT_CODE, required=True),
        CompletionSignalRule(CompletionSignalKind.FINISH_MARKER, required=True),
    ]
    assert evaluate_completion_signals(node_run, rules) is NodeRunStatus.COMPLETED


def test_incomplete_when_required_signal_fails() -> None:
    node_run = NodeRun(
        "place",
        completion_signal_results=[
            CompletionSignalResult(CompletionSignalKind.EXIT_CODE, passed=True),
            CompletionSignalResult(CompletionSignalKind.OUTPUT_EXISTS, passed=False, message="missing def"),
        ],
    )
    rules = [
        CompletionSignalRule(CompletionSignalKind.EXIT_CODE, required=True),
        CompletionSignalRule(CompletionSignalKind.OUTPUT_EXISTS, required=True),
    ]
    assert evaluate_completion_signals(node_run, rules) is NodeRunStatus.INCOMPLETE


def test_ignores_unconfigured_signals() -> None:
    node_run = NodeRun(
        "place",
        completion_signal_results=[
            CompletionSignalResult(CompletionSignalKind.EXIT_CODE, passed=True),
            CompletionSignalResult(CompletionSignalKind.FINISH_MARKER, passed=False),
        ],
    )
    rules = [CompletionSignalRule(CompletionSignalKind.EXIT_CODE, required=True)]
    assert evaluate_completion_signals(node_run, rules) is NodeRunStatus.COMPLETED


def test_node_document_preserves_configured_completion_signals() -> None:
    from flow_definitions.schemas import flow_from_document, flow_to_document

    flow = flow_from_document(
        {
            "name": "Completion Flow",
            "nodes": [
                {
                    "id": "place",
                    "name": "Place",
                    "lifecycleActions": ["setup", "prepare", "fire", "report", "teardown"],
                    "completionSignals": [
                        {"kind": "EXIT_CODE", "required": True},
                        {"kind": "FINISH_MARKER", "required": True, "config": {"path": "runs/place/.done"}},
                    ],
                }
            ],
        }
    )

    node = flow_to_document(flow)["nodes"][0]
    assert node["completionSignals"] == [
        {"kind": "EXIT_CODE", "required": True, "config": {}},
        {"kind": "FINISH_MARKER", "required": True, "config": {"path": "runs/place/.done"}},
    ]
```

- [ ] **Step 2: Run completion tests and verify failure**

Run:

```powershell
$env:PYTHONPATH="$PWD\backend\src"
uv run pytest backend/tests/unit/test_completion_signals.py -v
```

Expected: FAIL because completion signal models and evaluator do not exist.

- [ ] **Step 3: Add completion signal enums and models**

In `backend/src/flow_definitions/enums.py`, add:

```python
class CompletionSignalKind(StrEnum):
    RUNNER_STATUS = "RUNNER_STATUS"
    EXIT_CODE = "EXIT_CODE"
    FINISH_MARKER = "FINISH_MARKER"
    OUTPUT_EXISTS = "OUTPUT_EXISTS"
    REPORT_CHECK = "REPORT_CHECK"
```

In `backend/src/flow_definitions/models.py`, add:

```python
@dataclass(slots=True)
class CompletionSignalRule:
    kind: CompletionSignalKind
    required: bool = True
    config: dict[str, Any] = field(default_factory=dict)
```

Add `completion_signals: list[CompletionSignalRule] = field(default_factory=list)` to `NodeDefinition`.

In `backend/src/flow_runs/models.py`, add:

```python
@dataclass(slots=True)
class CompletionSignalResult:
    kind: CompletionSignalKind
    passed: bool
    message: str | None = None
    details: dict[str, Any] = field(default_factory=dict)
```

Add `completion_signal_results: list[CompletionSignalResult] = field(default_factory=list)` to `NodeRun`.

- [ ] **Step 4: Update flow document conversion**

In `backend/src/flow_definitions/schemas.py`, add `CompletionSignalKind` to the enum imports.

In `node_from_document`, add:

```python
        completion_signals=[
            CompletionSignalRule(
                kind=_enum(CompletionSignalKind, signal["kind"]),
                required=bool(signal.get("required", True)),
                config=dict(signal.get("config", {})),
            )
            for signal in data.get("completionSignals", [])
        ],
```

Add `CompletionSignalRule` to the model imports.

In `flow_to_document`, add this field to each node object:

```python
                "completionSignals": [
                    {
                        "kind": signal.kind.value,
                        "required": signal.required,
                        "config": signal.config,
                    }
                    for signal in node.completion_signals
                ],
```

- [ ] **Step 5: Implement completion evaluator**

Create `backend/src/lifecycle/completion_signals.py`:

```python
from __future__ import annotations

from flow_definitions.enums import NodeRunStatus
from flow_definitions.models import CompletionSignalRule
from flow_runs.models import CompletionSignalResult, NodeRun


def evaluate_completion_signals(
    node_run: NodeRun,
    rules: list[CompletionSignalRule],
) -> NodeRunStatus:
    results_by_kind = {result.kind: result for result in node_run.completion_signal_results}
    for rule in rules:
        if not rule.required:
            continue
        result: CompletionSignalResult | None = results_by_kind.get(rule.kind)
        if result is None or not result.passed:
            return NodeRunStatus.INCOMPLETE
    return NodeRunStatus.COMPLETED
```

- [ ] **Step 6: Run completion tests**

Run:

```powershell
$env:PYTHONPATH="$PWD\backend\src"
uv run pytest backend/tests/unit/test_completion_signals.py -v
```

Expected: PASS.

- [ ] **Step 7: Commit**

```powershell
git add backend/src/flow_definitions/enums.py backend/src/flow_definitions/models.py backend/src/flow_definitions/schemas.py backend/src/flow_runs/models.py backend/src/lifecycle/completion_signals.py backend/tests/unit/test_completion_signals.py
git commit -m "Add configurable completion signal evaluation"
```

## Task 5: Loop Iteration Context And Generator Contract

**Files:**
- Modify: `backend/src/flow_definitions/models.py`
- Modify: `backend/src/flow_definitions/schemas.py`
- Modify: `backend/src/flow_runs/models.py`
- Modify: `backend/tests/unit/test_flow_definition_document.py`

- [ ] **Step 1: Add loop document test**

Add this test to `backend/tests/unit/test_flow_definition_document.py`:

```python
def test_loop_rule_preserves_iteration_generator_and_checkpoint_policy() -> None:
    flow = flow_from_document(
        {
            "name": "Reentrant ECO",
            "nodes": [
                {"id": "eco", "name": "ECO", "lifecycleActions": ["setup", "prepare", "fire", "report", "teardown"]}
            ],
            "loopRules": [
                {
                    "id": "eco-loop",
                    "sourceNodeId": "eco",
                    "targetNodeId": "eco",
                    "repeatCondition": "timing_wns < 0",
                    "maxIterations": 5,
                    "checkpointPolicy": {"mode": "PER_ITERATION"},
                    "iterationParameterGenerator": {
                        "name": "next_eco_iteration",
                        "inputs": ["reports.timing"],
                        "outputSchema": {"type": "object", "required": ["work_dir", "input_file"]},
                    },
                }
            ],
        }
    )
    document = flow_to_document(flow)
    loop = document["loopRules"][0]
    assert loop["checkpointPolicy"]["mode"] == "PER_ITERATION"
    assert loop["iterationParameterGenerator"]["name"] == "next_eco_iteration"
```

- [ ] **Step 2: Run loop document test and verify failure**

Run:

```powershell
$env:PYTHONPATH="$PWD\backend\src"
uv run pytest backend/tests/unit/test_flow_definition_document.py::test_loop_rule_preserves_iteration_generator_and_checkpoint_policy -v
```

Expected: FAIL because loop generator fields are not preserved.

- [ ] **Step 3: Update loop model**

In `backend/src/flow_definitions/models.py`, add fields to `LoopRule`:

```python
    checkpoint_policy: dict[str, Any] = field(default_factory=dict)
    iteration_parameter_generator: dict[str, Any] = field(default_factory=dict)
```

- [ ] **Step 4: Update loop schema conversion**

In `backend/src/flow_definitions/schemas.py`, update `loop_from_document`:

```python
        checkpoint_policy=dict(data.get("checkpointPolicy", {})),
        iteration_parameter_generator=dict(data.get("iterationParameterGenerator", {})),
```

In `flow_to_document`, add:

```python
                "checkpointPolicy": rule.checkpoint_policy,
                "iterationParameterGenerator": rule.iteration_parameter_generator,
```

- [ ] **Step 5: Add node run iteration context**

In `backend/src/flow_runs/models.py`, add this field to `NodeRun`:

```python
    iteration_context: dict[str, Any] = field(default_factory=dict)
```

- [ ] **Step 6: Run loop tests**

Run:

```powershell
$env:PYTHONPATH="$PWD\backend\src"
uv run pytest backend/tests/unit/test_flow_definition_document.py -v
```

Expected: PASS.

- [ ] **Step 7: Commit**

```powershell
git add backend/src/flow_definitions/models.py backend/src/flow_definitions/schemas.py backend/src/flow_runs/models.py backend/tests/unit/test_flow_definition_document.py
git commit -m "Add loop iteration context contract"
```

## Task 6: Restart Impact Approval

**Files:**
- Modify: `backend/src/flow_runs/service.py`
- Modify: `backend/src/flow_runs/models.py`
- Modify: `backend/src/flow_runs/schemas.py`
- Modify: `backend/tests/integration/test_selected_restart_impact.py`

- [ ] **Step 1: Replace restart impact test**

Replace `backend/tests/integration/test_selected_restart_impact.py` with:

```python
from flow_definitions.enums import NodeRunStatus
from flow_definitions.service import FlowDefinitionService
from flow_runs.service import FlowRunService
from persistence.database import reset_database


def _create_run() -> tuple[FlowRunService, dict]:
    reset_database()
    flow = FlowDefinitionService().create(
        {
            "name": "Restartable",
            "nodes": [
                {"id": "a", "name": "A", "kind": "ACTION", "lifecycleActions": ["setup", "prepare", "fire", "report", "teardown"]},
                {"id": "b", "name": "B", "kind": "ACTION", "lifecycleActions": ["setup", "prepare", "fire", "report", "teardown"]},
                {"id": "c", "name": "C", "kind": "ACTION", "lifecycleActions": ["setup", "prepare", "fire", "report", "teardown"]},
            ],
            "dependencyRules": [
                {"id": "a-b", "parentNodeIds": ["a"], "childNodeId": "b", "condition": "ALL"},
                {"id": "b-c", "parentNodeIds": ["b"], "childNodeId": "c", "condition": "ALL"},
            ],
        }
    )
    service = FlowRunService()
    run = service.start({"flowDefinitionId": flow["id"]})
    stored = service.flow_runs.get(run["id"])
    for node_run in stored.node_runs:
        node_run.status = NodeRunStatus.COMPLETED
    service.flow_runs.save(stored)
    return service, run


def test_selected_restart_requires_approval_when_completed_descendants_are_affected() -> None:
    service, run = _create_run()
    selected = run["nodeRuns"][0]["id"]
    response = service.restart(run["id"], {"mode": "SELECTED_NODES", "nodeRunIds": [selected]})
    assert response["approvalRequired"] is True
    assert [item["nodeDefinitionId"] for item in response["affectedDownstreamNodes"]] == ["b", "c"]
    assert response["affectedDownstreamNodes"][0]["reason"] == "completed descendant depends on restarted node"


def test_selected_restart_applies_after_approval() -> None:
    service, run = _create_run()
    selected = run["nodeRuns"][0]["id"]
    response = service.restart(
        run["id"],
        {"mode": "SELECTED_NODES", "nodeRunIds": [selected], "approval": {"approved": True, "actor": "cad.owner"}},
    )
    assert response["approvalRequired"] is False
    restarted = service.flow_runs.get(run["id"])
    statuses = {node.node_definition_id: node.status for node in restarted.node_runs}
    assert statuses == {"a": NodeRunStatus.READY, "b": NodeRunStatus.PENDING, "c": NodeRunStatus.PENDING}
```

- [ ] **Step 2: Run restart tests and verify failure**

Run:

```powershell
$env:PYTHONPATH="$PWD\backend\src"
uv run pytest backend/tests/integration/test_selected_restart_impact.py -v
```

Expected: FAIL because current implementation marks descendants `BLOCKED` and does not require approval.

- [ ] **Step 3: Update restart selected logic**

In `backend/src/flow_runs/service.py`, replace `_restart_selected` with:

```python
    def _restart_selected(self, flow_run: FlowRun, node_run_ids: set[str], approved: bool = False) -> list[dict]:
        flow = self.flow_definitions.get(flow_run.flow_definition_id)
        if not flow:
            return []
        selected = [run for run in flow_run.node_runs if run.id in node_run_ids]
        if len(selected) != len(node_run_ids):
            raise ApiError(ErrorCode.NOT_FOUND, "One or more selected node runs were not found")

        selected_definition_ids = {run.node_definition_id for run in selected}
        downstream_ids = self._downstream_node_ids(flow.dependency_rules, selected_definition_ids)
        affected = self._restart_impact(flow_run, downstream_ids)
        has_completed_descendants = any(item["status"] == NodeRunStatus.COMPLETED.value for item in affected)
        if has_completed_descendants and not approved:
            return affected

        for node_run in selected:
            node_run.status = NodeRunStatus.READY
            node_run.current_action = None
            node_run.ended_at = None
            node_run.updated_at = utcnow()
        for node_run in flow_run.node_runs:
            if node_run.node_definition_id in downstream_ids:
                node_run.status = NodeRunStatus.PENDING
                node_run.current_action = None
                node_run.ended_at = None
                node_run.updated_at = utcnow()
        flow_run.status = FlowRunStatus.RUNNING
        flow_run.restarted_at = utcnow()
        return affected
```

Add helper:

```python
    def _restart_impact(self, flow_run: FlowRun, downstream_ids: set[str]) -> list[dict]:
        affected = []
        for node_run in flow_run.node_runs:
            if node_run.node_definition_id in downstream_ids:
                affected.append(
                    {
                        "nodeRunId": node_run.id,
                        "nodeDefinitionId": node_run.node_definition_id,
                        "status": node_run.status.value,
                        "invalidatedArtifacts": [],
                        "reason": "completed descendant depends on restarted node"
                        if node_run.status is NodeRunStatus.COMPLETED
                        else "descendant depends on restarted node",
                    }
                )
        return affected
```

In `restart`, update the selected-node call:

```python
            approval = request.get("approval", {})
            affected = self._restart_selected(flow_run, node_run_ids, approved=bool(approval.get("approved")))
```

Before saving the response, add:

```python
        approval_required = mode == "SELECTED_NODES" and any(
            item["status"] == NodeRunStatus.COMPLETED.value for item in affected
        ) and not bool(request.get("approval", {}).get("approved"))
```

Then add to response:

```python
        response["approvalRequired"] = approval_required
```

- [ ] **Step 4: Run restart tests**

Run:

```powershell
$env:PYTHONPATH="$PWD\backend\src"
uv run pytest backend/tests/integration/test_selected_restart_impact.py -v
```

Expected: PASS.

- [ ] **Step 5: Commit**

```powershell
git add backend/src/flow_runs/service.py backend/tests/integration/test_selected_restart_impact.py
git commit -m "Require approval for downstream restart impact"
```

## Task 7: Graph Payload And Frontend Phase Display

**Files:**
- Modify: `backend/src/flow_runs/graph_status.py`
- Modify: `backend/tests/contract/test_graph_status_contract.py`
- Modify: `frontend/src/graph/types.ts`
- Modify: `frontend/src/graph/FlowGraph.tsx`
- Modify: `frontend/tests/unit/FlowGraph.test.tsx`

- [ ] **Step 1: Update graph contract test**

Add this assertion to `backend/tests/contract/test_graph_status_contract.py` after assembling a graph:

```python
node = graph["nodes"][0]
assert "lifecyclePhase" in node
assert "configuredCompletionSignals" in node
assert "parameters" in node
assert "workDir" in node
edge = graph["edges"][0]
assert "mergeRule" in edge
```

- [ ] **Step 2: Run graph contract test and verify failure**

Run:

```powershell
$env:PYTHONPATH="$PWD\backend\src"
uv run pytest backend/tests/contract/test_graph_status_contract.py -v
```

Expected: FAIL because the graph payload lacks these fields.

- [ ] **Step 3: Update graph status assembler**

In `backend/src/flow_runs/graph_status.py`, add node fields:

```python
                    "lifecyclePhase": node_run.current_action.value if node_run and node_run.current_action else None,
                    "configuredCompletionSignals": [
                        signal.kind.value for signal in getattr(node, "completion_signals", [])
                    ],
                    "parameters": getattr(node, "parameters", {}),
                    "workDir": getattr(node, "parameters", {}).get("work_dir"),
```

Add edge field inside the dependency edge object:

```python
                        "mergeRule": {
                            "parentNodeIds": rule.parent_node_ids,
                            "condition": rule.condition.value,
                            "requiredParentCount": rule.required_parent_count,
                            "eligibleParentStatuses": [
                                status.value for status in rule.eligible_parent_statuses
                            ],
                        },
```

- [ ] **Step 4: Update frontend types**

In `frontend/src/graph/types.ts`, add:

```typescript
export type LifecyclePhase = "setup" | "prepare" | "fire" | "report" | "teardown" | null;
```

Extend `FlowGraphNode`:

```typescript
  lifecyclePhase: LifecyclePhase;
  configuredCompletionSignals: string[];
  parameters: Record<string, unknown>;
  workDir: string | null;
```

Extend `FlowGraphEdge`:

```typescript
  mergeRule?: {
    parentNodeIds: string[];
    condition: "ANY" | "ALL" | "AT_LEAST_N";
    requiredParentCount: number | null;
    eligibleParentStatuses: NodeStatus[];
  };
```

- [ ] **Step 5: Update FlowGraph rendering**

In `frontend/src/graph/FlowGraph.tsx`, inside each node article after the header, render:

```tsx
            {node.lifecyclePhase ? (
              <p className="flow-node__phase" title={`Lifecycle phase: ${node.lifecyclePhase}`}>
                {node.lifecyclePhase}
              </p>
            ) : null}
            {node.workDir ? <p title={`Working directory: ${node.workDir}`}>{node.workDir}</p> : null}
```

- [ ] **Step 6: Run graph/frontend tests**

Run:

```powershell
$env:PYTHONPATH="$PWD\backend\src"
uv run pytest backend/tests/contract/test_graph_status_contract.py -v
npm --prefix frontend test -- FlowGraph.test.tsx
npm --prefix frontend run typecheck
```

Expected: all commands pass after updating test fixtures to include the new required fields.

- [ ] **Step 7: Commit**

```powershell
git add backend/src/flow_runs/graph_status.py backend/tests/contract/test_graph_status_contract.py frontend/src/graph/types.ts frontend/src/graph/FlowGraph.tsx frontend/tests/unit/FlowGraph.test.tsx
git commit -m "Expose lifecycle and merge details in graph payload"
```

## Task 8: Product Contract Documentation And Full Verification

**Files:**
- Modify: `specs/001-flow-manager-tool/contracts/flow-definition-contract.md`
- Modify: `specs/001-flow-manager-tool/contracts/api-contract.md`
- Modify: `README.md`

- [ ] **Step 1: Update flow definition contract**

Add this section to `specs/001-flow-manager-tool/contracts/flow-definition-contract.md`:

```markdown
## Product-Aligned Flow YAML Fields

Flow YAML is the canonical source of truth. FlowManager imports the YAML,
validates it against the same JSON-compatible contract, and stores validated
snapshots plus run state.

### Merge Dependency Rule

```yaml
dependencyRules:
  - id: merge-place-route
    parentNodeIds: [place, cts, route]
    childNodeId: signoff
    condition: AT_LEAST_N
    requiredParentCount: 2
    eligibleParentStatuses: [COMPLETED]
```

### Node Adapter Binding

```yaml
nodes:
  - id: place
    name: Place
    adapterName: innovus.place
    adapterVersion: "1.0"
    parameters:
      work_dir: runs/place
      input_file: inputs/floorplan.def
    inputBindings:
      floorplan: floorplan.outputs.def
    outputDeclarations:
      def: runs/place/output.def
    completionSignals:
      - kind: EXIT_CODE
        required: true
      - kind: FINISH_MARKER
        required: true
        config:
          path: runs/place/.finished
```

### Reentrant Loop Rule

```yaml
loopRules:
  - id: timing-eco-loop
    sourceNodeId: sta
    targetNodeId: eco
    repeatCondition: timing_wns < 0
    maxIterations: 5
    checkpointPolicy:
      mode: PER_ITERATION
    iterationParameterGenerator:
      name: next_eco_iteration
      inputs: [sta.outputs.timing_report]
      outputSchema:
        type: object
        required: [work_dir, input_file]
```
```

- [ ] **Step 2: Update API contract**

Add this section to `specs/001-flow-manager-tool/contracts/api-contract.md`:

```markdown
## Actor-Neutral Operations

Human engineers and LLM agent orchestrators call the same operation APIs. The
request carries actor metadata; execution state and action logs use the same
schema regardless of actor type.

```json
{
  "actor": {
    "type": "AGENT",
    "id": "pd-orchestrator"
  },
  "action": "SELECTED_NODE_RESTART",
  "approval": {
    "approved": true,
    "actor": "cad.owner"
  }
}
```

## Selected Restart Impact Response

```json
{
  "approvalRequired": true,
  "affectedDownstreamNodes": [
    {
      "nodeRunId": "node-run-1",
      "nodeDefinitionId": "route",
      "status": "COMPLETED",
      "invalidatedArtifacts": ["runs/route/output.def"],
      "reason": "completed descendant depends on restarted node"
    }
  ]
}
```
```

- [ ] **Step 3: Update README status list**

In `README.md`, add:

```markdown
## Product Status Model

Node runs expose two fields: lifecycle phase and status. Status values are
`PENDING`, `READY`, `RUNNING`, `COMPLETED`, `FAILED`, `INCOMPLETE`, and
`SUSPENDED`. The product status model does not expose node-level `BLOCKED` or
`SKIPPED`.
```

- [ ] **Step 4: Run full verification**

Run:

```powershell
$env:PYTHONPATH="$PWD\backend\src"
uv run pytest backend/tests
npm --prefix frontend test
npm --prefix frontend run typecheck
```

Expected: all commands pass.

- [ ] **Step 5: Commit**

```powershell
git add specs/001-flow-manager-tool/contracts/flow-definition-contract.md specs/001-flow-manager-tool/contracts/api-contract.md README.md
git commit -m "Document product-aligned flow contracts"
```

## Self-Review Notes

Spec coverage:

- Product status set is covered by Task 1.
- Merge dependency rules with `all`, `any`, and `at_least_n` are covered by Task 2.
- Typed adapter packages and capability registry are covered by Task 3.
- Configurable completion signals are covered by Task 4.
- Loop iteration context and generator contract are covered by Task 5.
- Selected-node restart impact approval is covered by Task 6.
- Graph-first GUI status and lifecycle phase display are covered by Task 7.
- Human/agent actor-neutral APIs and contract docs are covered by Task 8.

The plan intentionally does not implement real LSF execution, secret-manager integration, full graphical authoring, or full LLM conversation capture because those are outside the approved MVP scope.
