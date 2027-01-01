# ADR-0035 — Local Owner Credential and Authentication Throttling Policy

- **Status:** ACCEPTED
- **Date:** 2027-01-01
- **Decision owners:** Repository owner through delegated architecture decision; this ADR does not appoint a Product Owner, Architecture Decision Authority or G0 gate approver.

## Context

ADR-0005 selects a local PIN or passphrase as the first-generation primary owner credential. ADR-0032 selects independently keyed DE/CE owner storage and assigns credential verification to Authentication Service and key activation to Key Broker. The project now needs a concrete local credential policy that resists both online guessing and offline extraction without inventing unqualified hardware capabilities.

TALKEN's owner unlock is a local device operation, not a remote account password verifier. NIST SP 800-63B-4 distinguishes centrally verified passwords from local activation secrets used to access an authenticator key. This ADR uses those requirements as a security reference, but does not claim that local device unlock by itself establishes NIST AAL2/AAL3 conformance.

## Standards basis and applicability

- **NIST SP 800-63B-4 (July 2025), §§3.1.1, 3.2.2 and 3.2.10:** password length/blocklist/usability guidance, retry throttling, and local activation-secret requirements. The local activation-secret section requires at least four characters, recommends at least six, and limits consecutive failed activation attempts to no more than ten. TALKEN adopts stronger PIN/passphrase length floors and the ten-attempt upper bound as product policy.
- **RFC 9106:** Argon2id and its recommended memory-constrained parameter profile. The profile is a baseline for measurement, not a claim of FIPS validation.
- **NIST SP 800-132:** storage-oriented password-based key derivation. NIST currently identifies this publication as planned for revision; this ADR selects RFC 9106 Argon2id for the local credential KDF rather than asserting that the old SP 800-132 profile defines Argon2.
- **ADR-0004, ADR-0005, ADR-0032:** defense in depth, local single-owner model, BFU/AFU separation, fscrypt DE/CE key release and no universal recovery bypass remain authoritative.

## Decision

TALKEN adopts a local PIN-or-passphrase credential, with mandatory hardware-backed retry enforcement and a memory-hard derivation path for production owner-key activation.

### 1. Credential forms and enrollment rules

Both forms are supported; the owner chooses one primary knowledge-based credential during first-run setup:

| Form | Minimum | Accepted form |
|---|---:|---|
| Numeric PIN | 8 decimal digits | Numeric string; leading zeroes are significant. |
| Passphrase | 12 Unicode code points | Spaces and Unicode characters; allow at least 64 code points and do not truncate. |

The product floors intentionally exceed NIST SP 800-63B-4's local activation-secret minimum/recommendation of four/six characters. The eight-digit PIN and twelve-code-point passphrase are TALKEN product policy, not a claim that these lengths alone make an authenticator secure.

- Enrollment MUST reject common/compromised values and predictable PINs (for example, repeated digits, ascending/descending sequences, obvious date values and device/owner-derived values). The blocklist is guidance, not a replacement for retry controls.
- No other character-composition rule is imposed. Do not require an arbitrary mix of uppercase, lowercase, digits or symbols.
- Passphrase entry SHOULD support paste and password-manager/autofill input where the trusted UI supports it. The full credential is verified; silent truncation is prohibited.
- If Unicode is accepted, normalize using Unicode NFC consistently before derivation; count Unicode code points for the minimum length and document the exact transformation. Do not apply locale-sensitive case folding or destructive whitespace rewriting.
- A credential hint, security question/KBA, or remote cloud account MUST NOT be a recovery substitute.
- The system MUST NOT force arbitrary periodic credential changes. It requires a change after evidence of compromise or an owner-authorized authenticator replacement.
- Raw credential bytes exist only transiently in the trusted authentication path. They MUST NOT be written to logs, diagnostics, crash dumps, swap, persistent caches or service databases. Clear temporary buffers as soon as the authentication operation completes.

### 2. Credential derivation and key separation

The credential is not an fscrypt master key and MUST NOT be used directly as `K_DE`, `K_CE`, a device identity key or a wrapping key.

The initial local derivation profile is **Argon2id v1.3, 64 MiB memory, three passes, four lanes, 128-bit unique random salt and 256-bit output**. RFC 9106 identifies this as its second recommended profile for memory-constrained environments. The implementation records the algorithm/version and parameters with the protected credential record. It MUST NOT silently lower the memory/time cost below this baseline; any lower profile requires a new reviewed ADR and explicit residual-risk decision. If target hardware cannot meet the memory/latency envelope, the design must be revisited rather than quietly weakening the KDF.

