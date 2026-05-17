from flow_definitions.enums import CompletionSignalKind, LifecycleAction, NodeRunStatus
from flow_definitions.service import FlowDefinitionService
from flow_runs.models import CompletionSignalResult
from flow_runs.service import FlowRunService
from persistence.database import reset_database


def test_selected_restart_requires_approval_when_completed_descendants_are_affected() -> None:
    reset_database()
    service = FlowRunService()
    run = service.start({"flowDefinitionId": _create_restartable_flow()["id"]})
    selected, descendant = _complete_selected_and_descendant(service, run["id"])

    response = service.restart(
        run["id"],
        {"mode": "SELECTED_NODES", "nodeRunIds": [selected.id]},
    )

    assert response["approvalRequired"] is True
    assert response["affectedDownstreamNodes"] == [
        {
            "nodeRunId": descendant.id,
            "nodeDefinitionId": "b",
            "status": "COMPLETED",
            "invalidatedArtifacts": [],
            "reason": "completed descendant depends on restarted node",
        }
    ]
    current = service.get(run["id"])
    node_statuses = {
        node["nodeDefinitionId"]: node["status"]
        for node in current["nodeRuns"]
    }
    assert node_statuses == {"a": "COMPLETED", "b": "COMPLETED"}


def test_approved_selected_restart_applies_selected_ready_and_descendants_pending() -> None:
    reset_database()
    service = FlowRunService()
    run = service.start(
        {
            "flowDefinitionId": _create_restartable_flow(
                eligible_parent_statuses=["READY"]
            )["id"]
        }
    )
    selected, descendant = _complete_selected_and_descendant(service, run["id"])

    response = service.restart(
        run["id"],
        {
            "mode": "SELECTED_NODES",
            "nodeRunIds": [selected.id],
            "approval": {"approved": True},
        },
    )

    assert response["approvalRequired"] is False
    assert response["affectedDownstreamNodes"] == [
        {
            "nodeRunId": descendant.id,
            "nodeDefinitionId": "b",
            "status": "PENDING",
            "invalidatedArtifacts": [],
            "reason": "completed descendant depends on restarted node",
        }
    ]
    response_node_runs = {
        node["nodeDefinitionId"]: node
        for node in response["nodeRuns"]
    }
    assert response_node_runs["a"]["status"] == "READY"
    assert response_node_runs["b"]["status"] == "PENDING"
    current = service.get(run["id"])
    node_runs = {
        node["nodeDefinitionId"]: node
        for node in current["nodeRuns"]
    }
    assert node_runs["a"]["status"] == "READY"
    assert node_runs["a"]["currentAction"] is None
    assert node_runs["a"]["endedAt"] is None
    assert node_runs["a"]["completionSignalResults"] == []
    assert node_runs["b"]["status"] == "PENDING"
    assert node_runs["b"]["currentAction"] is None
    assert node_runs["b"]["endedAt"] is None
    assert node_runs["b"]["completionSignalResults"] == []


def _create_restartable_flow(eligible_parent_statuses: list[str] | None = None) -> dict:
    dependency_rule = {
        "id": "a-b",
        "parentNodeIds": ["a"],
        "childNodeId": "b",
        "condition": "ALL",
    }
    if eligible_parent_statuses is not None:
        dependency_rule["eligibleParentStatuses"] = eligible_parent_statuses
    return FlowDefinitionService().create(
        {
            "name": "Restartable",
            "nodes": [
                {
                    "id": "a",
                    "name": "A",
                    "kind": "ACTION",
                    "lifecycleActions": ["setup", "prepare", "fire", "report", "teardown"],
                },
                {
                    "id": "b",
                    "name": "B",
                    "kind": "ACTION",
                    "lifecycleActions": ["setup", "prepare", "fire", "report", "teardown"],
                },
            ],
            "dependencyRules": [dependency_rule],
        }
    )


def _complete_selected_and_descendant(service: FlowRunService, flow_run_id: str):
    flow_run = service._require_run(flow_run_id)
    selected = flow_run.node_run_by_definition_id("a")
    descendant = flow_run.node_run_by_definition_id("b")
    assert selected is not None
    assert descendant is not None
    for node_run in (selected, descendant):
        node_run.status = NodeRunStatus.COMPLETED
        node_run.current_action = LifecycleAction.TEARDOWN
        node_run.ended_at = node_run.updated_at
        node_run.completion_signal_results.append(
            CompletionSignalResult(kind=CompletionSignalKind.EXIT_CODE, passed=True)
        )
    service.flow_runs.save(flow_run)
    return selected, descendant
