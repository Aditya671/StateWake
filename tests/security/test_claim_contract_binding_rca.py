"""Independent controls for receipt-bound profile resolution and assurance."""

from __future__ import annotations

import json
from dataclasses import replace
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from typing import TypedDict

import pytest

from statewake import (
    build_reliability_decision_basis,
    evaluate_claim_profile,
    evaluate_claim_profile_with_sources,
    evaluate_claim_profile_with_workspace,
    get_builtin_claim_profile,
)
from statewake.ai_contracts import (
    EvaluatorEvidenceContract,
    HumanApprovalContract,
    ModelInvocationContract,
    PolicyEvidenceContract,
    PromptEvidenceContract,
    RetrievalEvidenceContract,
    RuntimeTraceContract,
    ToolCallContract,
)
from statewake.ai_contracts.base import canonical_json_bytes, sha256_hex
from statewake.domain.reliability_evidence import EvidenceReference
from statewake.integrations import capture_contract, profile_evidence_reference
from statewake.integrations.base import ContractCaptureResult
from statewake.validation_study.chains import chain_for_workload
from statewake.workspace import StateWakeWorkspace

NOW = datetime(2026, 1, 1, tzinfo=UTC)
D = "1" * 64
RUN = "run-1"


class _CaptureBase(TypedDict):
    contract_version: str
    producer_id: str
    run_id: str
    captured_at: datetime


def captures() -> tuple[ContractCaptureResult, ...]:
    base: _CaptureBase = {
        "contract_version": "1",
        "producer_id": "host",
        "run_id": RUN,
        "captured_at": NOW,
    }
    return tuple(
        capture_contract(contract)
        for contract in (
            PromptEvidenceContract(**base, source="host", rendered_prompt_digest=D),
            ModelInvocationContract(
                **base,
                provider="local",
                model_name="fixture",
                parameters={},
                request_digest=D,
                response_digest=D,
                model_version="1",
            ),
            RetrievalEvidenceContract(
                **base,
                corpus_identity="kb",
                query_digest=D,
                retrieved_item_ids=("doc",),
                chunk_digests=(D,),
                citation_boundary="host",
                corpus_snapshot_id="1",
            ),
            RuntimeTraceContract(
                **base,
                framework="local",
                trace_id="trace",
                span_id="span",
                started_at=NOW,
            ),
            PolicyEvidenceContract(
                **base,
                policy_id="policy",
                policy_version="1",
                decision="allow",
                rationale_digest=D,
                residual_risk="bounded",
            ),
            EvaluatorEvidenceContract(
                **base,
                evaluator_id="eval",
                evaluator_version="1",
                metric_version="1",
                metric_values={"score": 1},
                thresholds={"score": 1},
                dataset_identity="fixture",
                evaluator_limitations="fixture",
            ),
            ToolCallContract(
                **base,
                tool_name="read",
                schema_version="1",
                input_digest=D,
                output_digest=D,
                execution_status="success",
                side_effect_classification="none",
            ),
            HumanApprovalContract(
                **base,
                actor_identity_ref="reviewer",
                role="reviewer",
                approval_action="approved",
                approval_basis_digest=D,
                scope="fixture",
            ),
        )
    )


def _chain(refs: tuple[EvidenceReference, ...]):  # type: ignore[no-untyped-def]
    chain = chain_for_workload("incident_recovery")
    return replace(chain, run=replace(chain.run, identity=RUN), evidence=refs)


@pytest.mark.parametrize(
    "profile_id",
    (
        "rag_answer_verified.v1",
        "tool_action_authorized.v1",
        "model_invocation_reconstructable.v1",
        "human_approval_recorded.v1",
        "incident_recovery_verified.v1",
        "release_evidence_complete.v1",
        "ai_decision_with_limitations.v1",
        "policy_reverification_required.v1",
    ),
)
def test_all_profiles_on_actual_persisted_contracts(
    tmp_path: Path, profile_id: str
) -> None:
    events = captures()
    refs = tuple(profile_evidence_reference(event) for event in events)
    with StateWakeWorkspace.open(tmp_path / "workspace") as workspace:
        for event in events:
            event.persist(workspace)
    with StateWakeWorkspace.open(tmp_path / "workspace") as workspace:
        chain = _chain(refs)
        profile = get_builtin_claim_profile(profile_id)
        if profile_id == "ai_decision_with_limitations.v1":
            chain = replace(chain, decision="review")
        elif profile_id == "policy_reverification_required.v1":
            chain = replace(
                chain,
                decision="review",
                reliability_state="degraded",
                reconciliation_state="stale",
                verification_status="failed",
            )
        result = evaluate_claim_profile_with_workspace(chain, profile, workspace)
        assert result.assurance_level == "workspace_contracts"
        if profile_id == "policy_reverification_required.v1":
            # The built-in profile still requires verified chain state; stale state blocks acceptance.
            assert not result.satisfied and result.decision == "requires_reverification"
            assert (
                "resolved-ai-contract:policy_evidence" not in result.failed_conditions
            )
        else:
            assert result.satisfied, result.failed_conditions
        mismatch = replace(chain, run=replace(chain.run, identity="unrelated"))
        rejected = evaluate_claim_profile_with_workspace(mismatch, profile, workspace)
        assert not rejected.satisfied
        assert rejected.decision in {"rejected", "requires_reverification"}


