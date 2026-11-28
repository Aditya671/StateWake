"""Canonical mapping between producer contract names and claim evidence roles."""

from __future__ import annotations

PROFILE_CONTRACT_TYPES = frozenset(
    {
        "prompt",
        "retrieval",
        "policy",
        "evaluator",
        "model_invocation",
        "runtime_trace",
        "tool_call",
        "human_approval",
    }
)

_CONTRACT_ROLES = {
    "prompt": "prompt_evidence",
    "retrieval": "retrieval_evidence",
    "policy": "policy_evidence",
    "evaluator": "evaluator_evidence",
}


def evidence_role(contract_type: str) -> str:
    """Return the canonical profile role, preserving unaliased contract types."""
    return _CONTRACT_ROLES.get(contract_type, contract_type)


def contract_names(role: str) -> frozenset[str]:
    """Return both the producer name and the compatible profile role."""
    canonical = evidence_role(role)
    return frozenset(
        {
            canonical,
            *(name for name, value in _CONTRACT_ROLES.items() if value == canonical),
        }
    )
