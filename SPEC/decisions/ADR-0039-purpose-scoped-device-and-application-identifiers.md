# ADR-0039 — Purpose-Scoped Device and Application Identifiers

- **Status:** ACCEPTED
- **Date:** 2027-01-01
- **Decision owners:** Repository owner through delegated architecture decision; this ADR does not appoint a Product Owner, Architecture Decision Authority or G0 gate approver.

## Context

TALKEN has several identifier domains that can be correlated if a universal identifier is exposed across applications or network services: production device identity, manufacturing inventory, modem/subscriber identity, application package identity, per-install application identity, owner profile identity and short-lived session/operation identifiers. The project needs a clear service-owned access model, particularly for radio scans, network metadata, logs and remote service relationships.

ADR-0034 already defines a unique hardware-protected device identity and a separate device-identity PKI. ADR-0036 defines a random, internal owner profile ID. Those identities must not become application tracking identifiers. #38/#39 have also established that SIM/eSIM data, DE/CE state and exported owner content have separate lifecycle boundaries.

## Standards and design basis

- **RFC 6973 — Privacy Considerations for Internet Protocols:** data minimization, identifiability, pseudonymity and limiting the reuse of identifiers across contexts. It is an Informational RFC, used as design guidance rather than a product compliance certification.
- **NIST SP 800-122 — Guide to Protecting the Confidentiality of PII:** minimum-necessary use, collection, disclosure and retention of PII.
- **OpenID Connect Core 1.0 §8.1 — Pairwise Identifier Algorithm:** a comparative pattern in which different relying parties receive different non-reversible subject identifiers. TALKEN does not adopt OIDC as its remote-device protocol.
- **RFC 5280 — X.509 PKI Certificate and CRL Profile:** device certificates remain constrained to their declared cryptographic purpose under ADR-0034; they are not general application identifiers.

## Constraints

- Preserve ADR-0034's unique production device identity and separation from boot/update/recovery signing, manufacturing credentials, owner keys and app/service keys.
- Preserve ADR-0036's random internal owner profile ID and single-writer profile ownership.
- Preserve SIM/eSIM and subscriber identity inside the modem/eUICC/Telephony trust domain.
- Preserve package/publisher trust and the Flatpak/SELinux sandbox model.
- Preserve least-privilege portal/D-Bus policy. An application declaring a capability or connecting to a bus does not gain authorization.
- No general analytics/ad identifier or mandatory cloud identity is introduced.
- Exact radio hardware, modem, eUICC and remote relying-party protocol remain open until selected and qualified.

## Options considered

### Option A — One stable device ID shared with all applications and remote services

Rejected. A stable universal identifier creates cross-app and cross-service correlation, expands the impact of data disclosure and conflicts with the separation of device, owner, subscriber and app identity.

### Option B — Per-install local identity plus purpose-scoped brokered remote identity

Selected. Apps use their local package principal and a random per-install identifier. When a narrowly approved first-party remote function needs device authentication, a trusted broker issues/uses a pairwise relying-party-scoped credential without releasing the root device identity.

### Option C — Let each application read hardware IDs and perform its own pseudonymization

Rejected. Ordinary apps should not receive IMEI/serial/MAC/device certificates or subscriber identifiers at all. Application-side promises are not an access-control boundary and cannot prevent other app code or third-party SDKs from correlating them.

## Decision

### 1. Identity domains and ownership

| Domain | Authority | Scope and rule |
|---|---|---|
| Production device identity | Approved platform key provider and dedicated device-identity PKI | One per physical device; private key is non-exportable in production. Internal to trusted platform services and approved broker workflows. |
| Manufacturing/repair inventory | Authenticated factory/RMA inventory | Physical serial, board revision and custody data stay in the factory/repair domain. They are not app-facing identifiers. |
| Radio/subscriber identity | Modem, UICC/eUICC and Telephony Service | IMEI/IMEISV, IMSI, ICCID, EID, MSISDN, temporary network identifiers and carrier credentials remain in the provider/service domain. |
| Local package identity | Package Manager / Application Identity authority | Stable reverse-DNS package ID bound to signing/publisher identity; local sandbox principal only, not a remote or device identity. |
| App install instance | Package Manager / Application Identity authority | Random at least 128-bit identifier for one installation, visible only to that app's trusted local process context. |
| Pairwise relying-party identity | Device Identity Broker and approved protected key provider | Separate credential/opaque subject per relying party and purpose; never returns root device identity, private key or raw production certificate to an app. |
| Session/operation correlation | Session Manager or owning service | Random, short-lived, session- or operation-scoped; not a reusable identity or authorization token. |

### 2. Application-facing identifier policy