def test_content_backed_basis_rejects_missing_or_wrong_run(tmp_path: Path) -> None:
    events = captures()
    chain = _chain(tuple(profile_evidence_reference(e) for e in events))
    profile = get_builtin_claim_profile("rag_answer_verified.v1")
    assert (
        build_reliability_decision_basis(chain, profile).assurance_level == "structural"
    )
    with StateWakeWorkspace.open(tmp_path / "workspace") as workspace:
        with pytest.raises(ValueError, match="claim profile was not satisfied"):
            build_reliability_decision_basis(chain, profile, workspace=workspace)
        for event in events:
            event.persist(workspace)
        basis = build_reliability_decision_basis(chain, profile, workspace=workspace)
        assert basis.assurance_level == "workspace_contracts"
        assert type(basis).from_dict(basis.to_dict()) == basis
        with pytest.raises(ValueError, match="claim profile was not satisfied"):
            build_reliability_decision_basis(
                replace(chain, run=replace(chain.run, identity="unrelated")),
                profile,
                workspace=workspace,
            )


def test_malformed_and_forged_producer_cannot_satisfy(tmp_path: Path) -> None:
    event = captures()[2]
    profile = get_builtin_claim_profile("rag_answer_verified.v1")
    profile = replace(profile, required_ai_contract_types=("retrieval_evidence",))
    for malformed in (False, True):
        with StateWakeWorkspace.open(tmp_path / f"workspace-{malformed}") as workspace:
            payload = dict(event.payload)
            if malformed:
                del payload["corpus_identity"]
            raw = canonical_json_bytes(payload)
            digest = sha256_hex(raw)
            identity = f"ai-contract:retrieval:{RUN}:{digest[:16]}"
            workspace.ingest(
                raw,
                producer_type="statewake-integration",
                producer_id="host" if malformed else "impostor",
                source_ref=f"ai-contract:retrieval:{digest}",
                run_id=RUN,
                captured_at=NOW,
                metadata={
                    "contract_type": "retrieval",
                    "evidence_id": identity,
                    "evidence_digest": digest,
                },
            )
            ref = EvidenceReference("ai-contract:retrieval_evidence", identity, digest)
            chain = _chain((ref,))
            assert evaluate_claim_profile(chain, profile).satisfied
            assert not evaluate_claim_profile_with_workspace(
                chain, profile, workspace
            ).satisfied


def test_portable_receipt_content_not_reference_only(tmp_path: Path) -> None:
    profile = get_builtin_claim_profile("rag_answer_verified.v1")
    events = captures()[:3]
    source_root = tmp_path / "sources"
    source_root.mkdir()
    refs = []
    with StateWakeWorkspace.open(tmp_path / "workspace") as workspace:
        for index, event in enumerate(events):
            record = event.persist(workspace)
            source = source_root / f"contract-{index}.json"
            source.write_bytes(canonical_json_bytes(event.payload))
            receipt = source_root / f"receipt-{index}.json"
            receipt.write_text(json.dumps(record.receipt.to_dict()), encoding="utf-8")
            refs.append(
                EvidenceReference(
                    "evidence",
                    record.receipt_id,
                    record.artifact_digest,
                    source.name,
                    record.receipt.receipt_reference(source=receipt.name),
                )
            )

    def sourced(ref: EvidenceReference) -> EvidenceReference:
        path = source_root / f"{ref.kind}.json"
        path.write_text(json.dumps({"identity": ref.identity}), encoding="utf-8")
        return replace(
            ref, source=path.name, digest=sha256(path.read_bytes()).hexdigest()
        )

    base = _chain(tuple(refs))
    chain = replace(
        base,
        run=sourced(base.run),
        state=sourced(base.state),
        provenance=sourced(base.provenance),
        integrity=sourced(base.integrity),
        recovery_ref=None,
        reconciliation_ref=None,
        attestation_ref=None,
        decision_basis_ref=None,
    )
    assert not evaluate_claim_profile(
        chain, profile
    ).satisfied  # receipts require resolution
    with pytest.raises(ValueError, match="local sources"):
        evaluate_claim_profile_with_sources(
            replace(chain, run=replace(chain.run, source=None)),
            profile,
            root=source_root,
        )
    checked = evaluate_claim_profile_with_sources(chain, profile, root=source_root)
    assert checked.satisfied and checked.assurance_level == "verified_sources"
    (source_root / "contract-0.json").write_bytes(b"tamper")
    with pytest.raises(ValueError, match="digest mismatch"):
        evaluate_claim_profile_with_sources(chain, profile, root=source_root)


