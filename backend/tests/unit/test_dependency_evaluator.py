from flow_definitions.enums import DependencyCondition, NodeRunStatus
from flow_definitions.models import DependencyRule
from flow_runs.models import NodeRun
from lifecycle.dependency_evaluator import is_dependency_satisfied


def test_dependency_policies() -> None:
    runs = {
        "a": NodeRun("a", status=NodeRunStatus.COMPLETED),
        "b": NodeRun("b", status=NodeRunStatus.RUNNING),
    }
    assert is_dependency_satisfied(DependencyRule("any", ["a", "b"], "c", DependencyCondition.ANY_ONE), runs)
    assert is_dependency_satisfied(
        DependencyRule("one", ["a", "b"], "c", DependencyCondition.ONE_OR_MORE), runs
    )
    assert not is_dependency_satisfied(
        DependencyRule("all", ["a", "b"], "c", DependencyCondition.ALL), runs
    )
