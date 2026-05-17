from flow_definitions.enums import CompletionSignalKind, NodeRunStatus
from flow_definitions.models import CompletionSignalRule
from flow_runs.models import CompletionSignalResult, NodeRun
from lifecycle.completion_signals import evaluate_completion_signals


def test_completed_when_configured_required_signals_pass() -> None:
    node_run = NodeRun(
        node_definition_id="place",
        completion_signal_results=[
            CompletionSignalResult(kind=CompletionSignalKind.RUNNER_STATUS, passed=True),
            CompletionSignalResult(kind=CompletionSignalKind.EXIT_CODE, passed=True),
        ],
    )

    status = evaluate_completion_signals(
        node_run,
        [
            CompletionSignalRule(kind=CompletionSignalKind.RUNNER_STATUS),
            CompletionSignalRule(kind=CompletionSignalKind.EXIT_CODE),
        ],
    )

    assert status is NodeRunStatus.COMPLETED


def test_incomplete_when_required_configured_signal_fails() -> None:
    node_run = NodeRun(
        node_definition_id="route",
        completion_signal_results=[
            CompletionSignalResult(
                kind=CompletionSignalKind.REPORT_CHECK,
                passed=False,
                message="report contains violations",
            )
        ],
    )

    status = evaluate_completion_signals(
        node_run,
        [CompletionSignalRule(kind=CompletionSignalKind.REPORT_CHECK)],
    )

    assert status is NodeRunStatus.INCOMPLETE


def test_ignores_unconfigured_signals() -> None:
    node_run = NodeRun(
        node_definition_id="sta",
        completion_signal_results=[
            CompletionSignalResult(kind=CompletionSignalKind.RUNNER_STATUS, passed=True),
            CompletionSignalResult(kind=CompletionSignalKind.OUTPUT_EXISTS, passed=False),
        ],
    )

    status = evaluate_completion_signals(
        node_run,
        [CompletionSignalRule(kind=CompletionSignalKind.RUNNER_STATUS)],
    )

    assert status is NodeRunStatus.COMPLETED


def test_incomplete_when_required_signal_is_missing() -> None:
    node_run = NodeRun(node_definition_id="route")

    status = evaluate_completion_signals(
        node_run,
        [CompletionSignalRule(kind=CompletionSignalKind.REPORT_CHECK)],
    )

    assert status is NodeRunStatus.INCOMPLETE


def test_ignores_failed_optional_signal() -> None:
    node_run = NodeRun(
        node_definition_id="route",
        completion_signal_results=[
            CompletionSignalResult(
                kind=CompletionSignalKind.REPORT_CHECK,
                passed=False,
                message="optional report check failed",
            )
        ],
    )

    status = evaluate_completion_signals(
        node_run,
        [CompletionSignalRule(kind=CompletionSignalKind.REPORT_CHECK, required=False)],
    )

    assert status is NodeRunStatus.COMPLETED