- There is no general `GetDeviceId()`, `GetHardwareId()`, `GetSubscriberId()` or equivalent global-identifier API for ordinary applications.
- Ordinary applications MUST NOT read IMEI/IMEISV, IMSI, ICCID, EID, MSISDN/phone number, physical or SoC/TEE/SE serial, hardware MAC/BSSID, cell identifiers, device certificate subject/serial/fingerprint, device private key, owner profile ID or another app's installation ID.
- An application may know its own stable package ID and verified publisher/signing identity for local attribution. These values are not secret, but must not be represented as an anonymous or unlinkable network identity.
- The app install identifier is generated from a cryptographically secure random source with at least 128 bits of entropy. It is stable across ordinary updates, but changes on uninstall/reinstall by default. Retaining app data for reinstall under #39 does not retain active grants or silently restore a prior install ID.
- The install ID is not derived from owner ID, device identity, radio/subscriber identity, serial, MAC/BSSID or another app. The package manager MUST NOT offer an app-enumeration endpoint exposing other apps' package/install identities.
- Apps may choose to identify their own users to their own servers, subject to app privacy and network permission. TALKEN does not provide a universal system device ID or promise to prevent an app from correlating data that the app itself legitimately collects.

### 3. Remote device authentication and pairwise credentials

A first-generation installable application has **no direct access** to the production device identity key, X.509 device certificate, certificate serial/fingerprint, TEE/SE attestation key or general signing oracle.

Where a concrete, approved first-party remote service genuinely requires device authentication:
1. A trusted broker function validates the relying-party service identity and its approved integration/purpose. This is a logical responsibility hosted by an existing trusted platform service; it does not mandate a new daemon or standalone service. The exact hosting component remains OPEN until an approved integration exists.
2. The operation is limited to the minimum required claims and attributes. Owner consent is required unless a specific essential system function has a separately approved policy basis.
3. The broker uses a distinct pairwise credential or opaque subject for each relying-party scope. The identifier must not be reversible by the relying party or another unrelated relying party, and the broker must not send the raw root device certificate/key or a stable cross-service identifier. The same production device certificate MUST NOT be reused across unrelated relying parties. If cryptographic client authentication is required, the protected provider uses a separate per-relying-party keypair/certificate; the production device identity key MUST NOT become an arbitrary signing oracle.
4. The credential has explicit expiry, revocation, renewal, audit and owner-transparency rules. A credential or handle is not an authorization grant for local owner data.
5. The app receives, at most, a short-lived, operation-scoped result or opaque handle that cannot be exported or replayed outside its authorized caller/session/purpose.

This ADR selects the privacy boundary, not the remote protocol, pairwise derivation algorithm, token format, certificate profile, relying-party registration model or rotation interval. Those remain OPEN until an actual first-party relying-party integration is approved. No pairwise issuer/broker implementation is claimed.

### 4. Radio and nearby-device metadata

- The modem, SIM/eUICC, Wi-Fi, Bluetooth, NFC and GNSS providers retain their authoritative low-level identifiers and scan data. Connectivity, Telephony, Location and the relevant radio service expose only their documented service-level output.
- Ordinary apps do not receive full raw Wi-Fi scan lists, persistent BSSID history, hardware MAC addresses, raw cell IDs, IMSI/ICCID/EID or unfiltered nearby-device observations by default.
- A user-initiated Wi-Fi or Bluetooth selection flow is presented by a trusted system portal. The app receives only the selected network/device result or a narrow, revocable handle and only the fields necessary for the declared operation. It does not receive an unrestricted background scan capability merely because it asked to connect.
- Continuous/background scans or access to a broader list require a separately named capability, explicit purpose, owner authorization, duration/foreground limits and revocation semantics. Exact scan precision and result fields remain conditional on the selected radio stack and regulatory/product requirements.
- Location Service remains the authority for location outputs. Apps request an approved location capability with documented precision, age, duration and background policy; they do not receive raw GNSS/provider or cellular identifiers as a side channel.

### 5. SIM/eSIM, reset and hardware lifecycle

- SIM removal, SIM replacement, eSIM profile download/enable/disable/delete or carrier change MUST NOT change the owner profile ID or production device identity.
- Ordinary owner reset/factory reset revokes owner-scoped pairwise relationships, app grants, sessions and owner data according to ADR-0036/ADR-0038. It does not silently regenerate the immutable production device identity.
- Mainboard/SoC trust-bearing assembly replacement creates a new production device identity under ADR-0034. A remote relying-party pairing must be re-established under its own authorization/consent policy.
- App uninstall removes the app install identity. Reinstall creates a new random install ID by default even when owner data retention was explicitly selected.
- Device retirement revokes/retire production identity and service credentials through their authoritative authorities; it remains separate from owner-data cryptographic erasure and physical media sanitization.

### 6. Authorization and exceptional disclosure

Every exceptional identifier release is evaluated by the authoritative service using:
- actual caller identity derived from the trusted platform/sandbox principal, not a caller-supplied app ID;
- the specific identifier class and requested fields;
- the operation purpose and capability;
- owner consent or a separately approved essential-system basis;
- scope, duration, rate and retention;
- revocation state and attributable audit result.

D-Bus connectivity, package declaration, first-party status or a caller-provided identifier/Boolean does not authorize disclosure. Runtime authorization must be enforced through D-Bus routing policy, Unix peer credentials, SELinux and receiver-side method checks under #41. The privacy dashboard may report the requesting app/trusted service, identifier class, purpose and result where appropriate; it MUST NOT echo the raw identifier merely to explain the event.

