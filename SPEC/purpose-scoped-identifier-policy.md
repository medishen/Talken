# TALKEN Purpose-Scoped Device and Application Identifiers

- **Status:** ACCEPTED architecture baseline under [ADR-0039](decisions/ADR-0039-purpose-scoped-device-and-application-identifiers.md).
- **Canonical machine-readable policy:** [purpose-scoped-identifier-policy.json](purpose-scoped-identifier-policy.json).
- **Normative decision:** [ADR-0039](decisions/ADR-0039-purpose-scoped-device-and-application-identifiers.md).
- **Identity model:** [SPEC/08](08-data-and-identity-architecture.md), [SPEC/09](09-application-architecture.md), [SPEC/15](15-connectivity-radio-and-rf-architecture.md), [SPEC/20](20-connectivity-and-network-security-architecture.md), [SPEC/21](21-privacy-controls-permissions-and-security-transparency.md), [SPEC/27](27-observability-diagnostics-logging-and-crash-reporting.md).
- **Evidence boundary:** architecture and API-policy review only; no runtime sandbox, broker or pairwise credential implementation is claimed.

## 1. Governing rule

There is no stable, globally exposed device identifier for ordinary applications. Device identity, radio/subscriber identity, physical inventory identity, owner profile identity and application sandbox identity are separate namespaces with separate owners and purposes.

A broad “device information” permission does not grant access to hardware or subscriber identifiers. App identity is local sandbox attribution, not an online tracking identifier.

## 2. Identifier domains and access

| Domain | Owner | Purpose | Application access | Scope |
|---|---|---|---|---|
| `DEVICE_IDENTITY` | approved platform key provider and dedicated device-identity PKI under ADR-0034 | manufacturing, RMA and explicitly authorized first-party device authentication | none; privileged broker only | per physical device; internal and non-exportable private key |
| `MANUFACTURING_INVENTORY` | manufacturing/repair inventory | warranty, traceability and authorized service | none | factory/repair domain only |
| `RADIO_SUBSCRIBER` | modem, SIM/eUICC and Telephony Service | network attachment, carrier operations and legally required emergency functions | no general access; narrow documented capability only | provider/carrier domain |
| `LOCAL_PACKAGE_IDENTITY` | Package Manager / Application Identity authority | sandbox ownership, app data, permissions and audit attribution | an app may know its own package identity only | local device; not a network identity |
| `APP_INSTALL_INSTANCE` | Package Manager / Application Identity authority | local app-instance binding and app data ownership | the installed app itself only | random per installation; at least 128 bits; replaced on uninstall/reinstall by default |
| `PAIRWISE_RELYING_PARTY_CREDENTIAL` | Device Identity Broker using protected platform key provider | one explicitly authorized remote service relationship | no raw key/certificate; brokered short-lived handle/token only if separately authorized | distinct for each relying party; not a stable global device identifier |
| `SESSION_CORRELATION` | Session Manager or calling service | one live session or operation | not available as cross-session/global ID | ephemeral and short-lived |

## 3. Identifier data flows

