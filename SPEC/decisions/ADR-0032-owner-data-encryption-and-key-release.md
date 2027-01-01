# ADR-0032 — Owner-Data Encryption and BFU/AFU Key-Release Architecture

- **Status:** ACCEPTED
- **Date:** 2027-01-01
- **Decision owners:** TALKEN project

## Context

ADR-0004 requires encryption at rest for personal and sensitive persistent data. ADR-0005 establishes a local single-owner model, BFU/AFU separation, a local PIN/passphrase credential, and no universal recovery secret. The exact credential, Argon2id and retry policy is now defined in [ADR-0035](ADR-0035-local-owner-credential-and-authentication-throttling.md). The remaining architectural choice is how to implement DE/CE as independently unlockable data classes without selecting an unsupported SoC, filesystem, storage controller, TEE or Secure Element.

The first-generation device is a low-power embedded Linux system. The storage design should use maintained kernel facilities, keep the key lifecycle separate from application authorization, and avoid unnecessary encryption layers or custom cryptography.

## Constraints

- ADR-0004 and ADR-0005 remain authoritative.
- The device returns to BFU after every reboot; CE data is unavailable until successful local owner authentication.
- Screen lock is not automatically equivalent to key eviction; approved AFU background behavior remains possible under explicit policy.
- No universal credential, vendor bypass, shared fleet secret or custom cryptographic algorithm is permitted.
- Filesystem selection and storage-media qualification remain under Issue #155; candidate hardware/key-provider qualification remains under Issues #30, #115–#117 and #119–#120.
- A P0 software fixture may exercise the logical state machine but cannot claim hardware-rooted key isolation.

## Options considered

### Option A — Block-device encryption only (dm-crypt)

Advantages:
- Encrypts the complete mapped block device, including filesystem metadata.
- Uses the Linux device-mapper and kernel crypto infrastructure.

Disadvantages:
- A single unlocked mapping does not itself preserve separate BFU/AFU key-release semantics. Separate DE and CE mappings or an additional inner mechanism would be needed.
- It does not provide the directory-tree key lifecycle needed for independently protected DE/CE areas without extra volume/layout complexity.
- It can add another dependency on boot and storage-controller mapping behavior.

### Option B — Filesystem-level encryption with fscrypt v2

Advantages:
- Native filesystem integration and independently keyed directory trees.
- Supports separate DE and CE key lifecycles on a supported filesystem.
- Avoids a second block-encryption layer on every owner-data I/O.
- The kernel API supports key addition/removal and hardware-wrapped-key integration on capable platforms.

Disadvantages:
- Non-filename filesystem metadata remains visible in the offline storage image.
- It does not provide integrity/authentication of stored file contents.
- While keys are active, the running kernel and normal Linux access controls remain the security boundary.

### Option C — Mandatory dm-crypt plus fscrypt layering

Advantages:
- Adds block-level confidentiality for filesystem metadata while retaining per-directory DE/CE keys.

Disadvantages:
- Adds another key hierarchy, mapping, boot dependency and I/O path.
- May add latency, CPU and energy cost; inline-encryption compatibility is platform-specific.
- It is not justified unless metadata confidentiality is an accepted product requirement or candidate hardware demonstrates a concrete need.

## Decision

**Select Option B: fscrypt v2 as the first-generation owner-data encryption mechanism.**

