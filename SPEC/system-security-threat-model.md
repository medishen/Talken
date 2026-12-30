# TALKEN system-wide security threat model

- **Status:** PROPOSED threat-model baseline; not a security certification or implementation approval.
- **Method:** Asset-centric threat modeling, STRIDE categories, explicit trust boundaries, qualitative severity and verification mapping.
- **Evidence boundary:** Architecture review and static consistency only. No penetration test, runtime enforcement, hardware validation or independent security audit is claimed.
- **Gate:** G0 BLOCKED; ADR-0031 PROPOSED; P0 NOT STARTED.

## 1. Purpose

This document turns the security principles in SPEC/07 into a reviewable register of assets, trust boundaries, threat scenarios, existing architectural controls, verification expectations and unresolved residual risks. It spans the complete device lifecycle rather than only the running Linux userspace.

The machine-readable source of truth is [system-security-threat-model.json](system-security-threat-model.json). This threat model is additive: SPEC/07 remains the normative security specification, while this register maps threats to its controls and verification work.

## 2. Security objectives and scope

TALKEN protects authenticity of boot/update/release artifacts; confidentiality of owner data, keys, credentials and sensor streams; integrity of service-owned state and permission decisions; availability of essential functions and safe recovery; authorization bound to actual caller identity and live session state; and privacy through minimization and truthful owner-facing status.

The lifecycle includes development, build/release, factory provisioning, first boot, normal and locked operation, update/rollback, repair/recovery, ownership transfer and retirement. The register spans hardware trust, boot, secure-world providers, kernel, privileged services, shell, applications, modem, networks, storage, supply chain and physical interfaces.

Explicit exclusions and unproven claims are listed in the JSON. In particular, this design does not claim protection of active plaintext from a fully compromised kernel, complete protection from invasive physical/side-channel attacks, or secure interaction paths without end-to-end hardware evidence.

## 3. Assets and trust boundaries

The asset inventory identifies the confidentiality, integrity and availability importance and logical owner of boot trust, owner data, keys, authentication state, permissions, app data, subscriber/network secrets, update/recovery state, build provenance, diagnostics, sensor streams and device availability.

The 13 trust boundaries are:

| ID | Boundary | Core security interpretation |
|---|---|---|
| TB-01 | Hardware root / immutable boot stage | Platform assumption; requires candidate-specific evidence. |
| TB-02 | Bootloader and boot artifacts | Each stage authenticates the next. |
| TB-03 | Secure world / key providers | TEE, SE and RPMB are conditional, not assumed. |
| TB-04 | Kernel and system foundation | Part of the privileged TCB. |
| TB-05 | Privileged TALKEN services | Distinct authorities with least privilege. |
| TB-06 | Trusted shell / interactive session | Presentation client, never policy authority. |
| TB-07 | Installable applications | Untrusted by default; portal-mediated access. |
| TB-08 | Application processor / modem | Modem firmware and messages are a separate untrusted boundary. |
| TB-09 | Network / remote peers | Untrusted network and endpoint inputs. |
| TB-10 | Build and release supply chain | PR, build, promotion and signing trust are separated. |
| TB-11 | Factory / service / provisioning | Controlled environment, not implicitly trusted. |
| TB-12 | Recovery / update / mutable state | Trusted only after authenticity, freshness and compatibility checks. |
| TB-13 | Physical UI / sensors | Security depends on the complete hardware and software path. |

## 4. Threat register and prioritization

The JSON register contains scenario-specific threats, each with:
- stable threat ID and STRIDE categories;
- affected assets and trust boundaries;
- threat actor and attack preconditions;
- security impact and qualitative severity;
- controls already described in SPEC/07 and related contracts;
- required negative/runtime/hardware verification;
- residual risk and current evidence status.

Severity is qualitative and describes impact if the scenario succeeds. It is not a claim about exploit probability. No numeric risk score is invented before platform selection and attack-surface measurement.

