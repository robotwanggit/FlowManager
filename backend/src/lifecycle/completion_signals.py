from __future__ import annotations

from flow_definitions.enums import NodeRunStatus
from flow_definitions.models import CompletionSignalRule
from flow_runs.models import NodeRun


def evaluate_completion_signals(
    node_run: NodeRun, rules: list[CompletionSignalRule]
) -> NodeRunStatus:
    for rule in rules:
        if not rule.required:
            continue
        results = [
            result
            for result in node_run.completion_signal_results
            if result.kind == rule.kind
        ]
        if not results or any(not result.passed for result in results):
            return NodeRunStatus.INCOMPLETE

    return NodeRunStatus.COMPLETED