1. All new encrypted owner-data directory trees MUST use fscrypt policy v2. Policy v1 is deprecated and MUST NOT be used.
2. The baseline mode pair is AES-256-XTS for file contents and AES-256-CBC-CTS for filenames. This is the upstream kernel documentation's recommended default pair. HCTR2 may be evaluated later only with end-to-end kernel/tool/compatibility support.
3. The DE and CE trees MUST use independent, cryptographically random master keys of at least 256 bits for the selected AES-256 modes. The credential MUST NOT be used directly as an fscrypt master key.
4. The DE key is device-bound and may be activated only after verified boot/integrity checks for the explicitly approved DE allowlist. The CE key is owner-profile-bound and MUST remain unavailable in BFU until Authentication Service verifies the local owner credential and Key Broker authorizes release.
5. Key Broker owns key creation, wrapping/provider access, authorization, kernel installation, rotation, revocation and destruction. Applications receive no raw master keys or unrestricted key handles. Domain services and SELinux remain authoritative for data access after key activation.
6. Hardware-wrapped fscrypt keys and inline encryption SHOULD be used where supported and verified. The selected hardware provider, TEE, Secure Element, RPMB and exact boot chain remain open. Unsupported hardware wrapping is a recorded residual risk requiring explicit platform/security review; no production security claim may silently downgrade.
7. dm-crypt is not an additional mandatory layer over DE/CE trees in the first-generation baseline. The documented metadata leakage of fscrypt is accepted for this threat model. A new metadata-confidentiality requirement or platform evidence may justify a later dm-crypt layer, but requires measurement and a new ADR.
8. Persistent unencrypted swap, hibernation images, crash dumps or diagnostics containing CE plaintext or raw keys are prohibited. Hibernation remains excluded by ADR-0003.
9. fscrypt is a confidentiality mechanism, not data-integrity/authenticity proof, application sandbox or defense against a compromised running kernel. SELinux, Unix permissions, service isolation, transaction durability and corruption recovery remain separate controls.
10. BFU/AFU, key eviction, reset and recovery semantics are normative as detailed in SPEC/08 §5 and §7. The implementation MUST NOT claim instantaneous memory sanitization merely because a master key was removed; open files, in-use per-file keys, processes and caches must be handled and verified.

The filesystem implementation remains an evidence-based choice among maintained candidates supporting fscrypt v2 (currently ext4 and F2FS). This ADR does not choose the final filesystem, storage medium, partition map, SoC, TEE, SE, hardware key provider or biometric hardware.

## Consequences

### Positive
- DE/CE are separate cryptographic domains with independent activation conditions.
- The storage mechanism is a maintained Linux kernel facility, not a custom encryption format.
- The baseline avoids mandatory double encryption and preserves a clear policy/mechanism boundary.
- Key ownership is centralized in Key Broker while data authorization remains with each service and SELinux.
- Hardware-specific decisions remain traceable to candidate evidence rather than vendor assumptions.

### Negative and residual risks
- Filesystem metadata such as file sizes, timestamps, permissions and extended attributes is not protected by fscrypt.
- Once a key is active, a compromised kernel/root context can access the corresponding plaintext.
- Key removal does not guarantee immediate erasure of all cached plaintext or keys for in-use files.
- Hardware-wrapped-key support and secure key release vary by platform and require candidate qualification.
- Filesystem and storage behavior must be tested under crash, power-loss, corruption, backup and recovery scenarios.

## Validation

- Static contract checks confirm distinct DE/CE keys, v2-only policy, supported mode pair, key ownership and no plaintext credential/key exposure.
- P0 tests use synthetic owner identity and a test-only key provider; they prove only the software state machine and must not be presented as hardware security evidence.
- Candidate-board tests identify exact kernel, filesystem, BSP, storage controller, firmware and key provider; prove v2 policy support, key release in BFU/AFU, wrong-credential denial, key eviction, crash/reboot recovery and data access isolation.
- Security validation must include offline inspection of the storage image and document the metadata that remains visible.
- Performance and energy impact must be measured on representative hardware before any optional block-encryption or inline-encryption optimization is accepted.
- Reset/transfer validation must prove old owner keys and grants become unusable; physical flash sanitization claims require separate media-specific evidence.

## References

- [SPEC/08 — Data and Identity Architecture](../08-data-and-identity-architecture.md)
- [SPEC/07 — Security Architecture](../07-security-architecture.md)
- [SPEC/19 — Trusted Hardware and Key Management](../19-trusted-hardware-and-key-management-architecture.md)
- [ADR-0003 — Power Management](ADR-0003-power-architecture.md)
- [ADR-0004 — Security Baseline](ADR-0004-security-baseline.md)
- [ADR-0005 — Local-First Identity](ADR-0005-data-identity.md)
- [ADR-0016 — Trusted Hardware and Key Management](ADR-0016-trusted-hardware-and-key-management.md) (PROPOSED)
- [Linux fscrypt documentation](https://docs.kernel.org/filesystems/fscrypt.html)
- [Linux inline encryption documentation](https://docs.kernel.org/next/block/inline-encryption.html)
- [NIST SP 800-111 — Guide to Storage Encryption Technologies for End User Devices](https://csrc.nist.gov/pubs/sp/800/111/final)
- [NIST SP 800-132 — Password-Based Key Derivation for Storage Applications](https://csrc.nist.gov/pubs/sp/800/132/final) (planning note: NIST announced a revision; this ADR does not select its KDF parameters)
