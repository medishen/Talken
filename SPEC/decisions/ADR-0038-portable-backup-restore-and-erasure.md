# ADR-0038 — Portable Backup, Restore, Owner Reset and Cryptographic Erasure

- **Status:** ACCEPTED
- **Date:** 2027-01-01
- **Decision owners:** Repository owner through delegated architecture decision; this ADR does not appoint a Product Owner, Architecture Decision Authority or G0 gate approver.

## Context

TALKEN requires owner-controlled backup/export, safe restore, credential recovery boundaries, owner reset, factory reset, transfer and retirement. These operations must preserve the DE/CE boundary and the authority split in ADR-0032, ADR-0035, ADR-0036 and ADR-0037. A portable backup must not become a copy of hardware identity or a way to export the device's protected key hierarchy.

## Standards basis

- RFC 9106 defines Argon2id and recommended parameter profiles. The memory-constrained profile selected here is 64 MiB, three passes, four lanes, 128-bit salt and 256-bit output.
- NIST SP 800-38D specifies GCM authenticated encryption. TALKEN uses AES-256-GCM for authenticated backup chunks; nonce uniqueness and authenticated associated data are mandatory.
- NIST SP 800-88 Rev. 2 is the media sanitization guidance baseline. Cryptographic erase and physical media sanitization are different claims; flash-controller behavior and evidence are device-specific.
- NIST SP 800-57 Part 1 Rev. 5 supplies the published key-management lifecycle baseline for generation, storage, use, rotation, revocation and destruction. A portable data archive is not a key-recovery mechanism.

## Options considered

### Option A — Back up raw device/owner filesystem images and key files

Rejected. Raw images capture hardware-specific layout and may include credentials, key wrappers, app grants, device identifiers and stale state. Copying keys would undermine hardware-bound key release and device identity separation.

### Option B — Export logical owner data through domain-owned APIs into an independently encrypted archive

Selected. Data is portable; credentials, keys, hardware identity and trust anchors remain device/provider-bound and are never exported.

### Option C — Mandatory cloud sync/recovery account

Rejected for the first-generation baseline. Export is owner-initiated to an owner-selected destination; no cloud account or remote service is mandatory for local operation.

## Decision

### 1. Separate credential recovery, data backup and key recovery

- **Credential change:** an authenticated owner changes the credential while the current owner session and protected Key Broker path are valid. Authentication and Key Broker update their own verifier/wrapping state; owner data is not exported or re-encrypted through a UI-level file operation.
- **Credential recovery/rebinding:** follows the protected recovery route defined by ADR-0035 and Issue #39 implementation work. No vendor, factory, SIM, device-identity certificate or universal master credential bypass exists.
- **Portable backup:** exports selected logical owner data into a passphrase-encrypted archive. It does not export K_DE, K_CE, K_AUTH, raw hardware handles, device identity private keys, boot/update signing keys, SIM/eSIM secrets or credentials.
- **Restore:** decrypts and validates the archive, then imports logical data into a newly enrolled owner profile with newly generated DE/CE keys and credentials. Restore does not resurrect the old device key hierarchy.
- **Key recovery:** is not implied by backup. Without a separately accepted, owner-held recovery mechanism that can authorize the original protected key hierarchy, forgotten credentials make old CE data unrecoverable; the supported path is an explicitly confirmed owner-data reset or restore from a prior portable backup.

### 2. Export authorization and destination

1. Export requires an authenticated, interactive, unlocked owner session (AFU + UNLOCKED) and explicit owner confirmation of the selected data categories and destination.
2. The trusted export workflow calls each authoritative domain service through its versioned export API. No raw owner database, filesystem path or encryption key is exposed to the Settings UI or an installable application.
3. The destination is owner-selected removable or otherwise explicitly authorized storage. An untrusted destination is assumed; the archive is encrypted before writing. Automatic cloud sync is not selected and no cloud account is required.
4. Export is read-only with respect to source data. A failed export does not delete or mutate source data. Incomplete temporary archives are clearly marked incomplete and are not presented as valid backups.
5. The user is told which categories were included or omitted, the archive date/version, and that losing the export passphrase makes that archive unrecoverable.

### 3. Version 1 portable backup container

The first-generation container is a versioned encrypted stream, not a raw device image. Its outer header contains only non-personal format metadata: magic/version, KDF identifier and parameters, random salt, AEAD identifier, random nonce base and framing version. The manifest and all record names, owner data and per-domain metadata are inside the authenticated ciphertext.

Cryptographic profile:
- Export passphrase is independent of the device unlock PIN/passphrase and has a minimum of 16 Unicode code points. No arbitrary character-composition rule is imposed. Common/compromised values are rejected where the local blocklist is available.
- Derive a 256-bit archive key using Argon2id v1.3 with the RFC 9106 memory-constrained profile: 64 MiB, three passes, four lanes and a unique random 128-bit salt.
- Encrypt the archive as independently authenticated chunks with AES-256-GCM. Each archive uses a fresh random 96-bit initial nonce under its unique archive key; it is treated as an unsigned integer and incremented once per chunk. Nonce wraparound or reuse aborts export.
- Associated data binds the canonical clear-header digest, format version, random archive ID, chunk sequence and declared plaintext length. The encrypted manifest includes record count, per-domain schema versions, content hashes/lengths and an export-completion marker. The reader validates KDF parameter and header length bounds before running the memory-hard KDF.
- The manifest and record paths remain encrypted. No personally identifying device metadata is placed in the clear header.
- Version 1 does not compress records before encryption. This avoids decompression ambiguity and compression-oracle complexity; any future compression requires a new reviewed format version.
- No custom cipher, KDF or cryptographic primitive is introduced. Unknown algorithms, KDF parameters or format versions are rejected, not silently downgraded.

