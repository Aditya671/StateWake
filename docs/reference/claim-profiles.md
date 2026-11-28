# Built-in Claim Profiles

StateWake claim profiles declare the minimum evidence and state conditions required for a bounded reliability claim. They do not score model quality, approve release, execute policy, or replace human authorization.

## Phase 2 profile catalog

| Profile ID | Required AI contract evidence | Decision boundary |
| --- | --- | --- |
| `rag_answer_verified.v1` | `prompt_evidence`, `model_invocation`, `retrieval_evidence` | Accept only when the answer has digest-bound prompt, model, and retrieval evidence. |
| `tool_action_authorized.v1` | `tool_call`, `policy_evidence` | Accept only when the tool action and authorization policy evidence are both present. |
| `model_invocation_reconstructable.v1` | `model_invocation`, `runtime_trace` | Accept only when the invocation and runtime trace can be reconstructed. |
| `human_approval_recorded.v1` | `human_approval` | Accept only when approval actor, role, scope, basis, and timestamp evidence exists. |
| `incident_recovery_verified.v1` | `runtime_trace` plus recovery reference | Accept only when failure and recovery remain separately visible. |
| `release_evidence_complete.v1` | `policy_evidence`, `human_approval` | Accept the evidence profile only; publication remains a separate human decision. |
| `ai_decision_with_limitations.v1` | `policy_evidence`, `evaluator_evidence` | Return `accepted_with_limitations` only when caveats remain visible. |
| `policy_reverification_required.v1` | `policy_evidence` | Return `requires_reverification` when stale, missing, or invalid trust state blocks acceptance. |

## Evaluation result

`evaluate_claim_profile(chain, profile)` returns a `ClaimProfileEvaluation` with:

- `profile_id` and `profile_version`;
- `satisfied` for legacy boolean use;
- `decision` using the Phase 2 vocabulary: `accepted`, `rejected`, `accepted_with_limitations`, or `requires_reverification`;
- `passed_requirements` and `failed_requirements`;
- `missing_evidence` with exact missing contract labels such as `ai-contract:retrieval_evidence`;
- `caveats` copied from the selected profile.

## Public access

Python:

```python
from statewake import get_builtin_claim_profile, list_builtin_claim_profiles

profile = get_builtin_claim_profile("rag_answer_verified.v1")
profiles = list_builtin_claim_profiles()
```

CLI:

```bash
statewake claim-profiles
statewake claim-profiles --id rag_answer_verified.v1
```

Legacy IDs such as `release-evidence-complete` remain accepted as aliases where possible, but new work should use the Phase 2 profile IDs.

## Assurance boundaries (RCA repair candidate)

- `evaluate_claim_profile` remains a structural evaluator. `satisfied` means its declared conditions were met, not that sources or receipts were independently checked. `assurance_level=structural` is emitted even for an accepted structural result. An unsatisfied profile cannot return an acceptance decision; the reverification profile always returns `requires_reverification` rather than an acceptance decision. All evaluations explicitly emit `authorization=false`. A successfully reconciled recovery counts as verified reconciliation.
- `evaluate_claim_profile_with_workspace` resolves each required typed contract from verified receipt and artifact bytes in the chain's **own run**, checking canonical evidence identity, contract role, producer identity and capture time. `workspace_contracts` describes that bounded check, not external truth, policy enforcement or approval. Legacy typed role aliases remain readable. Parent, retry and recovery references remain useful lineage observations, but are not authorization to borrow another run's evidence. Separate authenticated lineage authorization would be required for cross-run profile satisfaction; no such authority is introduced here.
- `evaluate_claim_profile_with_sources` requires local sources for every chain reference and verifies those sources and receipt-bound typed contracts for portable proofs. AI-profile release-proof construction now requires these content-backed receipt bindings; a reference-only chain cannot qualify. A verified receipt establishes a captured occurrence, not the honesty or authorization of its producer.
- The decision-basis builder remains a preparation step; passing `workspace=` requests workspace-backed evaluation before preparation (CLI: `reliability-decision-basis-build --profile-workspace PATH`, opened read-only). New bases persist the assurance level in the digest-bound payload. Existing bases lacking this field retain their original digest and display `unspecified`. A verified decision-basis binding is not an approval or completed policy evaluation.
