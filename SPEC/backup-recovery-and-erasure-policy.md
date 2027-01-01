# TALKEN Portable Backup, Restore, Reset and Erasure Policy

- **Status:** ACCEPTED architecture baseline under [ADR-0038](decisions/ADR-0038-portable-backup-restore-and-erasure.md).
- **Canonical machine-readable policy:** [backup-recovery-and-erasure-policy.json](backup-recovery-and-erasure-policy.json).
- **Data/key model:** [SPEC/08](08-data-and-identity-architecture.md), [SPEC/19](19-trusted-hardware-and-key-management-architecture.md), [ADR-0032](decisions/ADR-0032-owner-data-encryption-and-key-release.md).
- **Owner lifecycle:** [ADR-0036](decisions/ADR-0036-owner-profile-lifecycle-and-identity-service-contract.md).
- **Evidence boundary:** architecture only; no export/restore implementation, key destruction or media sanitization is claimed. G0 remains BLOCKED, ADR-0031 remains PROPOSED and P0 remains NOT_STARTED.

## 1. The essential distinction

A portable backup contains logical owner data, **not the device's key hierarchy**. It does not carry K_DE, K_CE, K_AUTH, hardware key handles, device identity or boot/update trust. Restore recreates the owner on the target device with a new owner ID, new credentials and new DE/CE keys.

A backup passphrase protects the archive; it is not a replacement device-unlock credential and does not recover a hardware-bound key. Losing the export passphrase loses that archive. Losing the device credential without an approved recovery method makes the old CE data unrecoverable; the supported alternative is an explicitly confirmed reset or restore from a previously created portable backup.

## 2. Portable archive format v1

| Property | Selected value |
|---|---|
| Format | Versioned logical owner-data archive; no raw filesystem or device image |
| KDF | Argon2id v1.3 |
| KDF parameters | 64 MiB memory, 3 passes, 4 lanes, 128-bit unique salt, 256-bit output |
| Export passphrase | Independent of device credential; minimum 16 Unicode code points; NFC normalized |
| AEAD | AES-256-GCM with 128-bit tag |
| Nonce | Fresh random 96-bit per-archive base plus unique monotonically increasing chunk counter |
| Chunking | Independently authenticated chunks, at most 4 MiB plaintext |
| AAD | SHA-256 digest of canonical clear header, format version, random archive ID, chunk sequence, declared plaintext length and framing version |
| Compression | None in v1 |
| Clear header | Format/KDF/AEAD/framing parameters only; no owner/device IDs, categories, record names or PII |
| Completion | Encrypted manifest and terminal completion marker; incomplete archives are not valid backups |

The manifest contains the selected category inventory, schema versions, record counts, hashes and lengths. Record names and owner data stay inside authenticated ciphertext. Unknown versions or weaker parameters are rejected; the reader does not silently downgrade.

### Export flow

1. Require AFU and interactive UNLOCKED session verified by Authentication Service and Session Manager.
2. Owner explicitly selects data categories and destination.
3. Each domain owner exports only its own supported logical records through a versioned API.
4. Encrypt as chunks before writing to destination; do not create plaintext temporary export files.
5. Write encrypted manifest and terminal completion marker only after all records are exported and authenticated.
6. Read back and verify destination length, archive structure and AEAD integrity before reporting export verified.
7. On failure, leave source data unchanged and mark partial output incomplete; clean up where possible and never report a valid backup.

### Portable data categories

| Category | Included | Excluded |
|---|---|---|
| `contacts` | owner-selected supported contacts and groups | device identity, SIM/eSIM, credentials and app grants |
| `messages` | owner-selected SMS/MMS content and supported attachments after domain export | carrier secrets and radio identity |
| `call-history` | owner-selected call-history records | live call state, emergency call trust and modem secrets |
| `documents-and-media` | owner-selected user files and media through Document/Storage Broker | OS images, raw partitions, caches and diagnostics memory |
| `owner-preferences` | owner-visible preferences explicitly classified as portable | DE/CE keys, security provider state, device-specific hardware configuration and BFU protected state |
| `application-data` | only when an app provides a reviewed versioned export/import contract | packages, executable code, app permissions, tokens, installation identity, private key material |

### Never exported

