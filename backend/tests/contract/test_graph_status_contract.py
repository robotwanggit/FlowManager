from flow_definitions.enums import LifecycleAction
from flow_definitions.service import FlowDefinitionService
from flow_runs.graph_status import GraphStatusAssembler
from flow_runs.repository import FlowRunRepository
from flow_runs.service import FlowRunService
from persistence.database import reset_database


def test_graph_status_payload_contains_nodes_edges_and_subflows() -> None:
    reset_database()
    defs = FlowDefinitionService()
    defs.create({"id": "child-flow", "name": "Child", "nodes": []})
    flow = defs.create(
        {
            "name": "Graph",
            "nodes": [
                {
                    "id": "a",
                    "name": "A",
                    "kind": "ACTION",
                    "lifecycleActions": ["setup", "prepare", "fire", "report", "teardown"],
                    "parameters": {"work_dir": "/tmp/flow/a", "corner": "ss"},
                    "completionSignals": [
                        {"kind": "EXIT_CODE"},
                        {"kind": "REPORT_CHECK", "required": False},
                    ],
                },
                {"id": "sub", "name": "Sub", "kind": "SUBFLOW", "subflowDefinitionId": "child-flow", "lifecycleActions": ["setup", "prepare", "fire", "report", "teardown"]},
            ],
            "dependencyRules": [
                {
                    "id": "a-sub",
                    "parentNodeIds": ["a"],
                    "childNodeId": "sub",
                    "condition": "AT_LEAST_N",
                    "requiredParentCount": 1,
                    "eligibleParentStatuses": ["COMPLETED", "FAILED"],
                }
            ],
            "subflowInstances": [{"id": "sub-i", "nodeDefinitionId": "sub", "childFlowDefinitionId": "child-flow"}],
        }
    )
    run = FlowRunService().start({"flowDefinitionId": flow["id"]})
    run_repository = FlowRunRepository()
    flow_run = run_repository.get(run["id"])
    assert flow_run is not None
    flow_run.node_runs[0].current_action = LifecycleAction.FIRE
    run_repository.save(flow_run)

    graph = GraphStatusAssembler().assemble(run["id"])
    assert graph["nodes"]
    assert graph["nodes"][0]["lifecyclePhase"] == "fire"
    assert graph["nodes"][0]["configuredCompletionSignals"] == ["EXIT_CODE", "REPORT_CHECK"]
    assert graph["nodes"][0]["parameters"] == {"work_dir": "/tmp/flow/a", "corner": "ss"}
    assert graph["nodes"][0]["workDir"] == "/tmp/flow/a"
    assert graph["nodes"][1]["lifecyclePhase"] is None
    assert graph["nodes"][1]["workDir"] is None
    assert graph["edges"][0]["condition"] == "AT_LEAST_N"
    assert graph["edges"][0]["requiredParentCount"] == 1
    assert graph["edges"][0]["eligibleParentStatuses"] == ["COMPLETED", "FAILED"]
    assert graph["edges"][0]["mergeRule"] == {
        "parentNodeIds": ["a"],
        "condition": "AT_LEAST_N",
        "requiredParentCount": 1,
        "eligibleParentStatuses": ["COMPLETED", "FAILED"],
    }
    assert graph["subflows"][0]["nodeId"] == "sub"
