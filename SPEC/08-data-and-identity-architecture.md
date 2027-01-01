# 08 — Data and Identity Architecture

> **Status:** Draft  
> **Architecture decision:** Local-first, single-owner identity model for the first generation  
> **Implementation maturity:** Logical data classes and trust boundaries selected; credential, key, and application details OPEN

## 1. Purpose

This document defines the identity domains, owner profile, authentication and unlock model, data ownership, storage classes, application data boundaries, and lifecycle operations for TALKEN.

It builds on the accepted Linux, power, and security architectures. It does not select a hardware key-storage component, final filesystem, credential length, or application packaging runtime.

## 2. Core principles

1. **Local-first ownership:** A TALKEN device MUST be usable without creating an online account or depending on a vendor cloud service.
2. **Identity separation:** Device identity, owner identity, SIM/subscriber identity, application identity, and system-service identity MUST remain distinct.
3. **Least access:** Data is private by default. Access is granted through explicit, narrow system APIs.
4. **No implicit sharing:** An application does not gain access to all owner data merely because it runs in the owner's session.
5. **Minimize pre-unlock data:** Only data strictly necessary for boot, security, and explicitly required pre-unlock services may be available before owner authentication.
6. **No universal recovery secret:** The project MUST NOT ship a shared master password, universal unlock code, or factory credential that can decrypt owner data.
7. **Clear lifecycle:** Setup, lock, unlock, reset, transfer, and retirement MUST have defined data and key consequences.

## 3. Identity domains

The following identities represent different principals and MUST NOT be conflated.

### 3.1 Device identity

Represents the physical TALKEN unit.

- Each production device MUST receive a unique cryptographic identity during controlled provisioning.
- Private device identity keys SHOULD be hardware-protected and non-exportable where the selected platform supports it.
- Device identity is used for device-local trust, authenticated service operations, and any explicitly enabled device-to-service authentication.
- A public serial number or hardware identifier MUST NOT automatically become a general application tracking identifier.
- Applications MUST NOT receive unrestricted access to stable hardware identifiers.
- Externally visible device identifiers SHOULD be scoped to a purpose and avoid unnecessary cross-service correlation.

