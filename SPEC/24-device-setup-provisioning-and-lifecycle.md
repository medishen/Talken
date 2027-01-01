# 24 — Device Setup, Provisioning and Lifecycle Architecture

> **Status:** Draft
> **Architecture decision:** ADR-0021 — PROPOSED
> **Scope:** First boot, owner enrollment, factory provisioning, migration, reset, recovery, transfer, repair and retirement
> **Implementation maturity:** Product and logical service contracts documented; no manufacturing process, target hardware, reset implementation or lifecycle prototype has been validated.

## 1. Purpose

This document defines the end-to-end lifecycle of a TALKEN device, from controlled manufacturing provisioning through first owner setup, normal use, migration, recovery, reset, repair, ownership transfer and end of life.

It composes the existing security, identity, key-management, connectivity, localization, service and power architectures. It does not replace their authoritative responsibilities, choose a SoC or secure element, define a vendor cloud, or claim that secure erasure can be guaranteed on an unselected storage device.

The lifecycle architecture must preserve TALKEN's product priorities: simplicity, a polished experience, low power consumption and clear control over the device.

## 2. Normative language and status

The terms MUST, MUST NOT, SHOULD, SHOULD NOT and MAY have the meanings defined in [SPEC/README.md](README.md).

The inherited decisions in Section 3 remain binding. The coordinated lifecycle model and detailed operational contracts in this document are **PROPOSED** through ADR-0021 until explicitly accepted. Hardware-specific implementation choices remain OPEN.

## 3. Inherited constraints

This architecture MUST preserve the following existing decisions:

1. **Local-first owner model:** one primary local owner profile for the first generation. Creating, unlocking and administering that profile MUST NOT require an online account or cloud service.
2. **Identity separation:** device, owner, SIM/subscriber, application and system-service identities are distinct. SIM replacement MUST NOT change device ownership.
3. **BFU/AFU protection:** after every reboot, credential-encrypted owner data remains unavailable until successful local owner authentication. Screen lock and device lifecycle state are separate concepts.
4. **No universal recovery secret:** no shared master password, vendor bypass, fleet-wide private device key or universal service credential may decrypt owner data or silently bypass owner authentication.
5. **Verified software and recovery:** production boot artifacts, update bundles and recovery software must follow the authenticated boot/update trust policy, including anti-rollback where supported.
6. **Brokered privileged operations:** lifecycle actions are coordinated through narrowly authorized system services; applications and ordinary UI processes do not manipulate protected keys, partitions or device identity directly.
7. **Hardware and key uncertainty:** TEE, Secure Element, RPMB, hardware key APIs, filesystem and storage erase guarantees remain subject to candidate-platform evidence.
8. **Power and safety:** interrupted lifecycle operations must fail safely and be recoverable without bypassing battery, thermal or hardware protection.
9. **Localization:** setup must use the language/locale preferences model in Stage 23. Locale or region selection is not proof of nationality, legal residence, physical location or regulatory market.

Normative sources include ADR-0004, ADR-0005, ADR-0016 (PROPOSED), and SPEC/07, SPEC/08, SPEC/19 and SPEC/23.

## 4. Lifecycle model

### 4.1 Device lifecycle states

The following states describe ownership and provisioning lifecycle, not momentary runtime power or lock state.

| State | Meaning | Permitted high-level behavior |
|---|---|---|
| Manufacturing | Device is under controlled production or test custody | Authenticated manufacturing operations only |
| Provisioning pending | Production identity/trust enrollment has not been completed | Continue the authenticated provisioning transaction; no owner enrollment |
| Quarantined | A provisioning, integrity, uniqueness or certificate-validation check failed or is ambiguous | No owner enrollment or production use; authenticated factory/RMA investigation only |
| Provisioned / unowned | Production trust and per-device identity enrollment are complete; no owner profile exists | Trusted first-run setup or authenticated service/recovery |
| Owner setup in progress | First-run setup has begun but has not committed | Resume, retry or safely abandon according to transaction state |
| Owned / active | A primary owner profile is enrolled | Normal system operation subject to BFU/AFU and lock policy |
| Reset pending / erasing | An authorized reset or transfer operation has been committed | Complete the defined erasure transaction; do not expose old owner data |
| Reset / transfer complete | Prior owner data and owner-scoped grants are invalidated; device is unowned | Fresh setup or approved service operation |
| Service / repair | Device is under an authorized, constrained service workflow | Only explicitly permitted diagnostics and repair actions |
| Retired | Device is permanently withdrawn from use | No normal owner operation; credentials and data disposition completed |

A device that fails a security-critical manufacturing or provisioning check MUST enter a quarantined/non-production condition. It MUST NOT silently become a production-ready device.

### 4.2 Orthogonal runtime and trust states

The lifecycle state MUST NOT be conflated with:

- **BFU/AFU:** whether owner credential-encrypted data has been unlocked since the latest boot.
- **Screen locked/unlocked:** whether interactive owner input is currently permitted.
- **Boot integrity state:** verified, recovery, developer/unlocked, degraded or failed as defined by the platform.
- **Power state:** active, idle, suspended, charging, low battery or thermal-limited.

A reset, setup, repair or recovery workflow must evaluate all relevant states before each privileged transition.

### 4.3 State transition rules