Highest-impact areas include boot-chain/rollback, update signing, application-to-service privilege boundaries, live caller authorization and lock transitions, kernel compromise, owner-data encryption, provisioning identity, and recovery bypass. The exact order must be revisited when exposure and candidate-hardware evidence exist.

## 5. Cross-cutting security rules

1. **Fail closed:** unknown, stale, contradictory or unavailable authority state never grants access.
2. **One owner:** only the authoritative domain service commits its sensitive records.
3. **No implicit trust:** D-Bus connectivity, app identity strings, SSID, signed-but-old software, process existence and UI state are not sufficient proof by themselves.
4. **Re-check at the boundary:** each protected operation validates caller, permission, session/lock state and capability at the enforcing service.
5. **No silent downgrade:** hardware-backed key protection, TLS/VPN, signature checking and security policy cannot silently degrade to weaker behavior.
6. **Recovery is security-critical:** repair and reset paths preserve signature, freshness, BFU/AFU, authorization and data ownership constraints.
7. **Separate evidence levels:** design/static checks do not establish runtime enforcement or target-hardware assurance.
8. **Minimize records:** logs, events and diagnostics exclude secrets and unnecessary owner content.

## 6. Verification and assurance model

The assurance ladder is: ARCHITECTURE_SPECIFIED → STATIC_CONSISTENCY_CHECKED → IMPLEMENTATION_REVIEWED → RUNTIME_TESTED → TARGET_HARDWARE_VALIDATED → INDEPENDENTLY_ASSESSED.

A threat control is not verified merely because it appears in a specification. Each execution must identify exact build and hardware/firmware, procedure, expected state, observed outcome, evidence artifact, coverage and exclusions. Security boundaries require negative tests for unauthorized callers, malformed input, stale/replayed state, unavailable dependencies and interruption where applicable.

The machine-readable model lists TC-THREAT-RT-001..018 as planned runtime/target verification scenarios. They are **not implemented or executed**.

## 7. Ownership and open decisions

Threat-specific individual owners are intentionally not assigned because the project has not formally named its architecture/security authority and maintainers. G0 remains blocked on that governance input.

Key unresolved matters include candidate SoC boot/debug capabilities, per-service SELinux/D-Bus enforcement, the production signing ceremony, factory role and tooling controls, modem interface inventory, real firewall/VPN behavior, sensor revocation/teardown and threat-specific test execution.

## 8. Relationship to existing specifications

- [07 — Security Architecture](../../SPEC/07-security-architecture.md) remains the normative security baseline and requirement source (SEC-001..SEC-039 and related domain requirements).
- [19 — Trusted Hardware and Key Management](../../SPEC/19-trusted-hardware-and-key-management-architecture.md) owns key and hardware-provider details.
- [20 — Connectivity and Network Security](../../SPEC/20-connectivity-and-network-security-architecture.md) owns network-specific controls.
- [08 — Data and Identity](../../SPEC/08-data-and-identity-architecture.md) and [10 — System Services](../../SPEC/10-system-services-architecture.md) own data, identity and service boundaries.
- [25 — Build and Release Engineering](../../SPEC/25-build-system-ci-cd-reproducible-builds-and-release-engineering.md) owns supply-chain and release evidence.
- [26 — Testing and Verification](../../SPEC/26-testing-strategy-quality-assurance-and-verification-engineering.md) owns test method and evidence maturity.
- [28 — Reliability and Recovery](../../SPEC/28-system-reliability-fault-tolerance-and-recovery-engineering.md), [30 — Storage and Data Integrity](../../SPEC/30-storage-persistence-and-data-integrity-architecture.md), and [34 — Prototype Readiness](../../SPEC/34-prototype-readiness-and-architecture-baseline.md) define recovery, persistence and gate boundaries.

## References

- [Linux Kernel Self-Protection](https://docs.kernel.org/security/self-protection.html)
- [D-Bus/SELinux policy design](../interfaces/dbus/dbus-selinux-policy-design.md)
- [Service process isolation](../interfaces/dbus/service-process-isolation.md)
- [Cross-service recovery contract](../interfaces/dbus/cross-service-recovery-contract.md)
