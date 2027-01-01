# Architecture Decision Records

Architecture Decision Records (ADRs) capture significant decisions that shape TALKEN.

An ADR records not only the selected option, but also the context, constraints, alternatives, consequences, and evidence behind the decision.

## Recorded decisions

- [ADR-0001 — TALKEN Product Direction](ADR-0001-product-direction.md) — ACCEPTED
- [ADR-0002 — Linux-Based Embedded Software Platform](ADR-0002-linux-platform.md) — ACCEPTED
- [ADR-0003 — Hierarchical Power Management Architecture](ADR-0003-power-architecture.md) — ACCEPTED
- [ADR-0004 — Defense-in-Depth Security Baseline](ADR-0004-security-baseline.md) — ACCEPTED
- [ADR-0005 — Local-First Single-Owner Identity and Data Model](ADR-0005-data-identity.md) — ACCEPTED
- [ADR-0006 — Flatpak Application Deployment and Sandbox Baseline](ADR-0006-flatpak-app-model.md) — ACCEPTED
- [ADR-0007 — Domain-Oriented, Brokered System Services](ADR-0007-system-services.md) — ACCEPTED
- [ADR-0008 — Mobile Shell and Interaction Model](ADR-0008-mobile-shell-interaction-model.md) — PROPOSED
- [ADR-0009 — Compositor-Centered Display and Input Pipeline](ADR-0009-display-input-pipeline.md) — PROPOSED
- [ADR-0010 — Serviceable Modular Mechanical Architecture](ADR-0010-serviceable-mechanical-architecture.md) — PROPOSED
- [ADR-0011 — Hardware-Enforced Battery Safety and System-Managed Energy Policy](ADR-0011-battery-safety-and-energy-policy.md) — PROPOSED
- [ADR-0012 — Brokered Multi-Radio Architecture and Baseband Isolation](ADR-0012-brokered-radio-and-baseband-isolation.md) — PROPOSED
- [ADR-0013 — Layered Linux Audio Stack and Brokered Product Audio Policy](ADR-0013-layered-linux-audio-stack.md) — ACCEPTED
- [ADR-0014 — Brokered Camera Capture and Conditional libcamera Baseline](ADR-0014-brokered-camera-capture-and-libcamera.md) — ACCEPTED
- [ADR-0015 — Brokered Location and Sensor Services with Linux IIO Baseline](ADR-0015-brokered-location-and-sensor-services.md) — ACCEPTED
- [ADR-0016 — Hardware-Rooted Trust and Brokered Key Management](ADR-0016-trusted-hardware-and-key-management.md) — PROPOSED
- [ADR-0017 — Brokered Connectivity Policy and Default-Deny Network Security](ADR-0017-connectivity-network-security.md) — PROPOSED
- [ADR-0018 — Privacy Controls and Permission Transparency](ADR-0018-privacy-controls-and-permission-transparency.md) — PROPOSED
- [ADR-0019 — Accessibility and Inclusive Interaction](ADR-0019-accessibility-and-inclusive-interaction.md) — PROPOSED
- [ADR-0020 — Internationalization and Localization Baseline](ADR-0020-internationalization-localization.md) — PROPOSED
- [ADR-0021 — Device Setup, Provisioning and Lifecycle](ADR-0021-device-setup-provisioning-and-lifecycle.md) — PROPOSED
- [ADR-0022 — Build System, CI/CD and Release Engineering](ADR-0022-build-and-release-engineering.md) — PROPOSED
- [ADR-0023 — Testing Strategy, QA and Verification Engineering](ADR-0023-testing-qa-and-verification-engineering.md) — PROPOSED
- [ADR-0024 — Observability, Diagnostics, Logging and Crash Reporting](ADR-0024-observability-diagnostics-logging-and-crash-reporting.md) — PROPOSED

