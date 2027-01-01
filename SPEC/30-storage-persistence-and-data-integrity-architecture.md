# 30 — Storage, Persistence and Data-Integrity Architecture

- Status: Draft
- Architecture decision: [ADR-0027 — Storage and Persistence Integrity Model](decisions/ADR-0027-storage-and-persistence-integrity-model.md) (PROPOSED)
- Requirement namespace: `DUR-xxx`
- Depends on: 05, 07, 08, 14, 19, 24–29
- Supersedes: none

## 1. Purpose

This document defines durable storage boundaries, transaction semantics, crash consistency, flash-wear management, corruption detection and owner-data recovery. Its purpose is to ensure that TALKEN does not report an operation as complete before its promised durability point, does not silently confuse stale cache with authoritative data, and can recover predictably after interruption, storage exhaustion or media failure.

The document does not select a filesystem, database engine, flash type, partition layout, storage capacity or key-storage chip. These choices depend on the target SoC/BSP, storage controller, NAND/UFS/eMMC behavior, kernel support, encryption design, repairability and physical test evidence.

## 2. Ownership and architectural boundaries

### 2.1 Data ownership

The authoritative logical owner of each dataset remains defined by ADR-0007 and SPEC/08. Contacts, Messaging, Call History, Telephony state, app-private data, settings, media and diagnostics must not acquire competing write authorities. Storage technology does not change domain ownership.

The storage architecture provides persistence mechanisms; it must not become a generic bypass around service APIs. Ordinary apps cannot directly open privileged service databases, raw block devices, journal files, key stores or system partitions.

### 2.2 Storage classes

The target partition and volume map shall classify data by lifecycle and trust:
- immutable or verified OS root filesystem;
- bootloader, kernel, device tree and recovery artifacts;
- A/B update slots and slot metadata;
- mutable platform configuration and system state;
- minimal pre-unlock Device Encrypted (DE) data;
- owner-protected Credential Encrypted (CE) data;
- application-private data and app-managed cache;
- media/document content;
- logs, metrics, crash metadata and diagnostic staging;
- temporary/update/download workspace;
- calibration, radio and other vendor/firmware state where applicable.

The precise partitioning and backing media remain OPEN. The map must state owner, access identity, encryption, integrity, backup, retention, update, erase, quota and recovery behavior for each class. DE remains allowlisted and content-minimized; sensitive owner content is CE-protected consistent with ADR-0005.

### 2.3 Storage failure domains

Document and test the complete path: application/service → database/library → filesystem → page cache/VFS → block layer → controller/firmware → flash media and power path. A successful userspace write may not imply non-volatile persistence if caches or device firmware are involved. A filesystem consistency check cannot repair every controller or NAND failure.

## 3. Persistence contract

### 3.1 Durability levels

Every persistent API must declare one of these semantics:
- volatile accepted: operation is in memory only and may be lost on process or power failure;
- locally queued: work is durably queued for later processing, but the domain operation is not yet committed;
- locally committed: authoritative local state has passed its documented transaction/durability boundary;
- externally acknowledged: a remote peer/operator/service acknowledged the operation; this is distinct from local commit;
- replicated/exported: a separately defined copy/export process completed and verified.

User-facing wording must not conflate queued, sent, delivered, received, committed, backed up or synchronized. For example, a queued SMS is not a network-delivered message; a successful file write is not a verified backup.

### 3.2 Atomicity and commit

Each state-changing operation must define:
1. input validation and authorization;
2. transaction/idempotency identifier;
3. preconditions and authoritative version/generation;
4. prepare/write phase;
5. durable commit point;
6. response and event publication;
7. recovery behavior if interruption occurs before or after commit.

A client retry must not duplicate a committed operation. The service must either return the existing result for the same operation identifier or report an unambiguous conflict. Events are published only after authoritative commit or carry explicit tentative/committed semantics.

### 3.3 Files and directory operations

File-based state changes shall use a documented atomic-update pattern where supported by the selected filesystem: write a new temporary object, validate contents, flush file data and metadata as required, atomically replace/rename within the correct filesystem, and persist the relevant directory metadata when durable name replacement is required. Cross-filesystem rename is not assumed atomic.

The exact ordering and guarantees of write(), fdatasync(), fsync(), syncfs(), directory fsync, barriers/flushes, FUA and controller cache depend on the target stack and must be proven. A design must not copy a POSIX API pattern and assume it survives every power-loss mode.

### 3.4 Database transactions

