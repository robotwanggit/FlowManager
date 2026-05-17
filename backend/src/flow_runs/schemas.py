from __future__ import annotations

from typing import Any

from flow_runs.models import ExecutionEvent, FlowRun, NodeRun


def node_run_to_document(node_run: NodeRun) -> dict[str, Any]:
    return {
        "id": node_run.id,
        "nodeDefinitionId": node_run.node_definition_id,
        "status": node_run.status.value,
        "currentAction": node_run.current_action.value if node_run.current_action else None,
        "iteration": node_run.iteration,
        "iterationContext": node_run.iteration_context,
        "diagnostics": node_run.diagnostics,
        "completionSignalResults": [
            {
                "kind": result.kind.value,
                "passed": result.passed,
                "message": result.message,
                "details": result.details,
            }
            for result in node_run.completion_signal_results
        ],
        "startedAt": node_run.started_at.isoformat() if node_run.started_at else None,
        "endedAt": node_run.ended_at.isoformat() if node_run.ended_at else None,
        "updatedAt": node_run.updated_at.isoformat(),
    }


def event_to_document(event: ExecutionEvent) -> dict[str, Any]:
    return {
        "id": event.id,
        "flowRunId": event.flow_run_id,
        "nodeRunId": event.node_run_id,
        "eventType": event.event_type.value,
        "message": event.message,
        "details": event.details,
        "createdAt": event.created_at.isoformat(),
    }


def flow_run_to_document(flow_run: FlowRun) -> dict[str, Any]:
    return {
        "id": flow_run.id,
        "flowDefinitionId": flow_run.flow_definition_id,
        "definitionVersion": flow_run.definition_version,
        "runName": flow_run.run_name,
        "status": flow_run.status.value,
        "startedAt": flow_run.started_at.isoformat() if flow_run.started_at else None,
        "endedAt": flow_run.ended_at.isoformat() if flow_run.ended_at else None,
        "suspendedAt": flow_run.suspended_at.isoformat() if flow_run.suspended_at else None,
        "restartedAt": flow_run.restarted_at.isoformat() if flow_run.restarted_at else None,
        "nodeRuns": [node_run_to_document(node_run) for node_run in flow_run.node_runs],
        "events": [event_to_document(event) for event in flow_run.events],
    }
