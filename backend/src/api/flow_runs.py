from __future__ import annotations

from typing import Any

from flow_runs.graph_status import GraphStatusAssembler
from flow_runs.service import FlowRunService

_SERVICE = FlowRunService()
_GRAPH_STATUS = GraphStatusAssembler(_SERVICE.flow_definitions, _SERVICE.flow_runs)


def start_flow_run(body: dict[str, Any]) -> dict[str, Any]:
    return _SERVICE.start(body)


def get_flow_run(flow_run_id: str) -> dict[str, Any]:
    return _SERVICE.get(flow_run_id)


def suspend_flow_run(flow_run_id: str) -> dict[str, Any]:
    return _SERVICE.suspend(flow_run_id)


def restart_flow_run(flow_run_id: str, body: dict[str, Any]) -> dict[str, Any]:
    return _SERVICE.restart(flow_run_id, body)


def get_flow_graph_status(flow_run_id: str) -> dict[str, Any]:
    return _GRAPH_STATUS.assemble(flow_run_id)


def list_events(flow_run_id: str, node_run_id: str | None = None) -> dict[str, Any]:
    return _SERVICE.events(flow_run_id, node_run_id)


def register_routes(app: Any) -> None:
    app.add_route("POST", "/flow-runs", start_flow_run)
    app.add_route("GET", "/flow-runs/{flowRunId}", get_flow_run)
    app.add_route("POST", "/flow-runs/{flowRunId}/suspend", suspend_flow_run)
    app.add_route("POST", "/flow-runs/{flowRunId}/restart", restart_flow_run)
    app.add_route("GET", "/flow-runs/{flowRunId}/graph", get_flow_graph_status)
    app.add_route("GET", "/flow-runs/{flowRunId}/events", list_events)
