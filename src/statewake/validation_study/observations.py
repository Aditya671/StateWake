"""Paired fixture observations and blind detectors (not live product benchmarks)."""

from __future__ import annotations

import json
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from nacl.signing import SigningKey

from statewake.adapters.content_store import ContentAddressedArtifactStore
from statewake.adapters.reliability_state import (
    JsonlReliabilityStateStore,
    parse_reliability_state_history,
)
from statewake.ai_contracts import RetrievalEvidenceContract
from statewake.ai_contracts.validation import validate_profile_contract_payload
from statewake.domain.diff import compare
from statewake.domain.provenance import ProvenanceGraph, ProvenanceNode
from statewake.domain.reliability_evidence import ReliabilityEvidenceChain
from statewake.domain.reliability_state import ReliabilityStateTransition
from statewake.domain.state import SystemState
from statewake.release_trust import (
    ArtifactDigest,
    BuildProvenance,
    ExternalEvidence,
    HumanReleaseDecision,
    ReleaseTrustBundle,
    SourceIdentity,
    release_signature_payload,
    verify_release_authenticity,
)
from statewake.services.reliability_claim_profile_service import (
    evaluate_claim_profile,
    get_builtin_claim_profile,
)
from statewake.utils.json_support import JsonObject
from statewake.validation_study.chains import chain_for_workload
from statewake.validation_study.model import BaselineMode, FaultKind, WorkloadDefinition

NOW = datetime(2026, 1, 1, tzinfo=UTC)
D = sha256(b"fixture").hexdigest()
EXPECTED = SystemState("expected", NOW, "1", "local:1", D, retrieval_digest=D)
TRUSTED_KEY = SigningKey(
    b"\x01" * 32
)  # public deterministic test key; never operational


@dataclass(frozen=True, slots=True)
class Observation:
    """One shared synthetic host execution; no injected ground-truth label."""

    output: str
    log_status: str
    trace_parent: str | None
    chain: ReliabilityEvidenceChain
    state: SystemState
    payload: JsonObject
    content_root: Path
    content_digest: str
    from_state: str
    history: bytes
    release: ReleaseTrustBundle | None
    release_root: Path


def _transition(
    from_state: str, to_state: str, *, previous: str = ""
) -> ReliabilityStateTransition:
    return ReliabilityStateTransition(
        f"fixture-{to_state}",
        "subject",
        from_state,
        to_state,
        NOW,
        "fixture-host",
        "fixture-chain",
        D,
        "reject" if to_state == "unreliable" else "accept",
        previous_transition_digest=previous,
    )


def _release(root: Path, *, unsigned: bool) -> ReleaseTrustBundle:
    root.mkdir()

    def evidence(kind: str, status: str = "present") -> ExternalEvidence:
        """Persist a synthetic release evidence artifact and bind its digest."""
        path = root / f"{kind}.json"
        path.write_bytes(kind.encode())
        return ExternalEvidence(
            kind, path.name, sha256(path.read_bytes()).hexdigest(), status, path.name
        )

    wheel = root / "fixture.whl"
    wheel.write_bytes(b"fixture package")
    bundle = ReleaseTrustBundle(
        schema_version="1",
        source=SourceIdentity("statewake-fixture", "0.0.0", "fixture", D, D),
        artifacts=(
            ArtifactDigest(
                wheel.name, sha256(wheel.read_bytes()).hexdigest(), wheel.stat().st_size
            ),
        ),
        build=BuildProvenance("fixture", "wheel", ("fixture",), {"mode": "synthetic"}),
        tests=(evidence("tests", "passed"),),
        sbom=evidence("sbom"),
        vulnerability_scan=evidence("vulnerability-scan", "passed"),
        provenance=evidence("build-provenance"),
        signature=evidence("signature"),
        human_decision=HumanReleaseDecision("fixture-reviewer", "reviewer", "pending"),
    )
    if unsigned:
        # A declared limitation is legitimate evidence, not signer authentication.
        assert bundle.signature is not None
        return replace(
            bundle,
            signature=replace(
                bundle.signature,
                status="limitation",
                limitation="fixture intentionally unsigned",
            ),
            limitations=("fixture intentionally unsigned",),
        )
    signed = TRUSTED_KEY.sign(release_signature_payload(bundle)).signature
    path = root / "signature.json"
    path.write_text(
        json.dumps({"key_id": "fixture", "signature_hex": signed.hex()}),
        encoding="utf-8",
    )
    assert bundle.signature is not None
    return replace(
        bundle,
        signature=replace(
            bundle.signature, digest=sha256(path.read_bytes()).hexdigest()
        ),
    )


