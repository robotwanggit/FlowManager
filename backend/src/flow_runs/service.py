from __future__ import annotations

from api.errors import ApiError, ErrorCode, not_found
from flow_definitions.enums import EventType, FlowRunStatus, NodeRunStatus
from flow_definitions.repository import FlowDefinitionRepository
from flow_runs.events import record_event
from flow_runs.models import FlowRun, NodeRun
from flow_runs.repository import FlowRunRepository
from flow_runs.schemas import flow_run_to_document
from lifecycle.dependency_evaluator import is_dependency_satisfied
from persistence.models import utcnow


class FlowRunService:
    def __init__(
        self,
        flow_definition_repository: FlowDefinitionRepository | None = None,
        flow_run_repository: FlowRunRepository | None = None,
    ) -> None:
        self.flow_definitions = flow_definition_repository or FlowDefinitionRepository()
        self.flow_runs = flow_run_repository or FlowRunRepository()

    def start(self, request: dict) -> dict:
        flow_id = request["flowDefinitionId"]
        flow = self.flow_definitions.get(flow_id)
        if flow is None:
            raise not_found("FlowDefinition", flow_id)

        flow_run = FlowRun(
            flow_definition_id=flow.id,
            definition_version=str(request.get("definitionVersion", flow.version)),
            run_name=request.get("runName"),
            status=FlowRunStatus.RUNNING,
            started_at=utcnow(),
            node_runs=[NodeRun(node_definition_id=node.id) for node in flow.nodes],
        )
        self._refresh_ready_nodes(flow_run)
        record_event(flow_run, EventType.STATE_CHANGED, "Flow run started")
        self.flow_runs.save(flow_run)
        return flow_run_to_document(flow_run)

    def get(self, flow_run_id: str) -> dict:
        return flow_run_to_document(self._require_run(flow_run_id))

    def suspend(self, flow_run_id: str) -> dict:
        flow_run = self._require_run(flow_run_id)
        if flow_run.status is not FlowRunStatus.RUNNING:
            raise ApiError(ErrorCode.INVALID_STATE, "Only running flows can be suspended")
        flow_run.status = FlowRunStatus.SUSPENDED
        flow_run.suspended_at = utcnow()
        for node_run in flow_run.node_runs:
            if node_run.status is NodeRunStatus.RUNNING:
                node_run.status = NodeRunStatus.SUSPENDED
                node_run.updated_at = utcnow()
        record_event(flow_run, EventType.SUSPENDED, "Flow run suspended")
        self.flow_runs.save(flow_run)
        response = flow_run_to_document(flow_run)
        response["statusSummary"] = self._status_summary(flow_run)
        return response

    def restart(self, flow_run_id: str, request: dict) -> dict:
        flow_run = self._require_run(flow_run_id)
        mode = request.get("mode", "WHOLE_FLOW")
        approval_required = False
        refresh_ready_nodes = False
        if mode == "WHOLE_FLOW":
            flow_run.status = FlowRunStatus.RUNNING
            flow_run.restarted_at = utcnow()
            for node_run in flow_run.node_runs:
                node_run.completion_signal_results.clear()
                if node_run.status is NodeRunStatus.SUSPENDED:
                    node_run.status = NodeRunStatus.READY
                    node_run.updated_at = utcnow()
            affected: list[dict] = []
            refresh_ready_nodes = True
        elif mode == "SELECTED_NODES":
            node_run_ids = set(request.get("nodeRunIds", []))
            approved = (request.get("approval") or {}).get("approved") is True
            affected, approval_required = self._restart_selected(flow_run, node_run_ids, approved)
        else:
            raise ApiError(ErrorCode.VALIDATION_ERROR, "Unsupported restart mode", {"mode": mode})

        if not approval_required:
            record_event(
                flow_run,
                EventType.RESTARTED,
                request.get("reason", "Flow run restarted"),
                details={"mode": mode, "affectedDownstreamNodes": affected},
            )
            if refresh_ready_nodes:
                self._refresh_ready_nodes(flow_run)
            self.flow_runs.save(flow_run)
        response = flow_run_to_document(flow_run)
        response["affectedDownstreamNodes"] = affected
        response["approvalRequired"] = approval_required
        return response

    def events(self, flow_run_id: str, node_run_id: str | None = None) -> dict:
        flow_run = self._require_run(flow_run_id)
        events = flow_run.events
        if node_run_id:
            events = [event for event in events if event.node_run_id == node_run_id]
        return {
            "items": [
                {
                    "id": event.id,
                    "flowRunId": event.flow_run_id,
                    "nodeRunId": event.node_run_id,
                    "eventType": event.event_type.value,
                    "message": event.message,
                    "details": event.details,
                    "createdAt": event.created_at.isoformat(),
                }
                for event in events
            ]
        }

    def _require_run(self, flow_run_id: str) -> FlowRun:
        flow_run = self.flow_runs.get(flow_run_id)
        if flow_run is None:
            raise not_found("FlowRun", flow_run_id)
        return flow_run

    def _refresh_ready_nodes(self, flow_run: FlowRun) -> None:
        flow = self.flow_definitions.get(flow_run.flow_definition_id)
        if not flow:
            return
        node_runs_by_definition_id = {
            node_run.node_definition_id: node_run for node_run in flow_run.node_runs
        }
        children_with_rules = {rule.child_node_id for rule in flow.dependency_rules}
        for node in flow.nodes:
            node_run = node_runs_by_definition_id[node.id]
            if node_run.status is not NodeRunStatus.PENDING:
                continue
            rules = [rule for rule in flow.dependency_rules if rule.child_node_id == node.id]
            if node.id not in children_with_rules or all(
                is_dependency_satisfied(rule, node_runs_by_definition_id) for rule in rules
            ):
                node_run.status = NodeRunStatus.READY
                node_run.updated_at = utcnow()

    def _restart_selected(
        self,
        flow_run: FlowRun,
        node_run_ids: set[str],
        approved: bool,
    ) -> tuple[list[dict], bool]:
        flow = self.flow_definitions.get(flow_run.flow_definition_id)
        if not flow:
            return [], False
        selected = [run for run in flow_run.node_runs if run.id in node_run_ids]
        if len(selected) != len(node_run_ids):
            raise ApiError(ErrorCode.NOT_FOUND, "One or more selected node runs were not found")
        selected_definition_ids = {run.node_definition_id for run in selected}
        downstream_ids = self._downstream_node_ids(flow.dependency_rules, selected_definition_ids)
        affected = []
        for node_run in flow_run.node_runs:
            if node_run.node_definition_id in downstream_ids:
                was_completed = node_run.status is NodeRunStatus.COMPLETED
                affected.append(
                    {
                        "nodeRunId": node_run.id,
                        "nodeDefinitionId": node_run.node_definition_id,
                        "status": node_run.status.value,
                        "invalidatedArtifacts": [],
                        "reason": (
                            "completed descendant depends on restarted node"
                            if was_completed
                            else "descendant depends on restarted node"
                        ),
                    }
                )
        approval_required = (
            any(item["status"] == NodeRunStatus.COMPLETED.value for item in affected)
            and not approved
        )
        if approval_required:
            return affected, True
        for node_run in selected:
            node_run.status = NodeRunStatus.READY
            node_run.current_action = None
            node_run.ended_at = None
            node_run.completion_signal_results.clear()
            node_run.updated_at = utcnow()
        for node_run in flow_run.node_runs:
            if node_run.node_definition_id in downstream_ids:
                node_run.status = NodeRunStatus.PENDING
                node_run.current_action = None
                node_run.ended_at = None
                node_run.completion_signal_results.clear()
                node_run.updated_at = utcnow()
        for item in affected:
            item["status"] = NodeRunStatus.PENDING.value
        flow_run.status = FlowRunStatus.RUNNING
        flow_run.restarted_at = utcnow()
        return affected, False

    def _downstream_node_ids(self, dependency_rules: list, roots: set[str]) -> set[str]:
        downstream: set[str] = set()
        frontier = set(roots)
        while frontier:
            next_frontier: set[str] = set()
            for rule in dependency_rules:
                if any(parent in frontier for parent in rule.parent_node_ids):
                    if rule.child_node_id not in downstream:
                        downstream.add(rule.child_node_id)
                        next_frontier.add(rule.child_node_id)
            frontier = next_frontier
        return downstream

    def _status_summary(self, flow_run: FlowRun) -> dict[str, int]:
        summary: dict[str, int] = {}
        for node_run in flow_run.node_runs:
            summary[node_run.status.value] = summary.get(node_run.status.value, 0) + 1
        return summary
