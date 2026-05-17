from flow_definitions.schemas import flow_from_document
from graph_validation.validator import FlowDefinitionValidator


def base_node(node_id: str) -> dict:
    return {
        "id": node_id,
        "name": node_id,
        "kind": "ACTION",
        "lifecycleActions": ["setup", "prepare", "fire", "report", "teardown"],
    }


def test_accidental_cycle_is_rejected() -> None:
    flow = flow_from_document(
        {
            "name": "Cycle",
            "nodes": [base_node("a"), base_node("b")],
            "dependencyRules": [
                {"id": "a-b", "parentNodeIds": ["a"], "childNodeId": "b", "condition": "ALL"},
                {"id": "b-a", "parentNodeIds": ["b"], "childNodeId": "a", "condition": "ALL"},
            ],
        }
    )
    result = FlowDefinitionValidator().validate(flow)
    assert result.validation_status == "INVALID"
    assert any(finding.code == "ACCIDENTAL_CYCLE" for finding in result.findings)


def test_explicit_loop_allows_cycle_edge() -> None:
    flow = flow_from_document(
        {
            "name": "Loop",
            "nodes": [base_node("a"), base_node("b")],
            "dependencyRules": [
                {"id": "a-b", "parentNodeIds": ["a"], "childNodeId": "b", "condition": "ALL"},
                {"id": "b-a", "parentNodeIds": ["b"], "childNodeId": "a", "condition": "ALL"},
            ],
            "loopRules": [
                {
                    "id": "loop",
                    "sourceNodeId": "b",
                    "targetNodeId": "a",
                    "repeatCondition": "repeat",
                    "maxIterations": 2,
                }
            ],
        }
    )
    result = FlowDefinitionValidator().validate(flow)
    assert result.validation_status == "VALID"
