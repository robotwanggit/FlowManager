from flow_definitions.enums import NodeRunStatus


def test_node_run_status_matches_product_design() -> None:
    assert [status.value for status in NodeRunStatus] == [
        "PENDING",
        "READY",
        "RUNNING",
        "COMPLETED",
        "FAILED",
        "INCOMPLETE",
        "SUSPENDED",
    ]