- device or owner master keys K_DE, K_CE, K_AUTH or provider-wrapped copies
- raw credentials, PIN/passphrase, verifier, retry counters or recovery authenticator secrets
- device identity private key, production X.509 identity credential as a continuity credential, boot/update/recovery trust anchors or signing keys
- SIM/eSIM PIN/PUK, IMSI, ICCID, EID, activation codes, carrier credentials or subscriber secrets
- D-Bus sender identity, session tokens, app permission grants, paired-device trust or privileged service credentials
- raw databases, filesystem images, system partitions, swap, logs, crash memory, caches or temporary staging

Apps/packages are not silently reinstalled from a backup. An app may export its own owner data only through a reviewed, versioned contract. Application permissions and grants are never restored; they return to deny/default and require fresh owner consent.

## 3. Restore

The archive is untrusted input. All cryptographic and structural validation occurs before any live owner data is mutated.

- authenticate/decrypt the whole archive
- verify terminal completion marker
- verify all AEAD tags and manifest digests
- check schema compatibility and resource limits
- reject path traversal, absolute paths, symlinks, hard links, device nodes and unsupported record types
- validate Unicode, IDs, references, file sizes/counts and duplicate/conflicting records
- verify adequate free space and domain service readiness

Restore proceeds into a restricted staging area. After fresh target DE/CE keys are provisioned, decrypted records are staged only in a protected CE area inaccessible to shell/apps; no plaintext staging is written to DE, shared temp paths, swap, crash dumps or diagnostics. Each authoritative domain service validates and imports its own records through a versioned API; no UI/coordinator writes directly into service databases. A durable coordinator journal and idempotent per-domain operation IDs allow crash recovery without blind replay.

Restore creates a new profile ID, new local owner credential and new DE/CE keys. It does not restore device identity, SIM/eSIM secrets, boot trust, sessions or application grants. If restore fails before commit, existing good owner data remains unchanged. If a multi-service commit becomes uncertain, the operation remains RESTORE_PENDING until every participant is reconciled.

## 4. Reset, transfer and retirement are separate operations

| Operation | Effect | Authorization |
|---|---|---|
| `CREDENTIAL_CHANGE` | Changes credential/authentication state while current owner authorization and protected Key Broker path are valid; no data erasure. | AFU + interactive UNLOCKED |
| `CREDENTIAL_RECOVERY` | Uses a separately approved owner-held recovery/rebinding method; cannot silently reconstruct unavailable hardware-bound keys. | ADR-0035 and owner-authorized recovery path |
| `OWNER_DATA_RESET` | Revokes owner profile, owner DE/CE keys, application grants and domain-owned data; returns device to provisioned/unowned. | authenticated owner or approved non-decrypting recovery authorization |
| `FACTORY_RESET` | Removes owner/application data, owner configuration, grants and pairing state; retains production boot trust and device identity unless separately revoked. | explicit owner confirmation or approved trusted recovery ceremony |
| `OWNERSHIP_TRANSFER` | Runs owner-data reset, retires previous-owner grants/pairings and returns to provisioned/unowned for new owner; SIM/eSIM handling is separately disclosed. | authenticated owner or approved non-decrypting transfer route |
| `OS_RECOVERY_REINSTALL` | Restores an authenticated compatible system image; data preservation or wiping must be a separately explicit choice. | verified recovery image and boot/update policy |
| `BOOTLOADER_UNLOCK_DEVELOPER_TRANSITION` | Changes device integrity state under a dedicated trust policy; not a normal owner/factory reset. | separate authenticated policy and warning |
| `RETIREMENT` | Revokes device identity/service credentials, invalidates owner data access and performs approved media disposition. | authorized retirement/RMA process |

The UI must state exactly what is removed, what remains, what cannot be recovered, and whether exported copies may still exist elsewhere.

## 5. Cryptographic erasure vs physical media sanitization

Cryptographic erasure is a key-destruction claim, not a synonym for deleting files or formatting a filesystem. Before claiming it, the implementation must:

