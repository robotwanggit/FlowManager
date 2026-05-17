from __future__ import annotations

from flow_runs.models import FlowRun
from persistence.database import InMemoryDatabase, get_database


class FlowRunRepository:
    def __init__(self, db: InMemoryDatabase | None = None) -> None:
        self._db = db or get_database()

    def save(self, flow_run: FlowRun) -> FlowRun:
        self._db.flow_runs[flow_run.id] = flow_run
        for event in flow_run.events:
            self._db.events[event.id] = event
        return flow_run

    def get(self, flow_run_id: str) -> FlowRun | None:
        return self._db.flow_runs.get(flow_run_id)

    def list(self) -> list[FlowRun]:
        return list(self._db.flow_runs.values())