The exact byte-level container framing is maintained in the machine-readable [backup/recovery policy](../backup-recovery-and-erasure-policy.json) and human-readable contract (SPEC/backup-recovery-and-erasure-policy.md). It must be versioned and covered by known-answer, truncation, tamper and interoperability tests before release.

### 4. Backup contents and exclusions

Included data is selected by the owner and exported only by its authoritative owner service: supported contacts, messages, call history, documents, media, app-private user content that exposes a reviewed export API, and explicitly selected non-secret preferences. Each record carries a schema version and logical object identity; it is not a raw database copy.

Never export:
- owner credential, verifier, PIN/passphrase or recovery authenticator secret;
- K_DE, K_CE, K_AUTH, provider-wrapped key blobs, raw hardware key handles or TEE/SE/RPMB data;
- device-identity private key, X.509 device certificate as an identity-continuity credential, boot/update/recovery signing keys, trust anchors or factory station credentials;
- SIM/eSIM credentials, PIN/PUK, IMSI, ICCID, EID, activation code or carrier secrets;
- session tokens, app permission grants, paired-device trust, D-Bus credentials or privileged service credentials;
- diagnostic secrets, raw logs, crash memory, cache or temporary data unless a separate owner-approved export category explicitly permits a minimized subset.

Apps and packages are not silently reinstalled from a backup. The archive may contain an inventory of app IDs/versions for user review, but actual packages must be reacquired from a trusted catalog and verified independently. Application permissions and grants are not restored; they return to deny/default and require fresh user consent. Device identity and production provisioning are never restored from owner backup.

### 5. Restore and untrusted-import handling

1. Restore requires a newly initialized target device, an authenticated owner session and explicit confirmation of the source archive and selected categories. The source archive is untrusted input.
2. Authenticate/decrypt the full archive and verify the completion marker, manifest, chunk tags, record hashes, schema versions and compatibility before mutating live owner data.
3. Parse in a restricted staging area. Reject path traversal, absolute paths, symlinks, hard links, device nodes, duplicate/conflicting IDs, unsupported record types, malformed Unicode, excessive sizes/counts and resource-exhaustion inputs. After fresh target DE/CE keys exist, decrypted records are staged only in a protected CE staging area inaccessible to the shell/apps; no plaintext is staged in DE, shared temporary paths, swap, crash dumps or diagnostics.
4. Stage domain data without replacing current authoritative records. Each domain owner validates and imports only its own records through its versioned API; no cross-service direct database writes.
5. Reconcile all required domain validations and capacity checks before the restore commit. Existing good owner data remains intact until the user-approved replacement/merge decision is ready.
6. Commit with a durable coordinator operation journal and idempotent per-domain import IDs. A lost reply is reconciled by operation ID and authoritative service state; never blindly replay a non-idempotent import.
7. Restore creates new credentials and fresh DE/CE keys. The user must enroll the primary credential on the target device. Old hardware-bound keys are not imported.
8. If restore fails before commit, discard staging and leave existing owner state unchanged. If a cross-service commit has begun and completion becomes uncertain, remain in RESTORE_PENDING and reconcile; do not claim success or expose a mixed state as complete.

### 6. Reset and transfer operation taxonomy

These operations are distinct and require separate UI confirmation and authorization:

- **Credential change:** requires current valid owner authentication; changes authentication/key-wrap state only. It does not erase owner data.
- **Credential recovery/rebind:** uses the separately approved recovery method; it never silently opens CE without proof for the existing key hierarchy.
- **Owner-data reset:** revokes the current owner profile, application grants and owner DE/CE keys, then returns the device to a provisioned-unowned state. Production device identity and boot trust remain.
- **Factory reset:** removes all owner data, application data, owner configuration, pairing state and local preferences; it preserves immutable boot trust and device identity unless an independently authorized trust operation requires otherwise.
- **Ownership transfer:** performs owner-data reset, revokes old pairing/grants and clears owner identifiers, then leaves the device provisioned-unowned for new enrollment. The per-device identity remains unchanged.
- **Retirement/decommissioning:** revokes or retires device identity and service credentials, performs owner-data/key disposition and the approved media sanitization method, and records the result.

No operation may be represented by a generic ambiguous “reset” action. The user must be told what remains, what is deleted, what cannot be recovered and whether an external backup still exists.

### 7. Cryptographic erasure and media sanitization

