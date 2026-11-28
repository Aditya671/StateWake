# Golden Application B — Enterprise AI Reliability

This offline support-policy workflow performs a real local policy lookup and deterministic answer routing. It uses no paid model or external service. The first lookup fails because the policy corpus is absent. StateWake captures typed prompt/model/runtime evidence, rejects the incomplete RAG profile and records the unreliable outcome. The test operator restores the local corpus and the host runs again with a separate run ID. The reopened workspace retains the failed attempt and captures the retry's own retrieval evidence; it rejects evidence borrowed from the failed run.

The actual retry chain is bound to the recovery and reconciliation records, state history and attestation. It is used to build a receipt-backed RAG proof, which an offline verifier checks. A source modification is rejected and the original bytes are restored. The JSON output reports `unreliable -> recovered`, the number of retained records, assurance level, proof verification and tamper rejection. It does not assert external source truth, actual customer approval, or publication authorization.

```bash
PYTHONPATH=src:. python examples/golden/enterprise_ai_reliability.py --output ./support-workflow-evidence
pytest -q tests/integration/golden/test_golden_applications.py
```

The output directory must not already exist. Omit `--output` for an ephemeral demonstration. The preserved directory includes each attempt's actual receipt and evidence chain, state history, workspace, verification report and portable proof. The scenario is a synthetic local support policy and not an external customer trial or production model-quality evaluation.
