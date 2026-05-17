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


def test_at_least_n_dependency_requires_threshold() -> None:
    flow = flow_from_document(
        {
            "name": "Missing threshold",
            "nodes": [base_node("a"), base_node("b")],
            "dependencyRules": [
                {
                    "id": "merge",
                    "parentNodeIds": ["a"],
                    "childNodeId": "b",
                    "condition": "AT_LEAST_N",
                }
            ],
        }
    )
    result = FlowDefinitionValidator().validate(flow)
    assert result.validation_status == "INVALID"
    assert any(finding.code == "INVALID_REQUIRED_PARENT_COUNT" for finding in result.findings)


def test_at_least_n_dependency_rejects_out_of_range_threshold() -> None:
    flow = flow_from_document(
        {
            "name": "Bad threshold",
            "nodes": [base_node("a"), base_node("b"), base_node("c")],
            "dependencyRules": [
                {
                    "id": "zero",
                    "parentNodeIds": ["a"],
                    "childNodeId": "b",
                    "condition": "AT_LEAST_N",
                    "requiredParentCount": 0,
                },
                {
                    "id": "too-many",
                    "parentNodeIds": ["a"],
                    "childNodeId": "c",
                    "condition": "AT_LEAST_N",
                    "requiredParentCount": 2,
                },
            ],
        }
    )
    result = FlowDefinitionValidator().validate(flow)
    assert result.validation_status == "INVALID"
    assert [
        finding.target
        for finding in result.findings
        if finding.code == "INVALID_REQUIRED_PARENT_COUNT"
    ] == ["zero", "too-many"]
