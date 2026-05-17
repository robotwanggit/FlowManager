import json
from pathlib import Path

from flow_definitions.service import FlowDefinitionService
from persistence.database import reset_database


def test_create_get_and_validate_flow_definition_contract() -> None:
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
    document = json.loads(
        Path("backend/tests/fixtures/representative_flow.json").read_text(encoding="utf-8")
    )
    created = service.create(document)

    assert created["validationStatus"] == "VALID"
    fetched = service.get(created["id"])
    assert fetched["nodes"][0]["id"] == "entry"
    assert service.validate(created["id"]) == {"validationStatus": "VALID", "findings": []}
