from __future__ import annotations

TABLES = (
    "flow_definitions",
    "node_definitions",
    "dependency_rules",
    "loop_rules",
    "subflow_instances",
    "flow_runs",
    "node_runs",
    "execution_events",
)


def upgrade() -> tuple[str, ...]:
    return TABLES


def downgrade() -> tuple[str, ...]:
    return tuple(reversed(TABLES))