- First-run setup can begin only from a valid provisioned/unowned state.
- Setup commits ownership once, atomically, after owner authentication and protected owner-data initialization are complete.
- An interrupted setup MUST resume from a validated checkpoint or return to an explicitly safe unowned state. It MUST NOT create multiple active owner identities.
- Normal reboot changes BFU/AFU runtime state but does not change owner lifecycle state.
- A reset request becomes irreversible only after an explicit authenticated commit point. After that point, reboot or power loss MUST continue erasure rather than restore access to the prior owner.
- Transfer completion requires the reset/erasure and trust-revocation steps required by the selected platform. It MUST NOT be declared complete solely because the welcome screen is visible.
- Retirement is terminal for normal device use. Recommissioning, if permitted, requires a separately authenticated process and fresh trust assessment.

## 5. Lifecycle authority and service boundaries

### 5.1 Logical coordinator

A **Device Setup & Lifecycle** logical responsibility coordinates state transitions, user-facing workflow, transaction checkpoints and cross-service outcomes.

It SHOULD be implemented within an existing trusted platform process where trust level, lifecycle and resource profile permit. This document does not mandate a new daemon. A separate process is justified only by a demonstrated security, fault-isolation or lifecycle requirement.

The coordinator MUST NOT own or duplicate the authoritative data of other services.

### 5.2 Authoritative responsibilities

| Responsibility | Authoritative owner |
|---|---|
| Device lifecycle transaction and setup progress | Device Setup & Lifecycle logical coordinator |
| Local owner profile and ownership metadata | Identity & Profile Service |
| Credential verification and BFU/AFU authentication outcomes | Authentication Service |
| Owner DE/CE key creation, release, invalidation and protection metadata | Key Broker |
| Device identity key operations and protection-level metadata | Key Broker / approved platform key provider |
| Device identity certificate issuance and revocation | Dedicated device-identity PKI authority; provisioned through an authenticated factory transaction |
| Boot integrity, signed system installation and recovery coordination | Update & Recovery Manager and verified boot chain |
| Wi-Fi/network onboarding and trust policy | Connectivity Service / NetworkManager adapter |
| SIM, eSIM profile and subscriber operations | Telephony Service / modem and eUICC provider |
| Contacts, messages, call history and other domain data | Existing authoritative domain services |
| Diagnostics and service event records | Diagnostics Service |
| Power transition and safe-operation constraints | Power Manager and hardware protection |

The UI presents the workflow but is not the security authority. A successful UI confirmation MUST be followed by authorization and state validation in the owning service.

### 5.3 Cross-service contract

Lifecycle operations MUST use typed, versioned APIs with explicit authorization, current-state preconditions, bounded errors and idempotency semantics.

Long-running actions SHOULD return an operation identifier and expose progress/state through the established service contract pattern. Clients must be able to reconnect after process restart and query authoritative status.

A client disconnect, shell restart or duplicated request MUST NOT duplicate key destruction, create a second owner, or reverse a committed reset.

## 6. Manufacturing and production provisioning

### 6.1 Separation of manufacturing and owner enrollment

Manufacturing provisioning establishes trusted production hardware and device identity. Owner enrollment establishes the human owner's local profile. These are separate trust ceremonies, separate authorities and separate transactions.

A device MUST NOT enter first-run owner setup until its lifecycle state is PROVISIONED_UNOWNED and the platform has verified the production boot-integrity/provisioning record. A device in QUARANTINED, with an incomplete certificate chain, duplicate identity, ambiguous provider state or failed provisioning result MUST NOT appear as a normal unowned retail device.

The accepted device-identity architecture is [ADR-0034 — Device Identity and Manufacturing Provisioning Lifecycle](decisions/ADR-0034-device-identity-and-manufacturing-provisioning.md). It implements the key classes and provider boundary in [19 — Trusted Hardware and Key Management](19-trusted-hardware-and-key-management-architecture.md). A device identity certificate authenticates one device to an authorized relying party; it is not a firmware-signing key, boot authorization, owner-data key or application tracking identifier.

### 6.2 Provisioning requirements

The production state machine is:

`MANUFACTURING → PROVISIONING_PENDING → PROVISIONING_IN_PROGRESS → PROVISIONED_UNOWNED`

Any failed, partial, duplicate, inconsistent or unauthenticated operation transitions to `QUARANTINED`. Quarantine blocks owner enrollment and production-ready claims. Only an authenticated factory/RMA workflow may resume or rework a quarantined device.

The controlled manufacturing transaction MUST:
- Authenticate the factory station and operator using individual, revocable credentials and a least-privilege role.
- Validate SKU, board revision, hardware trust state, station authorization, manufacturing record and unique transaction identifier.
- Generate the unique device identity key inside the approved non-exportable key provider, or use only an approved secure wrapped-import path that does not expose plaintext private key material to normal-world software or a factory workstation.
- Generate proof of possession and request an X.509 v3 device identity certificate from a dedicated device-identity issuing CA separate from boot/update/recovery signing authorities.
- Require the end-entity certificate to be CA:FALSE, restricted to Key Usage digitalSignature and a device-client-authentication EKU. It MUST NOT authorize CA issuance, code signing, firmware signing or arbitrary server authentication.
- Bind the certificate to a random opaque device identifier. Do not place IMEI, IMSI, ICCID, EID, phone number, owner identity, stable MAC/BSSID or raw physical serial in the certificate subject/SAN.
- Verify the chain, constraints, Key Usage/EKU, device binding, fresh proof-of-possession challenge and provider-reported protection/non-exportability before marking the device provisioned.
- Commit a durable provisioning record containing non-secret identity references, certificate fingerprint/serial, station/operator, board/firmware revision, policy revision and result. Never record key bytes, credentials or secret values.