| Flow | Source | Recipient | Data | Rule |
|---|---|---|---|---|
| `ID-FLOW-001` | Manufacturing station / device identity provisioning authority | Protected platform key provider and device-identity PKI | Per-device production identity key and X.509 device certificate | Non-exportable device key; factory/repair scope only; not app-facing. |
| `ID-FLOW-002` | Package Manager | Installed application sandbox | Stable package ID, verified publisher binding and random per-install ID | App receives only its own local identifiers; install ID stable across updates, regenerated on uninstall/reinstall; no cross-app enumeration. |
| `ID-FLOW-003` | Modem, SIM/eUICC, Wi-Fi, Bluetooth and GNSS providers | Authoritative Telephony, Connectivity and Location services | Raw subscriber/device/radio identifiers and scan observations | Stay in provider/service trust domains; no general application API exposes them. |
| `ID-FLOW-004` | Trusted Wi-Fi/Bluetooth selection portal | Requesting application | User-selected network/device result or narrow revocable handle | Only minimum necessary fields; no full scan list or persistent BSSID/MAC/nearby history by default. |
| `ID-FLOW-005` | Approved first-party system operation | Logical pairwise identity broker | Authenticated relying-party, approved purpose, minimum claims and consent | Broker uses distinct pairwise subject or per-RP keypair/certificate; never returns root device key/certificate or global ID to apps. |
| `ID-FLOW-006` | Trusted application/service access event | Protected local Privacy Dashboard | Local package/service reference, capability, outcome and timestamp | Local owner attribution only, bounded retention; no install ID or raw device/subscriber ID. |
| `ID-FLOW-007` | Services and platform components | Operational logs, metrics, traces and crash diagnostics | Stable event code, coarse result and short-lived boot/session/operation correlation | No stable device/subscriber/owner/app-install/package/publisher/certificate/pairwise identifiers by default. |
| `ID-FLOW-008` | SIM/eSIM lifecycle and hardware repair | Owner/device identity lifecycle authorities | SIM/eSIM profile change or trust-bearing board replacement event | SIM/eSIM changes preserve owner/device identity; trust-bearing board replacement creates a new device identity. |

This is the normative logical flow inventory. It intentionally shows no edge from raw hardware/subscriber identifiers to ordinary apps and no edge from a production device key/certificate to an installable app. The JSON registry is the machine-readable source of the same flows.

## 4. Identifiers forbidden in general app APIs

- IMEI or IMEISV
- IMSI
- ICCID
- EID
- MSISDN / phone number
- physical device serial
- SoC/TEE/SE/TPM serial
- device identity certificate subject or serial
- device identity key or certificate fingerprint
- hardware Wi-Fi/Bluetooth MAC address
- persistent BSSID history
- global advertising/device identifier
- owner profile ID or another app's installation identity

No general `GetDeviceId()` or equivalent API is provided. Hardware/subscriber identity may be read only by the authoritative platform/provider service for the specific operation that requires it; it is not an application identity API.

## 5. Per-install app identity

The package identity is the OS sandbox principal. Any per-install instance ID is generated from a cryptographically secure random source, has at least 128 bits of entropy and is visible only to the installed app's trusted process context. It remains stable across ordinary updates. It is not derived from owner ID, device identity, serial, radio identifiers or another app. Uninstall/reinstall creates a new identifier by default. A user-selected retention of app data for reinstall does not retain permissions or a remote identity credential.

Apps are not prevented from creating their own account identifiers, but TALKEN does not provide a global system identifier or help correlate one app with another. Apps remain responsible for transparent privacy behavior and owner-granted network access.

## 6. Pairwise remote identity

A first-party remote device relationship, where justified, is brokered. The relying party is authenticated; purpose and attributes are enumerated; required owner consent is obtained; and a separate pairwise credential or opaque subject is used for each relying-party scope. The production device certificate is not re-used across unrelated relying parties. The broker does not return the root device private key, certificate, certificate fingerprint or global ID to an app. A broker result is not a local data authorization token.

The exact protocol, pairwise derivation algorithm, certificate profile, key hierarchy and rotation interval are not selected until a concrete relying-party integration exists. Any app-facing use is not enabled by this ADR; only a trusted broker operation for an approved first-party system use is in scope. No silent analytics or advertising enrollment is permitted.

## 7. Attestation

Remote attestation is not a first-generation application capability. Apps cannot query TEE/SE attestation keys or obtain reusable attestation certificates. Any future feature requires a separate ADR covering verifier, nonce freshness, anti-replay, claims minimization, owner transparency, pairwise unlinkability, retention and revocation.

## 8. Radio and nearby-device metadata

Ordinary apps do not receive full raw Wi-Fi scan lists, persistent BSSID history, hardware MAC addresses, raw cellular cell IDs or unfiltered nearby-device observations by default.

