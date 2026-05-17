from __future__ import annotations

from api.errors import ErrorCode, ApiError, not_found
from flow_definitions.enums import ValidationStatus
from flow_definitions.models import FlowDefinition
from flow_definitions.repository import FlowDefinitionRepository
from flow_definitions.schemas import flow_from_document, flow_to_document
from graph_validation.validator import FlowDefinitionValidator


class FlowDefinitionService:
    def __init__(
        self,
        repository: FlowDefinitionRepository | None = None,
        validator: FlowDefinitionValidator | None = None,
    ) -> None:
        self.repository = repository or FlowDefinitionRepository()
        self.validator = validator or FlowDefinitionValidator()

    def create(self, document: dict) -> dict:
        flow = flow_from_document(document)
        result = self.validator.validate(flow, self.repository.known_flow_ids() | {flow.id})
        flow.validation_status = result.validation_status
        self.repository.save(flow)
        if result.validation_status is ValidationStatus.INVALID:
            response = flow_to_document(flow)
            response["validation"] = result.to_dict()
            return response
        return flow_to_document(flow)

    def get(self, flow_id: str) -> dict:
        flow = self.repository.get(flow_id)
        if not flow:
            raise not_found("FlowDefinition", flow_id)
        return flow_to_document(flow)

    def list(self, status: str | None = None) -> dict:
        return {"items": [flow_to_document(flow) for flow in self.repository.list(status)]}

    def validate(self, flow_id: str) -> dict:
        flow = self.repository.get(flow_id)
        if not flow:
            raise not_found("FlowDefinition", flow_id)
        result = self.validator.validate(flow, self.repository.known_flow_ids())
        flow.validation_status = result.validation_status
        self.repository.save(flow)
        return result.to_dict()

    def require_valid(self, flow_id: str) -> FlowDefinition:
        flow = self.repository.get(flow_id)
        if not flow:
            raise not_found("FlowDefinition", flow_id)
        if flow.validation_status is not ValidationStatus.VALID:
            raise ApiError(
                ErrorCode.VALIDATION_ERROR,
                "Flow definition is invalid",
                {"flowDefinitionId": flow_id},
            )
        return flow
