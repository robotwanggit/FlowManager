from adapters.models import (
    AdapterCapability,
    CompletionSignalDefinition,
    RunnerRequirement,
)
from adapters.registry import AdapterRegistry


def test_register_and_get_returns_adapter_by_name_and_version() -> None:
    registry = AdapterRegistry()
    capability = AdapterCapability(
        name="agent",
        version="1.0",
        parameter_schema={"type": "object"},
        runner=RunnerRequirement(kind="python"),
        completion_signals=[
            CompletionSignalDefinition(kind="exit_code", config={"success": 0})
        ],
        command_templates=["python run.py"],
    )

    registry.register(capability)

    assert registry.get("agent", "1.0") is capability


def test_to_document_lists_agent_and_human_capabilities_in_sorted_order() -> None:
    registry = AdapterRegistry()
    registry.register(
        AdapterCapability(
            name="human",
            version="1.0",
            parameter_schema={
                "type": "object",
                "properties": {"assignee": {"type": "string"}},
            },
            runner=RunnerRequirement(kind="manual", requirements={"queue": "ops"}),
            completion_signals=[CompletionSignalDefinition(kind="approval")],
            command_templates=[],
            working_directory_template=None,
            outputs={"decision": {"type": "string"}},
            retry_policy={"maxAttempts": 1},
            restart_policy={"mode": "resume"},
            examples=[{"parameters": {"assignee": "designer"}}],
        )
    )
    registry.register(
        AdapterCapability(
            name="agent",
            version="2.0",
            parameter_schema={
                "type": "object",
                "properties": {"prompt": {"type": "string"}},
            },
            runner=RunnerRequirement(kind="subprocess"),
            completion_signals=[
                CompletionSignalDefinition(
                    kind="file",
                    required=False,
                    config={"path": "done"},
                )
            ],
            command_templates=["agent --prompt {prompt}"],
            working_directory_template="runs/{node_id}",
            outputs={"summary": {"type": "string"}},
            retry_policy={"maxAttempts": 2},
            restart_policy={"mode": "rerun"},
            examples=[{"parameters": {"prompt": "review layout"}}],
        )
    )

    assert registry.to_document() == {
        "adapters": [
            {
                "name": "agent",
                "version": "2.0",
                "parameterSchema": {
                    "type": "object",
                    "properties": {"prompt": {"type": "string"}},
                },
                "runner": {"kind": "subprocess", "requirements": {}},
                "completionSignals": [
                    {
                        "kind": "file",
                        "required": False,
                        "config": {"path": "done"},
                    }
                ],
                "commandTemplates": ["agent --prompt {prompt}"],
                "workingDirectoryTemplate": "runs/{node_id}",
                "outputs": {"summary": {"type": "string"}},
                "retryPolicy": {"maxAttempts": 2},
                "restartPolicy": {"mode": "rerun"},
                "examples": [{"parameters": {"prompt": "review layout"}}],
            },
            {
                "name": "human",
                "version": "1.0",
                "parameterSchema": {
                    "type": "object",
                    "properties": {"assignee": {"type": "string"}},
                },
                "runner": {"kind": "manual", "requirements": {"queue": "ops"}},
                "completionSignals": [
                    {"kind": "approval", "required": True, "config": {}}
                ],
                "commandTemplates": [],
                "workingDirectoryTemplate": None,
                "outputs": {"decision": {"type": "string"}},
                "retryPolicy": {"maxAttempts": 1},
                "restartPolicy": {"mode": "resume"},
                "examples": [{"parameters": {"assignee": "designer"}}],
            },
        ]
    }