def test_receipt_backed_ai_release_proof_round_trip(tmp_path: Path) -> None:
    """Exercise actual receipt capture, portable chain, history and offline proof."""
    from statewake.adapters.reliability_attestation import (
        JsonlReliabilityOutcomeAttestationStore,
    )
    from statewake.adapters.reliability_state import JsonlReliabilityStateStore
    from statewake.services.release_proof_service import build_release_proof
    from statewake.services.reliability_attestation_service import (
        attest_reliability_outcome,
        write_reliability_outcome_attestation,
    )
    from statewake.services.reliability_evidence_service import (
        load_reliability_evidence_chain,
        write_reliability_evidence_chain,
    )
    from statewake.services.reliability_proof_bundle_service import (
        verify_reliability_proof_bundle,
    )
    from statewake.services.reliability_state_service import (
        transition_reliability_state,
    )
    from tests.support.reliability_proof import (
        _refresh_lineage_graph,
        prepare_reliability_proof_fixture,
    )

    root = tmp_path / "proof"
    root.mkdir()
    _, original_chain, _ = prepare_reliability_proof_fixture(root)
    base = load_reliability_evidence_chain(original_chain)
    refs = []
    with StateWakeWorkspace.open(tmp_path / "workspace") as workspace:
        for index, event in enumerate(captures()[:3]):
            record = event.persist(workspace)
            source = root / f"contract-{index}.json"
            source.write_bytes(canonical_json_bytes(event.payload))
            receipt = root / f"receipt-{index}.json"
            receipt.write_text(json.dumps(record.receipt.to_dict()), encoding="utf-8")
            refs.append(
                EvidenceReference(
                    "evidence",
                    record.receipt_id,
                    record.artifact_digest,
                    source.name,
                    record.receipt.receipt_reference(source=receipt.name),
                )
            )
    profile = get_builtin_claim_profile("rag_answer_verified.v1")
    # The generic reference-only chain cannot satisfy the selected AI claim.
    with pytest.raises(ValueError, match="claim profile was not satisfied"):
        build_release_proof(
            attestation_path=root / "attestation.json",
            evidence_chain_path=original_chain,
            history_path=root / "history.jsonl",
            evidence_root=root,
            output=root / "rejected.zip",
            profile=profile,
        )
    assert not (root / "rejected.zip").exists()
    chain = _refresh_lineage_graph(root, replace(base, evidence=tuple(refs)))
    chain_path = root / "typed-chain.json"
    write_reliability_evidence_chain(chain, chain_path)
    history_path = root / "typed-history.jsonl"
    transition = transition_reliability_state(
        "subject",
        chain,
        store=JsonlReliabilityStateStore(history_path),
        actor="host",
        occurred_at=NOW,
        evidence_root=root,
    )
    attestation = attest_reliability_outcome(
        chain,
        transition,
        actor="host",
        store=JsonlReliabilityOutcomeAttestationStore(
            root / "typed-attestations.jsonl"
        ),
        occurred_at=NOW,
    )
    attestation_path = root / "typed-attestation.json"
    write_reliability_outcome_attestation(attestation, attestation_path)
    output = root / "typed-proof.zip"
    _, report, evaluation = build_release_proof(
        attestation_path=attestation_path,
        evidence_chain_path=chain_path,
        history_path=history_path,
        evidence_root=root,
        output=output,
        profile=profile,
    )
    assert report.verified and evaluation.satisfied
    assert evaluation.assurance_level == "verified_sources"
    assert evaluation.to_dict()["authorization"] is False
    offline, _ = verify_reliability_proof_bundle(output)
    assert offline.verified