A provisioning operation MUST be idempotent and queryable by transaction ID. After a lost reply, station restart or device restart, the workflow MUST reconcile with the authoritative record rather than blindly generating another identity or issuing an unrelated second certificate.

Fleet-wide private device keys, shared factory passwords, universal service credentials and exportable factory root/release keys are prohibited. A factory station may request a permitted provisioning action but cannot export the root CA, release-signing or recovery-signing private key.

### 6.3 Device replacement and board replacement

A replacement mainboard/SoC containing the trust-bearing hardware is a new device identity and requires a fresh trust assessment and provisioning transaction. The old identity credential is retired/revoked; its private key MUST NOT be copied to the replacement board. Existing owner data recovery/migration is a separate, owner-authorized process and MUST NOT assume that old DE/CE keys transfer to the replacement hardware.

Replacing a non-trust-bearing module does not by itself create a new device identity. The repair record identifies the replaced component and the requalification required for its functions.

Before a repair that changes the device identity, protected storage or key provider, the workflow MUST disclose the likely effect on owner-data recoverability when practicable. A service technician does not gain owner-data access merely by replacing the board or entering service mode.

### 6.4 Revocation, offline operation and RMA

The device-identity issuing PKI manages certificate issuance, renewal, revocation and compromised-key response. Authenticated CRLs are the baseline revocation mechanism; online OCSP MAY be used by remote relying parties where a concrete requirement justifies it. Relying parties enforce certificate path, Key Usage/EKU, validity and revocation freshness independently.

Offline local boot, owner authentication and local recovery MUST NOT depend on a live CA/OCSP connection. An offline device MUST NOT claim that remote certificate-revocation status is current. Remote relying parties that require fresh revocation status may deny connection until status is refreshed.

An authenticated service/RMA workflow records custody, operator, authorization, operation, changed trust identity and result. A device whose identity key is irrecoverably lost is re-provisioned as a new identity; another device's key is never copied. Retirement invalidates device identity and service credentials and follows the owner-data and physical media disposition rules in SPEC/24 and ADR-0032.

### 6.5 Explicit implementation boundary

The logical trust-role separation, state machine, X.509 profile constraints, transaction idempotency, quarantine and board-replacement semantics are selected. The SoC, TEE, SE/eSE, RPMB, hardware key provider, HSM/CA product, factory-station topology, certificate algorithm/key size/validity period, revocation freshness thresholds and remote registry are not selected until candidate hardware, suppliers and relying-party requirements are available. A software-only key path may be used in test fixtures only and never silently promoted to a production hardware-protected claim.

## 7. First boot and owner setup

### 7.1 Entry conditions

Before presenting owner enrollment, the system MUST:

1. Verify the boot/integrity state and compatibility of the installed production image.
2. Confirm that manufacturing provisioning is complete and no unresolved quarantine condition exists.
3. Confirm that no prior owner profile or protected owner-data area is active.
4. Initialize the minimum required local device configuration.
5. Establish safe power and storage conditions for setup transactions.

If an integrity check fails, the device must follow the authenticated recovery/fail-closed behavior. It MUST NOT hide the failure behind a normal onboarding screen.

### 7.2 Recommended setup sequence

The exact visual sequence is a UX decision, but it MUST cover these capabilities with clear explanations. Owner creation and commit follow the [Identity & Profile owner-lifecycle API](../interfaces/dbus/org.talken.Identity1.OwnerLifecycle.xml) and [ADR-0036](decisions/ADR-0036-owner-profile-lifecycle-and-identity-service-contract.md); the UI is not the authority and does not call Auth, Key Broker or profile stores directly:

1. Choose UI language, accessibility preferences and basic presentation settings.
2. Set region/time-zone preferences only where needed, explaining that these preferences do not verify location or market eligibility.
3. Create the primary local owner profile and establish the initial owner credential.
4. Initialize owner-data protection and the required key hierarchy through Authentication Service and Key Broker.
5. Explain the practical consequences of BFU/AFU, screen lock, reset and recovery in understandable language.
6. Offer optional connectivity setup.
7. Offer optional SIM/eSIM setup and operator-dependent activation, without making it a prerequisite for local ownership.
8. Present optional data migration/import and explain supported data categories and exclusions.
9. Review critical privacy and security defaults, then commit owner enrollment.

The device MUST be usable for essential local setup and ownership without a SIM, Wi-Fi, mobile data, cloud account or remote activation service.

### 7.3 Resumability and atomic commit

First-run setup MUST be resumable and idempotent. The authoritative profile-state transitions are ABSENT, ENROLLMENT_PENDING and ACTIVE in Identity & Profile Service; the coordinator owns the durable cross-service operation journal.

