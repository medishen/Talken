# TALKEN BFU and Device-Encrypted (DE) Allowlist

- **Status:** ACCEPTED architecture baseline under [ADR-0037](decisions/ADR-0037-bfu-data-minimization-and-de-allowlist.md).
- **Canonical machine-readable source:** [bfu-de-allowlist.json](bfu-de-allowlist.json).
- **Storage and key boundary:** [SPEC/08](08-data-and-identity-architecture.md), [ADR-0032](decisions/ADR-0032-owner-data-encryption-and-key-release.md).
- **Authorization baseline:** NIST SP 800-53 Rev. 5 AC-6 (least privilege) and NIST SP 800-122 (PII minimization).
- **Evidence boundary:** architecture and field-level classification only; no runtime BFU/CE, device, alarm or SELinux qualification is claimed. G0 remains BLOCKED; ADR-0031 remains PROPOSED; P0 remains NOT_STARTED.

## 1. Governing rule

CE is the default for owner-private data. DE is an explicit field-level exception for essential pre-unlock functions, never a second owner home directory. Every DE record has one authoritative service owner, exact fields, purpose, reader/writer identity and retention. Physical path alone never grants access.

No third-party application runs in BFU in the first-generation baseline. Reboot returns the device to BFU; a stale or contradictory lock/provider state never implies that CE is available.

## 2. Filesystem DE allowlist

Only the following owner-data records are approved in the first-generation DE filesystem:

| Record | Owner | Purpose | Fields | Readers | Retention |
|---|---|---|---|---|---|
| `DE-LOCKSCREEN-PROJECTION-001` | Identity & Profile Service | Essential pre-unlock function | `ui_locale`, `text_scale`, `high_contrast`, `reduce_motion`, `screen_reader_enabled` | trusted-system-shell, session-manager | Retain only for the current owner; synchronize through Identity & Profile Service; delete/reset on owner reset, transfer or retirement. Until a new owner configures it, use safe system defaults. |
| `DE-ALARM-SCHEDULE-001` | Alarm Service | Essential pre-unlock function | `schedule_id`, `enabled`, `next_trigger_utc`, `time_zone_id`, `recurrence_rule` | alarm-service | Retain only while enabled. Remove one-shot records after firing, disabled/replaced records immediately, and all owner records during reset/transfer/retirement. |

The lock-screen projection is not a general profile database. It contains only the values needed to make the unlock surface understandable and accessible. Identity & Profile remains the logical owner and only exposes the narrow projection to the trusted shell/session path. Owner reset deletes it.

The alarm record intentionally excludes all user-authored descriptive content. Alarm Service owns the schedule; Power Manager receives only an authorized wake request rather than a copy of the alarm database.

## 3. Protected state outside the DE filesystem

| Record | Owner | Storage boundary | State | Rule |
|---|---|---|---|---|
| `AUTH-PROTECTED-VERIFIER-001` | Authentication Service / approved protected authenticator | hardware-protected authenticator/provider; not a general DE file | credential verifier or wrapped K_AUTH object; unique KDF salt and parameter metadata; rollback-resistant failed-attempt counter and delay state | No normal-world service or shell reads raw verifier, K_AUTH or counter secrets. Key Broker/Authentication policy follows ADR-0035. |

The verifier/counter are not readable DE files and are not exposed to normal-world service clients. This preserves ADR-0035's protected retry boundary.

## 4. Volatile BFU state

| Record | Owner | Volatile data | Presentation | Retention |
|---|---|---|---|---|
| `TEL-LIVE-CALL-001` | Telephony Service | live call-control state required to ring, answer or reject a call | generic incoming-call surface; no number, name, photo, contact lookup, call history, transcript or recording | clear on call end, service recovery or reboot as appropriate |
| `NOTIFY-GENERIC-EVENT-001` | Notification Service | a transient generic system event indication only, where required to communicate a live system event | no app name, sender, icon, text, preview, history or persistent count | clear on event completion or reboot |
| `MSG-INGRESS-BFU-001` | Messaging Service | incoming message payload only as transient protected volatile state while awaiting first unlock | no message content, sender, number, preview or app notification | commit to CE only after first-unlock authorization; the design does not claim durable BFU message retention |

Messaging has no persistent BFU plaintext or DE spool in the first-generation baseline. A payload may remain in protected volatile memory pending first unlock; durable owner delivery is not claimed until the Messaging Service commits it to CE.

## 5. Device-private state, not owner DE

- **DEVICE-BOOT-RECOVERY-001 — Update & Recovery Manager / verified boot chain:** authenticated boot slot and rollback state; device provisioning/quarantine state; verified system manifest identity. These are device-private integrity/recovery records, not owner DE content; they remain protected by the boot/update trust design.
- **DEVICE-POWER-STATE-001 — Power Manager and hardware/platform interfaces:** supported power state; wake reason where available; battery/thermal safety state. No owner content or precise location. Hardware protection remains independent of user-space DE access.
- **RADIO-SUBSCRIBER-STATE-001 — SIM/eUICC/modem trust domain; Telephony Service sees only authorized operational state:** SIM/eSIM secrets and subscriber identity remain inside the provider domain. PIN/PUK, IMSI, ICCID, EID, activation QR/code and carrier secrets are never copied into DE, app data, logs or diagnostics.

These records are not part of the owner-DE allowlist and follow their respective boot, device, radio and power-service policies.

## 6. Explicit exclusions

The following data classes are not available in BFU DE:

- contacts, address books, contact photos and contact search indexes
- SMS/MMS content, sender, recipient, delivery history and message previews
- call history, call recordings, voicemail, transcripts, caller number and contact association
- application-private databases, caches, tokens, app names/icons and app execution state
- documents, photos, videos, media metadata, search indexes and browser history
- clipboard contents, user files, exports and backup payloads
- saved Wi-Fi passwords, VPN credentials, certificates and owner network secrets
- precise location, location history, navigation routes and sensor history
- calendar event content, alarm labels/notes, reminders and custom alarm media
- notification content/history, sender identity, app source and persistent counts
- owner names, email addresses, avatars and identifiers derived from hardware/subscriber data

The list is conservative by default. Adding a new field requires a reviewed purpose, service owner, access identity, retention/delete rule, privacy rationale and corresponding test. A new app or provider cannot self-authorize a DE exception.

## 7. Runtime verification needed

The canonical JSON contains TC-BFU-001..012 as planned scenarios, not executed tests. They cover CE unavailability, the lock-screen projection, alarm firing, generic incoming-call UI, no plaintext messages or app notification state, no third-party app execution, hardware-backed retry state, owner reset and unauthorized DE access.

These tests require the selected filesystem, fscrypt v2 policy, Key Broker, D-Bus authorization, enforcing SELinux and the target platform. They remain unexecuted until the appropriate gated prototype and hardware evidence exists.
