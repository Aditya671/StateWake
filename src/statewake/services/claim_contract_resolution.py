"""Canonical receipt and typed AI evidence binding for claim evaluation."""

from __future__ import annotations

from datetime import datetime
from hashlib import sha256

from statewake.ai_contracts.roles import contract_names
from statewake.ai_contracts.validation import validate_profile_contract_payload
from statewake.domain.evidence_receipt import ExternalEvidenceReceipt
from statewake.domain.reliability_evidence import EvidenceReference
from statewake.utils.json_support import loads_object, require_string


def verify_claim_contract(
    reference: EvidenceReference,
    receipt: ExternalEvidenceReceipt,
    raw: bytes,
    *,
    run_id: str,
    role: str,
    provenance: EvidenceReference | None = None,
) -> None:
    """Reject inconsistent run, producer, role, occurrence, digest or typed shape.

    A receipt establishes a captured occurrence, not a producer's honesty or
    authority. Cross-run evidence requires a separate authoritative lineage
    contract; an asserted parent/retry field alone cannot authorize it here.
    """
    if receipt.producer_type != "statewake-integration" or receipt.run_id != run_id:
        raise ValueError("claim receipt is not bound to the requested run")
    if receipt.provenance_ref is not None and (
        provenance is None
        or receipt.provenance_ref.kind != provenance.kind
        or receipt.provenance_ref.identity != provenance.identity
        or receipt.provenance_ref.digest != provenance.digest
    ):
        raise ValueError("claim receipt provenance is not bound to the chain")
    kind = receipt.metadata.get("contract_type")
    if kind not in contract_names(role):
        raise ValueError("claim contract role mismatch")
    digest = sha256(raw).hexdigest()
    if (
        digest != reference.digest
        or digest != receipt.artifact_digest
        or len(raw) != receipt.artifact_size
        or receipt.metadata.get("evidence_digest") != digest
        or receipt.source_ref != f"ai-contract:{kind}:{digest}"
    ):
        raise ValueError("claim artifact binding mismatch")
    identity = f"ai-contract:{kind}:{run_id}:{digest[:16]}"
    if receipt.metadata.get("evidence_id") != identity:
        raise ValueError("claim contract identity mismatch")
    if reference.receipt_ref is not None:
        if (
            reference.identity != receipt.receipt_id
            or reference.receipt_ref.identity != receipt.receipt_id
            or reference.receipt_ref.digest != receipt.digest
        ):
            raise ValueError("claim receipt reference mismatch")
    elif reference.identity != identity:
        raise ValueError("claim reference identity mismatch")
    payload = loads_object(raw, field="ai_contract")
    validate_profile_contract_payload(payload)
    if (
        payload.get("contract_type") != kind
        or payload.get("run_id") != run_id
        or payload.get("producer_id") != receipt.producer_id
        or datetime.fromisoformat(
            require_string(payload.get("captured_at"), field="captured_at").replace(
                "Z", "+00:00"
            )
        )
        != receipt.captured_at
    ):
        raise ValueError("claim contract payload is not bound to receipt")