A trusted system Wi-Fi or Bluetooth selection portal presents choices. The app receives only the selected network/device result or a narrow, revocable handle with the minimum fields required for its operation. Background/continuous scans require a separately named capability, specific purpose, owner authorization, bounded rate/duration and revocation semantics. Modem, SIM/eUICC, GNSS, Wi-Fi and Bluetooth providers retain their underlying identifiers; Location Service returns approved location results under location permission, not raw provider/subscriber identifiers.

## 9. SIM/eSIM and device lifecycle

SIM removal/replacement, eSIM profile changes and carrier changes do not change owner profile ID or production device identity. Mainboard/SoC trust-bearing assembly replacement creates a new production device identity under ADR-0034. Owner/factory reset revokes owner-scoped pairwise relationships, app grants and sessions without silently regenerating immutable device identity. App uninstall/reinstall generates a new per-install ID by default.

## 10. Exceptional release and audit

Every exceptional identifier release is evaluated by the owning service using the actual trusted caller principal, identifier class/fields, specific purpose/capability, owner consent or approved essential-system basis, scope/duration/rate/retention, and revocation state. D-Bus connectivity, package declaration, first-party status, or caller-supplied UID/PID/app ID/owner/session/authenticated Boolean is not authorization. Runtime D-Bus and SELinux enforcement belongs to #41.

The Privacy Dashboard may report requesting app/trusted service, purpose, identifier class and outcome where appropriate; it MUST NOT echo the raw identifier.

## 11. Logs and diagnostics

Default operational logs, metrics, traces, privacy events, crash summaries and diagnostic bundles exclude stable device, subscriber, owner, app-install, package/publisher and certificate identifiers. Use stable event codes and short-lived random boot/session/operation correlations only. Do not reuse correlation IDs across unrelated sessions/relying parties or put high-cardinality identities in aggregate metric labels. Source-side minimization is mandatory; downstream redaction is defense in depth.

## 12. Permissions and privacy dashboard

Exceptional identity release is purpose-, caller-, data- and retention-scoped. Owner reset revokes owner-scoped relationships and app grants without silently regenerating production device identity. No general hardware-identifier permission is introduced.



Exceptional identity release is purpose-, caller-, data- and retention-scoped. The Privacy Dashboard should identify the requesting first-party service/relying party, purpose, identifier class and retention where applicable. Owner reset revokes owner-scoped relationships and app grants without silently regenerating the production device identity.

Routine logs, traces, metrics and crash reports use event codes and short-lived random correlation IDs; they do not include stable device, subscriber, owner or certificate identifiers.

## 13. Runtime qualification

The canonical JSON lists the initial runtime cases. They are planned, not executed:

- `TC-ID-001`: application API inventory contains no general global device ID or hardware/subscriber identifier getter. (planned, not run)
- `TC-ID-002`: app sandbox can access only its own package identity and per-install ID. (planned, not run)
- `TC-ID-003`: two applications cannot read each other's identity/install data. (planned, not run)
- `TC-ID-004`: reinstall creates a new per-install identifier by default. (planned, not run)
- `TC-ID-005`: IMEI/IMSI/ICCID/EID/serial/MAC and device certificate are inaccessible to ordinary apps. (planned, not run)
- `TC-ID-006`: pairwise brokered credentials differ across relying parties and do not disclose a root device ID. (planned, not run)
- `TC-ID-007`: owner consent, scope, revocation and expiry are enforced for pairwise credentials. (planned, not run)
- `TC-ID-008`: routine logs/traces/crashes contain no stable identifier. (planned, not run)
- `TC-ID-009`: no app can query raw TEE/SE attestation keys in first generation. (planned, not run)

Runtime enforcement requires the selected package identity model, AppArmor/SELinux or equivalent sandbox, D-Bus policy and a real broker implementation. No application-facing global ID is authorized by this architecture.
