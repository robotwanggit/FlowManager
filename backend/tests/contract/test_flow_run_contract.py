from flow_definitions.service import FlowDefinitionService
from flow_runs.service import FlowRunService
from persistence.database import reset_database


def test_flow_run_start_suspend_restart_contract() -> None:
    reset_database()
    flow = FlowDefinitionService().create(
        {
            "name": "Runnable",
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
    started = service.start({"flowDefinitionId": flow["id"], "definitionVersion": "1"})
    assert started["status"] == "RUNNING"
    suspended = service.suspend(started["id"])
    assert suspended["status"] == "SUSPENDED"
    restarted = service.restart(started["id"], {"mode": "WHOLE_FLOW", "reason": "resume"})
    assert restarted["status"] == "RUNNING"