### 7. Logs, telemetry and crash diagnostics

Default operational logs, metrics, traces, crash summaries and diagnostic bundles MUST NOT contain:
- IMEI/IMEISV, IMSI, ICCID, EID, MSISDN, phone number, physical serial, device certificate serial/fingerprint or hardware MAC/BSSID;
- raw cell/network scan identifiers or persistent nearby-device observations;
- owner profile ID, app install ID, stable package/publisher identifiers or pairwise remote subject;
- raw device key handles, credentials, access tokens or provider secrets.

The protected local Privacy Dashboard is a separate data class. It MAY retain a local package reference when necessary to tell the owner which app requested a capability, subject to bounded retention and owner deletion policy. This local attribution reference MUST NOT be copied into default operational logs, aggregate metrics, traces, crash records, diagnostic bundles or remote telemetry. The app install ID is never needed for this attribution.

Use stable event codes, coarse state/result classes and short-lived random correlation IDs scoped to a boot/session/operation. Do not reuse correlation IDs across unrelated sessions/relying parties or place high-cardinality identifiers in aggregate metric dimensions. Any narrowly approved diagnostic exception requires a separate purpose, authorized workflow, minimization, owner visibility where appropriate, access control and retention limit. Redaction after collection is defense in depth; source-side minimization is mandatory.

### 8. Attestation

Remote attestation is **not a first-generation application capability**. Apps cannot query raw TEE/SE attestation keys or receive reusable attestation certificates. Any later attestation feature requires a separate ADR with identified verifier/purpose, fresh nonce and anti-replay binding, minimal claims, owner transparency, pairwise unlinkability, retention and revocation.

## Consequences

### Positive
- A single hardware identity cannot become a universal identifier across apps or unrelated remote services.
- App local identity remains compatible with sandbox/package ownership without becoming a system tracking identifier.
- Wi-Fi/Bluetooth/cellular discovery can be mediated without handing raw hardware/network identifiers to apps.
- SIM/eSIM changes cannot accidentally change owner identity.
- Logs and telemetry are less useful for cross-session and cross-service correlation.

### Negative and residual risks
- Some app use cases may need new portal capabilities and user flows instead of raw scan data.
- A pairwise Device Identity Broker and relying-party credential lifecycle add complexity and are not implemented.
- MAC randomization, modem temporary identifiers and radio behavior depend on selected hardware/firmware and need target testing.
- An app can still correlate information it independently collects or receives through its own remote account; this ADR limits identifiers supplied by TALKEN rather than promising complete anonymity.

## Validation and evidence boundary

- Static review checks the identifier inventory, authority owner, allowed app-visible fields and lifecycle transitions.
- Runtime tests prove apps cannot read hardware/subscriber identifiers, enumerate other app identities, forge their app ID or access raw scan metadata.
- Reinstall tests prove per-install ID rotation while normal updates preserve the ID.
- SIM/eSIM removal/change tests prove owner ID and production device identity remain unchanged.
- Mainboard replacement tests prove new device identity provisioning under ADR-0034.
- Pairwise RP tests verify different relying-party identifiers, no root identity disclosure, expiry/revocation and owner consent.
- Log/trace/crash inspection proves default outputs contain no stable device/subscriber/owner/app-install/certificate identifiers.
- Runtime SELinux, portal, package-manager, modem/radio and pairwise broker enforcement is not implemented or qualified by this ADR. TC-ID-001..009 remain planned.

## References

- [SPEC/08 — Data and Identity Architecture](../08-data-and-identity-architecture.md)
- [SPEC/09 — Application Architecture](../09-application-architecture.md)
- [SPEC/15 — Connectivity, Radio and RF Architecture](../15-connectivity-radio-and-rf-architecture.md)
- [SPEC/20 — Connectivity and Network Security](../20-connectivity-and-network-security-architecture.md)
- [SPEC/21 — Privacy Controls and Permissions](../21-privacy-controls-permissions-and-security-transparency.md)
- [SPEC/27 — Observability, Diagnostics and Crash Reporting](../27-observability-diagnostics-logging-and-crash-reporting.md)
- [ADR-0034 — Device Identity and Manufacturing Provisioning Lifecycle](ADR-0034-device-identity-and-manufacturing-provisioning.md)
- [ADR-0036 — Owner Profile Lifecycle and Identity Service Contract](ADR-0036-owner-profile-lifecycle-and-identity-service-contract.md)
- [RFC 6973 — Privacy Considerations for Internet Protocols](https://www.rfc-editor.org/rfc/rfc6973)
- [NIST SP 800-122 — Guide to Protecting the Confidentiality of PII](https://csrc.nist.gov/pubs/sp/800/122/final)
- [OpenID Connect Core 1.0 §8.1 — Pairwise Identifier Algorithm](https://openid.net/specs/openid-connect-core-1_0.html#PairwiseAlg)
- [RFC 5280 — Internet X.509 PKI Certificate and CRL Profile](https://datatracker.ietf.org/doc/html/rfc5280)