Each service may choose a database or append-only/event model appropriate to its data, but choices must be justified by transaction, query, concurrency, migration, footprint, licensing, recovery and power requirements. SQLite is an evaluation candidate, not an accepted global database standard. Database use must define journal/WAL behavior, checkpoint policy, fsync mode, corruption checks, busy/lock handling, schema migration and backup method on the actual filesystem/storage stack.

No two services may independently edit the same authoritative database. Cross-service workflows use versioned APIs and explicit saga/compensation or staged import/export contracts rather than unsafe cross-database file access.

## 4. Filesystem and flash policy

### 4.1 Candidate evaluation

Candidate filesystems (including ext4 and F2FS where supported) must be evaluated using the actual kernel/BSP, storage controller, encryption stack, update model, memory footprint, recovery tools, filesystem repair, metadata behavior, write amplification and idle power. A filesystem is not selected because it is common on another phone.

Evaluation must include:
- kernel and Yocto layer maintenance status;
- fscrypt/SELinux compatibility and access semantics;
- journaling or copy-on-write transaction guarantees;
- atomic rename and fsync behavior;
- recovery after forced reset at write/metadata stages;
- trim/discard support and secure-discard claims;
- full and nearly-full volume behavior;
- flash wear, write amplification and endurance;
- read-only remount and repair process;
- backup/restore, factory reset and serviceability.

### 4.2 Flash endurance and write discipline

The system must avoid unnecessary writes and wakeups. Journals, databases, logs, metrics, crash metadata, caches, update staging and temporary downloads all contribute to write volume. The design shall allocate write budgets per workload and use bounded batching, coalescing, rate limiting, retention and checkpoints where they preserve correctness.

Wear leveling, bad-block management, reserved area and health reporting may be implemented by the flash/controller and may not be observable to the OS. SMART-like metrics are not assumed for eMMC/UFS. Any wear/lifetime claim must state the media, controller, workload, temperature and measurement basis.

Discard/TRIM is a maintenance/performance operation, not a secure-erasure guarantee. Its scheduling must account for power, latency, encryption and storage firmware. Secure deletion must use a validated cryptographic or device-supported erase procedure and must not rely solely on unlinking files or overwriting logical blocks.

## 5. Encryption, integrity and access control

### 5.1 Encryption boundary

Use the accepted ADR-0005/ADR-0004/ADR-0016 direction: owner CE data is unavailable before the required successful unlock; DE data is narrowly allowlisted; platform and app data have explicit identities and access controls. fscrypt remains a preferred candidate from prior architecture, not proof of final end-to-end encryption behavior. The final implementation must validate kernel configuration, policy version, key hierarchy, key caching/eviction and recovery.

Encryption protects confidentiality at rest but does not detect every form of corruption, rollback, malicious authorized modification or lost metadata. Integrity/authenticity controls must be designed separately.

### 5.2 Integrity checks

For each data class, select proportionate integrity detection: database integrity checks, checksums, signed manifests, content hashes, authenticated metadata, version/generation checks or filesystem-level mechanisms. Hashes detect accidental changes only when the expected hash is protected; they do not prove authenticity if an attacker can change both data and hash.

OS/update artifacts use the signed boot/update chain and applicable verified storage mechanisms. User-content integrity should not imply that every media file requires a cryptographic signature; choose based on threat and recovery consequences.

### 5.3 Key failure and recovery

A missing or unavailable key is not equivalent to an empty filesystem. The system must preserve the distinction between locked, key-provider unavailable, corrupted metadata, wrong key, authentication failure and permanently unrecoverable ciphertext. It must not format, overwrite or silently recreate protected owner data on any of these conditions.

Key rotation, revocation, hardware replacement, repair, ownership transfer and cryptographic erasure follow trusted hardware and lifecycle policies. A recovery path must not export keys or introduce a universal master credential.

## 6. Storage exhaustion and media faults

### 6.1 Capacity management

Every writable volume requires capacity accounting, owner/quota policy where appropriate, reserved operational headroom and an explicit behavior at warning, critical and full conditions. The system must reserve capacity for essential transactional operations, authentication/recovery metadata and controlled update rollback where the physical layout supports it.

Optional caches and downloads are reclaimed before authoritative owner data. No user data is silently deleted to make space. The UI shall identify the responsible category without revealing another app's private content.

### 6.2 Read-only, degraded and failing media

On I/O error, timeout, read-only remount, controller reset, filesystem check failure or integrity mismatch:
- stop unsafe writes to the affected volume;
- preserve other independent volumes where safe;
- expose a clear degraded/unavailable state;
- avoid repeated fsck/mount/retry loops;
- retain minimized diagnostic evidence;
- recover only from a validated source;
- never treat an empty or newly formatted volume as a valid replacement for existing owner data.

