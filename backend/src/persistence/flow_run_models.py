from __future__ import annotations

from typing import Any

from flow_runs.models import FlowRun
from flow_runs.schemas import flow_run_to_document


def flow_run_to_record(flow_run: FlowRun) -> dict[str, Any]:
    return flow_run_to_document(flow_run)
