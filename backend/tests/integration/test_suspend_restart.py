from flow_definitions.service import FlowDefinitionService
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
                }
            ],
        }
    )
    service = FlowRunService()
    started = service.start({"flowDefinitionId": flow["id"]})
    service.suspend(started["id"])
    restarted = service.restart(started["id"], {"mode": "WHOLE_FLOW"})
    assert restarted["nodeRuns"][0]["status"] == "READY"
