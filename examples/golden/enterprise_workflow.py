"""Executable local support-policy workflow with receipt-bound failure and retry."""

from __future__ import annotations

import json
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from pathlib import Path

from statewake import (
    build_evidence_chain,
    build_release_proof,
    evaluate_claim_profile_with_workspace,
    get_builtin_claim_profile,
    load_evidence_chain,
    read_reliability_state,
    verify_evidence_chain,
    verify_outcome,
    write_evidence_chain,
    write_outcome_attestation,
)
from statewake.adapters.reliability_attestation import (
    JsonlReliabilityOutcomeAttestationStore,
)
from statewake.adapters.reliability_state import JsonlReliabilityStateStore
from statewake.ai_contracts import (
    ModelInvocationContract,
    PromptEvidenceContract,
    RetrievalEvidenceContract,
    RuntimeTraceContract,
)
from statewake.ai_contracts.base import canonical_json_bytes
from statewake.domain.provenance import ProvenanceGraph, ProvenanceNode
from statewake.domain.reliability_evidence import ReliabilityEvidenceChain
from statewake.integrations import capture_contract
from statewake.integrations.base import ContractCaptureResult
from statewake.services.reliability_attestation_service import (
    attest_reliability_outcome,
)
from statewake.services.reliability_proof_bundle_service import (
    verify_reliability_proof_bundle,
)
from statewake.services.reliability_state_service import transition_reliability_state
from statewake.workspace import StateWakeWorkspace, WorkspaceRecordQuery

NOW = datetime(2026, 1, 1, tzinfo=UTC)
SUBJECT = "support-ticket-014"
PRODUCER = "local-support-workflow"
PROFILE = get_builtin_claim_profile("rag_answer_verified.v1")


def _digest(data: bytes) -> str:
    return sha256(data).hexdigest()


def _write(path: Path, value: object) -> Path:
    path.write_text(json.dumps(value, sort_keys=True), encoding="utf-8")
    return path


def _execute(
    root: Path,
    workspace: StateWakeWorkspace,
    *,
    retry: bool,
    predecessor: ReliabilityEvidenceChain | None = None,
) -> tuple[ReliabilityEvidenceChain, Path, str, str]:
    """Execute actual local retrieval and answer routing, then capture those observations."""
    run_id = "support-retry" if retry else "support-initial"
    when = NOW + timedelta(seconds=int(retry))
    query = b"Can I return an unopened item after 10 days?"
    prompt = b"Answer only from the current local return-policy corpus."
    # Initial dependency failure is real: the local corpus file has not been restored.
    corpus = root.parent / "return-policy.json"
    document = (
        json.loads(corpus.read_text(encoding="utf-8")) if corpus.exists() else None
    )
    answer = (
        "eligible: route to return desk"
        if document and document["return_days"] >= 10
        else "review: policy unavailable"
    )
    events: list[ContractCaptureResult] = [
        capture_contract(
            PromptEvidenceContract(
                "1",
                PRODUCER,
                run_id,
                "local-host",
                when,
                rendered_prompt_digest=_digest(prompt),
            )
        ),
        capture_contract(
            ModelInvocationContract(
                "1",
                PRODUCER,
                run_id,
                "local",
                "deterministic-policy-router",
                {},
                _digest(query),
                _digest(answer.encode()),
                when,
                model_version="1",
            )
        ),
        capture_contract(
            RuntimeTraceContract(
                "1", PRODUCER, run_id, "local", SUBJECT, run_id, when, when
            )
        ),
    ]
    if document is not None:
        raw = corpus.read_bytes()
        events.append(
            capture_contract(
                RetrievalEvidenceContract(
                    "1",
                    PRODUCER,
                    run_id,
                    "return-policy",
                    _digest(query),
                    ("return-policy",),
                    (_digest(raw),),
                    "local-policy-record",
                    when,
                    corpus_digest=_digest(raw),
                    corpus_snapshot_id=str(document["version"]),
                )
            )
        )
    root.mkdir()
    run = _write(
        root / "run.json",
        {
            "run_id": run_id,
            "subject": SUBJECT,
            "prior_chain_digest": predecessor.digest() if predecessor else None,
        },
    )
    state = _write(
        root / "state.json",
        {
            "state_id": run_id,
            "output": answer,
            "corpus_available": document is not None,
        },
    )
    nodes = [
        ProvenanceNode("run", "run", _digest(run.read_bytes()), run_id, path=run.name),
        ProvenanceNode(
            "state", "state", _digest(state.read_bytes()), run_id, ("run",), state.name
        ),
    ]
    paths: list[Path] = []
    receipts: dict[str, Path] = {}
    for index, event in enumerate(events):
        record = event.persist(workspace)
        workspace.verify(record)
        path = root / f"contract-{index}.json"
        path.write_bytes(canonical_json_bytes(event.payload))
        receipt_path = _write(root / f"receipt-{index}.json", record.receipt.to_dict())
        paths.append(path)
        receipts[path.name] = receipt_path
        nodes.append(
            ProvenanceNode(
                f"evidence-{index}",
                "evidence",
                record.artifact_digest,
                record.receipt_id,
                ("run",),
                path.name,
            )
        )
    rec = recovery = None
    if predecessor and document is not None:
        rec = _write(
            root / "reconciliation.json",
            {
                "reconciliation_id": "support-reconciled",
                "status": "recovered",
                "failed_chain": predecessor.digest(),
                "answer": answer,
            },
        )
        recovery = _write(
            root / "recovery.json",
            {
                "recovery_id": "support-restored",
                "occurred_at": when.isoformat(),
                "impact_id": SUBJECT,
                "source_reconciliation_id": "support-reconciled",
                "actor": "local-host",
                "approved": True,
                "status": "applied",
                "steps": [
                    {
                        "step_id": "restore",
                        "target": "return-policy",
                        "action": "restore-local-corpus",
                        "status": "applied",
                        "reason": "initial lookup failed",
                    }
                ],
                "reason": "local test operator restored corpus and reran policy lookup",
            },
        )
        nodes.extend(
            (
                ProvenanceNode(
                    "reconciliation",
                    "reconciliation",
                    _digest(rec.read_bytes()),
                    "support-reconciled",
                    ("run",),
                    rec.name,
                ),
                ProvenanceNode(
                    "recovery",
                    "recovery",
                    _digest(recovery.read_bytes()),
                    "support-restored",
                    ("reconciliation",),
                    recovery.name,
                ),
            )
        )
    graph = ProvenanceGraph(
        tuple(nodes),
        tuple((node.node_id, parent) for node in nodes for parent in node.derived_from),
    )
    provenance = _write(root / "provenance.json", graph.to_dict())
    integrity = _write(
        root / "integrity.json",
        {"verified_contracts": [event.digest for event in events]},
    )
    # Host decision follows the actual dependency result; the independent profile checks it.
    chain = build_evidence_chain(
        run_id=run_id,
        run_path=run,
        state_id=run_id,
        state_path=state,
        evidence_paths=tuple(paths),
        provenance_path=provenance,
        integrity_proof_path=integrity,
        evidence_receipt_paths=receipts,
        reliability_state="recovered" if recovery else "unreliable",
        reconciliation_state="recovered" if recovery else "verified",
        reconciliation_path=rec,
        recovery_path=recovery,
        decision="accept" if recovery else "reject",
        rationale=(answer,),
    )
    verify_evidence_chain(chain, root=root)
    evaluation = evaluate_claim_profile_with_workspace(chain, PROFILE, workspace)
    if evaluation.satisfied != (document is not None):
        raise AssertionError(
            f"unexpected persisted profile outcome: {evaluation.to_dict()}"
        )
    chain_path = root / "chain.json"
    write_evidence_chain(chain, chain_path)
    return chain, chain_path, record.receipt_id, answer