- [ADR-0025 — System Reliability and Fault-Tolerance Policy](ADR-0025-system-reliability-and-fault-tolerance.md) — PROPOSED
- [ADR-0026 — Workload-Based Performance and Resource-Budget Model](ADR-0026-workload-based-performance-and-resource-budgets.md) — PROPOSED
- [ADR-0027 — Storage and Persistence Integrity Model](ADR-0027-storage-and-persistence-integrity-model.md) — PROPOSED
- [ADR-0028 — Evidence-Based Hardware/Software Platform Qualification](ADR-0028-hardware-software-platform-qualification.md) — PROPOSED
- [ADR-0029 — Product Safety and Regulatory Compliance Framework](ADR-0029-product-safety-and-regulatory-compliance-framework.md) — PROPOSED
- [ADR-0030 — Integrated Architecture Baseline and Change Control](ADR-0030-integrated-architecture-baseline-and-change-control.md) — PROPOSED
- [ADR-0031 — Prototype Entry, Evidence and Exit Gates](ADR-0031-prototype-entry-and-exit-gates.md) — PROPOSED
- [ADR-0032 — Owner-Data Encryption and BFU/AFU Key-Release Architecture](ADR-0032-owner-data-encryption-and-key-release.md) — ACCEPTED
- [ADR-0033 — Service Readiness, Health and Failure Containment](ADR-0033-service-readiness-and-failure-containment.md) — ACCEPTED
- [ADR-0034 — Device Identity and Manufacturing Provisioning Lifecycle](ADR-0034-device-identity-and-manufacturing-provisioning.md) — ACCEPTED
- [ADR-0035 — Local Owner Credential and Authentication Throttling](ADR-0035-local-owner-credential-and-authentication-throttling.md) — ACCEPTED
- [ADR-0036 — Owner Profile Lifecycle and Identity Service Contract](ADR-0036-owner-profile-lifecycle-and-identity-service-contract.md) — ACCEPTED
- [ADR-0037 — BFU Data Minimization and DE Allowlist](ADR-0037-bfu-data-minimization-and-de-allowlist.md) — ACCEPTED
- [ADR-0038 — Portable Backup, Restore, Owner Reset and Cryptographic Erasure](ADR-0038-portable-backup-restore-and-erasure.md) — ACCEPTED
- [ADR-0039 — Purpose-Scoped Device and Application Identifiers](ADR-0039-purpose-scoped-device-and-application-identifiers.md) — ACCEPTED
- [ADR-0040 — D-Bus Sender Authorization and Service Access Control](ADR-0040-dbus-sender-authorization-and-service-access-control.md) — ACCEPTED
- [ADR-0041 — Application Identity, Sandbox Confinement and Permission Grants](ADR-0041-application-identity-sandbox-and-permission-grants.md) — ACCEPTED

## When to create an ADR

Create an ADR when a decision affects one or more of:

- Product direction or supported capabilities.
- Processor, memory, modem, display, battery, or other major hardware.
- Operating system, kernel, runtime, or application model.
- Hardware/software interfaces or subsystem boundaries.
- Security, privacy, boot, update, or recovery.
- Power architecture or significant performance constraints.
- Manufacturing, certification, repairability, or long-term maintainability.

Small implementation details do not need an ADR unless they establish a lasting constraint.

## Status

Use the specification status model:

- **PROPOSED:** candidate decision under consideration.
- **ACCEPTED:** approved decision.
- **REJECTED:** considered and not selected.
- **SUPERSEDED:** replaced by a later ADR.

An ADR should not be silently rewritten after acceptance. If a decision changes, create a new ADR that references the previous one.

## Naming

Use sequential identifiers:

`ADR-0001-short-title.md`

Do not reuse identifiers.

## Template

```markdown
# ADR-NNNN — Title

- Status: PROPOSED
- Date: YYYY-MM-DD
- Decision owners: TALKEN maintainers

## Context

What problem or decision needs to be addressed?

## Constraints

What requirements, limitations, and dependencies apply?

## Options considered

### Option A

Advantages, disadvantages, risks.

### Option B

Advantages, disadvantages, risks.

## Decision

What is selected, and why?

## Consequences

Positive, negative, and neutral consequences.

## Validation

What evidence or tests are required?

## References

Related requirements, documents, experiments, and previous ADRs.
```
