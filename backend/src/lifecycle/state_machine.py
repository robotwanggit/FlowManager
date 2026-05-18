from __future__ import annotations

from api.errors import ApiError, ErrorCode
from flow_definitions.enums import LIFECYCLE_ORDER, FlowRunStatus, LifecycleAction, NodeRunStatus
from flow_definitions.models import CompletionSignalRule
from flow_runs.models import FlowRun, NodeRun
from lifecycle.completion_signals import evaluate_completion_signals
from persistence.models import utcnow


def start_run(flow_run: FlowRun) -> FlowRun:
    if flow_run.status not in {FlowRunStatus.PENDING, FlowRunStatus.SUSPENDED}:
        raise ApiError(ErrorCode.INVALID_STATE, "Flow run cannot be started", {"status": flow_run.status})
    flow_run.status = FlowRunStatus.RUNNING
    flow_run.started_at = flow_run.started_at or utcnow()
    return flow_run


def start_node(node_run: NodeRun) -> NodeRun:
    if node_run.status not in {NodeRunStatus.READY, NodeRunStatus.SUSPENDED}:
        raise ApiError(ErrorCode.INVALID_STATE, "Node run is not ready", {"status": node_run.status})
    node_run.status = NodeRunStatus.RUNNING
    node_run.current_action = LIFECYCLE_ORDER[0]
    node_run.started_at = node_run.started_at or utcnow()
    node_run.updated_at = utcnow()
    return node_run


def advance_node(
    node_run: NodeRun,
    completion_signal_rules: list[CompletionSignalRule] | None = None,
) -> NodeRun:
    if node_run.status is not NodeRunStatus.RUNNING:
        raise ApiError(ErrorCode.INVALID_STATE, "Node run is not running", {"status": node_run.status})
    if node_run.current_action is None:
        node_run.current_action = LIFECYCLE_ORDER[0]
    else:
        index = LIFECYCLE_ORDER.index(LifecycleAction(node_run.current_action))
        if index == len(LIFECYCLE_ORDER) - 1:
            node_run.status = evaluate_completion_signals(
                node_run,
                completion_signal_rules or [],
            )
            node_run.ended_at = utcnow()
        else:
            node_run.current_action = LIFECYCLE_ORDER[index + 1]
    node_run.updated_at = utcnow()
    return node_run


def suspend_node(node_run: NodeRun) -> NodeRun:
    if node_run.status is NodeRunStatus.RUNNING:
        node_run.status = NodeRunStatus.SUSPENDED
        node_run.updated_at = utcnow()
    return node_run


def restart_node(node_run: NodeRun) -> NodeRun:
    if node_run.status not in {
        NodeRunStatus.COMPLETED,
        NodeRunStatus.FAILED,
        NodeRunStatus.SUSPENDED,
    }:
        raise ApiError(ErrorCode.INVALID_STATE, "Node run cannot be restarted", {"status": node_run.status})
    node_run.status = NodeRunStatus.READY
    node_run.current_action = None
    node_run.ended_at = None
    node_run.completion_signal_results.clear()
    node_run.updated_at = utcnow()
    return node_run
