from __future__ import annotations

from flow_definitions.enums import DependencyCondition
from flow_definitions.models import DependencyRule
from flow_runs.models import NodeRun


def dependency_resolution(
    rule: DependencyRule,
    node_runs_by_definition_id: dict[str, NodeRun],
) -> dict[str, object]:
    eligible_statuses = set(rule.eligible_parent_statuses)
    satisfied_parent_node_ids = [
        parent_id
        for parent_id in rule.parent_node_ids
        if (run := node_runs_by_definition_id.get(parent_id))
        and run.status in eligible_statuses
    ]

    if rule.condition == DependencyCondition.ANY:
        required_parent_count = 1
    elif rule.condition == DependencyCondition.AT_LEAST_N:
        if (
            rule.required_parent_count is None
            or rule.required_parent_count < 1
            or rule.required_parent_count > len(rule.parent_node_ids)
        ):
            raise ValueError("AT_LEAST_N dependency requires required_parent_count")
        required_parent_count = rule.required_parent_count
    else:
        required_parent_count = len(rule.parent_node_ids)

    return {
        "satisfied": len(satisfied_parent_node_ids) >= required_parent_count,
        "satisfiedParentNodeIds": satisfied_parent_node_ids,
        "requiredParentCount": required_parent_count,
        "eligibleParentStatuses": [
            status.value for status in rule.eligible_parent_statuses
        ],
    }


def is_dependency_satisfied(
    rule: DependencyRule,
    node_runs_by_definition_id: dict[str, NodeRun],
) -> bool:
    return bool(dependency_resolution(rule, node_runs_by_definition_id)["satisfied"])
