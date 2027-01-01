# ADR-0034 — Device Identity and Manufacturing Provisioning Lifecycle

- **Status:** ACCEPTED
- **Date:** 2027-01-01
- **Decision owners:** Repository owner through delegated architecture decision; this ADR does not appoint a Product Owner, Architecture Decision Authority or G0 gate approver.

## Context

TALKEN requires a unique device identity and a controlled production-provisioning process, while keeping device identity, boot/update trust, manufacturing credentials, owner-data keys and application/service identities separate. Device identity must survive ordinary owner reset without becoming a global application tracking identifier. Board replacement and device retirement require explicit trust lifecycle behavior.

The project has not selected a SoC, TEE, Secure Element, RPMB, HSM provider, factory partner or certificate authority. This ADR therefore selects the logical trust model and ceremony, not a vendor, cryptographic algorithm or physical key store.

## Constraints and standards basis

- ADR-0004 and ADR-0005 remain authoritative for production security and identity separation.
- ADR-0032 remains authoritative for DE/CE owner-data key release and fscrypt v2.
- NIST SP 800-57 Part 1 Rev. 5 provides the published key-management lifecycle baseline. NIST SP 800-57 Rev. 6 is tracked as an initial public draft only until a final revision is published.
- X.509 v3 certificate profiles and CRL handling follow RFC 5280. Key Usage and Extended Key Usage restrict certificate purpose.
- Firmware/root-of-trust protection, detection and authorized recovery follow the protection/detection/recovery model in NIST SP 800-193.
- No custom cryptography, fleet-wide private device secret, universal factory password or shared production debug credential is permitted.

## Options considered

### Option A — One product-wide private device key

Rejected. Compromise of one device or factory process could expose the whole fleet; it prevents meaningful per-device revocation and violates key separation.

### Option B — Per-device hardware-protected identity key with certificate issuance

Selected. A unique private key is generated or securely imported into the device's protected provider, a constrained certificate is issued by a separately controlled device-identity PKI, and the private key remains non-exportable during normal production operation.

### Option C — Per-device key stored in the normal-world filesystem

Permitted only as an explicitly labelled development/test fixture. It is not a production device-identity solution and MUST NOT be described as hardware-rooted or equivalent to a protected key provider.

## Decision

TALKEN adopts **Option B** for the production device-identity architecture.

### 1. Trust roles and key separation

The following key roles are distinct, even where the selected platform stores them in the same physical secure element or hardware provider:

| Role | Purpose | Location / restriction |
|---|---|---|
| Immutable boot root / platform trust anchor | Authenticate boot-critical firmware and verified-boot stages | Hardware/ROM trust boundary; public verification material may be on device |
| Boot/update/recovery signing keys | Sign firmware, production bundles and recovery artifacts | Private signing keys held outside devices in restricted HSM-backed signing services |
| Device-identity key pair | Authenticate one physical device to an explicitly authorized service | Unique per device; private key non-exportable in an approved hardware-protected provider |
| Device-identity issuing CA | Certify device public keys | Separate PKI from boot/update signing; CA private keys in HSM-controlled issuing infrastructure |
| Manufacturing-station credentials | Authenticate factory station and operator role | Unique per station/role, revocable and scoped to provisioning actions |
| Owner DE/CE keys | Protect owner/device data | Key Broker and ADR-0032; never reused as device identity credentials |
| Application/service keys | Application- or service-scoped operations | Separate per purpose/owner and revocable |
| Attestation key (optional) | Sign scoped platform-integrity evidence | Separate key and certificate; not enabled until an explicit use case and privacy policy are accepted |

No private boot, release-signing, recovery-signing or CA root key is installed on a production device. Device identity keys MUST NOT sign firmware, issue certificates, encrypt owner content or serve as general-purpose signing oracles. Owner reset MUST NOT rotate immutable boot trust or silently create a new device identity.

### 2. Device key generation and certificate profile

