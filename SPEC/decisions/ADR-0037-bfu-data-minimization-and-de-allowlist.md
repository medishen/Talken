# ADR-0037 — BFU Data Minimization and Device-Encrypted Allowlist

- **Status:** ACCEPTED
- **Date:** 2027-01-01
- **Decision owners:** Repository owner through delegated architecture decision; this ADR does not appoint a Product Owner, Architecture Decision Authority or G0 gate approver.

## Context

TALKEN returns to Before First Unlock (BFU) after every reboot. The device must remain usable for a deliberately small set of essential functions without making the owner's personal data broadly available. SPEC/08 already distinguishes DE from CE, but a service-by-service allowlist and exact field-level boundaries are required to prevent DE from becoming a second general owner-data area.

## Standards and design basis

- NIST SP 800-53 Rev. 5, AC-6 applies least privilege to users and system processes: a process receives only the access necessary for its task.
- NIST SP 800-122 recommends minimizing the use, collection and retention of PII to what is necessary for the authorized purpose.
- Android Direct Boot is used only as a comparative implementation precedent: default applications do not run before unlock; explicitly approved components use device-encrypted storage and credential-encrypted storage remains locked until owner unlock. TALKEN adopts the separation/minimality principle, not Android manifest APIs or its exact component model.
- ADR-0032 defines fscrypt v2, separate DE/CE keys and the BFU key-release boundary. ADR-0035 defines the protected local-authenticator verifier and retry counter.

## Options considered

### Option A — Put all owner data needed by system services in DE

Rejected. This would make contacts, messages, call history, saved networks, notification content and application data accessible before first unlock and would defeat the purpose of CE.

### Option B — Keep all personal data in CE and allow only a narrow field-level DE projection for essential system behavior

Selected. Essential functions may operate before unlock only with explicitly enumerated, minimal records and narrowly scoped service identities.

### Option C — Permit arbitrary application opt-in to DE

Rejected for the first-generation baseline. A general app opt-in mechanism would enlarge the pre-unlock attack surface and create inconsistent privacy guarantees. No third-party application runs in BFU by default.

## Decision

### 1. Non-negotiable rules

1. CE is the default location for all owner-private data. DE is an explicit exception, not a general owner home directory.
2. Every DE record must appear in the canonical [BFU/DE allowlist](../bfu-de-allowlist.json) with service owner, exact fields, purpose, authorized reader/writer identities and retention/delete rule.
3. A file's location does not grant access. Unix identity, ACL, SELinux, service API authorization and Key Broker policy remain mandatory.
4. A service may access only the DE records and fields explicitly assigned to it. No broad shared DE database, arbitrary path API or app-readable DE mount is permitted.
5. No installable third-party application executes in BFU in the first-generation baseline. Any future exception requires a separate ADR, signed component identity, purpose, field-level allowlist, explicit owner consent, threat review and runtime enforcement evidence.
6. No personal content is presented on the lock screen in BFU. The default is a generic system surface with no app name, sender, contact, message text, call number, precise location or sensitive history.
7. Hardware-protected Authentication verifier and retry state are stored in the protected authenticator/provider, not in the general DE filesystem. The filesystem allowlist does not grant access to raw verifier or K_AUTH.
8. Device boot/update/recovery metadata is device-private system state, not owner DE. It is governed by the boot and update trust model.
9. No persistent plaintext SMS/MMS, voicemail, call history, contacts, documents, media, clipboard, browser state, location history or app-private database is allowed in BFU DE.
10. Unknown, stale or contradictory BFU/AFU, session, provider or integrity state fails closed. Reboot always returns the device to BFU.

### 2. Approved owner-DE records

The first-generation owner-DE filesystem allowlist is limited to:

- **Lock-screen presentation projection:** a small allowlisted subset of settings needed to render an accessible unlock surface, such as UI locale, text scale, high-contrast mode, reduce-motion preference and screen-reader enablement. Identity & Profile Service remains the logical owner; trusted shell/Session Manager receives only this projection through a narrow read API. These values are not a general settings database and are removed/reset on owner reset.
- **Minimal alarm schedule:** Alarm Service may retain only the fields required to fire an explicitly owner-configured alarm before unlock: random schedule ID, enabled flag, next trigger time, time-zone identifier and recurrence rule. No user-authored label, note, contact, calendar content, location, custom sound file or app association is stored in DE. Power Manager receives only an authorized wake request, not the alarm record.

All other owner preferences and user-generated content remain CE unless a future ADR adds a specific field and purpose to the allowlist.

### 3. Protected state and volatile state are not DE filesystem data

- **Authenticator verifier and retry counter:** remain inside the protected hardware/authenticator provider under ADR-0035. They are not readable as DE files.
- **Live call state:** Telephony may maintain the minimum volatile call-control state required to ring, answer, reject or maintain an active call. It is not persisted in DE. In BFU the trusted shell displays a generic incoming-call surface; caller number, contact name, photo and call history remain unavailable.
- **SIM/eSIM secrets and subscriber identity:** remain in the SIM/eUICC/modem trust domain. The host does not copy PIN/PUK, IMSI, ICCID, EID, activation codes or carrier secrets into DE or diagnostics.
- **Power, boot and update state:** minimal device-private state, not owner data. It is accessed only by the owning system service.
- **Notification content:** no persistent BFU notification records or previews. A generic volatile indication may be shown only while the system can prove a current event; it is cleared on reboot and does not reveal source, content or history.

