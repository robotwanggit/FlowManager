from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from uuid import uuid4

from flow_definitions.enums import (
    CompletionSignalKind,
    DependencyCondition,
    DisplayMode,
    LifecycleAction,
    LoopLimitAction,
    NodeRunStatus,
    NodeKind,
    ValidationStatus,
)
from persistence.models import utcnow


def new_id(prefix: str) -> str:
    return f"{prefix}-{uuid4().hex[:12]}"


@dataclass(slots=True)
class CompletionSignalRule:
    kind: CompletionSignalKind
    required: bool = True
    config: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class NodeDefinition:
    id: str
    name: str
    kind: NodeKind = NodeKind.ACTION
    description: str | None = None
    lifecycle_actions: list[LifecycleAction] = field(
        default_factory=lambda: [
            LifecycleAction.SETUP,
            LifecycleAction.PREPARE,
            LifecycleAction.FIRE,
            LifecycleAction.REPORT,
            LifecycleAction.TEARDOWN,
        ]
    )
    subflow_definition_id: str | None = None
    adapter_name: str | None = None
    adapter_version: str | None = None
    parameters: dict[str, Any] = field(default_factory=dict)
    input_bindings: dict[str, str] = field(default_factory=dict)
    output_declarations: dict[str, Any] = field(default_factory=dict)
    completion_signals: list[CompletionSignalRule] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class DependencyRule:
    id: str
    parent_node_ids: list[str]
    child_node_id: str
    condition: DependencyCondition = DependencyCondition.ALL
    eligible_parent_statuses: list[NodeRunStatus] = field(
        default_factory=lambda: [NodeRunStatus.COMPLETED]
    )
    required_parent_count: int | None = None
    description: str | None = None


@dataclass(slots=True)
class LoopRule:
    id: str
    source_node_id: str
    target_node_id: str
    repeat_condition: str
    max_iterations: int | None = None
    on_limit_reached: LoopLimitAction = LoopLimitAction.REQUIRE_OPERATOR_DECISION
    checkpoint_policy: dict[str, Any] = field(default_factory=dict)
    iteration_parameter_generator: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class SubflowInstance:
    id: str
    node_definition_id: str
    child_flow_definition_id: str
    display_mode: DisplayMode = DisplayMode.COLLAPSED


@dataclass(slots=True)
class FlowDefinition:
    name: str
    id: str = field(default_factory=lambda: new_id("flow"))
    description: str | None = None
    version: str = "1"
    nodes: list[NodeDefinition] = field(default_factory=list)
    dependency_rules: list[DependencyRule] = field(default_factory=list)
    loop_rules: list[LoopRule] = field(default_factory=list)
    subflow_instances: list[SubflowInstance] = field(default_factory=list)
    validation_status: ValidationStatus = ValidationStatus.DRAFT
    created_at: datetime = field(default_factory=utcnow)
    updated_at: datetime = field(default_factory=utcnow)

    def node_ids(self) -> set[str]:
        return {node.id for node in self.nodes}

    def node_by_id(self, node_id: str) -> NodeDefinition | None:
        return next((node for node in self.nodes if node.id == node_id), None)