- inventory every key that can decrypt the target data
- identify active fscrypt master keys, wrapped copies, provider slots, replicas, snapshots, backup/recovery artifacts and any service-held copies
- close/settle relevant file handles, mappings and processes retaining plaintext or key references where the platform requires it
- invoke the selected provider's documented key-destruction/revocation operation
- verify the target cannot be decrypted using every known production path and document provider/firmware/board identity
- record method, key-object references (not secrets), operation ID, provider result, software/firmware version and retained evidence
- state explicitly whether external portable exports exist; device reset cannot delete owner-held external copies

If any key copy, provider slot, wrapped copy, replica, snapshot or recovery artifact cannot be accounted for, the result is NOT_VERIFIED or INCOMPLETE. A missing reply is not proof of success.

Physical flash sanitization is a separate claim. Host-level file overwrite or formatting is not proof that wear-levelled, over-provisioned or remapped physical cells were sanitized. Use the selected controller's supported sanitize/secure-erase procedure or validated destruction process and retain exact media/controller evidence.

Portable archives already exported to removable or other destinations are outside device erase authority. The user must be told that reset/retirement will not delete those external copies.

## 6. Owner lifecycle ordering

Reset and transfer use the ADR-0036 owner lifecycle:
- Identity & Profile enters REMOVAL_PENDING and blocks new owner operations.
- Session Manager closes interactive admission and settles work through the existing lock/drain barrier.
- Permission & Portal Broker revokes grants/handles.
- Key Broker invalidates owner DE/CE and application keys.
- Domain services delete or cryptographically invalidate their own data.
- The coordinator reconciles every participant and commits ABSENT only after durable confirmations.

After irreversible revocation begins, the lifecycle cannot return to ACTIVE. Restart resumes the operation journal; timeout does not imply success.

## 7. App uninstall

By default, uninstall removes app-private data and per-app keys. The owner may explicitly choose to retain the app's data for reinstall; retained data stays protected/unmounted and inaccessible to other apps until the same trusted app identity is reinstalled and permissions are reviewed. Grants and portal handles are always revoked on uninstall, regardless of retained data. App-private data is portable only when the app supplies an approved export/import contract.

## 8. Runtime qualification

The canonical JSON contains the planned cases below. They are not implementation or execution evidence:

- `TC-BACKUP-001`: export requires AFU and interactive UNLOCKED session and explicit category/destination confirmation. (planned, not run)
- `TC-BACKUP-002`: no plaintext temporary export files are created; archive header contains no PII or record names. (planned, not run)
- `TC-BACKUP-003`: wrong passphrase, altered chunk, nonce/counter error, truncation and missing completion marker are rejected. (planned, not run)
- `TC-BACKUP-004`: credential, K_DE/K_CE/K_AUTH, device identity, trust anchors, app grants and SIM/eSIM secrets are absent from archive. (planned, not run)
- `TC-BACKUP-005`: restore rejects traversal, symlinks, hardlinks, device nodes, oversized records and malformed manifest before commit. (planned, not run)
- `TC-BACKUP-006`: restore uses domain APIs, staged import and idempotent operation IDs; no direct DB or filesystem replacement. (planned, not run)
- `TC-BACKUP-007`: target restore creates new owner ID, credential, DE/CE keys and app grants remain deny-by-default. (planned, not run)
- `TC-BACKUP-008`: partial restore interruption remains RESTORE_PENDING and is reconciled without duplicate imports. (planned, not run)
- `TC-ERASE-001`: owner reset cannot return REMOVAL_PENDING to ACTIVE after irreversible key/grant revocation. (planned, not run)
- `TC-ERASE-002`: crypto erase reports NOT_VERIFIED if any key copy, provider slot or recovery artifact is unaccounted for. (planned, not run)
- `TC-ERASE-003`: physical media sanitization is not reported from host overwrite or filesystem format alone. (planned, not run)
- `TC-ERASE-004`: external portable backups are disclosed as outside device erase authority. (planned, not run)
- `TC-APP-DELETE-001`: uninstall revokes grants/handles and removes or retains app data only according to the explicit owner choice. (planned, not run)

Target tests must verify encryption/tag/nonce handling, wrong passphrase and tamper rejection, no secret export, adversarial restore inputs, interruption/idempotency, all key-copy invalidation, explicit NOT_VERIFIED results, and exact media sanitization evidence. No universal recovery secret or vendor bypass exists.
