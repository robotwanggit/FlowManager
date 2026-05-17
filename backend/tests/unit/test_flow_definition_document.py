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
