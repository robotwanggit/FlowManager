from flow_definitions.service import FlowDefinitionService
from persistence.database import reset_database


def test_flow_definition_repository_persists_saved_definition() -> None:
    reset_database()
    service = FlowDefinitionService()
    created = service.create(
        {
            "name": "Persisted",
            "nodes": [
                {
                    "id": "entry",
                    "name": "Entry",
                    "kind": "ACTION",
                    "lifecycleActions": ["setup", "prepare", "fire", "report", "teardown"],
                }
            ],
        }
    )
    assert service.get(created["id"])["name"] == "Persisted"