The derived output is an intermediate input to a domain-separated Key Broker operation; it is not itself a DE/CE key. The production flow also requires a separate random device-bound authentication secret (`K_AUTH`) held by the approved protected provider and distinct from `K_DE`, `K_CE`, device identity, boot/update, SIM and application keys. The provider must verify the derived candidate or perform the corresponding protected unwrap internally. It MUST NOT expose `K_AUTH`, a raw verifier, a generic MAC oracle or an unrestricted signing/derivation oracle to normal-world callers.

The credential record stores only the unique salt, algorithm/version/parameters and a protected verifier or hardware-wrapped key object. It MUST NOT contain the raw credential or plaintext `K_AUTH`. The hardware provider's verification and attempt counter are the security boundary for physical/offline attacks; an extracted filesystem image alone must not be sufficient to test unlimited guesses.

### 3. Retry and lockout policy

- The production primary credential is limited to **ten consecutive failed attempts**. This is an upper bound, not a target to maximize. The protected authenticator/provider enforces the counter; Authentication Service presents state and coordinates the user-facing flow.
- A progressive delay begins after the third consecutive failure: 30 seconds, then exponential increase, capped at one hour. Delays are additional usability/friction controls; they are not a substitute for the hardware-backed counter.
- The failed-attempt counter and lockout state MUST survive reboot, power loss, clock rollback and normal storage restoration. They MUST NOT be cleared by reboot, safe-mode entry, factory-service command, restoring a filesystem snapshot or changing the wall clock.
- On the tenth consecutive failure, the credential authenticator is disabled. Re-enablement requires the owner's separately authorized recovery/rebinding procedure defined by Issue #39, or an explicitly confirmed destructive owner-data reset when no recovery material exists. There is no vendor, factory, support or universal master credential to bypass this state.
- A successful local authentication resets the consecutive-failure count only after the protected provider confirms success. A new PIN/passphrase, new boot, service restart or new login UI session MUST NOT reset the counter.
- Counter updates are atomic and monotonic. The provider MUST fail closed if counter integrity or freshness cannot be established. It MUST NOT roll back a failed-attempt count after power interruption.
- This ten-attempt rule is adopted as TALKEN product policy and is aligned with the NIST activation-secret upper bound when the local credential activates a protected authenticator. It is not a general statement that NIST mandates ten attempts for every kind of local phone unlock.

### 4. Hardware boundary and offline-guessing resistance

Production owner authentication requires a demonstrated hardware-protected verification/key-activation boundary with a persistent retry counter. Acceptable candidate mechanisms may include a TEE, Secure Element or another validated SoC protected key provider; this ADR does not select a vendor or hardware component.

The protected interface MUST provide a narrow verify/unwrap operation with:
- authenticated caller identity and explicit purpose/owner binding;
- the persistent failure counter and retry-delay enforcement inside the protected boundary;
- verification of the credential-derived candidate without disclosing the stored verifier or `K_AUTH`;
- successful activation of only the authorized owner-key hierarchy through Key Broker;
- typed failure for tampered, rolled-back, unavailable or inconsistent counter/provider state.

A normal-world timer, filesystem counter or user-space delay is not sufficient to claim resistance to offline guessing or physical counter rollback. If a candidate lacks a protected retry/key-derivation facility, it may be used for development experimentation only; the production security claim remains BLOCKED until an approved platform design or explicit risk acceptance exists. No silent software-only downgrade is permitted.

This boundary protects the stored verifier and retry authority. It does not claim a trusted PIN-entry/display path or protection against a compromised running kernel capturing the credential. Such a claim requires separate trusted-input/display evidence under the selected hardware platform.

### 5. BFU/AFU, reboot, suspend and key release

