# StateWake v0.5.3 Release Notes

**Release:** v0.5.3 — dependency security remediation. Release pages: [PyPI](https://pypi.org/project/statewake-ai/0.5.3/) and [GitHub](https://github.com/Aditya671/StateWake/releases/tag/v0.5.3). The published predecessor is v0.5.2. Publication status and exact-artifact qualification are recorded separately in the [release readiness record](../../governance/RELEASE_READINESS.md).

## Scope

Baseline Git revision: `df7550ff8e620cbc7053a7248b52b5a9f4c15892`.
The v0.5.2 release verification run 46176925880, job 141078156348, reported 12 filelock and two opentelemetry-api vulnerabilities in the isolated installed runtime. The separate audit tooling scan passed. The repair retains the blocking gate and adds a separate installed integrations audit.

| Dependency | Prior version | v0.5.3 version |
| --- | --- | --- |
| filelock | 3.32.4 | 4.5.0 |
| opentelemetry-api | 1.44.0 | 1.45.3 |
| opentelemetry-sdk | 1.44.0 (locked) | 1.45.3 |
| opentelemetry-semantic-conventions | 0.65b0 | 0.66b3 |

The new tests exercise cross-process workspace lock contention, exceptional release, valid trace-state propagation and invalid-parent rejection. No public API contract, persisted evidence format or existing authorization boundary is intentionally changed. The Python support declaration remains 3.11–3.13; the private UI package version is unchanged.

## Offline dependency qualification

The four supplied universal wheels were independently matched to PyPI-published SHA-256 and BLAKE2b-256 checksums. An offline uv resolution across the supported Python range on Linux established the updated dependency graph. The portable registry lock retains the unchanged original universal dependency branches and registry artifact metadata; only the affected dependency family and the root project record are updated using the resolver output and verified upstream digests. Registry connectivity and the live vulnerability service are still required for release qualification. The locally qualified implementation passed explicit security-baseline promotion after successful re-verification; this is not a substitute for a live dependency audit.

## Acceptance

The preceding locally qualified v0.5.3 implementation passed all 26 release SDLC gates (1,008 regression tests), 242 affected regression tests, and 144 installed-wheel tests on Linux CPython 3.13.5. All five native host qualification exercises passed. Unrelated dependency records were preserved. Full online universal lock resolution, fresh base, integration and tooling vulnerability audits, Twine validation, cross-platform external CI, SBOM/provenance and protected publication approval remain separate required checks. These results refer to the inspected implementation, not proof of published bytes or an authorized release. Consult the delivery state and exact-artifact verification evidence.