A volume marked read-only is not automatically healthy; a successful read does not prove that future writes will persist. If the device reports media-health indicators, validate their meaning and uncertainty before surfacing them to the owner.

## 7. Backup, migration, restore and erasure

The normative policy is [ADR-0038 — Portable Backup, Restore, Owner Reset and Cryptographic Erasure](decisions/ADR-0038-portable-backup-restore-and-erasure.md), the [machine-readable policy](backup-recovery-and-erasure-policy.json) and its [human-readable contract](backup-recovery-and-erasure-policy.md). It defines the container format, KDF/AEAD profile, untrusted-import handling, lifecycle ordering and evidence needed for erasure claims.

### 7.1 Backup/export

Local-first remains the baseline; no cloud backup is mandatory. Export is owner-initiated, AFU + interactive UNLOCKED, category-selectable, encrypted before writing to destination, versioned and integrity-verified. The selected portable archive uses Argon2id v1.3 (RFC 9106 memory-constrained profile) and chunked AES-256-GCM. Its clear header contains only non-personal cryptographic/framing parameters; manifest, categories, record names and data are encrypted.

Export is logical and domain-owned, not a raw filesystem/database/device image. It excludes DE/CE/K_AUTH, wrapped key objects, owner credentials/verifiers, device identity keys/certificates as continuity credentials, boot/update/recovery keys, SIM/eSIM secrets, sessions, app grants, caches and crash data. The user is told that losing the export passphrase makes the archive unrecoverable and that exported copies remain outside device reset authority.

A successful export requires a valid terminal completion marker and read-back verification of destination structure and AEAD integrity. A partial output is never presented as a valid backup and must not alter source records.

### 7.2 Restore/import

The archive is untrusted input. Validate its complete authentication, manifest, record hashes, schema versions, path constraints, record sizes and compatibility before mutating authoritative state. Restore is staged; each data owner imports only through its versioned API. No direct database/filesystem replacement is allowed.

The coordinator uses a durable operation journal and idempotent per-domain import IDs. A lost reply is reconciled against participant state; no blind replay or global atomicity claim. Restore creates a new owner profile, credential and DE/CE key hierarchy on the target; device identity, production trust, SIM/eSIM, app grants and session state are not restored. A failure before commit leaves prior data unchanged; a partial cross-service commit remains pending until reconciled.

### 7.3 Erasure and sanitization

Logical deletion, key revocation, cryptographic erasure and physical media sanitization/destruction are separate claims. A filesystem format, file overwrite, key-file deletion, missing API reply or reboot alone is not cryptographic erasure.

Cryptographic erasure requires a complete inventory of active keys, wrapped copies, provider slots, replicas, snapshots, caches/handles, backups and recovery artifacts, plus provider-confirmed destruction and retained evidence tied to the exact device/provider/firmware. If anything is unknown or unverified, the result is NOT_VERIFIED or INCOMPLETE.

Physical sanitization is controller/media-specific and separate from key destruction. Wear levelling, over-provisioning, remapped blocks and caches mean host-level overwrite is not proof of physical flash sanitization. Use the selected storage controller's validated sanitize/secure-erase procedure or physical destruction process with retained device-specific evidence. External portable archives are not affected by device erase.

## 8. Updates, rollback and schema migration

A/B OS slots share or interact with mutable state according to the final partition architecture. Every database/schema migration must be forward/backward compatibility assessed against update rollback. Prefer expand/contract migrations:
1. introduce backward-compatible schema/data;
2. deploy code that can read old and new representations;
3. migrate in bounded, restartable transactions;
4. verify authoritative state;
5. remove obsolete representation only after rollback is no longer permitted and backup/recovery conditions are met.

Firmware, modem and secure-element state may have independent rollback constraints. Do not assume one RAUC slot transaction controls every device firmware or mutable data domain. Update interruption must not leave the only bootable system unable to interpret owner data.

## 9. Verification

Test at minimum:
- power cut before, during and after file data flush, rename and directory metadata persistence;
- database crash before/after transaction commit and during checkpoint/migration;
- duplicate requests, process restart, full volume, read-only remount and out-of-space errors;
- filesystem corruption, checksum mismatch, stale metadata and invalid backup;
- storage controller timeout/reset and media read/write error where approved fixtures permit;
- owner lock/unlock, BFU/AFU, key unavailability and key rotation;
- A/B update and rollback with data/schema migration;
- backup/export/import interrupted at every commit boundary;
- deletion, reset and crypto-erase evidence;
- write amplification, endurance workload, temperature and idle power on candidate hardware.

