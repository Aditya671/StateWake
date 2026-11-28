"""Fault-specific study validators do not borrow generic profile rejection."""

from __future__ import annotations

import pytest

from statewake.validation_study.metrics import run_validation_case
from statewake.validation_study.model import FaultKind


@pytest.mark.parametrize(
    "fault", ("broken_provenance_edge", "invalid_reliability_transition")
)
def test_fault_is_detected_by_its_own_validator(fault: FaultKind) -> None:
    observed = run_validation_case("tool_action", "statewake_full", (fault,))
    assert observed.injected_faults == (fault,)
    assert observed.detected_faults == (fault,)
    assert observed.profile_satisfied is True  # no generic failed chain is substituted


def test_provenance_edge_positive_and_negative_controls() -> None:
    clean = run_validation_case("tool_action", "statewake_full")
    faulty = run_validation_case(
        "tool_action", "statewake_full", ("broken_provenance_edge",)
    )
    assert clean.observed_alerts is not None
    assert faulty.observed_alerts is not None
    assert faulty.executed_checks is not None
    assert "broken_provenance_edge" not in clean.observed_alerts
    assert "broken_provenance_edge" in faulty.observed_alerts
    assert "provenance-required-edge" in faulty.executed_checks


def test_reliability_transition_positive_and_negative_controls() -> None:
    clean = run_validation_case("tool_action", "statewake_full")
    faulty = run_validation_case(
        "tool_action", "statewake_full", ("invalid_reliability_transition",)
    )
    assert clean.observed_alerts is not None
    assert faulty.observed_alerts is not None
    assert faulty.executed_checks is not None
    assert "invalid_reliability_transition" not in clean.observed_alerts
    assert "invalid_reliability_transition" in faulty.observed_alerts
    assert "transition-guard" in faulty.executed_checks


def test_other_baselines_detect_only_observable_faults() -> None:
    for fault in ("broken_provenance_edge", "invalid_reliability_transition"):
        for baseline in ("final_output_only", "conventional_logs", "structured_traces"):
            result = run_validation_case("tool_action", baseline, (fault,))
            expected = (
                (fault,)
                if baseline == "structured_traces" and fault == "broken_provenance_edge"
                else ()
            )
            assert result.detected_faults == expected
            assert result.profile_satisfied is None