- Each step MUST declare whether it is reversible, repeatable or committing.
- Checkpoints MUST contain only the minimum non-secret progress metadata.
- Secret material and partially initialized key state MUST not be copied into ordinary progress logs.
- The system MUST validate actual owner/key/data state on resume rather than trusting a UI progress marker.
- Owner enrollment MUST have one atomic logical commit point. Identity & Profile remains ENROLLMENT_PENDING until Authentication Service, Key Broker, protected storage and the initial session prerequisites have been reconciled; only the trusted coordinator may request the final ACTIVE commit. The Device Setup & Lifecycle Coordinator owns the durable cross-service operation journal; Identity & Profile owns only profile metadata and its lifecycle revision. Auth, Key Broker, Session Manager and domain services confirm their own participant state before the coordinator requests ACTIVE commit.
- If protected owner-data initialization fails, the system MUST not expose a partially enrolled owner profile as active. Identity & Profile remains ENROLLMENT_PENDING until every partial credential/key/storage side effect has been compensated or reconciled; only then may the coordinator abort to ABSENT.
- Repeating a completed step MUST not duplicate owner identities, credentials, keys, SIM profiles or imported records.
- Failure messages MUST distinguish retryable conditions from conditions requiring authenticated recovery or service.

The implementation must define transaction semantics for sudden power loss, reset, update or process crash during every commit-capable step.

## 8. Language, region, accessibility and privacy in setup

The first-run experience MUST integrate with [23 — Internationalization, Localization and Regional Adaptation](23-internationalization-localization-and-regional-adaptation.md) and [22 — Accessibility](22-accessibility-assistive-technology-and-inclusive-interaction.md).

- Core setup and recovery instructions MUST have a tested, usable fallback language available offline.
- UI language, content-language preference, locale, region, time zone, calendar, numbering and input method remain separate settings.
- Region and locale choices MUST NOT be treated as identity proofs or silently configure radio bands, emergency policy or legal market state.
- Security prompts, credential entry, reset confirmation and recovery instructions require accessible semantics and critical-string translation review.
- Setup MUST avoid collecting optional personal information before explaining the purpose and storage behavior.
- Owner data and credentials MUST NOT be included in diagnostics by default.
- Notification/content surfaces before first unlock MUST follow the field-level [BFU/DE allowlist](bfu-de-allowlist.md) and ADR-0037. Only the lock-screen presentation projection and minimal alarm schedule are persistent owner-DE records; personal notification/message content is CE-only.

## 9. Network and SIM onboarding

Connectivity is an optional setup capability, not a condition of local device ownership.

- Wi-Fi credentials MUST be handled by the Connectivity Service's authorized credential path.
- Network-derived time, region or identity hints MUST NOT silently override owner preferences or be treated as verified identity.
- Captive portals, unavailable DNS, weak signal or operator activation failure MUST permit setup to continue offline.
- SIM/eSIM enrollment MUST remain under Telephony Service and the subscriber trust domain.
- SIM PIN/PUK, activation codes, QR codes, ICCID, IMSI, EID and related secrets/identifiers MUST not be exposed to ordinary apps or diagnostic logs.
- eSIM profile download, deletion or transfer can affect subscription availability and MUST require clear owner confirmation and the applicable carrier/provider authorization.
- Factory reset MUST NOT be assumed to cancel a mobile subscription or automatically erase every subscriber-side association.

Physical SIM, eSIM, slot topology and operator support remain open in Stage 12 radio architecture and Issue #83.

## 10. Data migration and import

### 10.1 User-controlled migration

Migration from another phone is an explicit, optional owner action. TALKEN MUST NOT assume it can directly clone another vendor's private storage or bypass source-device security.

The first-generation baseline should support a documented import contract for selected data categories, beginning with categories whose schemas and ownership services are defined (for example contacts and supported message/history exports).

### 10.2 Security and user experience

Before importing, the owner MUST be able to:

- Authenticate or otherwise authorize the source/export package using the supported migration method.
- See the source, data categories, approximate size and limitations.
- Preview the categories to be imported and choose the allowed scope.
- Understand conflict, duplicate and unsupported-record handling.
- Cancel before the import commit point.

Migration MUST use an authenticated, encrypted transport or an authenticated encrypted export artifact. Secrets MUST NOT be placed in plain temporary files or logs.

Imported records and attachments MUST be treated as untrusted input. Services MUST validate formats, sizes, references, encoding and content before durable insertion. Malformed input MUST fail safely without corrupting existing owner data.

### 10.3 Explicit exclusions

Migration MUST NOT silently import or transfer:

- Device identity keys, boot/update trust anchors or Key Broker root material.
- Previous-device unlock credentials, raw secrets, biometric templates or session tokens.
- SIM/eSIM subscriber secrets or subscription ownership.
- App-private data unless that application supplies a documented, authorized export/import format.
- Unsupported OS settings that could weaken TALKEN security, privacy or power policy.

A successful content import does not mean the old device is deprovisioned, wiped or transferred. Those are separate owner-controlled lifecycle operations.

### 10.4 Data ownership and idempotency

Imported contacts, messages, call history and media MUST be written through their respective authoritative services, not directly into private databases.

The import operation MUST define duplicate detection, conflict policy, cancellation boundaries and recovery from interruption. Retrying a completed import MUST not create uncontrolled duplicate records.

## 11. Export, backup and restore boundaries