- On every boot/reboot, the owner state is BFU and CE data remains unavailable. The persistent failure counter remains intact.
- Authentication Service validates the local credential. Key Broker authorizes and activates only the required owner-key operations; successful authentication is not a blanket authorization for the caller.
- After successful authentication during the current boot, the device may enter AFU. A normal screen lock returns the interactive session to LOCKED, requiring reauthentication for interactive APIs. Consistent with ADR-0005, screen lock does not automatically evict every CE key needed for explicitly approved background phone behavior.
- Suspend/resume preserves the boot's BFU/AFU state only if the protected provider and memory-retention path retain integrity; the interactive session returns locked according to the session policy. Unknown or rolled-back provider state fails closed.
- A full reboot, power loss requiring a cold boot, key-provider reset or loss of required integrity state returns owner data to BFU. No credential, session token or cached authentication result may be reused to skip the first-unlock flow.

### 6. Biometrics and alternate authenticators

Biometrics are **not required and are not selected for first generation**, consistent with ADR-0005. A later biometric option may serve only as a convenience activation factor for a separate protected authenticator. It MUST:
- retain PIN/passphrase as an available non-biometric alternative;
- perform matching and template protection in an appropriately isolated provider where supported;
- meet the applicable NIST SP 800-63B-4 biometric controls, including presentation-attack detection, per-attempt limits and false-match performance testing;
- never become the sole means of owner recovery or release raw owner-data keys.

Biometric hardware, modality, PAD implementation and numerical biometric thresholds remain open under platform qualification.

### 7. Recovery and reset boundary

Issue #39 owns offline recovery material, enrollment, backup, credential reset, lost-credential behavior and the destructive reset flow. That work must be designed consistently with this ten-attempt disable policy before production enrollment is qualified.

A credential reset without proof of access to the existing key hierarchy MUST NOT preserve or decrypt old CE data. If no recovery material can authorize the previous keys, the only supported route is an explicitly confirmed owner-data reset and new enrollment. No remote service, factory credential, SIM identity or board-replacement process silently restores owner-data access.

## Consequences

### Positive
- Supports both convenient numeric unlock and stronger memorable passphrases.
- Distinguishes online guessing controls from offline storage-verifier attacks.
- Protects the retry authority and credential verifier from simple filesystem rollback/extraction.
- Keeps owner credentials separate from fscrypt master keys and all other trust domains.
- Retains local/offline owner authentication with no cloud dependency.

### Negative and residual risks
- A hardware-backed retry/key-activation provider is a production dependency that has not been selected or demonstrated.
- The 64 MiB Argon2id profile adds measurable memory and latency cost at unlock; target hardware must be measured.
- Ten failures can disable the primary credential and make data unrecoverable without the separately configured recovery path in Issue #39.
- The credential is not protected against all attacks on a compromised kernel or untrusted input/display path.
- Biometrics, trusted input/display, hardware provider and recovery implementation remain unqualified.

## Validation

- Static review confirms form lengths, no composition/periodic-rotation rule, key separation and the distinction between local activation secrets and centrally verified passwords.
- Target-platform measurements validate the Argon2id latency/RSS/energy profile under cold and warm conditions and memory pressure.
- Hardware tests prove the retry counter survives reboot, power loss, storage rollback and clock changes; the tenth failure disables the authenticator; success/recovery semantics are correct.
- Offline storage-image inspection proves no raw credential, plaintext verifier, `K_AUTH`, `K_DE` or `K_CE` is present.
- BFU/AFU, suspend/resume, service-restart, provider-loss, wrong-credential and lock-barrier tests use the exact selected board, key provider, firmware and build identity.
- No NIST AAL conformance, hardware-protected key path, offline-guessing resistance or runtime enforcement is claimed until the corresponding evidence is retained.

## References

- [SPEC/08 — Data and Identity Architecture](../08-data-and-identity-architecture.md)
- [SPEC/19 — Trusted Hardware and Key Management](../19-trusted-hardware-and-key-management-architecture.md)
- [ADR-0005 — Local-First Single-Owner Identity](ADR-0005-data-identity.md)
- [ADR-0032 — Owner-Data Encryption and BFU/AFU Key Release](ADR-0032-owner-data-encryption-and-key-release.md)
- [NIST SP 800-63B-4 — Digital Identity Guidelines: Authentication and Authenticator Management](https://pages.nist.gov/800-63-4/sp800-63b.html)
- [RFC 9106 — Argon2 Memory-Hard Function](https://datatracker.ietf.org/doc/html/rfc9106)
- [NIST SP 800-132 — Password-Based Key Derivation for Storage Applications](https://csrc.nist.gov/pubs/sp/800/132/final) (NIST has announced a planned revision; this ADR does not claim the 2010 publication specifies Argon2id.)