Device identity provisioning and key lifecycle are tracked in [Issue #30](https://github.com/medishen/Talken/issues/30).

### 3.2 Owner identity

Represents the human who has configured and owns the device.

**Decision:** The first-generation product supports one primary local owner profile.

- The owner profile is created during first-run setup.
- A stable internal owner identifier MUST be random and independent of the user's name, phone number, SIM, email address, or serial number.
- The owner profile MUST be usable offline.
- A cloud identity MUST NOT be required to create, unlock, or administer the local owner profile.
- The profile contains owner preferences, local settings, data ownership metadata, and references to protected credentials/keys; it MUST NOT contain raw cryptographic secrets.
- The owner profile is not a general-purpose Unix login account with unrestricted shell access.

Multiple human profiles, guest mode, and work/personal profile separation are **DEFERRED** from the first-generation baseline. Reconsider them only if a concrete product requirement justifies their storage, UI, and security complexity.

### 3.3 System-service identity

Each privileged system service MUST have its own operating-system identity and SELinux security domain appropriate to its role.

A service identity is not a human account. Services MUST NOT run as the owner merely for convenience, and MUST NOT share credentials or writable state without a documented reason.

### 3.4 Application identity

An application is identified by its package identity and trusted publisher/signing identity, together with a device-local installation identity.

- Each application MUST run in an unprivileged security context.
- Application processes MUST NOT share a broad owner identity as their sole isolation boundary.
- Each installed application or explicitly defined trust class MUST have a distinct access-control identity.
- Application identity MUST be bound to the package/signing and update policy.
- Uninstalling an application MUST revoke its access grants and remove or securely retire its private data according to the user's chosen data-retention action.

The exact mapping to Unix UID, SELinux domain, namespaces, and package format remains OPEN pending the application runtime decision.

### 3.5 SIM and subscriber identity

SIM/eSIM credentials and mobile subscriber identity belong to the modem/operator domain.

- SIM identity MUST NOT be used as the owner account identifier.
- Removing or changing a SIM MUST NOT change ownership of local data.
- The operating system MUST NOT expose raw SIM secrets to ordinary applications.
- Subscriber identifiers MUST be disclosed only to system components with a documented need and must not be used as general-purpose tracking IDs.

## 4. First-generation account model

### 4.1 Single primary owner

The first-generation baseline has one local owner profile and one foreground owner session.

This is a product-simplicity decision, not a Linux limitation. The device may still run multiple isolated applications and many independent system services.

### 4.2 Setup

First-run setup MUST:

1. Verify the production boot/integrity state.
2. Initialize the local device state.
3. Create the primary owner profile.
4. Establish the initial owner authentication credential.
5. Create or initialize the protected owner-data area and its key hierarchy.
6. Explain what data is accessible before and after the first successful unlock.
7. Allow setup to complete without network access or cloud registration.

An online service MAY be configured later, but it MUST be optional and separate from local device ownership.

### 4.3 No general-purpose root login

The owner MUST NOT receive a general root shell or unrestricted administrative identity in the normal product UI.

Privileged device-management actions are exposed through narrow system services with authorization checks. Developer mode is a separate, visibly elevated device state and is not enabled by default in production.

## 5. Authentication and unlock model

### 5.1 Primary credential

**Decision:** A locally verified owner credential is the baseline primary authentication method. The owner may select either an eight-or-more-digit numeric PIN or a passphrase of at least twelve Unicode code points. The normative form, derivation and retry policy is [ADR-0035 — Local Owner Credential and Authentication Throttling](decisions/ADR-0035-local-owner-credential-and-authentication-throttling.md).

- The credential is verified locally and MUST NOT be sent to a cloud service or remote verifier for routine unlock.
- The raw credential MUST NOT be stored. It is used only transiently in the trusted authentication path.
- No composition rules, security questions, credential hints or arbitrary periodic change are required. Common, compromised and predictable PIN/passphrase values are rejected.
- The initial credential KDF is Argon2id v1.3 using the RFC 9106 memory-constrained profile: 64 MiB, three passes, four lanes, a unique 128-bit salt and 256-bit output. The output is an intermediate input to the protected Key Broker operation, never an owner-data master key. The profile MUST NOT be silently weakened.
- The hardware-backed provider protects the credential verifier/unwrap authority and enforces the persistent retry counter. User-space delays alone are not sufficient against physical/offline guessing or counter rollback.
- The production policy disables the primary authenticator after ten consecutive failed attempts. Re-enablement follows the owner-controlled recovery/rebinding or explicit destructive reset process in Issue #39; no vendor or factory bypass exists.
- A normal screen lock requires fresh interactive authentication for interactive APIs but retains the accepted AFU/background key policy in ADR-0005. Every reboot returns the owner-data state to BFU.

### 5.2 Biometrics

Biometrics are NOT REQUIRED and are not selected for the first-generation baseline. Any later biometric option must follow [ADR-0035](decisions/ADR-0035-local-owner-credential-and-authentication-throttling.md): it may be a convenience activation factor only, must be bound to a protected physical authenticator, must retain a usable non-biometric alternative, and must be evaluated for presentation-attack detection, accuracy, retry limits and privacy. A biometric characteristic alone MUST NOT release owner keys. Biometrics do not replace the owner PIN/passphrase or the separately defined recovery flow.

### 5.3 First Unlock and After First Unlock

The platform MUST distinguish two states:

- **Before First Unlock (BFU):** after boot or reboot, owner credential has not yet been entered; credential-encrypted owner data is unavailable.
- **After First Unlock (AFU):** owner credential has been verified since the latest boot; required owner-data keys may be active under the OS security policy.

A normal screen lock after first unlock MUST lock the user interface and require re-authentication to interact with the device. It does not necessarily evict every owner-data key from memory, because approved background phone functions may need access while the display is locked.

The device MUST return to BFU after reboot. A separate high-security mode that evicts owner-data keys before reboot or during a lock transition is an OPEN product/security decision.

### 5.4 Authentication service boundary

Authentication and key release MUST be mediated by trusted system components.

- Applications MUST NOT validate the owner's credential themselves.
- Applications MUST NOT receive raw owner encryption keys.
- The lock screen submits authentication to a narrow system authentication service.
- A successful authentication may authorize a key broker to release or activate the required owner-data keys.
- Authentication success MUST NOT automatically grant the caller access to every owner resource.

The exact service decomposition and D-Bus API are deferred to [Issue #35](https://github.com/medishen/Talken/issues/35).


### 5.5 Interactive owner-data access and lock-transition authorization

Authentication state, interactive lock state and protected-storage availability are independent security dimensions. For interactive owner-profile APIs, a trusted system component MUST establish all of the following: the platform is AFU, the active interactive owner session is UNLOCKED, the caller is bound to the trusted system-shell session, and the protected owner store is available. AFU alone MUST NOT authorize interactive access while the session is locked.

The receiving service MUST derive the caller from the live D-Bus invocation and bus-supplied credentials, enforce D-Bus policy and SELinux, resolve the live connection through Session Manager, and consult authoritative Authentication Service state. It MUST NOT trust caller-supplied owner/profile/session identifiers or an authentication Boolean. Failures or contradictory authority state MUST deny access.

Lock completion and in-flight owner-data operations MUST have a defined serialization barrier. After the system reports the interactive session LOCKED, no previously admitted interactive Settings operation may still commit or disclose owner-private profile data. An admitted operation either completes and settles before lock completion or is cancelled/rejected without commit. The exact coordinator/cancellation mechanism remains an implementation choice, but the ordering guarantee is mandatory.

Identity & Profile Service MUST NOT verify credentials or release keys. Authentication Service owns credential and lock-state decisions; Key Broker controls key activation; Session Manager owns interactive session lifecycle. Screen lock may leave separately approved AFU background access intact, but it MUST block interactive Settings methods.

The detailed caller-binding, failure, restart and lock-barrier contract is maintained in [interfaces/dbus/identity-profile-authorization.md](../interfaces/dbus/identity-profile-authorization.md). Its runtime enforcement and implementation remain open under Issues #35, #41, #49 and #54.
The cross-service state-exchange semantics are maintained in [interfaces/dbus/identity-session-auth-exchange.md](../interfaces/dbus/identity-session-auth-exchange.md) and its machine-readable companion. Session Manager remains authoritative for live shell-session binding/lifecycle; Authentication Service remains authoritative for credential and BFU/AFU/interactive authorization state; Identity & Profile Service makes the final access decision. The private wire protocol and lock-barrier coordinator remain OPEN and are not implemented.
The proposed private method signatures, caller allowlists, error namespaces and lock Begin/Drain/Complete sequence are specified in [interfaces/dbus/internal-session-auth-wire-contract.md](../interfaces/dbus/internal-session-auth-wire-contract.md), with canonical proposed XML under `interfaces/dbus/`. These are PROPOSED design artifacts only; no private service API or runtime lock coordinator is implemented.

### 5.6 Recovery

There MUST NOT be a universal vendor or factory credential that bypasses owner authentication.

The first-generation key-release and encrypted-storage architecture is defined by [ADR-0032](decisions/ADR-0032-owner-data-encryption-and-key-release.md). Portable backup, restore, recovery separation, owner reset and erasure semantics are defined by [ADR-0038](decisions/ADR-0038-portable-backup-restore-and-erasure.md) and remain distinct from device key recovery. A credential reset that cannot prove access to existing encryption keys MUST NOT silently decrypt or preserve the previous owner's data. The safe fallback is an explicitly authorized owner-data reset and new owner setup.

## 6. Data classification

Every persistent data object MUST have a documented owner, classification, access path, retention policy, and encryption state.

| Class | Examples | Default access |
|---|---|---|
| Public/system image | Read-only OS binaries, public resources | Read-only; integrity verified |
| Device-private state | Hardware calibration, device configuration, service state | Authorized system services only |
| Owner-private data | Contacts, messages, call history, documents, preferences | Owner after authentication |
| Application-private data | App settings, databases, caches, tokens | Owning application and authorized brokers |
| Shared/mediated data | User-selected files, contact entries, media selections | Explicit system-mediated grant |
| Secrets and key material | Device keys, update trust, data-encryption keys | Dedicated trusted key services/hardware |
| Diagnostics/telemetry | Boot results, error events, security logs | Restricted; minimize personal content |

Classification determines storage and permission requirements. A file's location alone MUST NOT be treated as its authorization policy.

## 7. Storage and encryption model

### 7.1 Logical storage areas

The logical storage model is:

1. **Verified system slots:** immutable A/B operating-system images and boot artifacts, protected by the verified update/integrity chain.
2. **Device-private state:** minimal mutable settings and service state, accessible only to authorized system services.
3. **Pre-unlock owner state (DE):** only the field-level records in the [BFU/DE allowlist](bfu-de-allowlist.md) and its canonical [JSON registry](bfu-de-allowlist.json); no general personal content or app-readable owner directory.
4. **Credential-encrypted owner data (CE):** personal information and application data requiring successful owner authentication.
5. **Application-private areas:** isolated per-application data within the protected owner-data boundary by default.
6. **Recovery/update metadata:** authenticated state needed to select, verify, and recover system images.

This is a logical model. The number of partitions, filesystem types, subvolumes, and encryption layers remain OPEN until storage and boot hardware are selected. The DE allowlist is deliberately limited to a lock-screen presentation projection and minimal alarm schedule. Authenticator verifier/retry state remains inside the protected provider, while live call state is volatile. All other owner content defaults to CE.

### 7.2 Device-Encrypted and Credential-Encrypted data

The project adopts the conceptual distinction between DE and CE data.

DE data is limited to the minimum required before first unlock, such as essential system configuration and specifically approved boot-time or telephony state.

CE data includes personal user content, contacts, messages, call history, personal documents, application-private databases, and application credentials.

The DE allowlist MUST be explicit. A service MUST NOT put sensitive owner content in DE merely to make startup more convenient.

Notifications received before unlock MUST be redacted by default. Content from messages, contacts, and other personal data MUST remain hidden until the owner unlocks the device.

The exact DE/CE directory and service map is tracked in [Issue #38](https://github.com/medishen/Talken/issues/38).

### 7.3 Encryption mechanism

**Decision — ADR-0032:** The first-generation owner-data baseline uses Linux **fscrypt policy v2** for filesystem-level encryption of DE and CE directory trees. New encrypted directories MUST use v2. Deprecated v1 policies MUST NOT be used. The final filesystem remains an evidence-based choice between maintained candidates that implement fscrypt v2 (currently ext4 and F2FS); Issue #155 owns the exact filesystem, kernel/BSP and storage-media qualification.

The baseline encryption-mode pair is:
- File contents: **AES-256-XTS**.
- Filenames: **AES-256-CBC-CTS** (the fscrypt API name is `FSCRYPT_MODE_AES_256_CTS`).

This is the upstream kernel documentation's recommended default pair and is the portable baseline. AES-256-HCTR2 for filenames MAY be evaluated later, but it is not required for the first-generation baseline unless the pinned kernel, tools and compatibility tests support it end to end. Algorithm changes require a versioned migration plan; existing encrypted trees MUST NOT be silently reinterpreted under a new policy.

The Key Broker provisions independent, cryptographically random master keys for each security domain:
- `K_DE`: device-bound key for the explicitly allowlisted pre-unlock DE trees.
- `K_CE`: owner-profile key for CE owner data. It is distinct from device identity, boot trust, update-signing, SIM/subscriber and application identity keys.
- Application-private trees MAY receive separately wrapped per-application keys when the package/data lifecycle requires independent cryptographic revocation. The exact per-app key inventory is part of Issue #37 and MUST NOT weaken the mandatory DE/CE boundary.

A master key MUST be generated from a cryptographically secure random source and MUST be at least 256 bits for the selected AES-256 modes. A PIN or passphrase MUST NOT be used directly as an fscrypt master key, shortened/zero-padded into one, or reused as a key for another purpose. Credential verification and key release are separate operations: Authentication Service verifies the local credential; Key Broker authorizes and activates the appropriate random key hierarchy. The fscrypt v2 kernel KDF derives per-file and per-mode keys from the master key; the credential policy, hardware-backed throttling and any credential-verifier KDF remain with Issue #36 and the selected platform provider.

The Key Broker is the only logical owner of owner-data key lifecycle. Ordinary applications and unrelated services MUST NOT receive raw master keys, key-wrapping material, or unrestricted key handles. It MUST bind release to caller identity, device integrity, owner identity and BFU/AFU state; expose narrow operations; zeroize userspace copies after key installation; and never log or export key material. Hardware-wrapped fscrypt keys and inline-encryption acceleration SHOULD be used where the selected platform supports them and where key eviction and reset behavior are verified. Unsupported hardware wrapping MUST be recorded as a platform security limitation and receive explicit risk review; it MUST NOT silently downgrade a production security claim. P0 software fixtures remain test-only and do not prove hardware isolation.

**DE/CE release rules:**
- `K_DE` may be activated only after verified boot and the required device-integrity checks, for the narrow DE allowlist. DE availability does not authorize access to CE data.
- `K_CE` MUST be unavailable in BFU after every boot/reboot. It may be activated only after successful local owner authentication through Authentication Service and authorization by Key Broker.
- Under the accepted ADR-0005 baseline, screen lock blocks interactive owner access but does not automatically evict every AFU key needed for explicitly approved background phone behavior. Interactive APIs still require the unlocked-session checks and lock barrier in §5.5. Any future key-evicting high-security mode requires a separate decision.
- Owner reset, ownership transfer and retirement MUST revoke the prior owner's DE/CE and application keys/grants through their authoritative services. A credential reset without proof of access to the existing keys MUST NOT unlock old data.

**Block-level encryption decision:** dm-crypt is **not an additional mandatory layer** over the first-generation fscrypt owner-data trees. fscrypt already provides separate per-tree key lifecycles needed for DE/CE, avoids imposing a second encryption layer on every I/O path, and is directly integrated with supported filesystems. This choice explicitly accepts that fscrypt protects file contents and filenames but does not encrypt all non-filename filesystem metadata (for example file sizes, timestamps, permissions and extended attributes). The threat model MUST record that metadata leakage. A later requirement for metadata confidentiality, or a candidate-specific storage constraint, may justify a dm-crypt layer, but that change requires measured performance/power results, filesystem/controller compatibility evidence and a new ADR. dm-crypt-only is not an acceptable substitute for the separate DE/CE key-release boundary.

The filesystem-level encryption is a confidentiality control, not a complete integrity or authorization mechanism. Unix ownership, ACLs, SELinux, service isolation and application sandboxing remain mandatory while keys are active. fscrypt MUST NOT be described as protection against a compromised running kernel or as authenticated storage integrity. Durability, corruption detection and crash recovery remain governed by SPEC/30 and Issue #156.

Production images MUST NOT place plaintext CE content, raw owner credentials or data-encryption keys in persistent logs, crash dumps, unencrypted swap, diagnostics or update staging. Persistent swap MUST remain disabled until an encrypted design is qualified; non-persistent memory-backed swap such as zram may be evaluated. Hibernation remains excluded from the first-generation baseline under ADR-0003.

### 7.4 Key release, eviction and recovery

The boot and identity architecture MUST preserve the following sequence:

1. Verified boot establishes the platform integrity state.
2. The Key Broker obtains/derives the device-bound wrapping authority from the platform's approved hardware provider and activates only `K_DE` for the DE allowlist.
3. The device remains in BFU. No CE master key is present in the filesystem keyring.
4. Authentication Service verifies the owner's local credential and current lock/authentication state.
5. Key Broker authorizes and activates `K_CE`; Identity & Profile and domain services then enforce their own caller and data-owner authorization. Authentication success is not a general application grant.
6. Reboot returns the system to BFU. CE access MUST NOT be reconstructed from an untrusted cache, copied credential, application token or stale service state.

Key eviction MUST use the filesystem/kernel key-removal interfaces and must coordinate with open files, mappings, processes and services that may still hold decrypted data. Before claiming successful eviction, the implementation must close affected files, terminate or detach processes that retain affected paths where required, invoke the supported key-removal operation, and verify that new accesses return ciphertext/locked behavior. Kernel documentation notes that in-use per-file keys and cached plaintext may not be synchronously wiped merely by removing a master key; TALKEN MUST NOT claim instantaneous memory sanitization from key removal alone. Reboot is the mandatory boundary that restores BFU. Normal AFU screen lock behavior remains as stated in ADR-0005.

If Authentication Service, Key Broker, hardware key provider, entropy source or the authoritative storage state is unavailable or contradictory, CE activation MUST fail closed. The service MUST NOT format, recreate or silently replace an unavailable owner store. If the owner key hierarchy is irrecoverably lost and no owner-authorized recovery material exists, the old CE data is unrecoverable; the supported safe path is an explicitly confirmed owner-data reset and new owner enrollment, not plaintext bypass.

Cryptographic erasure may be claimed only after the implementation has accounted for and invalidated every decrypting key copy, wrapped key, backup/recovery copy and relevant key-provider state. Ordinary file deletion or overwrite MUST NOT be called cryptographic erasure, and software MUST NOT claim that overwrite sanitizes every physical flash cell. Issue #39 owns the detailed export, backup, reset and erasure flows; hardware-specific key destruction remains blocked on Issues #30, #115–#117 and #119–#120.

### 7.5 Backup and export

No cloud backup service is required by the first-generation baseline. The portable export/restore and erasure policy is defined by [ADR-0038](decisions/ADR-0038-portable-backup-restore-and-erasure.md) and [SPEC/backup-recovery-and-erasure-policy.md](backup-recovery-and-erasure-policy.md).

The owner MUST be able to export selected owner data through an explicit authenticated AFU + interactive UNLOCKED operation using the versioned encrypted archive. Export is performed through authoritative domain-service APIs, not by copying profile stores. The archive MUST NOT copy device identity keys, boot/update trust anchors, raw owner credentials, credential verifiers, DE/CE master keys or wrapped copies, biometric templates, SIM/eSIM secrets or Key Broker wrapping keys. Restore creates a new owner profile and a fresh key hierarchy; backup is not a recovery key. A successful export is not a verified backup until the encrypted destination has been read back and its structure and authentication tags checked.

Any future cloud backup MUST be opt-in, separately authenticated, and use end-to-end protection appropriate to the data. Cloud account credentials MUST NOT become the local device-unlock credential.


No cloud backup service is required by the first-generation baseline.

The owner MUST be able to export their data through an explicit, authenticated operation using a documented format and destination. Sensitive exports SHOULD be encrypted or clearly warn the user when written to unencrypted media.

Any future cloud backup MUST be opt-in, separately authenticated, and use end-to-end protection appropriate to the data. Cloud account credentials MUST NOT become the local device-unlock credential.

## 8. Application data access

The default is application-private storage.

Applications MUST NOT directly browse another application's private files or the complete owner data area. Contacts Service owns the contacts database, Messaging Service owns durable message records, and Call History Service owns persisted call-history records; their storage schemas and authorization remain service-owned.

Cross-application data access MUST use system-mediated APIs and the application portal/broker architecture defined in [09 — Application Architecture](09-application-architecture.md), for example:

- A file/document picker for user-selected files.
- A contacts broker for selected or authorized contacts.
- A media provider for selected images/audio.
- A location service with explicit permission.
- A telephony/messaging API with narrow capabilities and explicit authorization.

Permission grants SHOULD be scoped, revocable, and as narrow as practical. A grant to one contact or one selected file MUST NOT silently become access to the entire database or directory.

System-service authorization MUST combine caller identity, D-Bus system-bus policy, Unix credentials, and SELinux policy as appropriate. D-Bus connectivity alone is not authorization, and a session bus MUST NOT be treated as a security boundary between mutually untrusted applications. Sensitive credentials or personal content MUST NOT be emitted on broadcast signals. Public system-service interfaces SHOULD be versioned from their first release.

The application distribution and package/runtime model is defined in [09 — Application Architecture](09-application-architecture.md). The logical system-service boundaries and dataset ownership are defined in [10 — System Services Architecture](10-system-services-architecture.md). Implementation and runtime-validation work is tracked in [Issue #15](https://github.com/medishen/Talken/issues/15) and [Issue #37](https://github.com/medishen/Talken/issues/37).

## 9. Identity and data lifecycle

### 9.1 Owner profile creation

Identity & Profile Service is the sole logical owner of the local owner-profile record, opaque owner ID, profile lifecycle state, profile metadata and profile-scoped preferences. It generates the owner ID internally using a cryptographically secure random source with at least 128 bits of unpredictable entropy. The ID MUST NOT derive from name, email, phone, SIM/subscriber information, serial, IMEI/IMSI/ICCID/EID, MAC/BSSID, device certificate or any other hardware identifier.

Owner creation is a coordinated transaction under [ADR-0036 — Owner Profile Lifecycle](decisions/ADR-0036-owner-profile-lifecycle-and-identity-service-contract.md). The lifecycle is ABSENT → ENROLLMENT_PENDING → ACTIVE. Identity & Profile creates the pending record; Authentication Service enrolls the credential; Key Broker creates the independent owner DE/CE key hierarchy; the coordinator commits ACTIVE only after required participants are reconciled. No partially enrolled owner is exposed as ACTIVE.

Identity & Profile MUST NOT store raw credentials, CE/DE master keys, hardware key handles, SIM secrets or application-private data. No caller may supply the owner profile ID or mark a profile active.

### 9.2 Lock and unlock

Authentication Service owns credential verification and BFU/AFU and interactive lock state. Key Broker owns activation/revocation of the relevant key hierarchy. Session Manager owns the interactive owner session and live caller-to-shell binding. Identity & Profile evaluates authorization for its own APIs but does not verify the credential or release keys.

Locking the screen prevents interactive access even while the device remains AFU under ADR-0005. Interactive owner APIs require both current AFU state and an UNLOCKED trusted session bound to the actual D-Bus sender. The lock Begin/Drain/Complete barrier must settle or cancel admitted operations before lock completion. Raw keys and credentials are never disclosed to UI or applications.

### 9.3 Owner reset

Reset and credential recovery are different operations. Credential verification/lockout follows ADR-0035; recovery/rebinding of the credential follows the explicit policy in Issue #39. A credential reset that cannot prove access to the existing key hierarchy MUST NOT silently unlock or preserve old CE data.

Owner-data removal uses the REMOVAL_PENDING lifecycle state and the coordinator contract in ADR-0036. Once irreversible key/grant revocation begins, the profile cannot return to ACTIVE. On participant failure or restart, the device remains in REMOVAL_PENDING until the durable operation journal has reconciled the required invalidation.

### 9.4 Factory reset and transfer

Factory reset, owner-data reset, OS recovery/reinstall, bootloader unlock and retirement are distinct operations under SPEC/24. Owner reset/transfer invalidates the previous owner's DE/CE keys, credentials, application grants, sessions, paired-device trust and owner-scoped secrets through their authoritative services. A new owner profile is created only after the previous removal transaction commits ABSENT and the device is in the appropriate provisioned/unowned state.

Cryptographic erasure may be claimed only when all decrypting key copies, wrapped copies, backups and recovery artifacts are accounted for on the selected platform. Physical flash sanitization remains a separate, media-specific evidence claim. A normal owner reset preserves immutable production boot trust and device identity unless device replacement or compromise requires a separate trust-lifecycle action.

### 9.5 Application removal

Application removal is coordinated with Permission & Portal Broker and the authoritative application-data owner. It revokes the app's permission grants and identity mapping. The user MUST be told whether private data is removed, retained for reinstall or exported. Retained data MUST remain inaccessible to other applications. Identity & Profile Service does not delete application-private domain data directly.

## 10. Privacy-preserving identifiers

The normative identifier inventory, access scope, lifecycle and exceptional-release rules are defined in [ADR-0039 — Purpose-Scoped Device and Application Identifiers](decisions/ADR-0039-purpose-scoped-device-and-application-identifiers.md) and its [canonical machine-readable policy](purpose-scoped-identifier-policy.json).

- There is no general `GetDeviceId()`, `GetHardwareId()` or `GetSubscriberId()` API for ordinary applications.
- Production device identity, manufacturing inventory, radio/subscriber identity, owner profile identity, local package identity, per-install app identity, pairwise remote identity and session/operation correlation are distinct domains with separate authorities.
- Stable hardware/subscriber identifiers (IMEI/IMEISV, IMSI, ICCID, EID, MSISDN, physical/SoC/TEE/SE serial, hardware MAC/BSSID, cell IDs and device certificate/key identifiers) remain with their authoritative provider/service. Ordinary apps MUST NOT receive them.
- Package ID and verified publisher identity are local sandbox attribution, not remote/device identity. An app receives only its own random at-least-128-bit installation ID; it remains stable across ordinary updates and changes on uninstall/reinstall by default. No app can enumerate another app's package or installation identity.
- A concrete approved first-party remote device-authentication use may be brokered with a distinct pairwise relying-party credential/opaque subject. The root device key/certificate/global ID is never returned to an app or reused across unrelated relying parties. The protocol and broker implementation remain OPEN until an actual relying-party integration is approved.
- SIM/eSIM removal, replacement or profile changes MUST NOT change owner profile ID or production device identity. Trust-bearing mainboard/SoC replacement creates a new production device identity under ADR-0034.
- Exceptional identifier disclosure is purpose-, caller-, data-, scope-, duration-, retention- and consent-scoped. Bus connectivity, first-party status or caller-supplied IDs/Booleans is not authorization.
- Default logs, metrics, traces, privacy events and crash/diagnostic bundles MUST exclude stable device, subscriber, owner, app-install, package/publisher and certificate identifiers. Use short-lived random boot/session/operation correlation only.

### 10.1 Network and nearby-device metadata

Wi-Fi, Bluetooth, cellular, NFC and GNSS providers retain raw provider identifiers and scan data. Ordinary apps do not receive full raw Wi-Fi scan lists, persistent BSSID history, hardware MAC addresses, raw cell IDs or unfiltered nearby-device observations by default. A trusted system portal presents Wi-Fi/Bluetooth choices and returns only the selected network/device result or a narrow revocable handle with the minimum fields required. Background/continuous scanning requires a separate named capability, purpose, owner authorization, bounded rate/duration and revocation. Location Service returns approved location results under location permission, not raw provider/subscriber identifiers.

## 11. Data and identity requirements

- **IDN-001:** The first-generation product MUST support one primary local owner profile.
- **IDN-002:** Local setup and owner unlock MUST work without an online account or cloud service.
- **IDN-003:** Device, owner, SIM/subscriber, system-service, and application identities MUST remain separate.
- **IDN-004:** Owner profile identifiers MUST be random internal identifiers and MUST NOT be derived from personal or hardware identifiers.
- **IDN-005:** System services MUST use dedicated least-privilege operating-system identities and SELinux domains.
- **IDN-006:** Applications MUST NOT share the owner's broad operating-system identity as their only isolation boundary.
- **IDN-007:** Application identity MUST be bound to package/publisher trust and a device-local installation identity.
- **IDN-008:** Application access to owner data MUST be mediated through narrow, authorized system APIs.
- **IDN-009:** The first-generation baseline MUST NOT require cloud account creation or online authentication.
- **IDN-010:** Owner authentication MUST be performed locally by trusted system components.
- **IDN-011:** A numeric PIN or passphrase MUST be the baseline local owner authentication method and MUST follow the credential form, derivation, protected retry and recovery policy in ADR-0035.
- **IDN-012:** Raw owner credentials and encryption keys MUST NOT be exposed to applications.
- **IDN-013:** The platform MUST distinguish Before First Unlock and After First Unlock states.
- **IDN-014:** After reboot, credential-encrypted owner data MUST remain unavailable until successful owner authentication.
- **IDN-015:** A normal screen lock MUST prevent interactive access; background access after first unlock MUST be governed by explicit system policy.
- **IDN-016:** The DE data allowlist MUST be explicit and MUST exclude general personal content.
- **IDN-017:** Notifications containing personal content MUST be redacted before owner unlock by default.
- **IDN-018:** Application-private data MUST be inaccessible to unrelated applications by default.
- **IDN-019:** Factory reset and ownership transfer MUST invalidate prior owner-data keys and grants.
- **IDN-020:** Applications MUST NOT receive unrestricted stable hardware or subscriber identifiers.
- **IDN-021:** Sensitive system APIs MUST authorize callers using identity and security policy; bus connectivity alone MUST NOT grant access.
- **IDN-022:** Export, backup, credential recovery, and account reset MUST have explicit data-protection behavior.
- **IDN-023:** The project MUST NOT provide a universal master credential or undocumented recovery bypass.
- **IDN-024:** Multiple human profiles and guest mode are DEFERRED from the first-generation baseline.

## 12. Open decisions and required validation

1. Credential minimum length/entropy, retry policy, and hardware-backed throttling.
2. Owner authentication UI and Authentication/Key Broker service API.
3. Exact DE/CE service and directory allowlist.
4. Filesystem, fscrypt, block encryption, and hardware inline-encryption integration.
5. Application package identity, UID/domain mapping, sandbox implementation, and permission UX.
6. Concrete pairwise remote-identity protocol, relying-party registration, certificate/token profile and rotation interval (only if a first-party integration is approved); general hardware/app identifier policy is selected by ADR-0039.
7. Recovery credential, user-controlled backup, and credential-reset policy.
8. Data export format, backup/restore behavior, and encrypted external storage support.
9. Exact cryptographic-erasure and factory-reset verification procedure.
10. Whether an optional higher-security mode should evict CE keys on screen lock.
11. Whether additional human profiles or guest mode are needed after first-generation use cases are validated.

## 13. Exit criteria

The data and identity architecture can be promoted to an implementation baseline when:

- Owner, device, application, service, and SIM identities have documented contracts.
- First-run setup works offline.
- BFU/AFU and DE/CE behavior are specified and tested.
- The owner authentication and key-release design is reviewed against the hardware threat model.
- Application isolation and brokered data APIs are implemented before third-party app installation.
- Reset, export, backup, recovery, and ownership-transfer operations have explicit tests.
- Stable hardware/subscriber identifiers are restricted and permission-tested.
- All sensitive data classes have storage, encryption, access, and retention policies.

## 14. References

- [Linux fscrypt documentation](https://docs.kernel.org/filesystems/fscrypt.html)
- [fscrypt userspace tool — design and limitations](https://github.com/google/fscrypt)
- [D-Bus API Design Guidelines — Security Policies](https://dbus.freedesktop.org/doc/dbus-api-design.html)
- [D-Bus Specification — Authentication](https://dbus.freedesktop.org/doc/dbus-specification.html)
- [systemd-homed documentation](https://www.freedesktop.org/software/systemd/man/257/systemd-homed.html)
- [07 — Security Architecture](07-security-architecture.md)


## 15. Hardware-backed identity and owner key lifecycle

The detailed key classes, hardware trust boundaries, Key Broker, provider abstraction, provisioning, optional TEE/SE, attestation and validation requirements are defined in [19 — Trusted Hardware and Key Management Architecture](19-trusted-hardware-and-key-management-architecture.md) and proposed [ADR-0016](decisions/ADR-0016-trusted-hardware-and-key-management.md).

- **IDN-025:** Device identity private keys MUST be unique per device and protected from ordinary applications; hardware-backed non-exportable storage SHOULD be used where supported and verified.
- **IDN-026:** Owner-data keys MUST remain distinct from device identity, SIM/subscriber, application and update-signing keys.
- **IDN-027:** Owner-data key release MUST preserve BFU/AFU behavior and be mediated by Authentication and Key Broker policy.
- **IDN-028:** Applications MUST NOT receive raw owner-data keys or unrestricted cryptographic key handles.
- **IDN-029:** Credential reset without proof of access to existing data keys MUST NOT silently preserve or decrypt prior owner data.
- **IDN-030:** Ownership transfer and factory reset MUST invalidate owner-specific key material and grants while preserving immutable device trust anchors.
- **IDN-031:** Ordinary applications MUST NOT receive a global device ID, hardware identifier, subscriber identifier, device certificate/key identifier or another application's package/install identity.
- **IDN-032:** An app installation identifier MUST be random with at least 128 bits of entropy, app-scoped, stable across ordinary updates and regenerated on uninstall/reinstall by default.
- **IDN-033:** Package/publisher identity MUST be used only as local sandbox attribution and MUST NOT be represented as a globally unique device or remote identity.
- **IDN-034:** Remote device authentication, when explicitly approved for a first-party use, MUST use a distinct pairwise relying-party-scoped credential through a trusted broker; the root device key/certificate MUST NOT be returned to apps.
- **IDN-035:** SIM/eSIM changes MUST NOT alter owner profile identity or production device identity; replacement of the trust-bearing mainboard/SoC MUST create a new production device identity.
- **IDN-036:** Wi-Fi/Bluetooth selection and nearby-device metadata MUST be mediated by trusted portals; raw full scan lists and stable radio identifiers MUST NOT be exposed to ordinary apps by default.
- **IDN-037:** Default operational logs, metrics, traces, crash summaries and diagnostic bundles MUST exclude stable device, subscriber, owner, app-install, package/publisher, certificate and pairwise relying-party identifiers. Protected local Privacy Dashboard history MAY retain a local package reference only for owner attribution; it MUST NOT retain the app-install ID or export that reference through default telemetry/diagnostics.


## 16. Privacy access history and event data

The Privacy Dashboard and security-event architecture MUST preserve the existing DE/CE boundary. BFU-visible records are limited to a documented DE allowlist and must not expose personal app names, message/contact details, precise locations or sensitive resource history by default. AFU access history may be available to the owner under authenticated policy.

Privacy access history, security events, diagnostics and analytics are distinct data classes with separate access controls, retention and deletion behavior. Event records MUST exclude resource payloads, clipboard contents, media/audio, message content, credentials and precise location samples. Storage MUST be bounded and protected from ordinary applications.

See [21 — Privacy Controls, Permissions and Security Transparency](21-privacy-controls-permissions-and-security-transparency.md). Event schema, retention duration, quotas and narrowly scoped deletion exceptions remain OPEN.


## 16. Privacy access history and event data

The Privacy Dashboard and security-event architecture MUST preserve the existing DE/CE boundary. BFU-visible records are limited to a documented DE allowlist and must not expose personal app names, message/contact details, precise locations or sensitive resource history by default. AFU access history may be available to the owner under authenticated policy.

Privacy access history, security events, diagnostics and analytics are distinct data classes with separate access controls, retention and deletion behavior. Event records MUST exclude resource payloads, clipboard contents, media/audio, message content, credentials and precise location samples. Storage MUST be bounded and protected from ordinary applications.

See [21 — Privacy Controls, Permissions and Security Transparency](21-privacy-controls-permissions-and-security-transparency.md). Event schema, retention duration, quotas and narrowly scoped deletion exceptions remain OPEN.


## Internationalized data semantics (Stage 23)

Authoritative data services MUST preserve canonical semantic values independently of presentation locale. Dates/times, currency amounts, physical quantities and identifiers MUST NOT be stored solely as localized strings. Text MUST support Unicode while preserving original user-authored content; derived search indexes may use documented normalization without destructively rewriting source text. Locale-sensitive collation or case conversion MUST NOT be used for security identifiers or protocol tokens.

See [23 — Internationalization, Localization and Regional Adaptation](23-internationalization-localization-and-regional-adaptation.md).


## 18. Device setup and lifecycle integration (Stage 24)

The local owner profile is created only after authenticated production provisioning and a validated unowned device state. First-run setup MUST remain offline-capable and MUST commit owner enrollment atomically after credential and protected owner-data initialization.

Owner-data export, backup, import, reset, transfer and retirement are separate operations. Imported data MUST pass through its authoritative domain service and MUST be treated as untrusted input. Device identity keys, owner credentials, biometric templates, SIM/eSIM secrets and unsupported app-private data MUST NOT be silently migrated.

Reset and transfer MUST invalidate prior owner-data key access and owner-scoped grants. After a reset commit point, interruption MUST NOT restore the previous owner's data access. The system MUST NOT claim physical flash sanitization or cryptographic erasure beyond the evidence available for the selected storage and key architecture.

Detailed state transitions and requirements are defined in [24 — Device Setup, Provisioning and Lifecycle](24-device-setup-provisioning-and-lifecycle.md), with ADR-0021 (PROPOSED). Issue #39 remains the canonical owner-data export/reset/erasure work item; Issue #51 owns domain data schemas and migration boundaries.


## Persistence and recovery integration

Data ownership remains with the domain services defined in this document and ADR-0007. [30 — Storage, Persistence and Data Integrity](30-storage-persistence-and-data-integrity-architecture.md) defines storage-class, transaction, durability, backup/restore and erasure contracts; [28 — System Reliability](28-system-reliability-fault-tolerance-and-recovery-engineering.md) defines interruption recovery and non-destructive failure handling. Storage medium, filesystem, database engine and final key hardware remain OPEN pending platform evidence.
