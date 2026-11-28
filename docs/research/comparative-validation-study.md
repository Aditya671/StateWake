# Comparative Validation Study

The paired-observation v2 protocol supersedes the historical Phase 7 execution harness for new runs. It provides a deterministic, fixture-backed study harness for comparing
StateWake against simpler baselines: final-output-only retention, conventional
logs, structured traces, and full StateWake evidence/profile/workspace/report
records.

The harness intentionally starts without live AI calls. This keeps regression
results reproducible and prevents the study from overstating conclusions beyond
its fixtures.

## Scope

The executable study covers five workloads:

1. RAG answer
2. Tool action
3. Incident recovery
4. Release verification
5. Human approval workflow

The fault catalog includes more than ten deterministic fault classes, including
omitted evidence, stale corpus identity, missing tool authorization, modified
output digest, erased recovery history, and unsigned release artifacts.

## Metrics

The first metrics are:

- declared checkability (serialized under the historical `verification_coverage` key; not executed verification coverage)
- fault detection rate
- false-positive rate
- target/checkable property counts

Human reconstruction time, runtime overhead, storage overhead, and live-model
behavior require a separate measured study and are not claimed by this fixture
harness. The repository now provides `scripts/testing/system_trial.py` as the
independent-oracle evidence harness for that next measurement layer. Its local
controls validate the harness contract only; real public-host and operator
measurements remain separate qualification evidence.

## Usage

```python
from statewake.validation_study import run_comparative_validation_study

study = run_comparative_validation_study()
print(study.digest)
```

Reports can be rendered through:

```python
from statewake.validation_study.report import render_study_json, render_study_markdown
```

## Boundaries

Each of the twelve catalogued fault classes is exercised in a separate paired fixture; omitted evidence is exercised in two workloads. The shared observation is constructed before detectors run. Output, log status and trace parent checks are actually executed for the corresponding baselines. StateWake additionally invokes its domain profile, typed payload, snapshot-diff, provenance, content-store, transition, history and signature verifiers; these are bounded component checks, not a complete live product proof. The result separately records executed checks and observed alerts before scoring them against the injected labels. No comparison against commercial products or real customers is made. The deterministic fixture signing key is public and must never be used for real trust.

Historical frozen reports keep their original identity and limitations. Their baseline detection algorithms were not executed; the old detection metrics cannot be compared with the new paired results.

The study report must state its limitations. It does not claim general
statistical superiority beyond the tested workloads and injected faults.

## Measured-study bridge

Use [`../testing/REAL_SYSTEM_VALIDATION_HARNESS.md`](../testing/REAL_SYSTEM_VALIDATION_HARNESS.md) for the `generate -> validate-datasets -> run -> analyze` workflow. The bridge deliberately keeps measured results separate from the comparative fixture study so measured real-system results cannot be backfilled into the deterministic benchmark as if they were the same evidence.
