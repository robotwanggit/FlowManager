import pytest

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


def test_document_roundtrip_preserves_loop_iteration_contract() -> None:
    flow = flow_from_document(
        {
            "name": "Loop contract",
            "loopRules": [
                {
                    "id": "retry-route",
                    "sourceNodeId": "route",
                    "targetNodeId": "setup",
                    "repeatCondition": "$.route.drc_violations > 0",
                    "maxIterations": 4,
                    "checkpointPolicy": {
                        "capture": ["route.outputs", "reports.drc"],
                        "restore": "latest-successful",
                    },
                    "iterationParameterGenerator": {
                        "kind": "python",
                        "entrypoint": "generate_route_params",
                    },
                }
            ],
        }
    )

    document = flow_to_document(flow)

    assert document["loopRules"][0]["checkpointPolicy"] == {
        "capture": ["route.outputs", "reports.drc"],
        "restore": "latest-successful",
    }
    assert document["loopRules"][0]["iterationParameterGenerator"] == {
        "kind": "python",
        "entrypoint": "generate_route_params",
    }


def test_document_roundtrip_preserves_node_adapter_bindings() -> None:
    flow = flow_from_document(
        {
            "name": "Adapter roundtrip",
            "nodes": [
                {
                    "id": "agent-review",
                    "name": "Agent review",
                    "adapterName": "agent",
                    "adapterVersion": "2.0",
                    "parameters": {"prompt": "review layout"},
                    "inputBindings": {"layout": "$.inputs.layout"},
                    "outputDeclarations": {"summary": {"type": "string"}},
                }
            ],
        }
    )

    document = flow_to_document(flow)

    assert document["nodes"][0]["adapterName"] == "agent"
    assert document["nodes"][0]["adapterVersion"] == "2.0"
    assert document["nodes"][0]["parameters"] == {"prompt": "review layout"}
    assert document["nodes"][0]["inputBindings"] == {"layout": "$.inputs.layout"}
    assert document["nodes"][0]["outputDeclarations"] == {
        "summary": {"type": "string"}
    }


def test_document_roundtrip_preserves_configured_completion_signals() -> None:
    flow = flow_from_document(
        {
            "name": "Completion signals",
            "nodes": [
                {
                    "id": "signoff",
                    "name": "Signoff",
                    "completionSignals": [
                        {
                            "kind": "RUNNER_STATUS",
                            "required": True,
                            "config": {"status": "success"},
                        },
                        {
                            "kind": "FINISH_MARKER",
                            "required": False,
                            "config": {"path": "done.marker"},
                        },
                    ],
                }
            ],
        }
    )

    document = flow_to_document(flow)

    assert document["nodes"][0]["completionSignals"] == [
        {
            "kind": "RUNNER_STATUS",
            "required": True,
            "config": {"status": "success"},
        },
        {
            "kind": "FINISH_MARKER",
            "required": False,
            "config": {"path": "done.marker"},
        },
    ]


def test_completion_signal_required_false_is_preserved() -> None:
    flow = flow_from_document(
        {
            "name": "Completion signals",
            "nodes": [
                {
                    "id": "signoff",
                    "name": "Signoff",
                    "completionSignals": [
                        {
                            "kind": "FINISH_MARKER",
                            "required": False,
                        },
                    ],
                }
            ],
        }
    )

    assert flow.nodes[0].completion_signals[0].required is False


@pytest.mark.parametrize("required", ["false", None])
def test_completion_signal_required_rejects_non_bool(required: object) -> None:
    with pytest.raises(ValueError, match="completionSignals.required"):
        flow_from_document(
            {
                "name": "Completion signals",
                "nodes": [
                    {
                        "id": "signoff",
                        "name": "Signoff",
                        "completionSignals": [
                            {
                                "kind": "FINISH_MARKER",
                                "required": required,
                            },
                        ],
                    }
                ],
            }
        )
