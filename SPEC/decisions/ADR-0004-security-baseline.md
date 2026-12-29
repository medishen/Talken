# ADR-0004 — Defense-in-Depth Security Baseline

- **Status:** ACCEPTED
- **Date:** 2026-12-29
- **Decision owners:** TALKEN project

## Context

TALKEN is an embedded Linux smart phone. It handles personal information, credentials, communications, network connectivity, software updates, and physical interfaces. Security must be part of the system architecture rather than a collection of application-level features.

The project needs a security baseline that can be implemented incrementally while remaining independent of a not-yet-selected SoC.

## Options considered

### Minimal Linux defaults

Use ordinary Unix permissions, a signed update process, and a limited set of services.

**Rejected** as insufficient for a connected personal device with multiple privileged services and an eventual application model. It does not define a robust mandatory-access-control boundary.

### Android-derived full security architecture

Adopt Android's complete verified boot, application runtime, permission, and compatibility architecture.

**Not selected** because TALKEN's accepted product baseline is embedded Linux with native applications rather than AOSP. Useful security concepts may inform design, but the platform is not being replaced.

### Defense-in-depth Linux architecture

Combine hardware-rooted boot verification, immutable verified system image, signed updates, SELinux, service sandboxing, encryption at rest, least privilege, production lockdown, and security maintenance.

**Selected.**

## Decision

TALKEN adopts a defense-in-depth security baseline.

The following are accepted:

1. Hardware-rooted verified boot on production hardware wherever supported by the selected SoC.
2. Authenticated boot stages and dm-verity for the read-only system root filesystem when compatible with the boot chain.
3. Locked production boot policy and separation of development and production trust anchors.
4. Anti-rollback strategy for security-critical boot and system components.
5. Signed RAUC update bundles, with protected release-signing keys and a trusted recovery path.
6. SELinux as the MAC framework, enforcing in production.
7. Least-privilege services, dedicated identities/domains, and per-service systemd sandboxing.
8. Encryption at rest for personal user data and sensitive persistent device data.
9. Explicit permissions and brokered access for sensitive resources.
10. Default-deny network exposure and a restricted production debug/factory interface.
11. Per-release SBOM, vulnerability review, and a documented security-update process.
12. No custom cryptographic algorithms or protocols.

## Rationale

This design combines different controls that address different failure modes. Boot verification and system integrity protect the software that starts; signed updates protect the update path; SELinux and service isolation limit lateral access; encryption protects offline data; debug lockdown reduces physical attack surface; and vulnerability management addresses defects in the software supply chain.

No single control is treated as a substitute for the others.

## Consequences

### Positive

- Security boundaries are explicit and testable.
- A compromised unprivileged service has a constrained path to other system resources.
- Production system modification and unauthorized updates become detectable or preventable.
- Offline access to personal data is constrained by encryption.
- Production and development trust are separated.
- Security maintenance becomes a defined product responsibility.

### Negative and risks

- SELinux policy development and maintenance add engineering effort.
- Hardware-rooted boot, rollback protection, and hardware-backed keys constrain SoC selection.
- Encryption and credential gating require a carefully designed pre-unlock service model.
- A/B updates, verified root filesystems, and recovery must be integrated and tested together.
- Security controls can reduce compatibility or usability if permissions and recovery paths are poorly designed.

## Explicitly OPEN

This ADR does not select a SoC, TEE, secure element, key-storage part, exact bootloader, anti-rollback counter, user unlock factor, DE/CE data layout, filesystem, encryption key derivation, third-party application sandbox runtime, SBOM format, or security support lifetime. These require platform evidence or separate product decisions.

## Validation

Acceptance requires a candidate-hardware boot-chain demonstration, production SELinux enforcing policy, service-hardening review, encrypted user-data prototype, signed-update and rollback tests, recovery authentication tests, production debug lockdown, and an operating SBOM/vulnerability response process.

## References

- [03 — System Architecture](../03-system-architecture.md)
- [05 — Software Architecture](../05-software-architecture.md)
- [06 — Power Architecture](../06-power-architecture.md)
- [07 — Security Architecture](../07-security-architecture.md)
- [ADR-0002 — Linux-Based Embedded Software Platform](ADR-0002-linux-platform.md)
- [ADR-0003 — Hierarchical Power Management Architecture](ADR-0003-power-architecture.md)
