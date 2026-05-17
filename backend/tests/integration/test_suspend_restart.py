from flow_definitions.enums import CompletionSignalKind, NodeRunStatus
from flow_definitions.service import FlowDefinitionService
from flow_runs.models import CompletionSignalResult
from flow_runs.service import FlowRunService
from persistence.database import reset_database


def test_suspend_restart_restores_node_states() -> None:
    reset_database()
    flow = FlowDefinitionService().create(
        {
            "name": "Suspendable",
            "nodes": [
                {
                    "id": "entry",
                    "name": "Entry",
                    "kind": "ACTION",
                    "lifecycleActions": ["setup", "prepare", "fire", "report", "teardown"],
                },
                {
                    "id": "ready",
                    "name": "Ready",
                    "kind": "ACTION",
                    "lifecycleActions": ["setup", "prepare", "fire", "report", "teardown"],
                }
            ],
        }
    )
    service = FlowRunService()
    started = service.start({"flowDefinitionId": flow["id"]})
    service.suspend(started["id"])
    flow_run = service.flow_runs.get(started["id"])
    assert flow_run is not None
    flow_run.node_runs[0].status = NodeRunStatus.SUSPENDED
    flow_run.node_runs[0].completion_signal_results.append(
        CompletionSignalResult(kind=CompletionSignalKind.REPORT_CHECK, passed=True)
    )
    flow_run.node_runs[1].completion_signal_results.append(
        CompletionSignalResult(kind=CompletionSignalKind.REPORT_CHECK, passed=True)
    )
    restarted = service.restart(started["id"], {"mode": "WHOLE_FLOW"})
    assert restarted["nodeRuns"][0]["status"] == "READY"
    assert restarted["nodeRuns"][0]["completionSignalResults"] == []
    assert restarted["nodeRuns"][1]["status"] == "READY"
    assert restarted["nodeRuns"][1]["completionSignalResults"] == []
