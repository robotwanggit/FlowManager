from datetime import UTC, datetime

from flow_definitions.enums import (
    CompletionSignalKind,
    FlowRunStatus,
    LifecycleAction,
    NodeRunStatus,
)
from flow_definitions.models import DependencyRule, FlowDefinition, NodeDefinition
from flow_runs.models import CompletionSignalResult, FlowRun, NodeRun
from flow_runs.schemas import node_run_to_document
from flow_runs.service import FlowRunService
from lifecycle.state_machine import restart_node


def test_node_run_document_preserves_completion_signal_results() -> None:
    node_run = NodeRun(
        node_definition_id="route",
        completion_signal_results=[
            CompletionSignalResult(
                kind=CompletionSignalKind.REPORT_CHECK,
                passed=False,
                message="report contains violations",
                details={"violations": 3},
            )
        ],
    )

    document = node_run_to_document(node_run)

    assert document["completionSignalResults"] == [
        {
            "kind": "REPORT_CHECK",
            "passed": False,
            "message": "report contains violations",
            "details": {"violations": 3},
        }
    ]


def test_node_run_document_preserves_iteration_context() -> None:
    node_run = NodeRun(
        node_definition_id="route",
        iteration=2,
        iteration_context={
            "loopRuleId": "retry-route",
            "parameters": {"effort": "high"},
            "checkpointId": "checkpoint-2",
        },
    )

    document = node_run_to_document(node_run)

    assert document["iteration"] == 2
    assert document["iterationContext"] == {
        "loopRuleId": "retry-route",
        "parameters": {"effort": "high"},
        "checkpointId": "checkpoint-2",
    }


def test_restart_node_clears_completion_signal_results() -> None:
    node_run = NodeRun(
        node_definition_id="route",
        status=NodeRunStatus.COMPLETED,
        current_action=LifecycleAction.REPORT,
        ended_at=datetime(2026, 1, 1, tzinfo=UTC),
        completion_signal_results=[
            CompletionSignalResult(kind=CompletionSignalKind.REPORT_CHECK, passed=True)
        ],
    )

    restart_node(node_run)

    assert node_run.status is NodeRunStatus.READY
    assert node_run.current_action is None
    assert node_run.ended_at is None
    assert node_run.completion_signal_results == []


def test_selected_restart_clears_selected_and_downstream_completion_signal_results() -> None:
    flow = FlowDefinition(
        name="Restart flow",
        nodes=[NodeDefinition(id="a", name="A"), NodeDefinition(id="b", name="B")],
        dependency_rules=[
            DependencyRule(id="a-to-b", parent_node_ids=["a"], child_node_id="b")
        ],
    )
    selected = NodeRun(
        node_definition_id="a",
        id="node-run-a",
        status=NodeRunStatus.COMPLETED,
        current_action=LifecycleAction.REPORT,
        ended_at=datetime(2026, 1, 1, tzinfo=UTC),
        completion_signal_results=[
            CompletionSignalResult(kind=CompletionSignalKind.REPORT_CHECK, passed=True)
        ],
    )
    downstream = NodeRun(
        node_definition_id="b",
        id="node-run-b",
        status=NodeRunStatus.COMPLETED,
        current_action=LifecycleAction.REPORT,
        ended_at=datetime(2026, 1, 1, tzinfo=UTC),
        completion_signal_results=[
            CompletionSignalResult(kind=CompletionSignalKind.REPORT_CHECK, passed=False)
        ],
    )
    flow_run = FlowRun(
        flow_definition_id=flow.id,
        definition_version=flow.version,
        status=FlowRunStatus.SUSPENDED,
        node_runs=[selected, downstream],
    )

    service = FlowRunService(
        flow_definition_repository=_StaticRepository(flow),
        flow_run_repository=_StaticRepository(flow_run),
    )
    service.restart(
        flow_run.id,
        {
            "mode": "SELECTED_NODES",
            "nodeRunIds": ["node-run-a"],
            "approval": {"approved": True},
        },
    )

    assert selected.current_action is None
    assert selected.ended_at is None
    assert selected.completion_signal_results == []
    assert downstream.current_action is None
    assert downstream.ended_at is None
    assert downstream.completion_signal_results == []


class _StaticRepository:
    def __init__(self, item: object) -> None:
        self.item = item

    def get(self, item_id: str) -> object:
        return self.item

    def save(self, item: object) -> object:
        self.item = item
        return item
