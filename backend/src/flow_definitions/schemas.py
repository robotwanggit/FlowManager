from __future__ import annotations

from typing import Any

from flow_definitions.enums import (
    CompletionSignalKind,
    DependencyCondition,
    DisplayMode,
    LifecycleAction,
    LoopLimitAction,
    NodeKind,
    NodeRunStatus,
    ValidationStatus,
)
from flow_definitions.models import (
    CompletionSignalRule,
    DependencyRule,
    FlowDefinition,
    LoopRule,
    NodeDefinition,
    SubflowInstance,
)


def _enum(enum_type: type, value: Any) -> Any:
    if isinstance(value, enum_type):
        return value
    return enum_type(value)


def node_from_document(data: dict[str, Any]) -> NodeDefinition:
    return NodeDefinition(
        id=data["id"],
        name=data["name"],
        kind=_enum(NodeKind, data.get("kind", NodeKind.ACTION)),
        description=data.get("description"),
        lifecycle_actions=[
            _enum(LifecycleAction, action) for action in data.get("lifecycleActions", [])
        ],
        subflow_definition_id=data.get("subflowDefinitionId"),
        adapter_name=data.get("adapterName"),
        adapter_version=data.get("adapterVersion"),
        parameters=dict(data.get("parameters", {})),
        input_bindings=dict(data.get("inputBindings", {})),
        output_declarations=dict(data.get("outputDeclarations", {})),
        completion_signals=[
            completion_signal_from_document(item)
            for item in data.get("completionSignals", [])
        ],
        metadata=dict(data.get("metadata", {})),
    )


def completion_signal_from_document(data: dict[str, Any]) -> CompletionSignalRule:
    required = data.get("required", True)
    if not isinstance(required, bool):
        raise ValueError("completionSignals.required must be a boolean")
    return CompletionSignalRule(
        kind=_enum(CompletionSignalKind, data["kind"]),
        required=required,
        config=dict(data.get("config", {})),
    )


def dependency_from_document(data: dict[str, Any]) -> DependencyRule:
    return DependencyRule(
        id=data["id"],
        parent_node_ids=list(data["parentNodeIds"]),
        child_node_id=data["childNodeId"],
        condition=_enum(DependencyCondition, data.get("condition", DependencyCondition.ALL)),
        eligible_parent_statuses=[
            _enum(NodeRunStatus, status)
            for status in data.get("eligibleParentStatuses", ["COMPLETED"])
        ],
        required_parent_count=data.get("requiredParentCount"),
        description=data.get("description"),
    )


def loop_from_document(data: dict[str, Any]) -> LoopRule:
    return LoopRule(
        id=data["id"],
        source_node_id=data["sourceNodeId"],
        target_node_id=data["targetNodeId"],
        repeat_condition=data["repeatCondition"],
        max_iterations=data.get("maxIterations"),
        on_limit_reached=_enum(
            LoopLimitAction,
            data.get("onLimitReached", LoopLimitAction.REQUIRE_OPERATOR_DECISION),
        ),
        checkpoint_policy=dict(data.get("checkpointPolicy", {})),
        iteration_parameter_generator=dict(data.get("iterationParameterGenerator", {})),
    )


def subflow_from_document(data: dict[str, Any]) -> SubflowInstance:
    return SubflowInstance(
        id=data["id"],
        node_definition_id=data["nodeDefinitionId"],
        child_flow_definition_id=data["childFlowDefinitionId"],
        display_mode=_enum(DisplayMode, data.get("displayMode", DisplayMode.COLLAPSED)),
    )


def flow_from_document(data: dict[str, Any]) -> FlowDefinition:
    return FlowDefinition(
        id=data.get("id") or data.get("flowDefinitionId") or FlowDefinition(data["name"]).id,
        name=data["name"],
        description=data.get("description"),
        version=str(data.get("version", "1")),
        nodes=[node_from_document(item) for item in data.get("nodes", [])],
        dependency_rules=[
            dependency_from_document(item) for item in data.get("dependencyRules", [])
        ],
        loop_rules=[loop_from_document(item) for item in data.get("loopRules", [])],
        subflow_instances=[
            subflow_from_document(item) for item in data.get("subflowInstances", [])
        ],
        validation_status=_enum(ValidationStatus, data.get("validationStatus", "DRAFT")),
    )


def flow_to_document(flow: FlowDefinition) -> dict[str, Any]:
    return {
        "id": flow.id,
        "name": flow.name,
        "description": flow.description,
        "version": flow.version,
        "validationStatus": flow.validation_status.value,
        "createdAt": flow.created_at.isoformat(),
        "updatedAt": flow.updated_at.isoformat(),
        "nodes": [
            {
                "id": node.id,
                "name": node.name,
                "kind": node.kind.value,
                "description": node.description,
                "lifecycleActions": [action.value for action in node.lifecycle_actions],
                "subflowDefinitionId": node.subflow_definition_id,
                "adapterName": node.adapter_name,
                "adapterVersion": node.adapter_version,
                "parameters": node.parameters,
                "inputBindings": node.input_bindings,
                "outputDeclarations": node.output_declarations,
                "completionSignals": [
                    {
                        "kind": signal.kind.value,
                        "required": signal.required,
                        "config": signal.config,
                    }
                    for signal in node.completion_signals
                ],
                "metadata": node.metadata,
            }
            for node in flow.nodes
        ],
        "dependencyRules": [
            {
                "id": rule.id,
                "parentNodeIds": rule.parent_node_ids,
                "childNodeId": rule.child_node_id,
                "condition": rule.condition.value,
                "eligibleParentStatuses": [
                    status.value for status in rule.eligible_parent_statuses
                ],
                "requiredParentCount": rule.required_parent_count,
                "description": rule.description,
            }
            for rule in flow.dependency_rules
        ],
        "loopRules": [
            {
                "id": rule.id,
                "sourceNodeId": rule.source_node_id,
                "targetNodeId": rule.target_node_id,
                "repeatCondition": rule.repeat_condition,
                "maxIterations": rule.max_iterations,
                "onLimitReached": rule.on_limit_reached.value,
                "checkpointPolicy": rule.checkpoint_policy,
                "iterationParameterGenerator": rule.iteration_parameter_generator,
            }
            for rule in flow.loop_rules
        ],
        "subflowInstances": [
            {
                "id": instance.id,
                "nodeDefinitionId": instance.node_definition_id,
                "childFlowDefinitionId": instance.child_flow_definition_id,
                "displayMode": instance.display_mode.value,
            }
            for instance in flow.subflow_instances
        ],
    }
