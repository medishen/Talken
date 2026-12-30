# ADR-0022 — Build System, CI/CD and Release Engineering

- Status: PROPOSED
- Date: 2026-12-30
- Decision owners: TALKEN maintainers

## Context

TALKEN has selected Yocto/OpenEmbedded as its product image build system and already requires reproducible release builds, SBOMs, vulnerability review, signed updates and authenticated recovery. These controls need one coherent build, test, provenance, signing and promotion architecture.

The current Talken repository is still a specification repository: it does not contain a TALKEN Yocto layer, machine/image recipe, executable product tests or GitHub Actions product-build workflow. The architecture must therefore define the intended system without pretending a working firmware pipeline already exists.

## Constraints

- Preserve the accepted Linux/Yocto and RAUC software baseline.
- Avoid selecting a SoC, BSP, Yocto release or hardware-specific toolchain prematurely.
- Keep untrusted contribution builds outside production credentials and trusted release infrastructure.
- Keep production signing keys outside source control, ordinary CI workers and downloadable artifacts.
- Separate provenance, reproducibility and device update-signature guarantees.
- Generate SBOM and vulnerability evidence for production images and SDKs.
- Ensure a release can be rebuilt from retained, immutable inputs under supported maintenance conditions.
- Do not claim hardware validation from a host build or emulator test.

## Options considered

### Option A — Minimal CI with direct signing

Use basic hosted workflows to build artifacts and expose update-signing credentials to the release job.

Advantages: fewer components and a simpler first automation implementation.

Disadvantages: large blast radius if workflow code, actions, runner or credentials are compromised; ambiguous separation between build and release authorization; weak support for heavy Yocto builds and long-term rebuilds.

### Option B — Trust-separated CI, reproducible build and independent signer

Use CI as the orchestrator; build in isolated workers from a pinned Yocto input manifest; generate tests, SBOM, license and vulnerability evidence; verify reproducibility independently; then pass an immutable approved candidate to a protected production signer. Promote only the exact signed artifact digest.

Advantages: clear trust boundaries, release evidence, protection of production keys, cache isolation and long-term rebuildability. The design supports gradual adoption before hardware is selected.

Disadvantages: more infrastructure and operational policy; requires mirror, isolated worker, signer and artifact-retention design.

### Option C — Fully manual release engineering

Build and sign only on a designated maintainer workstation with a written checklist.

Advantages: no CI runner infrastructure required initially.

Disadvantages: poor repeatability, difficult auditability, key exposure risk, hidden host dependencies and weak long-term maintenance/rebuild capability.

## Decision

**Proposed: Option B.**

TALKEN SHOULD use a trust-separated build and release pipeline.

1. Yocto/OpenEmbedded remains the product image build system.
2. A locked manifest defines exact layer, source, patch, configuration and toolchain inputs.
3. A controlled immutable build environment and approved source mirror provide repeatable builds; the exact orchestration and container tools remain OPEN.
4. GitHub Actions is a candidate CI/CD control plane, while full Yocto build execution uses isolated workers whose provider and sizing remain OPEN.
5. Pull-request, trusted branch, scheduled, hardware and release workflows have distinct permissions, triggers and test scope.
6. The release process generates SBOM, license and vulnerability evidence, build provenance and reproducibility reports.
7. Production signing is a separate protected operation, unavailable to ordinary CI or untrusted code. RAUC production bundle signing uses a protected key provider; HSM/PKCS#11 is the preferred direction to evaluate.
8. Release candidates are immutable. Approval, signing, verification and promotion operate on exact artifact digests and do not silently rebuild or mutate a candidate.
9. Every claimed guarantee is independently verified. An artifact attestation is not a device update signature; a signed update is not proof of reproducibility or security.

The ADR does not select a Yocto release, builder technology, runner provider, SBOM format, provenance service, HSM, versioning scheme or update hosting service.

## Consequences

### Positive

- Production builds have a complete source/configuration identity.
- Untrusted PRs and ordinary CI cannot access production firmware-signing keys.
- Reproducibility is measured independently rather than inferred from a cache hit.
- Releases carry provenance, SBOM, license, vulnerability and test evidence.
- The same documented build definition can support local development, CI, candidate releases and maintenance rebuilds.
- Build and hardware validation claims remain clearly separated.

### Negative and risks

- Isolated Yocto workers and source mirrors need storage, CPU, memory and operational maintenance.
- Reproducibility failures in vendor recipes may require upstream fixes or documented exceptions.
- Hardware testing cannot be fully automated before boards and fixtures exist.
- Signing infrastructure, approval roles, key rotation and artifact retention need operational ownership.
- GitHub Actions may orchestrate jobs but may not be the best place to execute every resource-intensive or hardware-dependent build.

### Deferred

- Exact manifest manager, container engine, CI worker provider, artifact storage and source mirror.
- Yocto release and layer versions.
- SBOM/VEX formats and vulnerability tooling.
- SLSA assurance target and provenance implementation.
- HSM/PKCS#11 provider and signing ceremony.
- Release channels, update distribution and rollout policy.
- Maintenance support lifetime and archive retention.

## Validation

Before production approval, TALKEN must demonstrate:

1. A clean minimal Yocto image build from the locked input manifest.
2. Independent builds from separate clean workspaces with comparable output digests.
3. Offline build completion using only approved mirrored sources after fetch.
4. Isolation of untrusted PR workflows and caches from trusted build and signer infrastructure.
5. SBOM and license evidence tied to exact image/SDK outputs.
6. Vulnerability review with documented affected/not-affected decisions.
7. Build provenance verification against repository, commit, builder, workflow, inputs and artifact digest.
8. Denial of production signing access to ordinary build workers.
9. RAUC signing and verification using the intended production trust keyring.
10. Immutable release promotion and recovery/update validation on candidate hardware.

No SLSA level or reproducible-build status is claimed until the corresponding tests and policy are implemented and recorded.

## References

- [25 — Build System, CI/CD, Reproducible Builds and Release Engineering](../25-build-system-ci-cd-reproducible-builds-and-release-engineering.md)
- [ADR-0002 — Linux-Based Embedded Software Platform](ADR-0002-linux-platform.md)
- [ADR-0004 — Defense-in-Depth Security Baseline](ADR-0004-security-baseline.md)
- [ADR-0016 — Hardware-Rooted Trust and Brokered Key Management](ADR-0016-trusted-hardware-and-key-management.md)
- [05 — Software Architecture](../05-software-architecture.md)
- [07 — Security Architecture](../07-security-architecture.md)
- [24 — Device Setup, Provisioning and Lifecycle](../24-device-setup-provisioning-and-lifecycle.md)
- [Yocto Project — Reproducible Builds](https://docs.yoctoproject.org/current/test-manual/reproducible-builds.html)
- [Yocto Project — SPDX SBOM generation](https://docs.yoctoproject.org/dev/dev-manual/sbom.html)
- [GitHub Actions — Secure Use](https://docs.github.com/en/actions/reference/security/secure-use)
- [GitHub Actions — Artifact Attestations](https://docs.github.com/en/actions/concepts/security/artifact-attestations)
- [SLSA — Build Provenance](https://slsa.dev/spec/v1.1/build-provenance)
- [RAUC — Using and Signing Bundles](https://rauc.readthedocs.io/en/latest/using.html)
