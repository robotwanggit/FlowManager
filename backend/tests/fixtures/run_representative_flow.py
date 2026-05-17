from __future__ import annotations

import json
from pathlib import Path

from flow_definitions.service import FlowDefinitionService
from flow_runs.service import FlowRunService
from persistence.database import reset_database


def run() -> dict:
    reset_database()
    service = FlowDefinitionService()
    service.create(
        {
            "id": "signoff-flow",
            "name": "Signoff Flow",
            "nodes": [
                {
                    "id": "signoff-check",
                    "name": "Signoff Check",
                    "kind": "ACTION",
                    "lifecycleActions": ["setup", "prepare", "fire", "report", "teardown"],
                }
            ],
        }
    )
    fixture = Path(__file__).with_name("representative_flow.json")
    flow = service.create(json.loads(fixture.read_text()))
    return FlowRunService().start({"flowDefinitionId": flow["id"], "definitionVersion": flow["version"]})


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
