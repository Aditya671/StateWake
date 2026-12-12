# Versioning Policy

## Current package version

**StateWake source: `v0.5.3` (security release)**

The current source is v0.5.3. Its published predecessor is v0.5.2 (maintainer-confirmed). See the [release readiness record](RELEASE_READINESS.md) for confirmed PyPI and GitHub publication status. Published releases and tags must not be moved, deleted or reused.

The public release sequence is:

- `v0.1.1` — Production/Stable packaging promotion of the v0.1.0 public package baseline.
- `v0.2.0` — cybersecurity capability release completing the V1/V2/V3 security progression through V3 Tier 15.
- `v0.3.0` — historical Persistence & Dataset Architecture source release through Tier 15; external publication not established.
- `v0.4.0` — AI Systems Seven-Phase Roadmap release completing AI evidence contracts, claim profiles, reports, workspace guarantees, integrations, release trust, and comparative validation.
- `v0.4.1` — prior published Production/Stable PyPI reliability, native-integration, and assurance-consistency update.
- `v0.5.0` — historical GitHub release/tag for the operational-trust and publication-lifecycle capability line.
- `v0.5.1` — published PyPI and GitHub patch release carrying the cumulative v0.5.0 capability line plus post-tag reliability, CI, release-orchestration, production-readiness, and version-identity hardening.
- `v0.5.2` — published PyPI and GitHub RCA repair, validation and UI improvement release.
- `v0.5.3` — security dependency remediation and expanded dependency audit coverage.

Historical implementation identifiers remain provenance and do not override these public package versions. The published v0.5.2 package is the predecessor of the v0.5.3 source line. Future publications require their own external CI, release verification, protected-environment authorization and registry reconciliation.

## Version sources of truth

The package version is defined in `pyproject.toml` and exposed as `statewake.__version__`. `uv.lock` must resolve the same project version. Active API/reference documentation, current release notes, UI source-line labels, and release guidance must identify the same current version.

The public API contract version remains `1`. The v0.5.2 release preserves existing artifact formats and structural APIs, adds two typed evaluators, and intentionally rejects previously incorrectly accepted evidence. Consumers must respect the explicit assurance level and updated decision semantics. Additive interfaces normally merit a MINOR under this policy; the explicitly authorized pre-1.0 patch designation covers the bounded reliability/security repair and does not claim all behavior is unchanged.

## Semantic versioning policy

- **MAJOR**: incompatible public Python API, data-contract, or HTTP API changes.
- **MINOR**: backward-compatible public capabilities or new integration surfaces.
- **PATCH**: backward-compatible fixes, verification hardening, documentation corrections, packaging fixes, CI/release orchestration hardening, and production-readiness corrections.
- Historical phase numbers are implementation provenance, not versioning authority.

## Release sequence rationale

`v0.1.1` is a patch because the supplied release candidate documents a packaging/governance promotion without an intentional public API or data-contract break.

`v0.2.0` is a minor release because it introduces the completed cybersecurity capability set and additional security-facing public surfaces without changing the public contract version.

`v0.3.0` is the historical minor source release completing the Persistence & Dataset Architecture through Tier 15 while preserving public contract version 1.

`v0.4.0` is a minor release because it introduces the completed StateWake AI Systems Seven-Phase Roadmap while preserving existing public contracts.

`v0.4.1` is the published patch release for cumulative compatible changes after v0.4.0. Its changelog includes native SDK integration surfaces, an explicit pre-1.0 versioning exception retained for the published release.

`v0.5.0` records the historical GitHub operational-trust release boundary. The current source advanced beyond that immutable tag before production PyPI publication.

`v0.5.1` is a patch because the post-tag changes are backward-compatible reliability fixes and release/CI hardening: deterministic test cleanup, read-only SDLC verification, platform corrections, immutable-artifact publication orchestration, production-activation controls, and version-accurate registry transport identity. No public API contract bump is required.

`v0.5.2` is the explicitly authorized patch designation for the evidence attribution, canonical role, typed verification, and decision assurance corrections, with additive interfaces and tighter negative-case semantics as documented in the release notes. Existing artifacts retain their historical digests.

`v0.5.3` is intended as a PATCH for the dependency security repair, subject to confirming compatibility across the supported Python and operating-system matrix. It does not change the public API contract version or authorize publication.

## Release discipline

Each release must be assessed against the exact candidate identity, synchronized version sources, compatibility evidence, security evidence, package boundary, documentation, and external publication gates. Version changes do not authorize publication by themselves. Commit, tag, GitHub Release, TestPyPI/PyPI publication, and registry reconciliation remain separate actions.
