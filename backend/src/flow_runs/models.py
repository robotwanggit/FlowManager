from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from uuid import uuid4

from flow_definitions.enums import (
    CompletionSignalKind,
    EventType,
    FlowRunStatus,
    LifecycleAction,
    NodeRunStatus,
)
from persistence.models import utcnow


def new_run_id(prefix: str) -> str:
    return f"{prefix}-{uuid4().hex[:12]}"


@dataclass(slots=True)
class CompletionSignalResult:
    kind: CompletionSignalKind
    passed: bool
    message: str | None = None
    details: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class NodeRun:
    node_definition_id: str
    id: str = field(default_factory=lambda: new_run_id("node-run"))
    status: NodeRunStatus = NodeRunStatus.PENDING
    current_action: LifecycleAction | None = None
    iteration: int = 0
    iteration_context: dict[str, Any] = field(default_factory=dict)
    diagnostics: str | None = None
    completion_signal_results: list[CompletionSignalResult] = field(default_factory=list)
    started_at: datetime | None = None
    ended_at: datetime | None = None
    updated_at: datetime = field(default_factory=utcnow)


@dataclass(slots=True)
class ExecutionEvent:
    flow_run_id: str
    event_type: EventType
    message: str
    id: str = field(default_factory=lambda: new_run_id("event"))
    node_run_id: str | None = None
    details: dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=utcnow)


@dataclass(slots=True)
class FlowRun:
    flow_definition_id: str
    definition_version: str
    run_name: str | None = None
    id: str = field(default_factory=lambda: new_run_id("run"))
    status: FlowRunStatus = FlowRunStatus.PENDING
    node_runs: list[NodeRun] = field(default_factory=list)
    events: list[ExecutionEvent] = field(default_factory=list)
    started_at: datetime | None = None
    ended_at: datetime | None = None
    suspended_at: datetime | None = None
    restarted_at: datetime | None = None
    restart_policy: dict[str, Any] = field(default_factory=dict)

    def node_run_by_definition_id(self, node_definition_id: str) -> NodeRun | None:
        return next(
            (node_run for node_run in self.node_runs if node_run.node_definition_id == node_definition_id),
            None,
        )

    def node_run_by_id(self, node_run_id: str) -> NodeRun | None:
        return next((node_run for node_run in self.node_runs if node_run.id == node_run_id), None)
