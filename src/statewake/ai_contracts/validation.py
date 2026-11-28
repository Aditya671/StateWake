"""Validation helpers for serialized AI evidence contracts."""

from __future__ import annotations

from collections.abc import Mapping

from statewake.ai_contracts.base import AI_CONTRACT_SCHEMA_VERSION
from statewake.utils.json_support import JsonValue

REQUIRED_BASE_FIELDS = frozenset(
    {
        "schema_version",
        "contract_type",
        "contract_version",
        "producer_id",
        "run_id",
        "captured_at",
    }
)


def validate_contract_payload(payload: Mapping[str, JsonValue]) -> None:
    """Validate the common serialized shape shared by all AI contracts."""
    missing = sorted(REQUIRED_BASE_FIELDS - payload.keys())
    if missing:
        raise ValueError("AI contract payload missing: " + ", ".join(missing))
    if payload["schema_version"] != AI_CONTRACT_SCHEMA_VERSION:
        raise ValueError("unsupported AI contract schema_version.")
    for field_name in ("contract_type", "contract_version", "producer_id", "run_id"):
        value = payload[field_name]
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field_name} must be a non-blank string.")


def validate_profile_contract_payload(payload: Mapping[str, JsonValue]) -> None:
    """Reconstruct supported profile contracts from their canonical serialized shape.

    Common fields alone are insufficient evidence of a typed contract. Reuse the
    producer domain constructors and require an exact canonical round-trip.
    """
    from dataclasses import MISSING, fields
    from datetime import datetime
    from typing import Any

    from statewake.ai_contracts.evaluator import EvaluatorEvidenceContract
    from statewake.ai_contracts.human import HumanApprovalContract
    from statewake.ai_contracts.model import ModelInvocationContract
    from statewake.ai_contracts.policy import PolicyEvidenceContract
    from statewake.ai_contracts.prompt import PromptEvidenceContract
    from statewake.ai_contracts.retrieval import RetrievalEvidenceContract
    from statewake.ai_contracts.runtime import RuntimeTraceContract
    from statewake.ai_contracts.tool import ToolCallContract

    validate_contract_payload(payload)
    constructors: dict[str, Any] = {
        "prompt": PromptEvidenceContract,
        "retrieval": RetrievalEvidenceContract,
        "model_invocation": ModelInvocationContract,
        "policy": PolicyEvidenceContract,
        "evaluator": EvaluatorEvidenceContract,
        "runtime_trace": RuntimeTraceContract,
        "tool_call": ToolCallContract,
        "human_approval": HumanApprovalContract,
    }
    kind = str(payload["contract_type"])
    if kind not in constructors:
        raise ValueError("unsupported profile contract type")
    kwargs: dict[str, Any] = {}
    for key, value in payload.items():
        if key in {"schema_version", "contract_type"}:
            continue
        if key in {"captured_at", "started_at", "ended_at"}:
            if value is None and key == "ended_at":
                kwargs[key] = None
                continue
            if not isinstance(value, str):
                raise ValueError(f"{key} must be a timestamp string")
            kwargs[key] = datetime.fromisoformat(value.replace("Z", "+00:00"))
        elif key in {"retrieved_item_ids", "chunk_digests"}:
            if not isinstance(value, list) or not all(
                isinstance(item, str) for item in value
            ):
                raise ValueError(f"{key} must be a string array")
            kwargs[key] = value
        elif key in {
            "metadata",
            "parameters",
            "ranking_metadata",
            "metric_values",
            "thresholds",
        }:
            if not isinstance(value, dict):
                raise ValueError(f"{key} must be an object")
            kwargs[key] = value
        else:
            if value is not None and not isinstance(value, str):
                raise ValueError(f"{key} must be a string")
            kwargs["schema_version" if key == "tool_schema_version" else key] = value
    try:
        for field in fields(constructors[kind]):
            if (
                field.default is MISSING
                and field.default_factory is MISSING
                and kwargs.get(field.name) is None
            ):
                raise ValueError(f"{field.name} must not be missing or null")
        contract = constructors[kind](**kwargs)
        reconstructed = contract.to_dict()
    except (TypeError, AttributeError, KeyError) as exc:
        raise ValueError("malformed typed AI contract") from exc
    if reconstructed != dict(payload):
        raise ValueError("AI contract does not round-trip to canonical shape")
