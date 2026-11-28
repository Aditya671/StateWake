"""Metrics and case execution for the Phase 7 comparative validation study."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable

from statewake.validation_study.faults import FAULTS
from statewake.validation_study.model import (
    BaselineMode,
    ComparativeValidationStudy,
    FaultKind,
    StudyMetrics,
    ValidationBaseline,
    ValidationCaseResult,
    WorkloadDefinition,
    WorkloadKind,
    canonical_digest,
)
from statewake.validation_study.observations import paired_observations
from statewake.validation_study.workloads import BASELINES, WORKLOADS

_BASELINE_EXTRA_PROPERTIES: dict[BaselineMode, tuple[str, ...]] = {
    "final_output_only": (),
    "conventional_logs": (),
    "structured_traces": (),
    "statewake_full": (
        "actor_identity_reference",
        "actor_role",
        "approval_basis_digest",
        "approval_scope",
        "approval_timestamp",
        "citation_boundary",
        "evidence_contract",
        "failure_record",
        "human_release_decision",
        "lock_status",
        "package_digest",
        "post_recovery_state",
        "profile_result",
        "recovery_action",
        "retrieval_chunk_digest",
        "retrieval_corpus_identity",
        "release_limitation",
        "side_effect_classification",
        "test_result",
        "tool_authorization",
        "tool_input_digest",
        "tool_output_digest",
        "tool_schema_version",
    ),
}


def _baseline(mode: BaselineMode) -> ValidationBaseline:
    """Return one baseline descriptor by mode."""
    for baseline in BASELINES:
        if baseline.mode == mode:
            return baseline
    raise KeyError(f"unknown baseline: {mode}")


def _workload(kind: WorkloadKind) -> WorkloadDefinition:
    """Return one workload descriptor by kind."""
    for workload in WORKLOADS:
        if workload.workload == kind:
            return workload
    raise KeyError(f"unknown workload: {kind}")


def _checkable(workload: WorkloadDefinition, mode: BaselineMode) -> tuple[str, ...]:
    """Return target properties checkable by the supplied baseline."""
    baseline = _baseline(mode)
    supported = set(baseline.captured_properties) | set(
        _BASELINE_EXTRA_PROPERTIES[mode]
    )
    return tuple(item for item in workload.target_properties if item in supported)


def _paired_cases(
    workload: WorkloadKind,
    faults: tuple[FaultKind, ...],
    modes: tuple[BaselineMode, ...],
) -> tuple[ValidationCaseResult, ...]:
    definition = _workload(workload)
    observed = paired_observations(definition, faults, modes)
    return tuple(
        ValidationCaseResult(
            workload=workload,
            baseline=mode,
            injected_faults=faults,
            target_properties=definition.target_properties,
            checkable_properties=_checkable(definition, mode),
            detected_faults=tuple(fault for fault in faults if fault in alerts),
            false_positive=not faults and bool(alerts),
            profile_satisfied=profile,
            notes=(
                "paired deterministic fixture; detectors receive observations, not oracle fault labels",
                "profile satisfaction is structural, not content-backed authorization",
                "declared checkability is not executed verification coverage",
            ),
            observed_alerts=alerts,
            executed_checks=checks,
        )
        for mode, (alerts, checks, profile) in zip(modes, observed, strict=True)
    )


def run_validation_case(
    workload: WorkloadKind, baseline: BaselineMode, faults: Iterable[FaultKind] = ()
) -> ValidationCaseResult:
    """Run the paired observation protocol for one selected baseline."""
    return _paired_cases(workload, tuple(faults), (baseline,))[0]


def aggregate_metrics(
    cases: Iterable[ValidationCaseResult],
) -> tuple[StudyMetrics, ...]:
    """Aggregate deterministic study metrics by baseline."""
    grouped: dict[BaselineMode, list[ValidationCaseResult]] = defaultdict(list)
    for case in cases:
        grouped[case.baseline].append(case)
    metrics: list[StudyMetrics] = []
    for baseline in sorted(grouped):
        group = grouped[baseline]
        injected_fault_count = sum(len(case.injected_faults) for case in group)
        detected_fault_count = sum(len(case.detected_faults) for case in group)
        valid_cases = [case for case in group if not case.injected_faults]
        metrics.append(
            StudyMetrics(
                baseline=baseline,
                case_count=len(group),
                injected_fault_count=injected_fault_count,
                detected_fault_count=detected_fault_count,
                valid_case_count=len(valid_cases),
                false_positive_count=sum(case.false_positive for case in valid_cases),
                target_property_count=sum(
                    len(case.target_properties) for case in group
                ),
                checkable_property_count=sum(
                    len(case.checkable_properties) for case in group
                ),
            )
        )
    return tuple(metrics)


def run_comparative_validation_study() -> ComparativeValidationStudy:
    """Run the fixed Phase 7 comparison matrix over fixture workloads and faults."""
    selected_faults: dict[WorkloadKind, tuple[FaultKind, ...]] = {
        "rag_answer": (
            "omitted_evidence",
            "malformed_evidence",
            "stale_corpus",
            "wrong_model_version",
            "changed_prompt_template",
        ),
        "tool_action": (
            "missing_tool_authorization",
            "modified_tool_output",
            "broken_provenance_edge",
        ),
        "incident_recovery": (
            "invalid_reliability_transition",
            "partial_workspace_write",
            "recovery_without_preserved_failure",
        ),
        "release_verification": ("unsigned_release_artifact",),
        "human_approval_workflow": ("omitted_evidence",),
    }
    cases: list[ValidationCaseResult] = []
    modes = tuple(baseline.mode for baseline in BASELINES)
    for workload in WORKLOADS:
        for faults in ((), *((fault,) for fault in selected_faults[workload.workload])):
            cases.extend(_paired_cases(workload.workload, faults, modes))
    metrics = aggregate_metrics(cases)
    study_seed = {
        "baselines": [baseline.mode for baseline in BASELINES],
        "workloads": [workload.workload for workload in WORKLOADS],
        "faults": [fault.kind for fault in FAULTS],
        "protocol": "paired-observation-v2",
        "matrix": selected_faults,
    }
    return ComparativeValidationStudy(
        study_id=f"paired-v2-{canonical_digest(study_seed)[:12]}",
        baselines=BASELINES,
        workloads=WORKLOADS,
        faults=FAULTS,
        cases=tuple(cases),
        metrics=metrics,
        limitations=(
            "Paired deterministic fixtures with output, log, trace and StateWake domain detectors; not production comparisons.",
            "The historical verification_coverage field measures declared checkability, not executed verification.",
            "Final output cannot expose most catalogued evidence faults; non-detection is not proof of system correctness.",
            "Content-store loss models a missing persisted artifact, not full interrupted workspace transaction qualification.",
            "Structural claim fixtures do not establish content-backed authorization; signer authentication uses a public fixture key.",
            "Drift detectors compare against fixture-defined expected configuration; no independent live source truth is inferred.",
            "Metrics are scoped to these workloads and injected faults only.",
            "Human reconstruction-time measurement requires a separate timed study.",
        ),
    )
