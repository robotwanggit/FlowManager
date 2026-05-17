from __future__ import annotations

from flow_definitions.repository import FlowDefinitionRepository
from flow_runs.repository import FlowRunRepository


class GraphStatusAssembler:
    def __init__(
        self,
        flow_definition_repository: FlowDefinitionRepository | None = None,
        flow_run_repository: FlowRunRepository | None = None,
    ) -> None:
        self.flow_definitions = flow_definition_repository or FlowDefinitionRepository()
        self.flow_runs = flow_run_repository or FlowRunRepository()

    def assemble(self, flow_run_id: str) -> dict:
        flow_run = self.flow_runs.get(flow_run_id)
        if not flow_run:
            return {"flowRunId": flow_run_id, "nodes": [], "edges": [], "subflows": []}
        flow = self.flow_definitions.get(flow_run.flow_definition_id)
        if not flow:
            return {"flowRunId": flow_run_id, "nodes": [], "edges": [], "subflows": []}

        node_runs = {run.node_definition_id: run for run in flow_run.node_runs}
        loop_edges = {(rule.source_node_id, rule.target_node_id) for rule in flow.loop_rules}

        nodes = []
        for node in flow.nodes:
            node_run = node_runs.get(node.id)
            nodes.append(
                {
                    "id": node.id,
                    "label": node.name,
                    "kind": node.kind.value,
                    "status": node_run.status.value if node_run else "PENDING",
                    "currentAction": node_run.current_action.value if node_run and node_run.current_action else None,
                    "lifecyclePhase": node_run.current_action.value if node_run and node_run.current_action else None,
                    "configuredCompletionSignals": [
                        signal.kind.value for signal in node.completion_signals
                    ],
                    "parameters": node.parameters,
                    "workDir": node.parameters.get("work_dir"),
                    "iteration": node_run.iteration if node_run else 0,
                    "isExpandable": any(
                        instance.node_definition_id == node.id for instance in flow.subflow_instances
                    ),
                }
            )

        edges = []
        for rule in flow.dependency_rules:
            merge_rule = {
                "parentNodeIds": rule.parent_node_ids,
                "condition": rule.condition.value,
                "requiredParentCount": rule.required_parent_count,
                "eligibleParentStatuses": [
                    status.value for status in rule.eligible_parent_statuses
                ],
            }
            for parent_id in rule.parent_node_ids:
                edges.append(
                    {
                        "id": f"edge-{parent_id}-{rule.child_node_id}",
                        "sourceNodeId": parent_id,
                        "targetNodeId": rule.child_node_id,
                        "condition": rule.condition.value,
                        "isLoop": (parent_id, rule.child_node_id) in loop_edges,
                        "requiredParentCount": rule.required_parent_count,
                        "eligibleParentStatuses": [
                            status.value for status in rule.eligible_parent_statuses
                        ],
                        "mergeRule": merge_rule,
                    }
                )
        for rule in flow.loop_rules:
            edge_id = f"edge-{rule.source_node_id}-{rule.target_node_id}"
            if not any(edge["id"] == edge_id for edge in edges):
                edges.append(
                    {
                        "id": edge_id,
                        "sourceNodeId": rule.source_node_id,
                        "targetNodeId": rule.target_node_id,
                        "condition": "LOOP",
                        "isLoop": True,
                        "requiredParentCount": None,
                        "eligibleParentStatuses": [],
                    }
                )

        return {
            "flowRunId": flow_run.id,
            "nodes": nodes,
            "edges": edges,
            "subflows": [
                {
                    "nodeId": instance.node_definition_id,
                    "childFlowRunId": None,
                    "status": node_runs.get(instance.node_definition_id).status.value
                    if node_runs.get(instance.node_definition_id)
                    else "PENDING",
                }
                for instance in flow.subflow_instances
            ],
        }
