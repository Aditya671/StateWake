# Roadmap

## Current position

**Current source: v0.5.3 security release. Published predecessor: v0.5.2.** See the [release readiness record](RELEASE_READINESS.md) for publication status.

The release sequence records packaging stabilization at v0.1.1, cybersecurity completion at v0.2.0, the historical v0.3.0 Persistence & Dataset source release and AI Systems Seven-Phase Roadmap completion at v0.4.0, the v0.4.1 reliability/integration update, the v0.5.0 GitHub operational-trust release, and the v0.5.1 PyPI and GitHub reliability and release-hardening update. The v0.5.2 patch line is the published predecessor of v0.5.3.

## Completed product progression

```text
v0.1.1  →  Production/Stable packaging promotion
v0.2.0  →  Cybersecurity progression through V3 Tier 15
v0.3.0  →  Persistence & Dataset Architecture through Tier 15 (historical source release)
v0.4.0  →  AI Systems Seven-Phase Roadmap completion
v0.4.1  →  Production/Stable reliability, integration, and assurance update
v0.5.0  →  Historical GitHub operational-trust release/tag
v0.5.1  →  Published PyPI and GitHub reliability/release-hardening patch
v0.5.2  →  Published RCA assurance repair, validation and UI improvement release
v0.5.3  →  Security dependency repair and expanded dependency audit coverage
```

The underlying reliability lifecycle remains:

```text
execution
  → captured evidence
  → provenance / lineage
  → integrity
  → deterministic verification
  → reliability state
  → discrepancy detection
  → reconciliation / durable recovery
  → attestation / explainable decision
```

## Development boundary

The cybersecurity and persistence/dataset architecture roadmaps represented by the supplied design sources are complete at their respective Tier 15 boundaries. Future work should therefore be derived from an explicit architecture gap or adopter requirement rather than automatically inventing another tier sequence.

## Release gate

Before any future publication, run the repository release gates and external platform checks defined in `docs/governance/RELEASE_GOVERNANCE.md` and `docs/governance/RELEASE_CANDIDATE_PROTOCOL.md`.