1. The preferred path is key-pair generation inside the candidate platform's approved non-exportable hardware key provider. The private key never enters ordinary Linux process memory, factory workstation storage, USB media, source control or build artifacts.
2. If a candidate cannot generate keys internally but supports authenticated, cryptographically wrapped import, a device-specific key MAY be generated inside the controlled HSM and imported directly as a wrapped object. The plaintext private key MUST remain within the approved cryptographic boundary; a factory workstation must never receive it.
3. If neither hardware generation nor secure wrapped import is supported, that platform does not qualify for the production hardware-protected device-identity claim. A software-generated identity may be used only in development/test builds with explicit lab trust and no production-equivalence claim. There is no silent production fallback.
4. The device proves possession of the private key during enrollment, preferably by signing a fresh, transaction-bound provisioning challenge/CSR. The provisioning authority binds the resulting public key to a unique opaque random device identifier and the authorized product/hardware record.
5. The first-generation certificate format is X.509 v3 under RFC 5280. The end-entity certificate is CA:FALSE, uses only the required Key Usage (digitalSignature) and a restricted Extended Key Usage for device client authentication. The certificate MUST NOT grant CA, code-signing or arbitrary server-authentication authority.
6. The subject/SAN and certificate metadata use an opaque, random device identity. They MUST NOT embed IMEI, IMSI, ICCID, EID, raw serial number, MAC/BSSID, owner identity or other radio/subscriber identifiers. The physical serial may remain in a separately protected manufacturing inventory where necessary; it is not the application-facing device identity.
7. The exact asymmetric algorithm, curve/key size, certificate validity period, SAN encoding, PKI policy OIDs and revocation freshness thresholds are deferred until candidate hardware, supplier support, relying-party requirements and the selected cryptographic policy are known. No custom algorithm or format is introduced.

### 3. Production trust hierarchy and factory authority

- A production root CA is offline or otherwise protected by an independently validated HSM and strict multi-person/role controls. It issues a dedicated device-identity intermediate CA certificate.
- Device-identity issuing keys are separate from code-signing, recovery-signing, manufacturing-station and service/debug credentials. Compromise of one role does not automatically confer another role.
- Release and recovery signing keys are held by controlled signing services/HSMs. Factory stations can request provisioning and certificate issuance but cannot export root, intermediate, release or recovery signing private keys.
- Each factory station and authorized operator has an individually attributable, revocable credential and least-privilege role. Shared factory passwords and fleet-wide provisioning secrets are forbidden.
- Production provisioning records include opaque device identity, hardware/board revision, station/operator identity, transaction result, certificate fingerprint/serial, trust-policy revision and software/firmware manifest identity. Records MUST NOT store private key bytes, credentials or secret values.
- Factory and RMA access is audited. Debug/test trust chains and certificates are separate from production and are absent from production artifacts.

### 4. Manufacturing provisioning state machine

Manufacturing provisioning is separate from human owner enrollment. The lifecycle states are:

`MANUFACTURING → PROVISIONING_PENDING → PROVISIONING_IN_PROGRESS → PROVISIONED_UNOWNED`

Any failed, partial, duplicated, inconsistent or unauthenticated provisioning attempt transitions to `QUARANTINED`. Only an explicitly authorized factory/RMA workflow may resume or rework a quarantined unit. A quarantined unit MUST NOT enter owner setup or be represented as production-ready.

The controlled ceremony is:

1. Authenticate the factory station and operator and verify the permitted provisioning role.
2. Validate product SKU, board revision, boot-integrity state, manufacturing record and transaction identity.
3. Generate or securely import the unique device identity key using the approved provider path.
4. Produce proof of possession and request a certificate from the device-identity issuer.
5. Install the certificate and public trust data; verify chain, Key Usage/EKU, device binding and successful challenge response.
6. Verify that the private key is non-exportable using the candidate provider's supported evidence/verification method.
7. Commit the provisioning record and mark the device PROVISIONED_UNOWNED only after all required steps succeed.

The workflow MUST be idempotent and transaction-bound. A lost reply or restarted factory station reconciles the authoritative provisioning transaction; it does not blindly generate a second identity or issue an unrelated duplicate certificate. Provisioning state, credentials and audit records are separate from the first owner's profile.

### 5. Rotation, revocation and compromise response

- Routine rotation follows an overlap procedure: enroll/verify a replacement key and certificate, update authorized relying parties, then retire the old credential. No device may lose its only usable identity before the replacement is verified.
- On device-key compromise, the issuer revokes the corresponding device certificate, relying parties reject it, and the device enters an authenticated re-provisioning/RMA path. Replacement of the device identity does not authorize access to old owner data.
- Certificate revocation uses the issuing PKI's authenticated CRL/status distribution. Online OCSP MAY be used where a relying party requires it. Relying parties MUST apply freshness policy and MUST NOT interpret stale revocation data as a fresh GOOD result.
- Offline local boot, local owner authentication and local recovery MUST NOT require contacting a cloud PKI/OCSP service. Offline mode MUST NOT claim that remote revocation status is current. Remote services that require device identity enforce certificate validity and revocation policy independently.
- Compromise of boot/update/recovery signing keys is a separate platform incident. It requires the relevant signing-chain revocation and authenticated trust-anchor/recovery update; revoking a device identity certificate is not a substitute.
- Key destruction and revocation status are separately recorded. Removing a certificate from a local file does not prove that a private key has been destroyed.

### 6. Repair, board replacement, ownership transfer and retirement