def run_workflow(root: Path) -> dict[str, object]:
    """Run failure, workspace reopen, retry, durable recovery and portable proof."""
    history_path = root / "history.jsonl"
    history = JsonlReliabilityStateStore(history_path)
    attestation_store = JsonlReliabilityOutcomeAttestationStore(
        root / "attestations.jsonl"
    )
    with StateWakeWorkspace.open(root / "workspace") as workspace:
        failed, failed_path, _, failed_answer = _execute(
            root / "failed", workspace, retry=False
        )
        first = transition_reliability_state(
            SUBJECT,
            failed,
            store=history,
            actor=PRODUCER,
            occurred_at=NOW,
            evidence_root=failed_path.parent,
        )
        failed_attestation = attest_reliability_outcome(
            failed, first, actor=PRODUCER, store=attestation_store, occurred_at=NOW
        )
        write_outcome_attestation(
            failed_attestation, root / "failed" / "attestation.json"
        )
    if read_reliability_state(SUBJECT, history_path=history_path).state != "unreliable":
        raise AssertionError("failed attempt was not durable")
    _write(root / "return-policy.json", {"version": "1", "return_days": 30})
    with StateWakeWorkspace.open(root / "workspace") as workspace:
        chain, chain_path, receipt_id, answer = _execute(
            root / "retry", workspace, retry=True, predecessor=failed
        )
        borrowed = replace(chain, run=replace(chain.run, identity=failed.run.identity))
        if evaluate_claim_profile_with_workspace(
            borrowed, PROFILE, workspace
        ).satisfied:
            raise AssertionError("cross-run evidence accepted")
        stored_records = len(workspace.query(WorkspaceRecordQuery(limit=100)).records)
    now = NOW + timedelta(seconds=1)
    transition = transition_reliability_state(
        SUBJECT,
        chain,
        store=history,
        actor=PRODUCER,
        occurred_at=now,
        evidence_root=chain_path.parent,
    )
    attestation = attest_reliability_outcome(
        chain, transition, actor=PRODUCER, store=attestation_store, occurred_at=now
    )
    attestation_path = chain_path.parent / "attestation.json"
    write_outcome_attestation(attestation, attestation_path)
    outcome = verify_outcome(
        attestation,
        load_evidence_chain(chain_path),
        subject_id=SUBJECT,
        history_path=history_path,
        evidence_root=chain_path.parent,
    )
    proof_path = root / "proof.zip"
    _, report, evaluation = build_release_proof(
        attestation_path=attestation_path,
        evidence_chain_path=chain_path,
        history_path=history_path,
        evidence_root=chain_path.parent,
        output=proof_path,
        profile=PROFILE,
        report_path=root / "verification.json",
    )
    offline, _ = verify_reliability_proof_bundle(proof_path)
    source = chain_path.parent / "contract-0.json"
    original = source.read_bytes()
    source.write_bytes(original + b"tampered")
    try:
        verify_evidence_chain(chain, root=chain_path.parent)
    except ValueError:
        tamper_rejected = True
    else:
        tamper_rejected = False
    finally:
        source.write_bytes(original)
    return {
        "chain_verified": report.verified and evaluation.satisfied,
        "outcome_verified": outcome.verified,
        "proof_bundle_verified": offline.verified,
        "tamper_rejected": tamper_rejected,
        "receipt_id": receipt_id,
        "failed_answer": failed_answer,
        "retry_answer": answer,
        "states": [entry.to_state for entry in history.read(SUBJECT)],
        "records_after_restart": stored_records,
        "assurance_level": evaluation.assurance_level,
        "cross_run_rejected": True,
        "authorization": False,
    }