Host/QEMU tests can validate service logic and fault handling, not physical flash-controller guarantees or actual power-loss atomicity. Board/HIL tests require approved equipment and a controlled data set. Never conduct destructive storage testing on the only copy of user data.

## 10. Requirements

- **DUR-001** Every persistent data class shall have an authoritative service/owner.
- **DUR-002** Every storage class shall declare lifecycle, identity, encryption, integrity, retention and recovery behavior.
- **DUR-003** DE and CE storage boundaries shall preserve ADR-0005 guarantees.
- **DUR-004** Ordinary applications shall not directly access privileged service databases or raw block devices.
- **DUR-005** Persistent APIs shall declare durability semantics.
- **DUR-006** Queued, committed, delivered, replicated and backed-up states shall not be conflated.
- **DUR-007** State-changing operations shall define a durable commit point.
- **DUR-008** Operations shall use idempotency/version identifiers where retries could duplicate effects.
- **DUR-009** Events shall not imply committed state before authoritative commit.
- **DUR-010** File replacement shall use a documented atomic-update and flush sequence where supported.
- **DUR-011** Cross-filesystem rename shall not be assumed atomic.
- **DUR-012** Filesystem and device-cache durability assumptions shall be verified on target hardware.
- **DUR-013** Database choice shall be per-domain and evidence-based; no universal database is mandated.
- **DUR-014** Database journal/WAL/checkpoint and sync semantics shall be documented and tested.
- **DUR-015** Database corruption and schema migration shall have a non-destructive recovery path.
- **DUR-016** Filesystem candidates shall be compared using the same representative workloads and target kernel.
- **DUR-017** Filesystem selection shall account for SELinux, fscrypt, A/B updates, repair and serviceability.
- **DUR-018** Flash write volume shall be measured and attributed by workload and subsystem.
- **DUR-019** Logs, metrics, caches, temporary data and update staging shall be bounded.
- **DUR-020** Trim/discard shall not be represented as guaranteed secure erasure.
- **DUR-021** Flash endurance claims shall identify device, controller, workload and conditions.
- **DUR-022** Encryption and integrity protection shall be treated as separate properties.
- **DUR-023** Key unavailability shall never trigger automatic formatting or recreation of owner data.
- **DUR-024** Corruption detection shall use protected expected values where authenticity is claimed.
- **DUR-025** Full-volume handling shall reserve operational headroom and reclaim optional data first.
- **DUR-026** Owner data shall not be silently deleted to relieve storage pressure.
- **DUR-027** Read-only or failing media shall enter an explicit degraded state.
- **DUR-028** Recovery shall not repeatedly remount, repair or retry a persistently failing volume without limits.
- **DUR-029** Independent healthy data domains shall remain available where safe.
- **DUR-030** Backup/export shall be owner-controlled, versioned and integrity-verifiable.
- **DUR-031** Backup must exclude device/boot keys, owner credentials, biometrics and subscriber secrets.
- **DUR-032** Restore/import shall validate input and use idempotent, recoverable domain transactions.
- **DUR-033** Factory reset, logical deletion and cryptographic erasure shall have distinct semantics.
- **DUR-034** Schema migration shall account for A/B slot rollback compatibility.
- **DUR-035** Storage integrity and durability claims shall be linked to tests and hardware-specific evidence.

## 11. Open decisions

- eMMC/UFS/NVMe or other media; controller and capacity.
- Filesystem, mount options, encryption and integrity feature matrix.
- Partition/volume layout, A/B topology and recovery placement.
- Database engines and journal modes for each service.
- Hardware cache/flush/FUA behavior and power-loss guarantees.
- Flash endurance, reserved area, wear telemetry and replacement policy.
- Exact controller-supported sanitize/secure-erase method and cryptographic key-erasure evidence for the selected media.
- Export destination interoperability and domain-schema compatibility for each supported portable category.
- Numeric storage reserve, write budgets and retention periods.

## 12. Related work

- Issues: #39, #51, #137, #138, #155 and #156.
- Related requirements: IDN, SEC, LIFE, BLD, TST, OBS, REL and PERF.
- Related: SPEC/08 data ownership, SPEC/19 key management, SPEC/24 lifecycle, SPEC/28 recovery.


## Cross-service transaction and recovery contract (proposed)

Local atomicity remains the responsibility of each authoritative domain service. Coordinated workflows use durable intent, idempotent participant operations and reconciliation; they do not imply a distributed ACID transaction. The proposed [cross-service recovery contract](../interfaces/dbus/cross-service-recovery-contract.md) defines operation journals, participant deduplication, outbox/inbox semantics, compensation boundaries and partial-commit handling. Storage engines, retention, durability and runtime power-loss evidence remain OPEN.
