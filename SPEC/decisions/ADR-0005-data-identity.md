# ADR-0005 — Local-First Single-Owner Identity and Data Model

- **Status:** ACCEPTED
- **Date:** 2026-12-30
- **Decision owners:** TALKEN project

## Context

TALKEN is a Linux-based smart phone that stores personal information and runs independently managed system services and applications. It needs a clear owner model, local authentication, private data areas, and separation from device and SIM identities.

The product prioritizes simplicity and should remain usable without requiring a vendor cloud account.

## Options considered

### Cloud-account-first identity

Require an online account to establish ownership, authenticate the user, and recover access.

**Rejected** for the first-generation baseline. It creates a network/service dependency for core local device operation and couples device ownership to an external identity provider.

### General-purpose multi-user Linux account model

Expose multiple human Unix accounts, user switching, and guest sessions as the default phone model.

**Not selected** for the first generation. It adds user/session lifecycle, storage, permissions, and UX complexity without an accepted requirement. Linux service identities and application isolation remain distinct from the single human owner profile.

### Local-first single-owner model

Create one local owner profile at setup, keep device/SIM/service/application identities distinct, and mediate access to protected data through system services.

**Selected.**

### systemd-homed as the owner-account manager

systemd-homed provides home-area and human-user account management, including optionally encrypted storage. It was considered as an implementation component, but is **not selected as the complete TALKEN identity architecture**. TALKEN requires phone-specific BFU/AFU behavior, a restricted pre-unlock service allowlist, a dedicated authentication/key-release boundary, and application permission brokers. Individual systemd components MAY be reused if later prototypes prove compatibility, but they do not replace these product-level contracts.

## Decision

TALKEN first generation adopts a local-first, single-primary-owner model.

The accepted decisions are:

1. One primary local owner profile is created during first-run setup.
2. The device MUST be usable without cloud registration or online account authentication.
3. Device identity, owner identity, SIM/subscriber identity, system-service identity, and application identity MUST be distinct.
4. Owner profile identifiers are random internal identifiers, not personal or hardware identifiers.
5. System services use dedicated OS identities and SELinux domains.
6. Applications do not share the owner's broad OS identity and access owner data only through authorized broker APIs.
7. A PIN or passphrase is the baseline local primary authentication method; supported forms, local derivation and protected retry policy are defined by [ADR-0035 — Local Owner Credential and Authentication Throttling](ADR-0035-local-owner-credential-and-authentication-throttling.md).
8. The platform distinguishes Before First Unlock and After First Unlock states; CE owner data is unavailable after reboot until successful authentication.
9. Screen lock blocks interaction but does not automatically imply eviction of every owner-data key from memory; background access follows explicit policy.
10. DE data is minimized and allowlisted; personal content and notification contents remain unavailable before first unlock by default.
11. Application-private data is isolated by default.
12. Reset and ownership transfer invalidate prior owner-data keys and app grants.
13. No universal master credential or undocumented recovery bypass exists.
14. Multiple human profiles and guest mode are deferred from the first-generation baseline.

## Rationale

This design preserves offline ownership and local operation while maintaining distinct security principals. It prevents SIM replacement from changing the owner account, avoids exposing device identifiers as app tracking IDs, and provides a manageable first-generation owner experience.

The BFU/AFU distinction avoids the incorrect assumption that screen lock and cryptographic key eviction are the same operation. It permits controlled background phone behavior after the first successful unlock while still requiring owner authentication after reboot.

## Consequences

### Positive

- Local setup and use do not depend on cloud availability.
- SIM identity and owner identity are decoupled.
- Service and application privileges are easier to audit.
- Data sharing is explicit and mediated.
- Pre-unlock exposure is minimized.
- First-generation UX and account lifecycle remain simpler than multi-user support.

### Negative and risks

- A single owner profile does not support shared-device or guest scenarios.
- Local credential recovery is harder without a cloud account.
- The DE/CE split requires careful service design and may constrain pre-unlock features.
- Application isolation and broker APIs require substantial platform work.
- Screen-lock behavior must balance convenience, background function, and memory-resident key exposure.

## Explicitly OPEN

This ADR does not select biometric hardware, the Key Broker hardware provider, DE/CE directory map, filesystem/encryption layout, application package/runtime model, recovery-key format, backup destination, or privacy-preserving device identifier API. The local credential policy itself is selected in ADR-0035; recovery-key format and credential-reset flows remain tracked by Issue #39.

## Validation

Validation requires offline first-run setup, owner authentication and lock-state tests, BFU/AFU data-access tests, app/service identity isolation, D-Bus authorization tests, notification redaction, SIM replacement without owner change, owner reset, cryptographic erasure, and application uninstall/data-retention tests.

## References

- [03 — System Architecture](../03-system-architecture.md)
- [05 — Software Architecture](../05-software-architecture.md)
- [07 — Security Architecture](../07-security-architecture.md)
- [08 — Data and Identity Architecture](../08-data-and-identity-architecture.md)
- [ADR-0004 — Defense-in-Depth Security Baseline](ADR-0004-security-baseline.md)
- [ADR-0035 — Local Owner Credential and Authentication Throttling](ADR-0035-local-owner-credential-and-authentication-throttling.md)
- [Linux fscrypt documentation](https://docs.kernel.org/filesystems/fscrypt.html)
- [D-Bus API Design Guidelines](https://dbus.freedesktop.org/doc/dbus-api-design.html)
