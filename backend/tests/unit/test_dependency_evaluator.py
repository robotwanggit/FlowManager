import pytest

from flow_definitions.enums import DependencyCondition, NodeRunStatus
from flow_definitions.models import DependencyRule
from flow_runs.models import NodeRun
from lifecycle.dependency_evaluator import dependency_resolution, is_dependency_satisfied


def _runs() -> dict[str, NodeRun]:
    return {
        "a": NodeRun("a", status=NodeRunStatus.COMPLETED),
        "b": NodeRun("b", status=NodeRunStatus.FAILED),
        "c": NodeRun("c", status=NodeRunStatus.COMPLETED),
        "d": NodeRun("d", status=NodeRunStatus.PENDING),
    }


def test_all_requires_all_parents_to_have_eligible_outcomes() -> None:
    rule = DependencyRule("merge", ["a", "c"], "x", DependencyCondition.ALL)
    assert is_dependency_satisfied(rule, _runs())


def test_any_requires_one_parent_to_have_eligible_outcome() -> None:
    rule = DependencyRule("merge", ["a", "d"], "x", DependencyCondition.ANY)
    assert is_dependency_satisfied(rule, _runs())


def test_at_least_n_uses_threshold() -> None:
    rule = DependencyRule(
        "merge",
        ["a", "b", "c"],
        "x",
        DependencyCondition.AT_LEAST_N,
        required_parent_count=2,
    )
    assert is_dependency_satisfied(rule, _runs())


def test_eligible_outcomes_are_rule_specific() -> None:
    rule = DependencyRule(
        "cleanup",
        ["a", "b"],
        "cleanup",
        DependencyCondition.ALL,
        eligible_parent_statuses=[NodeRunStatus.COMPLETED, NodeRunStatus.FAILED],
    )
    assert is_dependency_satisfied(rule, _runs())


def test_resolution_returns_satisfied_parent_context() -> None:
    rule = DependencyRule("merge", ["a", "b", "c"], "x", DependencyCondition.AT_LEAST_N, required_parent_count=2)
    resolution = dependency_resolution(rule, _runs())
    assert resolution == {
        "satisfied": True,
        "satisfiedParentNodeIds": ["a", "c"],
        "requiredParentCount": 2,
        "eligibleParentStatuses": ["COMPLETED"],
    }


def test_at_least_n_without_threshold_raises_clear_error() -> None:
    rule = DependencyRule("merge", ["a", "b"], "x", DependencyCondition.AT_LEAST_N)
    with pytest.raises(ValueError, match="required_parent_count"):
        dependency_resolution(rule, _runs())


def test_at_least_n_with_zero_threshold_raises_clear_error() -> None:
    rule = DependencyRule(
        "merge",
        ["a", "b"],
        "x",
        DependencyCondition.AT_LEAST_N,
        required_parent_count=0,
    )
    with pytest.raises(ValueError, match="required_parent_count"):
        dependency_resolution(rule, _runs())


def test_at_least_n_with_threshold_above_parent_count_raises_clear_error() -> None:
    rule = DependencyRule(
        "merge",
        ["a", "b"],
        "x",
        DependencyCondition.AT_LEAST_N,
        required_parent_count=3,
    )
    with pytest.raises(ValueError, match="required_parent_count"):
        dependency_resolution(rule, _runs())