### 4. Messaging and incoming user content

Personal message content is CE-only. The first-generation baseline does not claim durable BFU storage or display of incoming SMS/MMS content. Telephony/Messaging may retain an incoming payload transiently in protected volatile memory while waiting for first unlock, but it MUST NOT acknowledge durable owner delivery before the CE commit succeeds. A persistent encrypted BFU ingress spool is not selected by this ADR; it would require a separate Key Broker envelope design, retention/overflow policy and threat review. After first unlock, content is committed to the Messaging Service's CE store before normal notification/preview behavior is permitted.

This boundary avoids quietly treating ciphertext in a DE directory as harmless: message envelopes, sender/timestamp metadata and replay queues are still personal content and need their own explicit key and retention design.

### 5. Alarm behavior and privacy

Alarms are a logical Alarm Service responsibility, distinct from Notification Service and Power Manager. Alarm Service owns schedules and minimal DE records; Power Manager owns the kernel/RTC wake transition; Audio Policy owns output routing; the trusted shell owns presentation. This is a logical service boundary and does not require a new process by itself.

Alarm schedule updates require a current authenticated owner session. Before first unlock, Alarm Service can read only its allowlisted minimal schedule and request a trigger. The ring surface uses a system default sound/haptic profile and does not reveal labels, notes, contacts or calendar details. After the alarm fires or is disabled, stale one-shot trigger metadata is removed. Owner reset clears all alarm records.

### 6. Telephony and lock-screen behavior

BFU call handling is limited to live call-control state and system-default UI. The user can answer or reject a call without exposing caller identity or owner contact data. No call record, number, name, photo, voicemail, transcript or recording is written to DE. Emergency call handling is a separately authorized safety path and MUST NOT depend on owner contacts or CE access.

After first unlock (AFU), CE remains available under ADR-0005 even when the screen is subsequently locked; ordinary lock-screen redaction policy still applies. This ADR does not change the AFU background model.

### 7. Retention and reset

- Lock-screen presentation projection: retained only for the current owner and deleted/reset during owner reset or transfer; defaults are used until the new owner configures it.
- Alarm schedule: retained while enabled; a fired one-shot is removed, disabled/replaced entries are removed, and all entries are removed on owner reset/transfer/retirement.
- Live call state and generic volatile event indication: memory-only and cleared on reboot/process recovery as appropriate; no persistent personal call/notification history is created in BFU.
- Protected authentication state: retained and changed only by Authentication/Key Broker under ADR-0035; ordinary owner reset/credential recovery follows the protected-provider semantics.
- No DE owner record is backed up or exported as ordinary personal content without an explicit owner-authorized export path.

### 8. Verification boundary

The allowlist is an architecture baseline. Runtime tests must verify that CE paths fail in BFU, non-allowlisted services cannot read DE, apps cannot execute or mount DE, lock-screen rendering omits content, alarm delivery works without owner content, call UI is generic, and reset clears all owner-DE records. Tests must use the selected filesystem, fscrypt v2 policy, Key Broker, D-Bus policy and enforcing SELinux profile. No such runtime or hardware proof is claimed here.

## Consequences

### Positive
- The data available before first unlock is small, explicit, service-owned and auditable.
- The lock screen can remain accessible and alarms can fire without making contacts/messages or app data available.
- Live telephony is supported without persisting caller or call-history content in DE.
- The policy aligns with least privilege and PII minimization and preserves the BFU/AFU split.

### Negative and residual risks
- First-generation BFU does not promise message previews or durable SMS/MMS receipt before first unlock.
- Alarm schedules and lock-screen preferences still reveal limited behavioral/presentation metadata and require strict access and retention.
- A field-level DE projection and Alarm Service contract add implementation and migration complexity.
- Hardware/provider availability and runtime filesystem/SELinux enforcement remain unverified until candidate platform qualification.

## References

- [SPEC/08 — Data and Identity Architecture](08-data-and-identity-architecture.md)
- [SPEC/10 — System Services Architecture](10-system-services-architecture.md)
- [SPEC/21 — Privacy Controls and Permissions](21-privacy-controls-permissions-and-security-transparency.md)
- [SPEC/24 — Device Setup and Lifecycle](24-device-setup-provisioning-and-lifecycle.md)
- [ADR-0032 — Owner-Data Encryption and Key Release](decisions/ADR-0032-owner-data-encryption-and-key-release.md)
- [ADR-0035 — Local Owner Credential and Authentication Throttling](decisions/ADR-0035-local-owner-credential-and-authentication-throttling.md)
- [NIST SP 800-53 Rev. 5, AC-6 — Least Privilege](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final)
- [NIST SP 800-122 — Protecting the Confidentiality of PII](https://csrc.nist.gov/pubs/sp/800/122/final)
- [Android Direct Boot documentation](https://developer.android.com/privacy-and-security/direct-boot) (comparative precedent only)