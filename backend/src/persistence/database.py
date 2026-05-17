from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class InMemoryDatabase:
    flow_definitions: dict[str, Any] = field(default_factory=dict)
    flow_runs: dict[str, Any] = field(default_factory=dict)
    events: dict[str, Any] = field(default_factory=dict)

    def clear(self) -> None:
        self.flow_definitions.clear()
        self.flow_runs.clear()
        self.events.clear()


_DEFAULT_DB = InMemoryDatabase()


def get_database() -> InMemoryDatabase:
    return _DEFAULT_DB


def reset_database() -> InMemoryDatabase:
    _DEFAULT_DB.clear()
    return _DEFAULT_DB
