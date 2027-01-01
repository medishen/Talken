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

## 3. Identifiers forbidden in general app APIs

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

## 4. Per-install app identity

The package identity is the OS sandbox principal. Any per-install instance ID is random, has at least 128 bits of entropy and is visible only to the installed app itself. It is not derived from owner ID, device identity, serial, radio identifiers or another app. Uninstall/reinstall creates a new identifier by default. A user-selected retention of app data for reinstall does not retain permissions or a remote identity credential.

Apps are not prevented from creating their own account identifiers, but TALKEN does not provide a global system identifier or help correlate one app with another. Apps remain responsible for transparent privacy behavior and owner-granted network access.

## 5. Pairwise remote identity

A first-party remote device relationship, where justified, is brokered. The relying party is authenticated; purpose and attributes are enumerated; required owner consent is obtained; and a separate pairwise credential or opaque subject is used for each relying-party scope. The production device certificate is not re-used across unrelated relying parties. The broker does not return the root device private key, certificate, certificate fingerprint or global ID to an app. A broker result is not a local data authorization token.

The exact protocol, pairwise derivation algorithm, certificate profile, key hierarchy and rotation interval are not selected until a concrete relying-party integration exists. Any app-facing use is not enabled by this ADR; only a trusted broker operation for an approved first-party system use is in scope. No silent analytics or advertising enrollment is permitted.

## 6. Attestation

Remote attestation is not a first-generation application capability. Apps cannot query TEE/SE attestation keys or obtain reusable attestation certificates. Any future feature requires a separate ADR covering verifier, nonce freshness, anti-replay, claims minimization, owner transparency, pairwise unlinkability, retention and revocation.

## 7. Permissions, privacy dashboard and logs

Exceptional identity release is purpose-, caller-, data- and retention-scoped. The Privacy Dashboard should identify the requesting first-party service/relying party, purpose, identifier class and retention where applicable. Owner reset revokes owner-scoped relationships and app grants without silently regenerating the production device identity.

Routine logs, traces, metrics and crash reports use event codes and short-lived random correlation IDs; they do not include stable device, subscriber, owner or certificate identifiers.

## 8. Runtime qualification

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
