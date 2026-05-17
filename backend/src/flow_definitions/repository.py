from __future__ import annotations

from flow_definitions.models import FlowDefinition
from persistence.database import InMemoryDatabase, get_database
from persistence.models import utcnow


class FlowDefinitionRepository:
    def __init__(self, db: InMemoryDatabase | None = None) -> None:
        self._db = db or get_database()

    def save(self, flow: FlowDefinition) -> FlowDefinition:
        flow.updated_at = utcnow()
        self._db.flow_definitions[flow.id] = flow
        return flow

    def get(self, flow_id: str) -> FlowDefinition | None:
        return self._db.flow_definitions.get(flow_id)

    def list(self, status: str | None = None) -> list[FlowDefinition]:
        flows = list(self._db.flow_definitions.values())
        if status:
            flows = [flow for flow in flows if flow.validation_status.value == status]
        return sorted(flows, key=lambda flow: flow.created_at)

    def known_flow_ids(self) -> set[str]:
        return set(self._db.flow_definitions)
