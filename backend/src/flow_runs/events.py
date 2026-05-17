from __future__ import annotations

import re
from typing import Any

from flow_definitions.enums import EventType
from flow_runs.models import ExecutionEvent, FlowRun

SENSITIVE_PATTERNS = (
    re.compile(r"(?i)(password|secret|token|license)[^,\s]*"),
    re.compile(r"(?i)(lm_license_file|snpslmd_license_file)=[^,\s]+"),
)


def sanitize_value(value: Any) -> Any:
    if isinstance(value, str):
        cleaned = value
        for pattern in SENSITIVE_PATTERNS:
            cleaned = pattern.sub("[REDACTED]", cleaned)
        return cleaned
    if isinstance(value, dict):
        return {key: sanitize_value(item) for key, item in value.items()}
    if isinstance(value, list):
        return [sanitize_value(item) for item in value]
    return value


def record_event(
    flow_run: FlowRun,
    event_type: EventType,
    message: str,
    node_run_id: str | None = None,
    details: dict[str, Any] | None = None,
) -> ExecutionEvent:
    event = ExecutionEvent(
        flow_run_id=flow_run.id,
        node_run_id=node_run_id,
        event_type=event_type,
        message=sanitize_value(message),
        details=sanitize_value(details or {}),
    )
    flow_run.events.append(event)
    return event
