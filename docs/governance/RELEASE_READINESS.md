# Release Readiness Decision

**Current source version:** `v0.5.2`

**Current published public PyPI release:** `v0.5.2`

**Current published GitHub release:** `v0.5.2`

**Published predecessor:** `v0.5.1`; earlier GitHub release `v0.5.0` — immutable historical records

This document records the maintainer-confirmed v0.5.2 PyPI and GitHub publication status and the evidence requirements for exact-artifact qualification. It does not reconstruct remote CI, approval, commit or registry receipt evidence. Historical releases remain immutable. A local version string or successful local verifier is not publication authorization.

## Current architecture

The active product is a framework-neutral reliability-evidence infrastructure layer. Its lifecycle is:

`execution → evidence → provenance → integrity → deterministic verification → reliability state → discrepancy/comparison → reconciliation/recovery → attestation/decision`

The current release line preserves the completed cybersecurity architecture through V3 Tier 15, the completed Persistence & Dataset Architecture through Tier 15, the v0.5.0 operational-trust/publication lifecycle, the v0.5.1 reliability/production-hardening corrections, and v0.5.2 RCA evidence-contract and assurance repairs.

## Required release evidence (for exact artifacts and future publication)

- package metadata and `statewake.__version__` agree at `0.5.2`;
- `uv.lock` project identity agrees with package metadata;
- current API/reference documentation and current release notes identify v0.5.2;
- public API contract version remains `1`;
- source compilation and the active test suite pass;
- package/distribution boundary is verified in an environment with the declared dependencies;
- public Python and optional HTTP surfaces are exercised when claimed;
- source-tree and distribution checksums are recorded for the exact candidate;
- release documentation identifies the exact release boundary and known environment limitations;
- the four stable required CI contexts pass on the exact GitHub candidate revision;
- Release Verification builds and verifies the exact immutable distributions before publication.

## Publication boundary

The v0.5.2 release is published on PyPI and GitHub according to the maintainer. Earlier release boundaries remain historical. Publication status is separate from proof that every required gate passed for the published bytes. For any future publication, the exact tested candidate, external CI evidence, repository governance checks, protected environment/Trusted Publisher configuration, and human publication approval remain separate controls. Do not republish v0.5.2 or move its tag.
