from flow_definitions.enums import CompletionSignalKind, LifecycleAction, NodeRunStatus
from flow_definitions.models import CompletionSignalRule
from flow_runs.models import CompletionSignalResult, NodeRun
from lifecycle.state_machine import advance_node, start_node


def test_lifecycle_advances_in_fixed_order() -> None:
    node_run = NodeRun("node-a", status=NodeRunStatus.READY)
    start_node(node_run)
    assert node_run.current_action is LifecycleAction.SETUP
    advance_node(node_run)
    assert node_run.current_action is LifecycleAction.PREPARE
    advance_node(node_run)
    advance_node(node_run)
    advance_node(node_run)
    advance_node(node_run)
    assert node_run.status is NodeRunStatus.COMPLETED


def test_lifecycle_marks_incomplete_when_required_completion_signal_is_missing() -> None:
    node_run = NodeRun("node-a", status=NodeRunStatus.READY)
    start_node(node_run)

    advance_node(node_run)
    advance_node(node_run)
    advance_node(node_run)
    advance_node(node_run)
    advance_node(
        node_run,
        [CompletionSignalRule(kind=CompletionSignalKind.FINISH_MARKER)],
    )

    assert node_run.status is NodeRunStatus.INCOMPLETE


def test_lifecycle_marks_completed_when_required_completion_signal_passes() -> None:
    node_run = NodeRun(
        "node-a",
        status=NodeRunStatus.READY,
        completion_signal_results=[
            CompletionSignalResult(kind=CompletionSignalKind.FINISH_MARKER, passed=True)
        ],
    )
    start_node(node_run)

    advance_node(node_run)
    advance_node(node_run)
    advance_node(node_run)
    advance_node(node_run)
    advance_node(
        node_run,
        [CompletionSignalRule(kind=CompletionSignalKind.FINISH_MARKER)],
    )

    assert node_run.status is NodeRunStatus.COMPLETED
