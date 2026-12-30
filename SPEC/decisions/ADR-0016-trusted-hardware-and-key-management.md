# ADR-0016 — Hardware-Rooted Trust and Brokered Key Management

- **Status:** PROPOSED
- **Date:** 2026-12-30
- **Decision owners:** TALKEN project

## Context

The accepted security and identity baselines require verified boot, device identity, encrypted owner data, BFU/AFU behavior, protected update signing and a narrow authentication/key-release boundary. These depend on hardware capabilities that cannot be assumed before selecting a SoC.

## Constraints

ADR-0004 and ADR-0005 remain authoritative. Core local operation MUST NOT depend on cloud attestation or vendor accounts. Hardware-backed claims require platform-specific evidence. No custom cryptography or universal recovery secret is permitted.

## Options considered

### Software-only key storage

Use ordinary Linux storage, filesystem permissions and SELinux for all secrets. Rejected as the target architecture for high-value long-lived secrets; it may be a clearly labelled development fallback.

### Mandate a TEE and discrete Secure Element

Require both on every device. Rejected because it prematurely constrains silicon, adds cost and supplier dependencies, and may duplicate capabilities without a demonstrated use case.

### Hardware-rooted trust with brokered key operations

Retain hardware-rooted verified boot where supported, define a logical Key Broker and lifecycle, and evaluate TEE/SE against actual platform capabilities and product use cases. Proposed.

## Proposed decision

1. Adopt the trust boundaries, key classes, lifecycle and verification requirements in 19 — Trusted Hardware and Key Management Architecture.
2. Preserve ADR-0004's hardware-rooted verified-boot target.
3. Define a logical Key Broker as the policy boundary; provider implementation remains platform-dependent.
4. Prefer non-exportable, purpose-bound keys and narrow operations.
5. Evaluate TEE only after candidate SoC selection. OP-TEE is an evaluation candidate on suitable Arm TrustZone platforms, not a selected dependency.
6. Require a concrete use case before selecting eSE, discrete Secure Element or other security chip.
7. Keep biometrics optional and outside first-generation requirements; PIN/passphrase remains the primary local credential.
8. Keep remote attestation optional and privacy-scoped.
9. Require unique-device provisioning and authenticated factory/service procedures.
10. Do not silently downgrade hardware-backed operations to software-only protection.

## Consequences

Positive: vendor-specific hardware is separated from policy; SoC evaluation has concrete criteria; key ownership/lifecycle is auditable; unnecessary hardware is not mandated.

Risks: Key Broker/provider adapters add work; capabilities vary by SoC/vendor; secure-world and factory provisioning require specialist validation; recovery and repair become more constrained; implementation depends on hardware selection.

## Explicitly OPEN

SoC, root-of-trust implementation, TEE, secure storage/RPMB, discrete SE/eSE, hardware key API, biometric modality, trusted UI, attestation, KDF parameters and factory provisioning equipment.

## Validation

Evaluate candidate platforms for secure boot, rollback protection, key isolation, secure storage, TEE maintenance, provisioning, debug lockdown, recovery and power/performance. Verify BFU/AFU release, app/service authorization, non-exportability and secure-storage rollback on physical hardware.

## References

- [19 — Trusted Hardware and Key Management Architecture](../19-trusted-hardware-and-key-management-architecture.md)
- [ADR-0004](ADR-0004-security-baseline.md)
- [ADR-0005](ADR-0005-data-identity.md)
- [NIST SP 800-57 Part 1 Rev. 5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final)
- [NIST SP 800-193](https://csrc.nist.gov/pubs/sp/800/193/final)
- [OP-TEE documentation](https://optee.readthedocs.io/en/latest/)