Export, backup and restore are distinct from migration, owner reset and factory reset. The accepted format, cryptographic profile, category rules, staging/commit behavior and erasure semantics are defined in [ADR-0038](decisions/ADR-0038-portable-backup-restore-and-erasure.md), [the canonical machine-readable policy](backup-recovery-and-erasure-policy.json) and [the human-readable contract](backup-recovery-and-erasure-policy.md).

- Local export MUST remain possible without a vendor cloud or cloud account.
- Export is owner-initiated, requires AFU + interactive UNLOCKED authorization and explicit category/destination confirmation.
- Sensitive export artifacts use the versioned RFC 9580 OpenPGP v6 (Argon2 S2K + AES-128-OCB) with POSIX PAX payload in ADR-0038. Plaintext export is not part of the first-generation baseline.
- The archive contains logical domain records only; never owner/DE/CE/device private keys, credentials, device identity secrets, boot/update trust, SIM/eSIM secrets, app grants or sessions.
- Restore treats every archive as untrusted input, validates it completely before commit, stages it, and imports through authoritative domain-service APIs. No raw filesystem or database replacement is allowed.
- Restore creates a new owner profile/credential and fresh DE/CE keys. It does not restore device identity, production trust anchors, subscriber secrets, app grants or stale authentication/session state.
- Restore failure before commit leaves prior committed data intact; uncertain cross-service commit remains pending and is reconciled through the durable operation journal.
- Cloud backup, remote account recovery and cross-vendor automatic cloning are not v1 requirements.

App-private retention and deletion are explicit: uninstall revokes grants/handles; private data is removed by default unless the owner explicitly chooses protected retention for reinstall. Retained app data does not retain permissions and is exportable only under a reviewed app data contract.

## 12. Reset and secure data erasure

### 12.1 Operations must be distinct

The UI and APIs MUST distinguish at least the operation taxonomy in [ADR-0038](decisions/ADR-0038-portable-backup-restore-and-erasure.md) and the [backup/recovery policy](backup-recovery-and-erasure-policy.md):

1. **Credential change:** change the local credential while current owner authorization and the protected key path are valid; does not erase owner data.
2. **Credential recovery/rebinding:** follows the separately approved recovery route; cannot silently reconstruct unavailable hardware-bound keys.
3. **Owner-data reset:** remove the current owner's profile, owner data, credentials and grants while retaining production device identity and immutable boot trust.
4. **Factory reset/prepare for new owner:** complete owner-data and application-data invalidation and return to the verified provisioned/unowned first-run state.
5. **OS recovery/reinstall:** restore an authenticated compatible system image; preservation or wiping of owner data is a separate explicit choice.
6. **Bootloader unlock/developer transition:** change device integrity state under a separate trust policy; never treat it as a normal owner reset.
7. **Ownership transfer:** owner-data reset, revoke old owner grants/pairing and return to provisioned/unowned; device identity remains unless separately replaced/revoked.
8. **Device retirement:** withdraw device identity/service credentials and perform the defined key/media disposition.

A single generic "reset" action MUST NOT ambiguously combine these operations. The user must be told what is removed, what remains, what cannot be recovered and whether external portable backups remain outside device erase authority.

### 12.2 Authorization and confirmation

Owner-data reset and transfer MUST require an authenticated owner or an explicitly defined trusted physical recovery authorization that does not decrypt old owner data.

The confirmation must explain which data, accounts, grants, profiles and local settings will be removed, what may remain, and whether the action is reversible.

Where a step is irreversible, the UI MUST identify the commit boundary. A reset initiated from an untrusted app or remote network request MUST NOT bypass the owner confirmation and authorization policy.

### 12.3 Erasure semantics

- Reset MUST invalidate owner-specific credentials, grants and encryption-key access through the Key Broker and authoritative services. Credential reset/recovery and portable data restore are separate operations; a backup archive is not a key-recovery token.
- Old owner data MUST remain inaccessible after reset, including following interrupted reset, reboot or recovery.
- Cryptographic erasure MAY be claimed only when the selected storage/key design proves that all keys capable of decrypting the target data are invalidated, including active key slots, wrapped copies, replicas, snapshots, caches/handles, backups and recovery artifacts. If any copy/provider result is unknown, report NOT_VERIFIED or INCOMPLETE.
- Software MUST NOT claim that overwriting files or partitions securely erases all physical flash cells. Wear levelling, remapped blocks, caches and controller behavior require platform-specific evidence. Physical media sanitization is a separate claim and must use the exact selected controller/media method and retained evidence.
- Physical sanitization requirements and residual-risk reporting must be defined for manufacturing, refurbishment and retirement.
- Immutable production trust anchors and anti-rollback state MUST not be destroyed by an ordinary owner reset.
- Minimal device identity and recovery metadata may remain only where documented and necessary; it MUST not retain previous owner content or become a general application tracking identifier.

### 12.4 Interruption safety

After the reset commit point, power loss, reboot or UI failure MUST continue the erasure transaction. Old owner data MUST not become available merely because the operation did not reach its final UI screen. Identity & Profile remains REMOVAL_PENDING and MUST NOT transition back to ACTIVE after any irreversible key or grant revocation begins. Completion returns to ABSENT only after the coordinator has durable confirmations from Key Broker, Permission & Portal Broker and the required domain data owners.

