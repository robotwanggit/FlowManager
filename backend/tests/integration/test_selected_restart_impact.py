from flow_definitions.service import FlowDefinitionService
from flow_runs.service import FlowRunService
from persistence.database import reset_database


def test_selected_restart_reports_downstream_nodes() -> None:
    reset_database()
    flow = FlowDefinitionService().create(
        {
            "name": "Restartable",
            "nodes": [
                {"id": "a", "name": "A", "kind": "ACTION", "lifecycleActions": ["setup", "prepare", "fire", "report", "teardown"]},
                {"id": "b", "name": "B", "kind": "ACTION", "lifecycleActions": ["setup", "prepare", "fire", "report", "teardown"]},
            ],
            "dependencyRules": [{"id": "a-b", "parentNodeIds": ["a"], "childNodeId": "b", "condition": "ALL"}],
        }
    )
    service = FlowRunService()
    run = service.start({"flowDefinitionId": flow["id"]})
    selected = run["nodeRuns"][0]["id"]
    restarted = service.restart(run["id"], {"mode": "SELECTED_NODES", "nodeRunIds": [selected]})
    assert restarted["affectedDownstreamNodes"][0]["nodeDefinitionId"] == "b"
