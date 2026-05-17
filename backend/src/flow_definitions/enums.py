from __future__ import annotations

from enum import StrEnum


class LifecycleAction(StrEnum):
    SETUP = "setup"
    PREPARE = "prepare"
    FIRE = "fire"
    REPORT = "report"
    TEARDOWN = "teardown"


LIFECYCLE_ORDER: tuple[LifecycleAction, ...] = (
    LifecycleAction.SETUP,
    LifecycleAction.PREPARE,
    LifecycleAction.FIRE,
    LifecycleAction.REPORT,
    LifecycleAction.TEARDOWN,
)


class NodeKind(StrEnum):
    ACTION = "ACTION"
    SUBFLOW = "SUBFLOW"


class DependencyCondition(StrEnum):
    ANY = "ANY"
    ALL = "ALL"
    AT_LEAST_N = "AT_LEAST_N"


class ValidationStatus(StrEnum):
    DRAFT = "DRAFT"
    VALID = "VALID"
    INVALID = "INVALID"


class FlowRunStatus(StrEnum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    SUSPENDED = "SUSPENDED"
    BLOCKED = "BLOCKED"
    CANCELLED = "CANCELLED"


class NodeRunStatus(StrEnum):
    PENDING = "PENDING"
    READY = "READY"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    INCOMPLETE = "INCOMPLETE"
    SUSPENDED = "SUSPENDED"


class CompletionSignalKind(StrEnum):
    RUNNER_STATUS = "RUNNER_STATUS"
    EXIT_CODE = "EXIT_CODE"
    FINISH_MARKER = "FINISH_MARKER"
    OUTPUT_EXISTS = "OUTPUT_EXISTS"
    REPORT_CHECK = "REPORT_CHECK"


class EventType(StrEnum):
    STATE_CHANGED = "STATE_CHANGED"
    ACTION_STARTED = "ACTION_STARTED"
    ACTION_COMPLETED = "ACTION_COMPLETED"
    SUSPENDED = "SUSPENDED"
    RESTARTED = "RESTARTED"
    FAILED = "FAILED"
    DIAGNOSTIC = "DIAGNOSTIC"


class LoopLimitAction(StrEnum):
    BLOCK = "BLOCK"
    FAIL = "FAIL"
    REQUIRE_OPERATOR_DECISION = "REQUIRE_OPERATOR_DECISION"


class DisplayMode(StrEnum):
    COLLAPSED = "COLLAPSED"
    EXPANDED = "EXPANDED"