Before the irreversible key/grant revocation phase, cancellation may be allowed only if no irreversible key/data destruction has begun and all participants reconcile to the original state. Once removal enters REMOVAL_PENDING or irreversible revocation begins, cancellation MUST NOT restore the old owner. The durable coordinator journal remains authoritative.

The implementation MUST define safe power conditions, battery reserve, progress persistence, retries and failure/quarantine behavior. Hardware battery/thermal protection always takes precedence. The coordinator must reconcile by operation ID after restart; it must not infer success from timeout or blindly repeat key destruction.

## 13. Trusted recovery and system restoration

Recovery is a maintenance and system-integrity path, not a hidden owner-data unlock path.

- Recovery code and installable artifacts MUST be authenticated by the production recovery trust policy.
- Recovery MUST enforce image compatibility and anti-rollback requirements where supported.
- Recovery MUST have a minimal, documented attack surface and must not expose an unrestricted shell or universal service credential in production.
- Network access MUST be optional where an authenticated local recovery artifact is available; network download does not replace signature validation.
- The owner MUST be told whether a recovery action preserves, invalidates or erases owner data before it begins.
- System repair MUST NOT silently reinitialize owner encryption keys or grant access to existing credential-encrypted data.
- If the required owner-data keys are lost or unavailable, recovery MUST not invent a bypass. The user may choose an authorized wipe and fresh setup, with clear loss-of-data consequences.
- Recovery attempts, results and integrity state changes SHOULD be recorded in bounded diagnostics without secrets or personal content.

Trusted recovery authorization, anti-rollback storage and hardware-specific recovery exceptions remain OPEN pending platform evaluation.

## 14. Ownership transfer and second-hand devices

Ownership transfer is a security transition, not merely a change of display name.

Before transfer completes, the workflow MUST:

1. Require the current owner's authentication or an explicitly documented non-decrypting recovery route.
2. Offer a supported export/backup path and clearly state that the new owner cannot access the previous owner's data.
3. Invalidate previous owner profile data, authentication credentials, encryption-key access, application grants, local sessions, paired-device trust and owner-scoped secrets.
4. Revoke or rotate device trust credentials where the platform supports it and where the credential is owner/service scoped; preserve immutable production boot trust and anti-rollback state.
5. Handle SIM/eSIM separately: explain physical SIM removal and carrier-dependent eSIM profile deletion/transfer, obtain explicit consent, and do not claim that wiping TALKEN cancels the subscription.
6. Return the device to a verified provisioned/unowned state.
7. Verify that first-run setup does not expose previous owner information.

A device received second-hand MUST be able to reveal whether it is in a trusted unowned setup state or is blocked by an unresolved ownership/provisioning condition. TALKEN MUST NOT provide an undocumented bypass that defeats a legitimate prior owner's data protection or device trust.

## 15. Repair, service and RMA

Repair access must preserve confidentiality and integrity rather than treating service personnel as implicit owners.

- Service authorization MUST be authenticated, role-limited, auditable and time-bounded where technically possible.
- Production service mode MUST NOT use a shared universal password or hidden master key.
- Diagnostics MUST collect the minimum data needed and redact owner content, credentials, subscriber secrets and cryptographic material.
- Service operations MUST declare whether they preserve owner data, alter device trust state, require a reset or may cause data loss.
- Access to owner data requires explicit owner authorization through the normal permission/key boundary; service mode alone is insufficient.
- A failed board, storage or key provider may make existing data unrecoverable. The repair workflow must not promise recovery without evidence.
- Parts replacement that changes device identity, secure storage or key providers must be reflected in the device lifecycle record.
- Return from service MUST include authenticated software/integrity verification, debug-interface policy verification and a clear result to the owner.
- RMA custody, shipping, vendor access, data retention and secure destruction require documented chain-of-custody controls.

A service technician must not be able to decrypt owner data merely by possessing the device.

## 16. Device retirement and end of life

Retirement is an owner- or authorized-operator-initiated terminal lifecycle operation.

It MUST define:
- Owner-data and device-private key invalidation.
- Device identity certificate/credential revocation or status update where such infrastructure exists.
- Removal of paired-device, owner and optional service associations.
- SIM/eSIM handling and explicit carrier-side cancellation/transfer responsibilities.
- Secure physical destruction or sanitization requirements for storage/boards where cryptographic erasure cannot be demonstrated.
- Minimal non-secret audit evidence and final lifecycle state.
- Responsible recycling and battery handling under the applicable product/regulatory process.

The system MUST NOT imply that an offline device has successfully revoked remote credentials. Remote revocation status may be pending until an authorized service receives it.

## 17. Power, availability and interruption behavior

Lifecycle operations are often storage- and crypto-intensive. They MUST cooperate with the Power Manager and hardware protection.

- No lifecycle action may disable hardware battery, charging or thermal safety.
- Large migration, export, restore or reset operations SHOULD be cancellable before their commit boundary and rate-limited to avoid unnecessary wakeups or sustained high load.
- Reset/key destruction after commit must be restartable and eventually completed; the device must not resume normal use with the old owner.
- Setup and recovery MUST use event-driven progress rather than excessive polling.
- Critical lifecycle services need explicit startup/readiness and restart behavior.
- Update installation and destructive reset operations MUST be serialized or coordinated to avoid modifying the same storage/state concurrently.
- Suspend MUST be inhibited only for the minimum period necessary to complete a safety-critical atomic operation; noncritical transfers may pause and resume.
- Low battery, thermal limiting, storage errors, filesystem errors and key-provider faults must have explicit user-visible and recoverable outcomes.

