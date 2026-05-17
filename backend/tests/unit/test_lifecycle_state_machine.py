from flow_definitions.enums import LifecycleAction, NodeRunStatus
from flow_runs.models import NodeRun
from lifecycle.state_machine import advance_node, start_node


def test_lifecycle_advances_in_fixed_order() -> None:
    node_run = NodeRun("node-a", status=NodeRunStatus.READY)
    start_node(node_run)
    assert node_run.current_action is LifecycleAction.SETUP
    advance_node(node_run)
    assert node_run.current_action is LifecycleAction.PREPARE
    advance_node(node_run)
    advance_node(node_run)
    advance_node(node_run)
    advance_node(node_run)
    assert node_run.status is NodeRunStatus.COMPLETED
