from __future__ import annotations

from typing import Any

from flow_definitions.service import FlowDefinitionService

_SERVICE = FlowDefinitionService()


def list_flow_definitions(status: str | None = None) -> dict[str, Any]:
    return _SERVICE.list(status)


def create_flow_definition(body: dict[str, Any]) -> dict[str, Any]:
    return _SERVICE.create(body)


def get_flow_definition(flow_definition_id: str) -> dict[str, Any]:
    return _SERVICE.get(flow_definition_id)


def validate_flow_definition(flow_definition_id: str) -> dict[str, Any]:
    return _SERVICE.validate(flow_definition_id)


def register_routes(app: Any) -> None:
    app.add_route("GET", "/flow-definitions", list_flow_definitions)
    app.add_route("POST", "/flow-definitions", create_flow_definition)
    app.add_route("GET", "/flow-definitions/{flowDefinitionId}", get_flow_definition)
    app.add_route("POST", "/flow-definitions/{flowDefinitionId}/validate", validate_flow_definition)