## 18. Requirements

### Lifecycle state and authorization
- **LIFE-001:** The device MUST maintain an authoritative lifecycle state distinct from BFU/AFU, screen lock, boot integrity and power state.
- **LIFE-002:** First-run owner enrollment MUST be permitted only after authenticated production provisioning and integrity validation.
- **LIFE-003:** Privileged lifecycle transitions MUST be authorized by the responsible system service, not by UI state alone.
- **LIFE-004:** Lifecycle operations MUST expose explicit preconditions, progress, terminal outcomes and typed failure states.
- **LIFE-005:** State transitions and long-running operations MUST be idempotent or provide explicit duplicate-request protection.

### Manufacturing and provisioning
- **LIFE-006:** Production provisioning MUST establish unique device credentials without fleet-wide private secrets or universal factory passwords.
- **LIFE-007:** Device identity, update signing, boot trust, manufacturing and owner-data keys MUST remain purpose-separated.
- **LIFE-008:** Failed or partial production provisioning MUST quarantine the device from owner enrollment.
- **LIFE-009:** Manufacturing and service events MUST record lifecycle evidence without storing secret values.

### First boot and owner setup
- **LIFE-010:** Essential first-run setup MUST complete offline without cloud registration or SIM activation.
- **LIFE-011:** Owner profile creation and protected data initialization MUST have one atomic logical commit point.
- **LIFE-012:** Interrupted setup MUST resume safely or return to a validated unowned state without duplicate owner identities.
- **LIFE-013:** Setup MUST integrate Stage 22 accessibility and Stage 23 localization requirements.
- **LIFE-014:** Region, locale, network hints and SIM identity MUST NOT be treated as proof of owner identity or legal market.

### Migration, export and restore
- **LIFE-015:** Migration MUST be optional, owner-authorized and scoped to visible supported data categories.
- **LIFE-016:** Imported data MUST be validated as untrusted input and written through authoritative domain services.
- **LIFE-017:** Device keys, owner credentials, biometric templates, SIM secrets and app-private data MUST NOT be silently migrated.
- **LIFE-018:** Interrupted or repeated import/restore operations MUST have defined cancellation, resume and duplicate-handling semantics.
- **LIFE-019:** Export/backup/restore formats MUST identify included categories, encryption state and limitations.

### Reset, recovery and transfer
- **LIFE-020:** Owner-data reset, factory reset, OS recovery, bootloader unlock and device retirement MUST be distinct operations.
- **LIFE-021:** Reset MUST invalidate prior owner keys, credentials, data grants and access paths before the device returns to unowned state.
- **LIFE-022:** The system MUST NOT claim physical flash sanitization or cryptographic erasure without evidence for the selected storage/key design.
- **LIFE-023:** After reset commit, interruption MUST NOT restore prior owner data access.
- **LIFE-024:** Recovery software and recovery-installed images MUST be authenticated and checked for compatibility and rollback policy.
- **LIFE-025:** Recovery MUST NOT bypass BFU/AFU or decrypt existing owner data without the authorized key path.
- **LIFE-026:** Ownership transfer MUST invalidate owner-scoped data and trust while preserving immutable production trust anchors.
- **LIFE-027:** SIM/eSIM deletion, transfer and subscription cancellation MUST remain explicit and separate from device reset.

### Repair, retirement and validation
- **LIFE-028:** Service mode MUST NOT grant technicians implicit access to owner data or universal service credentials.
- **LIFE-029:** Repair and board replacement MUST state their effect on device identity, protected keys and owner-data recoverability.
- **LIFE-030:** Retirement MUST define data/key disposition and remote revocation limitations for offline devices.
- **LIFE-031:** Lifecycle actions MUST coordinate with power, thermal, storage and update state.
- **LIFE-032:** Critical lifecycle failures and integrity transitions MUST be recorded without secrets or unnecessary personal content.
- **LIFE-033:** Production release validation MUST test interrupted setup, migration, reset, recovery, transfer and service operations.
- **LIFE-034:** Lifecycle claims MUST be backed by evidence on the selected hardware/storage implementation; simulation alone is not proof of hardware erase or root-of-trust behavior.

## 19. Validation plan

Validation must be performed first in unit/integration environments and then repeated on candidate hardware where the claim depends on physical storage, secure boot, key providers, modem/eUICC or power behavior.

