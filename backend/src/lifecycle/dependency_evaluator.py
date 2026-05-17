from __future__ import annotations

from flow_definitions.enums import DependencyCondition, NodeRunStatus
from flow_definitions.models import DependencyRule
from flow_runs.models import NodeRun


SUCCESS_STATUSES = {NodeRunStatus.COMPLETED}


def is_dependency_satisfied(
    rule: DependencyRule,
    node_runs_by_definition_id: dict[str, NodeRun],
) -> bool:
    parent_runs = [
        node_runs_by_definition_id.get(parent_id) for parent_id in rule.parent_node_ids
    ]
    successful = [run for run in parent_runs if run and run.status in SUCCESS_STATUSES]

    if rule.condition is DependencyCondition.ALL:
        return len(successful) == len(rule.parent_node_ids)
    if rule.condition in {DependencyCondition.ANY_ONE, DependencyCondition.ONE_OR_MORE}:
        return len(successful) >= 1
    return False
