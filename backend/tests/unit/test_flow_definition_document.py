from flow_definitions.schemas import flow_from_document, flow_to_document


def test_document_roundtrip_preserves_dependency_condition() -> None:
    flow = flow_from_document(
        {
            "name": "Roundtrip",
            "nodes": [
                {
                    "id": "a",
                    "name": "A",
                    "kind": "ACTION",
                    "lifecycleActions": ["setup", "prepare", "fire", "report", "teardown"],
                }
            ],
            "dependencyRules": [],
        }
    )
    document = flow_to_document(flow)
    assert document["nodes"][0]["lifecycleActions"] == [
        "setup",
        "prepare",
        "fire",
        "report",
        "teardown",
    ]


def test_document_roundtrip_preserves_dependency_eligibility_fields() -> None:
    flow = flow_from_document(
        {
            "name": "Roundtrip",
            "dependencyRules": [
                {
                    "id": "merge",
                    "parentNodeIds": ["a", "b"],
                    "childNodeId": "c",
                    "condition": "AT_LEAST_N",
                    "eligibleParentStatuses": ["COMPLETED", "FAILED"],
                    "requiredParentCount": 2,
                },
                {
                    "id": "default",
                    "parentNodeIds": ["a"],
                    "childNodeId": "d",
                    "condition": "ANY",
                },
            ],
        }
    )

    document = flow_to_document(flow)

    assert document["dependencyRules"][0] == {
        "id": "merge",
        "parentNodeIds": ["a", "b"],
        "childNodeId": "c",
        "condition": "AT_LEAST_N",
        "eligibleParentStatuses": ["COMPLETED", "FAILED"],
        "requiredParentCount": 2,
        "description": None,
    }
    assert document["dependencyRules"][1]["eligibleParentStatuses"] == ["COMPLETED"]
    assert document["dependencyRules"][1]["requiredParentCount"] is None