1. Exercise every lifecycle state transition, invalid transition and authorization denial.
2. Interrupt first-run setup at every durable checkpoint using process kill, reboot and power-loss simulation; verify idempotent resume and no duplicate owner.
3. Demonstrate unique per-device provisioning and rejection/quarantine of duplicate, malformed or partially provisioned identity state.
4. Verify that no factory/release signing secret is present on target devices, ordinary workstations, source control or normal build artifacts.
5. Complete first boot with no network, no SIM and no cloud account; verify a usable local owner session.
6. Test language fallback, RTL/LTR setup, secure credential entry, screen reader and switch/keyboard navigation in setup and recovery.
7. Test SIM/eSIM activation failure, loss of network and captive portal behavior without blocking local setup.
8. Fuzz and validate import packages, oversized attachments, malformed Unicode, path traversal attempts, duplicate records and conflicting domain data.
9. Interrupt import/export/restore; verify rollback/resume behavior and that imported content enters only through authoritative services.
10. Test BFU/AFU before and after reset, recovery, service and reboot; verify no path exposes CE data without the authorized owner key path.
11. Interrupt reset before and after its commit point; verify cancellation semantics before commit and continued secure invalidation after commit.
12. On selected hardware, test key invalidation, wrapped-key copies, backup artifacts, wear levelling and the actual scope of any cryptographic erase claim.
13. Verify authenticated recovery rejects invalid signatures, incompatible images and prohibited rollback.
14. Test ownership transfer with owner authentication, paired-device revocation, app-grant cleanup, optional SIM/eSIM handling and clean second-owner first run.
15. Test service authorization, expiration/revocation, diagnostics minimization, board replacement and post-repair integrity checks.
16. Test low-battery, thermal-limited, storage-full, filesystem-error and key-provider-failure conditions during every long-running operation.
17. Confirm update installation and reset cannot race or corrupt shared boot/system/user-data state.
18. Retain evidence with board revision, bootloader, firmware, kernel, storage and key-provider versions; state test limitations explicitly.

## 20. Open decisions

- Exact lifecycle state persistence and tamper-resistance mechanism.
- Manufacturing partner and factory-station/HSM/CA implementation; station credential technology and topology.
- Whether remote device registry/revocation infrastructure is deployed and the offline freshness/service policy.
- Initial onboarding screen sequence, required versus optional profile fields and credential UX.
- Exact supported import/export categories and source-device formats for v1.
- Migration transport and authentication mechanism.
- Export/backup container format and optional encryption UX.
- Storage/filesystem layout, key hierarchy implementation, and validated cryptographic erase scope.
- Recovery image layout, physical recovery entry mechanism and permitted offline artifacts.
- Whether service mode exists as a distinct boot environment or constrained maintenance session.
- Exact device identity behavior after mainboard, storage or secure-element replacement beyond the selected trust-bearing-board replacement rule.
- eSIM ownership transfer and operator-specific deletion/retention behavior.
- End-of-life revocation service availability and offline status semantics.
- Quantified power/thermal limits for setup, migration, reset and recovery on real hardware.

## 21. Related specifications and decisions

- [07 — Security Architecture](07-security-architecture.md)
- [08 — Data and Identity Architecture](08-data-and-identity-architecture.md)
- [10 — System Services Architecture](10-system-services-architecture.md)
- [15 — Connectivity, Radio and RF Architecture](15-connectivity-radio-and-rf-architecture.md)
- [19 — Trusted Hardware and Key Management Architecture](19-trusted-hardware-and-key-management-architecture.md)
- [20 — Connectivity and Network Security Architecture](20-connectivity-and-network-security-architecture.md)
- [21 — Privacy Controls, Permissions and Security Transparency](21-privacy-controls-permissions-and-security-transparency.md)
- [22 — Accessibility, Assistive Technology and Inclusive Interaction](22-accessibility-assistive-technology-and-inclusive-interaction.md)
- [23 — Internationalization, Localization and Regional Adaptation](23-internationalization-localization-and-regional-adaptation.md)
- [ADR-0004 — Defense-in-Depth Security Baseline](decisions/ADR-0004-security-baseline.md)
- [ADR-0005 — Local-First Single-Owner Identity and Data Model](decisions/ADR-0005-data-identity.md)
- [ADR-0016 — Hardware-Rooted Trust and Brokered Key Management](decisions/ADR-0016-trusted-hardware-and-key-management.md)
- [ADR-0021 — Device Setup, Provisioning and Lifecycle](decisions/ADR-0021-device-setup-provisioning-and-lifecycle.md)
- [ADR-0034 — Device Identity and Manufacturing Provisioning Lifecycle](decisions/ADR-0034-device-identity-and-manufacturing-provisioning.md)
- [Issue #30 — Device identity provisioning and key lifecycle](https://github.com/medishen/Talken/issues/30)
- [Issue #31 — Production debug, service and authenticated recovery](https://github.com/medishen/Talken/issues/31)
- [Issue #39 — Owner data export, backup, reset and cryptographic erasure](https://github.com/medishen/Talken/issues/39)
- [Issue #137 — First-run setup and owner enrollment](https://github.com/medishen/Talken/issues/137)
- [Issue #138 — Data migration and import](https://github.com/medishen/Talken/issues/138)


## Reliability and persistence integration

First-run setup, owner enrollment, migration, reset, repair and retirement shall follow the transaction and durability contracts in [30 — Storage, Persistence and Data Integrity](30-storage-persistence-and-data-integrity-architecture.md) and the bounded, non-destructive recovery model in [28 — System Reliability](28-system-reliability-fault-tolerance-and-recovery-engineering.md). Prototype-specific entry/exit criteria and proof boundaries are defined by [34 — Prototype Readiness](34-prototype-readiness-and-architecture-baseline.md). Recovery must not bypass BFU/AFU, key custody or authenticated service access.
