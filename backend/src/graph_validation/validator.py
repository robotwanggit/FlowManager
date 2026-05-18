from __future__ import annotations

from dataclasses import dataclass

from flow_definitions.enums import (
    LIFECYCLE_ORDER,
    DependencyCondition,
    NodeKind,
    ValidationStatus,
)
from flow_definitions.models import FlowDefinition


@dataclass(slots=True)
class ValidationFinding:
    code: str
    message: str
    target: str

    def to_dict(self) -> dict[str, str]:
        return {"code": self.code, "message": self.message, "target": self.target}


@dataclass(slots=True)
class ValidationResult:
    validation_status: ValidationStatus
    findings: list[ValidationFinding]

    def to_dict(self) -> dict[str, object]:
        return {
            "validationStatus": self.validation_status.value,
            "findings": [finding.to_dict() for finding in self.findings],
        }


class FlowDefinitionValidator:
    def validate(
        self,
        flow: FlowDefinition,
        known_flow_ids: set[str] | None = None,
    ) -> ValidationResult:
        findings: list[ValidationFinding] = []
        known_flow_ids = known_flow_ids or {flow.id}
        node_ids = flow.node_ids()

        if len(node_ids) != len(flow.nodes):
            findings.append(
                ValidationFinding("DUPLICATE_NODE_ID", "Node identifiers must be unique", flow.id)
            )

        for node in flow.nodes:
            if node.lifecycle_actions != list(LIFECYCLE_ORDER):
                findings.append(
                    ValidationFinding(
                        "INVALID_LIFECYCLE",
                        "Node lifecycle actions must be setup, prepare, fire, report, teardown",
                        node.id,
                    )
                )
            if node.kind is NodeKind.SUBFLOW and not node.subflow_definition_id:
                findings.append(
                    ValidationFinding("MISSING_SUBFLOW", "Subflow node needs a flow reference", node.id)
                )
            if node.kind is NodeKind.ACTION and node.subflow_definition_id:
                findings.append(
                    ValidationFinding("UNEXPECTED_SUBFLOW", "Action node cannot reference subflow", node.id)
                )
            if (node.adapter_name is None) != (node.adapter_version is None):
                findings.append(
                    ValidationFinding(
                        "INVALID_ADAPTER_REFERENCE",
                        "Adapter references must include both adapterName and adapterVersion",
                        node.id,
                    )
                )
            completion_signal_kinds = [signal.kind for signal in node.completion_signals]
            if len(completion_signal_kinds) != len(set(completion_signal_kinds)):
                findings.append(
                    ValidationFinding(
                        "DUPLICATE_COMPLETION_SIGNAL",
                        "Completion signal kinds must be unique per node",
                        node.id,
                    )
                )

        for rule in flow.dependency_rules:
            if not rule.parent_node_ids:
                findings.append(
                    ValidationFinding("EMPTY_PARENTS", "Dependency requires parent nodes", rule.id)
                )
            if rule.child_node_id not in node_ids:
                findings.append(
                    ValidationFinding("MISSING_CHILD", "Dependency child does not exist", rule.id)
                )
            for parent_id in rule.parent_node_ids:
                if parent_id not in node_ids:
                    findings.append(
                        ValidationFinding(
                            "MISSING_PARENT",
                            f"Dependency parent {parent_id} does not exist",
                            rule.id,
                        )
                    )
            if rule.child_node_id in rule.parent_node_ids:
                findings.append(
                    ValidationFinding("SELF_DEPENDENCY", "Dependency cannot target itself", rule.id)
                )
            if rule.condition is DependencyCondition.AT_LEAST_N and (
                rule.required_parent_count is None
                or rule.required_parent_count < 1
                or rule.required_parent_count > len(rule.parent_node_ids)
            ):
                findings.append(
                    ValidationFinding(
                        "INVALID_REQUIRED_PARENT_COUNT",
                        "AT_LEAST_N dependency requires requiredParentCount between 1 and parent count",
                        rule.id,
                    )
                )

        loop_edges = {(rule.source_node_id, rule.target_node_id) for rule in flow.loop_rules}
        for rule in flow.loop_rules:
            if rule.source_node_id not in node_ids or rule.target_node_id not in node_ids:
                findings.append(
                    ValidationFinding("INVALID_LOOP_ENDPOINT", "Loop endpoints must exist", rule.id)
                )
            if not rule.repeat_condition:
                findings.append(
                    ValidationFinding("MISSING_LOOP_CONDITION", "Loop needs repeat condition", rule.id)
                )
            if rule.max_iterations is None and not rule.repeat_condition:
                findings.append(
                    ValidationFinding("UNBOUNDED_LOOP", "Loop needs safeguard or bounded condition", rule.id)
                )

        for instance in flow.subflow_instances:
            node = flow.node_by_id(instance.node_definition_id)
            if node is None:
                findings.append(
                    ValidationFinding(
                        "MISSING_SUBFLOW_NODE", "Subflow instance node does not exist", instance.id
                    )
                )
            elif node.kind is not NodeKind.SUBFLOW:
                findings.append(
                    ValidationFinding(
                        "INVALID_SUBFLOW_NODE", "Subflow instance must reference SUBFLOW node", instance.id
                    )
                )
            if instance.child_flow_definition_id not in known_flow_ids:
                findings.append(
                    ValidationFinding(
                        "UNRESOLVED_SUBFLOW", "Nested flow reference does not resolve", instance.id
                    )
                )
            if instance.child_flow_definition_id == flow.id:
                findings.append(
                    ValidationFinding(
                        "RECURSIVE_SUBFLOW", "Recursive subflow references are not supported", instance.id
                    )
                )

        findings.extend(self._accidental_cycle_findings(flow, loop_edges))
        status = ValidationStatus.INVALID if findings else ValidationStatus.VALID
        return ValidationResult(status, findings)

    def _accidental_cycle_findings(
        self,
        flow: FlowDefinition,
        loop_edges: set[tuple[str, str]],
    ) -> list[ValidationFinding]:
        graph: dict[str, list[str]] = {node.id: [] for node in flow.nodes}
        for rule in flow.dependency_rules:
            for parent_id in rule.parent_node_ids:
                if (parent_id, rule.child_node_id) in loop_edges:
                    continue
                graph.setdefault(parent_id, []).append(rule.child_node_id)

        findings: list[ValidationFinding] = []
        visiting: set[str] = set()
        visited: set[str] = set()

        def visit(node_id: str, path: list[str]) -> None:
            if node_id in visiting:
                cycle_path = " -> ".join([*path, node_id])
                findings.append(
                    ValidationFinding(
                        "ACCIDENTAL_CYCLE",
                        f"Cycle must be represented by a LoopRule: {cycle_path}",
                        node_id,
                    )
                )
                return
            if node_id in visited:
                return
            visiting.add(node_id)
            for child_id in graph.get(node_id, []):
                visit(child_id, [*path, node_id])
            visiting.remove(node_id)
            visited.add(node_id)

        for node_id in graph:
            visit(node_id, [])
        return findings