- Replacing the mainboard/SoC trust-bearing assembly creates a **new device identity** and requires a fresh hardware trust assessment and provisioning ceremony. The old identity certificate is revoked or retired; its private key is not copied to the replacement board.
- Replacing a non-trust-bearing module (for example display, camera or battery) does not by itself create a new device identity. The repair record updates the component inventory and qualification status.
- Owner reset/transfer invalidates owner DE/CE keys, application grants, paired-device trust and sessions according to ADR-0032 and SPEC/24. It preserves immutable production boot trust and device identity unless the transfer is part of a board replacement or identity compromise.
- RMA/debug access uses a purpose-limited, authenticated and time-bounded service credential. It MUST NOT expose a universal shell, raw owner keys or a general signing oracle. Production debug remains locked except for an explicitly authorized, auditable repair procedure.
- Retirement revokes the device identity credential, invalidates service credentials and performs owner-data/key disposition under SPEC/24 and ADR-0032. Physical flash sanitization or hardware zeroization claims require exact provider/media evidence; certificate revocation alone is not data erasure.

### 7. Privacy and application disclosure

- The opaque device identity and certificate are available only to explicitly authorized system services and remote relying parties for a documented purpose.
- Ordinary applications MUST NOT read the device private key, certificate, certificate serial, opaque device identity, IMEI, IMSI, ICCID, EID, physical serial or raw radio identifiers.
- Application identity is a separate, installation-scoped identifier. Cross-app correlation through a stable global device identifier is prohibited by default.
- Logs, metrics, traces and crash records use minimized event codes, not stable device/certificate identifiers. Exceptional diagnostic access requires a specific authorized workflow and retention limit.

This decision does not mandate a particular TEE, SE, eSE, RPMB, HSM vendor, PKCS#11 implementation, root-CA product, station architecture, cryptographic curve or certificate lifetime. Those remain candidate-platform and manufacturing-partner qualification inputs. Device identity is not a mandatory cloud account and does not authorize remote control of the device.

## Consequences

### Positive
- No single fleet-wide private key or shared factory password can identify every TALKEN device.
- Device identity, firmware-signing, owner-data and station credentials have separate compromise boundaries.
- Board replacement and owner transfer have different, explicit identity consequences.
- X.509 certificate purpose is constrained through Key Usage and Extended Key Usage.
- Device provisioning is transaction-safe and failed units are visibly quarantined.

### Negative and residual risks
- Secure generation/import, boot attestation and non-exportability depend on candidate silicon and provider APIs.
- A secure factory PKI, HSM operations and auditable station credentials add manufacturing cost and operational complexity.
- Offline devices cannot learn current revocation status until they receive authenticated status updates; remote relying parties must enforce their own revocation policy.
- Replacing a trust-bearing board creates a new device identity and may make old owner data unrecoverable unless a separately authorized data migration/recovery path exists.

## Validation and evidence boundary

- Static review verifies trust-role separation, certificate profile constraints and lifecycle semantics.
- Candidate-board work under #115 and #117 proves hardware root-of-trust, protected key generation/import, debug lock, key storage and secure rollback.
- Key Broker API and operation authorization remain under #116.
- Secure Element/eSE selection remains under #119.
- Platform-specific provisioning, reset, key-extraction and revocation tests remain under #120 and #157.
- Privacy and application-facing identifier controls remain under #40 and its related radio/SIM issues.
- No factory station, CA, HSM, hardware key provider, certificate issuance flow or revocation service is implemented or qualified by this ADR.

## References

- [SPEC/19 — Trusted Hardware and Key Management](../19-trusted-hardware-and-key-management-architecture.md)
- [SPEC/24 — Device Setup, Provisioning and Lifecycle](../24-device-setup-provisioning-and-lifecycle.md)
- [SPEC/07 — Security Architecture](../07-security-architecture.md)
- [ADR-0004 — Security Baseline](ADR-0004-security-baseline.md)
- [ADR-0005 — Local-First Owner Identity](ADR-0005-data-identity.md)
- [ADR-0032 — Owner-Data Encryption and Key Release](ADR-0032-owner-data-encryption-and-key-release.md)
- [NIST SP 800-57 Part 1 Rev. 5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final)
- [NIST SP 800-57 Part 1 Rev. 6 — Initial Public Draft](https://csrc.nist.gov/pubs/sp/800/57/pt1/r6/ipd)
- [RFC 5280 — Internet X.509 PKI Certificate and CRL Profile](https://datatracker.ietf.org/doc/html/rfc5280)
- [NIST SP 800-193 — Platform Firmware Resiliency Guidelines](https://csrc.nist.gov/pubs/sp/800/193/final)