def construct_observation(
    workload: WorkloadDefinition, faults: tuple[FaultKind, ...], root: Path
) -> Observation:
    """Apply fault mutations once, before any detector sees the observations."""
    omit = workload.required_ai_contracts if "omitted_evidence" in faults else ()
    if "missing_tool_authorization" in faults:
        omit = (*omit, "policy_evidence")
    chain = chain_for_workload(
        workload.workload,
        omit_contracts=omit,
        preserve_failure="recovery_without_preserved_failure" not in faults,
    )
    state = replace(
        EXPECTED,
        state_id="observed",
        model="local:2" if "wrong_model_version" in faults else EXPECTED.model,
        prompt_digest=sha256(b"changed").hexdigest()
        if "changed_prompt_template" in faults
        else EXPECTED.prompt_digest,
        retrieval_digest=sha256(b"stale").hexdigest()
        if "stale_corpus" in faults
        else EXPECTED.retrieval_digest,
    )
    payload = RetrievalEvidenceContract(
        "1",
        "fixture",
        "run",
        "corpus",
        D,
        ("doc",),
        (D,),
        "fixture",
        NOW,
        corpus_digest=state.retrieval_digest,
    ).to_dict()
    if "malformed_evidence" in faults:
        del payload["corpus_identity"]
    store = ContentAddressedArtifactStore(root / "artifacts")
    digest = store.put(b"fixture output")
    path = store.root / digest[:2] / digest[2:]
    if "modified_tool_output" in faults:
        path.write_bytes(b"modified output")
    if "partial_workspace_write" in faults:
        path.unlink()
    history_path = root / "history.jsonl"
    history = JsonlReliabilityStateStore(history_path)
    failure = history.append(_transition("unknown", "unreliable"))
    history.append(
        _transition("unreliable", "recovered", previous=failure.computed_digest)
    )
    raw_history = history_path.read_bytes()
    if "recovery_without_preserved_failure" in faults:
        raw_history = raw_history.split(b"\n", 1)[1]
    return Observation(
        "fixture response",
        "authorization_missing" if "missing_tool_authorization" in faults else "ok",
        None if "broken_provenance_edge" in faults else "input",
        chain,
        state,
        payload,
        store.root,
        digest,
        "reliable" if "invalid_reliability_transition" in faults else "unreliable",
        raw_history,
        _release(root / "release", unsigned="unsigned_release_artifact" in faults)
        if workload.workload == "release_verification"
        else None,
        root / "release",
    )


def detect(
    workload: WorkloadDefinition, mode: BaselineMode, observation: Observation
) -> tuple[tuple[FaultKind, ...], tuple[str, ...], bool | None]:
    """Run the same registered checks on clean and faulty inputs, without oracle labels.

    Baselines see only their permitted fields. The full fixture runs individual
    StateWake domain validators, not a complete live proof or authorization path.
    """
    alerts: list[FaultKind] = []
    checks = ["final-output-nonblank"]
    if not observation.output.strip():
        alerts.append("omitted_evidence")
    if mode == "final_output_only":
        return tuple(alerts), tuple(checks), None
    checks.append("host-error-status")
    if observation.log_status == "authorization_missing":
        alerts.append("missing_tool_authorization")
    if mode == "conventional_logs":
        return tuple(alerts), tuple(checks), None
    checks.append("trace-parent-present")
    if observation.trace_parent != "input":
        alerts.append("broken_provenance_edge")
    if mode == "structured_traces":
        return tuple(alerts), tuple(checks), None
    checks.extend(
        (
            "structural-claim-profile",
            "typed-retrieval-payload",
            "snapshot-diff",
            "provenance-required-edge",
            "content-address-read",
            "transition-guard",
            "hash-linked-recovery-history",
        )
    )
    evaluation = evaluate_claim_profile(
        observation.chain, get_builtin_claim_profile(workload.profile_id)
    )
    if (
        evaluation.missing_evidence
        and observation.log_status != "authorization_missing"
    ):
        alerts.append("omitted_evidence")
    try:
        validate_profile_contract_payload(observation.payload)
    except ValueError:
        alerts.append("malformed_evidence")
    fields: dict[str, FaultKind] = {
        "model": "wrong_model_version",
        "prompt_digest": "changed_prompt_template",
        "retrieval_digest": "stale_corpus",
    }
    for change in compare(EXPECTED, observation.state).state_changes:
        if change.path in fields:
            alerts.append(fields[change.path])
    graph = ProvenanceGraph(
        nodes=(
            ProvenanceNode("input", "input", D, "input"),
            ProvenanceNode(
                "output",
                "output",
                D,
                "output",
                derived_from=(observation.trace_parent,)
                if observation.trace_parent
                else (),
            ),
        ),
        required_edges=(("output", "input"),),
    )
    try:
        graph.validate_required_edges()
    except ValueError:
        alerts.append("broken_provenance_edge")
    try:
        ContentAddressedArtifactStore(observation.content_root).get(
            observation.content_digest
        )
    except FileNotFoundError:
        alerts.append("partial_workspace_write")
    except ValueError:
        alerts.append("modified_tool_output")
    try:
        _transition(observation.from_state, "recovered")
    except ValueError:
        alerts.append("invalid_reliability_transition")
    try:
        history = parse_reliability_state_history(observation.history)
        if not any(item.to_state == "unreliable" for item in history):
            alerts.append("recovery_without_preserved_failure")
    except ValueError:
        alerts.append("recovery_without_preserved_failure")
    if observation.release is not None:
        checks.append("trusted-release-signature")
        try:
            verify_release_authenticity(
                observation.release,
                observation.release_root,
                trusted_signers={"fixture": bytes(TRUSTED_KEY.verify_key)},
            )
        except ValueError:
            alerts.append("unsigned_release_artifact")
    return tuple(dict.fromkeys(alerts)), tuple(checks), evaluation.satisfied


def paired_observations(
    workload: WorkloadDefinition,
    faults: tuple[FaultKind, ...],
    modes: tuple[BaselineMode, ...],
) -> tuple[tuple[tuple[FaultKind, ...], tuple[str, ...], bool | None], ...]:
    """Replay identical observed content through each comparison detector."""
    with TemporaryDirectory(prefix="statewake-study-") as temp:
        observation = construct_observation(workload, faults, Path(temp))
        return tuple(detect(workload, mode, observation) for mode in modes)