Cryptographic erasure is a claim about key destruction, not a synonym for deleting files or formatting a filesystem. It may be claimed only when:
- all copies of the keys needed to decrypt the target data are identified, including active keys, wrapped copies, recovery slots, replicas, snapshots, caches, swap/hibernation artifacts and service-held copies;
- Key Broker and the selected provider report successful invalidation/destruction of every relevant key object and wrapping path;
- the design proves that no alternate key, stale hardware slot, exported copy or recovery secret remains capable of decrypting the data;
- the operation record captures device/board/provider identity, key-object references (not secret values), method, provider result, firmware/software revision and verification evidence.

If the provider cannot prove destruction or a required key copy cannot be accounted for, the system reports erasure as NOT VERIFIED/INCOMPLETE and does not claim cryptographic erase. A missing reply is not proof of success.

Physical media sanitization is a separate activity under the current NIST SP 800-88 revision and the selected flash/storage controller. Host-level overwrite of flash files is not proof that over-provisioned, remapped or wear-levelled physical cells were sanitized. Use supported controller sanitize/secure-erase or validated destruction processes, and retain device-specific evidence. Cryptographic erasure does not automatically prove physical media sanitization.

External backups are outside the device's erase authority. The user must be told that reset/retirement does not delete copies previously exported to removable media or other destinations.

### 8. Owner lifecycle and recovery states

Owner reset/transfer uses the owner lifecycle in ADR-0036. Identity & Profile enters REMOVAL_PENDING; the coordinator closes new owner admission and obtains participant confirmations from Session Manager, Permission & Portal Broker, Key Broker and each domain owner. The state cannot return to ACTIVE after irreversible revocation begins. The coordinator commits ABSENT only when the required operations are durably reconciled.

Restore uses a distinct RESTORE_PENDING operation state in the coordinator journal and does not change the owner profile to ACTIVE until the domain imports and new key/credential setup are reconciled.

Recovery that cannot authorize the old key hierarchy never reconstructs or guesses the old keys. Without the separately approved recovery mechanism, old CE data is unrecoverable; user data may be restored only from a previously created valid portable backup.

## Consequences

### Positive
- Portable backups do not contain device or owner master keys and can be restored into a fresh device key hierarchy.
- Authenticated chunk encryption protects integrity as well as confidentiality of exported data.
- Restore is treated as untrusted import and is staged through domain authorities rather than filesystem replacement.
- Reset, transfer and retirement have distinct, explicit effects.
- Cryptographic erase and physical media sanitization claims remain evidence-based.

### Negative and residual risks
- Losing the independent export passphrase makes the archive unrecoverable.
- Portable backups are not a way to recover keys from a device whose credential and protected key path are lost.
- Domain export/import APIs, coordinator journal, compatibility migrations and provider-specific erasure evidence require implementation.
- NIST SP 800-88 sanitization method and evidence depend on the final storage controller/media.

## Validation

- Export tests verify Argon2id parameters, nonce uniqueness, chunk sequence, AAD binding, manifest encryption, tamper/truncation detection and rejection of unknown format versions.
- Restore tests cover path traversal, symlinks/hardlinks/device nodes, malformed manifests, duplicate IDs, oversized records, wrong passphrase, corruption, disk-full, partial import and restart at every commit boundary.
- Negative tests prove no credential, raw verifier, DE/CE key, device private key, SIM/eSIM secret, app permission or session token is exported.
- Key-destruction tests verify all key copies/slots are invalidated on the exact candidate provider; absence of proof is reported as unverified.
- Sanitization tests use the exact storage controller/media method and retained evidence; host file overwrite alone is not accepted as proof.
- No export/restore implementation, device key-recovery, cryptographic erase or physical sanitization result is claimed by this ADR.

## References

- [SPEC/08 — Data and Identity Architecture](../08-data-and-identity-architecture.md)
- [SPEC/19 — Trusted Hardware and Key Management](../19-trusted-hardware-and-key-management-architecture.md)
- [SPEC/24 — Device Setup and Lifecycle](../24-device-setup-provisioning-and-lifecycle.md)
- [SPEC/30 — Storage and Data Integrity](../30-storage-persistence-and-data-integrity-architecture.md)
- [ADR-0032 — Owner-Data Encryption and Key Release](ADR-0032-owner-data-encryption-and-key-release.md)
- [ADR-0035 — Local Owner Credential and Authentication Throttling](ADR-0035-local-owner-credential-and-authentication-throttling.md)
- [ADR-0036 — Owner Profile Lifecycle and Identity Service Contract](ADR-0036-owner-profile-lifecycle-and-identity-service-contract.md)
- [RFC 9106 — Argon2](https://datatracker.ietf.org/doc/html/rfc9106)
- [NIST SP 800-38D — GCM](https://csrc.nist.gov/pubs/sp/800/38/d/final)
- [NIST SP 800-88 Rev. 2 — Guidelines for Media Sanitization](https://csrc.nist.gov/pubs/sp/800/88/r2/final)
- [NIST SP 800-57 Part 1 Rev. 5 — Key Management](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final)
- [Portable backup/recovery policy](../backup-recovery-and-erasure-policy.md)
- [Machine-readable backup/recovery policy](../backup-recovery-and-erasure-policy.json)