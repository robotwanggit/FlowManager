from __future__ import annotations

from dataclasses import asdict
from typing import Any

from flow_definitions.models import FlowDefinition
from flow_definitions.schemas import flow_from_document, flow_to_document


def flow_definition_to_record(flow: FlowDefinition) -> dict[str, Any]:
    return flow_to_document(flow)


def flow_definition_from_record(record: dict[str, Any]) -> FlowDefinition:
    return flow_from_document(record)


def dataclass_record(value: Any) -> dict[str, Any]:
    return asdict(value)
