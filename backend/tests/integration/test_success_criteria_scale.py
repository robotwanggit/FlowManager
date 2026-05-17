from flow_definitions.service import FlowDefinitionService
from flow_runs.service import FlowRunService
from persistence.database import reset_database


def test_50_node_definition_and_100_node_run_status_restoration() -> None:
    reset_database()
    nodes = [
        {
            "id": f"n{i}",
            "name": f"Node {i}",
            "kind": "ACTION",
            "lifecycleActions": ["setup", "prepare", "fire", "report", "teardown"],
        }
        for i in range(100)
    ]
    rules = [
        {"id": f"dep{i}", "parentNodeIds": [f"n{i - 1}"], "childNodeId": f"n{i}", "condition": "ALL"}
        for i in range(1, 100)
    ]
    flow = FlowDefinitionService().create({"name": "Scale", "nodes": nodes, "dependencyRules": rules})
    assert len(flow["nodes"]) >= 50
    service = FlowRunService()
    run = service.start({"flowDefinitionId": flow["id"]})
    suspended = service.suspend(run["id"])
    restored = service.restart(run["id"], {"mode": "WHOLE_FLOW"})
    assert len(restored["nodeRuns"]) == 100
    assert suspended["statusSummary"]["READY"] >= 1
