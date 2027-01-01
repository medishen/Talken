# 19 — Trusted Hardware and Key Management Architecture

> Status: Draft  
> Direction: Hardware-rooted trust where supported; brokered key operations; TEE and Secure Element remain conditional  
> Maturity: Trust boundaries and requirements defined; hardware and provider selections OPEN

## 1. Purpose

This document defines TALKEN's hardware trust boundaries, key hierarchy, protected key operations, trusted execution options, device provisioning, attestation constraints, optional biometric integration, and validation requirements. It complements ADR-0004 and ADR-0005. It does not select a SoC, TEE, Secure Element, TPM-like device, biometric sensor, or cryptographic algorithm suite.

This is an architecture baseline, not evidence that a selected platform provides these capabilities or that TALKEN has passed security validation.

## 2. Principles

1. Production trust begins from a hardware-protected root where the selected platform supports a verifiable implementation.
2. Long-lived private keys and root secrets MUST NOT be embedded in Linux images, source repositories, ordinary build artifacts, or application packages.
3. Clients request narrowly authorized cryptographic operations; they do not receive raw key material by default.
4. Trusted computing base (secure-world code, firmware and trusted applications) MUST remain small and reviewable.
5. A TEE, Secure Element, biometric sensor or attestation feature is not automatically a security improvement. Isolation, lifecycle, threat coverage and maintenance must be demonstrated.
6. Core local operation MUST NOT depend on cloud attestation or a vendor account.
7. No custom cryptography. Use maintained implementations and standardized protocols.
8. Hardware-backed and software-only protection levels MUST be distinguishable; no silent downgrade.

## 3. Threat model and trust boundaries

TALKEN MUST distinguish: immutable SoC ROM/hardware root; boot firmware and bootloader; secure world/TEE; discrete or integrated Secure Element; Linux kernel and normal world; privileged TALKEN services; ordinary applications; modem/baseband; factory/service tooling; and user input/display paths.

A TEE can protect selected secrets from a compromised normal-world OS only to the extent guaranteed by its hardware isolation and implementation. It does not protect plaintext after it is returned to a compromised normal-world process, nor does it eliminate side-channel, fault-injection, silicon or supply-chain risks.

TALKEN MUST NOT claim trusted PIN entry, trusted display, secure biometric capture or trusted confirmation unless the complete relevant hardware and software path is protected and tested.

## 4. Root of trust and boot chain

ADR-0004 remains authoritative. Production boot MUST authenticate each boot-critical stage. Trust anchors MUST use the selected SoC's supported immutable or hardware-protected mechanism. Development and production trust hierarchies MUST be separate. Enrollment, revocation, rotation, recovery and emergency response MUST be documented before production. Anti-rollback state MUST resist replay or modification through ordinary writable storage. Recovery firmware and the artifacts it installs MUST be authenticated.

A platform without a credible hardware-rooted boot path requires a documented exception and explicit risk acceptance; it MUST NOT be described as hardware-rooted.

The platform/boot trust hierarchy and the per-device identity PKI are separate trust systems. A device identity certificate authenticates one device to an authorized relying party; it does not authenticate firmware, authorize a boot stage, sign updates, or replace secure boot/anti-rollback. The device-identity issuing CA is not a firmware-release signing authority.

## 5. Key hierarchy and ownership

TALKEN MUST maintain an inventory of logical key classes, owners, purposes, protection levels and lifecycle states.

| Key class | Purpose | Required protection |
|---|---|---|
| Platform/boot trust | Authenticate boot firmware and artifacts | Hardware-protected trust anchor; private signing keys offline or HSM-backed |
| Device identity | Unique device authentication | Per-device; non-exportable where supported |
| Device state/storage | Protect sensitive device-private state | Hardware-backed wrapping or strongest demonstrated protection |
| Owner data | Protect credential-encrypted owner data | Credential-gated; distinct from device identity and app keys |
| Application/service | App- or service-specific credentials | Identity- and purpose-bound, revocable |
| Update signing | Authenticate production bundles | Offline/HSM-backed; never installed on devices |
| Attestation (optional) | Sign scoped integrity evidence | Hardware-protected, privacy-scoped and revocable |

These are logical classes, not a mandated physical key count or derivation tree. Implementation MUST document relationships, derivation context, allowed operations, exportability, rotation, recovery and destruction.

The production identity model in [ADR-0034](decisions/ADR-0034-device-identity-and-manufacturing-provisioning.md) adds separate trust roles for the device-identity issuing CA and authenticated manufacturing-station credentials. The identity issuing CA MUST be separate from boot/update/recovery signing authorities. Its public certificate chain is not a private key and does not itself authorize access to device data.

Keys MUST be separated by purpose, owner and security domain. A key MUST NOT be reused across unrelated protocols. Derived keys MUST use reviewed standard KDFs with domain separation and explicit context. Device identity keys MUST NOT directly encrypt owner content. Update-signing private keys MUST never be provisioned to devices. Key metadata and authorization policy MUST be protected. Secrets MUST NOT appear in logs, crash dumps, telemetry or ordinary IPC payloads.

Owner-data key release MUST preserve ADR-0005 BFU/AFU semantics: after reboot, CE data remains unavailable until successful local owner authentication; authentication authorizes only the necessary key hierarchy and operations; credential reset without proof of access MUST NOT silently decrypt old data; reset/transfer invalidates owner-specific keys and grants but does not regenerate immutable platform trust anchors.

## 6. Key Broker

A logical Key Broker is the policy boundary for key lifecycle and cryptographic operations. It may use hardware-backed providers, a TEE, Secure Element or kernel facility. Any software-only fallback is explicitly confined to development/test or non-production operations; it cannot support the production owner-credential throttling or hardware-protected key-release claim.

The Key Broker MUST authenticate caller identity and authorize each operation; enforce key purpose, owner, lifecycle, lock state and rate limits; prefer non-exportable keys and operation-based APIs; expose protection-level metadata; support appropriate create/use/rotate/revoke/destroy/status operations; return bounded typed errors; audit lifecycle events without secrets; and prevent ordinary apps from accessing raw TEE, SE, RPMB or vendor key interfaces.

It MUST NOT become a generic remote signing oracle. Each API needs a narrow purpose, caller authorization and input constraints. Provider failure MUST be explicit.

Owner credential verification and retry enforcement are a distinct Key Broker/Authentication provider operation under [ADR-0035](decisions/ADR-0035-local-owner-credential-and-authentication-throttling.md). The protected provider MUST hold the device-bound `K_AUTH` secret and protected verifier/unwrap authority, enforce the monotonic failed-attempt counter, and expose only a purpose-bound verify/unwrap operation. It MUST NOT expose the verifier, `K_AUTH`, a generic MAC oracle or a raw credential-derived key to normal-world clients. `K_AUTH` is distinct from `K_DE`, `K_CE`, device identity, boot/update and application keys. A provider without rollback-resistant attempt storage cannot support the production credential-security claim.

## 7. TEE and trusted execution

A TEE MAY be selected only if the candidate SoC offers maintained hardware isolation, secure-boot integration, secure storage, rollback controls, documented update support and sustainable maintenance.

OP-TEE MAY be evaluated on suitable Arm TrustZone platforms; it is not selected by this document. Evaluation MUST cover the exact BSP, Linux TEE interface, secure boot, trusted-storage backend, RPMB availability and provisioning, TA signing/update/rollback, memory isolation, failure recovery and maintenance.

If adopted, Trusted Applications MUST be few, small, purpose-limited and reviewed. Normal-world inputs MUST be treated as untrusted. Secure storage MUST be assessed for confidentiality, integrity, atomicity, device binding and rollback resistance. A filesystem-backed encrypted store alone MUST NOT be assumed rollback-proof. TEE failure behavior MUST be explicit.

## 8. Secure Element and discrete hardware

An eSE, discrete Secure Element or other security chip remains OPEN. It requires a concrete product/security use case (for example eSIM/eUICC, payment/credential, NFC or isolated-key requirements) that cannot adequately be met by selected SoC facilities.

Compare SoC key storage/TEE, integrated SE and discrete SE for threat coverage, certification, interfaces, provisioning, applet lifecycle, update authority, supply chain, power, board area, cost, repairability, Linux integration and support lifetime. No discrete SE, TPM or security chip is mandated here.

## 9. Biometrics and trusted interaction

Biometrics are NOT required for first generation, consistent with ADR-0005. They MAY be considered as convenience authentication only. PIN/passphrase remains the primary local credential and recovery baseline.

If proposed, biometric templates and raw samples MUST remain inaccessible to ordinary apps and cloud services by default. Matching SHOULD occur in a hardware-isolated component where a maintained and verifiable path exists. Enrollment, removal, fallback, retry/lockout, spoof/liveness claims and sensor failure MUST be defined. A match authorizes a narrow authentication/key-release action; it MUST NOT export owner encryption keys. No fingerprint, face, iris, voice or other modality is selected.

## 10. Attestation and privacy

Attestation MAY be evaluated for a concrete integrity use case. It is not required for local phone operation. Any design MUST define measured components, freshness, verifier authorization, evidence format, revocation, replay resistance, privacy/consent and retention. It MUST NOT become a persistent cross-service tracking identifier or claim that valid boot measurements prove runtime software is uncompromised.

## 11. Manufacturing and lifecycle

The accepted manufacturing identity and provisioning architecture is [ADR-0034 — Device Identity and Manufacturing Provisioning Lifecycle](decisions/ADR-0034-device-identity-and-manufacturing-provisioning.md). Its requirements are normative for the first-generation production trust model.

### 11.1 Trust-role separation

- Platform/boot trust anchors authenticate boot-critical firmware. Firmware/release/recovery signing private keys remain outside the device in independently controlled signing infrastructure.
- Device identity uses a unique per-device asymmetric key pair and an X.509 v3 certificate issued by a dedicated device-identity CA. The CA is separate from firmware/release-signing authority.
- Manufacturing stations and operators use unique, revocable station/role credentials. A station credential authorizes only the permitted provisioning operations; it does not confer CA-root or firmware-signing authority.
- Owner DE/CE keys, device identity keys, app/service keys, modem/SIM credentials and update-signing keys MUST remain purpose-separated.
- Fleet-wide private device keys, shared factory passwords and universal service credentials are prohibited.

### 11.2 Device identity key and certificate

The preferred production path generates the device private key inside the candidate platform's approved non-exportable hardware key provider. A secure wrapped import MAY be used only if the selected provider and import protocol keep the plaintext private key inside an approved cryptographic boundary. A factory workstation, normal-world service or build artifact MUST NOT receive private key bytes.

If a candidate platform has neither protected key generation nor an approved wrapped-import path, that platform cannot receive a production hardware-protected device-identity claim. A software-only key may exist in isolated development/test fixtures only and MUST NOT silently become the production fallback.

The device proves possession of the private key during certificate enrollment, using a fresh, transaction-bound provisioning challenge/CSR. The resulting X.509 v3 end-entity certificate is CA:FALSE and uses Key Usage digitalSignature plus a restricted device-client-authentication EKU. It MUST NOT authorize CA issuance, code signing, firmware signing or general server authentication. Exact algorithms, key sizes, validity period, SAN encoding, policy OIDs and revocation freshness limits remain tied to the selected hardware, cryptographic policy and relying-party requirements; no custom certificate or cryptographic format is introduced.

The certificate subject/SAN identifies the device with a random opaque identifier. It MUST NOT embed IMEI, IMSI, ICCID, EID, phone number, owner identity, stable MAC/BSSID or a raw physical serial. The manufacturing inventory may retain a separately protected serial-to-device mapping where necessary; that does not make the serial an application API.

### 11.3 Provisioning state and ceremony

The production provisioning state machine is:

`MANUFACTURING → PROVISIONING_PENDING → PROVISIONING_IN_PROGRESS → PROVISIONED_UNOWNED`

Any failed, partial, duplicate, inconsistent or unauthenticated provisioning attempt MUST transition to `QUARANTINED`. A quarantined device cannot enter owner setup or be described as production-ready. Only an authenticated factory/RMA workflow may inspect, resume or rework it.

The controlled ceremony MUST:
1. Authenticate the station and operator and validate their role and authorization scope.
2. Verify product SKU, board revision, boot-integrity state, manufacturing record and unique transaction identity.
3. Generate or securely import the per-device identity key using the approved provider.
4. Produce proof of possession and request certificate issuance from the dedicated device-identity CA.
5. Install the public certificate/chain and validate issuer, constraints, Key Usage/EKU, device binding and a fresh challenge response.
6. Verify provider-reported key non-exportability/protection level using the available platform evidence; a software fallback does not satisfy this step.
7. Commit the provisioning record and move to PROVISIONED_UNOWNED only after all required checks succeed.

The operation MUST be idempotent and transaction-bound. If the factory client, station or device restarts after a lost response, it MUST query the authoritative provisioning transaction and reconcile; it MUST NOT blindly create a second device identity or issue duplicate credentials. Audit records contain identity reference, certificate fingerprint/serial, station/operator, board/firmware revision, policy revision and result, but never private key bytes or secret values.

### 11.4 Rotation, revocation and compromise

Routine device-key rotation uses an overlap procedure: the new key/certificate is enrolled and verified, relying parties are updated, and only then is the old credential retired. A device MUST NOT destroy its only usable identity credential before the replacement is valid.

On compromise, the device certificate is revoked at the issuing PKI and affected relying parties reject it. The device enters a controlled re-provisioning or RMA path; revoking device identity does not implicitly decrypt, erase or transfer owner data. Firmware/root-of-trust compromise is a separate incident governed by the boot/update trust hierarchy.

Certificate revocation uses authenticated CRL/status distribution; OCSP MAY be used by online relying parties where a concrete requirement justifies it. Offline local boot, owner authentication and local recovery MUST NOT depend on online PKI availability. An offline device MUST NOT claim that remote revocation status is current. Relying parties that require fresh revocation state may deny connection until status is refreshed.

### 11.5 Repair, board replacement and retirement

A replacement mainboard/SoC containing the trust-bearing hardware constitutes a new device identity. The old identity is retired/revoked; the old private key is not copied to the replacement board. Existing owner data migration, if supported, is a separate, owner-authorized data operation and cannot assume the old DE/CE keys remain usable.

Replacing a non-trust-bearing module does not by itself issue a new device identity. The repair inventory records the changed component and requalification requirements. Service/RMA access is authenticated, role-limited, auditable and time-bounded where technically possible; service mode alone MUST NOT expose owner data or raw keys.

Retirement invalidates the device identity credential, service credentials and owner-data access through their authoritative owners. Cryptographic erasure and physical sanitization remain separate claims requiring exact provider/storage evidence. Certificate revocation alone is not data erasure.

Owner reset MUST NOT erase immutable production boot trust anchors or enroll an untrusted boot authority.

## 12. Failure and downgrade

For every protected operation, define behavior when hardware key storage, TEE, SE, entropy source, secure clock/counter, factory station, certificate issuer or provider interface is unavailable or reports an integrity error. A provider failure MUST NOT silently downgrade a security-sensitive operation to software-only protection. Any allowed fallback must be policy-approved, reported and visible to diagnostics.

- If the hardware key provider cannot generate or securely import the device identity key, production provisioning MUST fail and the device MUST remain QUARANTINED.
- If certificate issuance, chain validation, proof-of-possession or device binding fails, do not mark the device PROVISIONED_UNOWNED and do not accept an incomplete certificate.
- A lost factory response is reconciled using the transaction identifier and authoritative provisioning record; no blind re-enrollment or new key is assumed.
- If a revocation feed is stale while offline, represent its freshness as unknown; local functions may remain available, but remote relying parties MUST enforce their own configured freshness policy.
- If the device identity key is irrecoverably lost, re-provision through an authenticated factory/RMA ceremony with a new device identity. Never recover by exporting another device's key.

## 13. Verification

Candidate-platform validation MUST include boot-chain inspection; production/development key separation; rollback attempts against boot, recovery, TAs and secure storage; key extraction attempts from normal-world storage, memory, logs and debug interfaces; cross-owner/service/app authorization tests; TEE boundary fuzzing where applicable; secure-storage confidentiality/integrity/atomicity/device-binding/replay tests; provisioning uniqueness; RMA and transfer tests; debug lockdown; and power, boot-time, memory, thermal and reliability measurements. Side-channel/fault-injection assessment must be proportionate to the threat model. Biometric spoof testing and attestation privacy/freshness testing apply only if those features are proposed.

Passing software tests is not proof against all physical attacks. Assurance statements MUST identify hardware/firmware revisions, methods, coverage and exclusions.

## 14. Requirements

### TRUST

- **TRUST-001:** Production boot MUST begin from an authenticated hardware root of trust where supported.
- **TRUST-002:** Development and production trust anchors MUST be separate.
- **TRUST-003:** Trust-anchor enrollment, rotation, revocation and recovery MUST be documented before production.
- **TRUST-004:** Anti-rollback state MUST resist replay/modification through ordinary writable storage.
- **TRUST-005:** Security boundaries and limitations of each hardware trust component MUST be documented.
- **TRUST-006:** Hardware-backed claims MUST have platform-specific verification evidence.
- **TRUST-007:** TEE adoption MUST be conditional on isolation, secure boot, storage, rollback and maintenance evidence.
- **TRUST-008:** Secure Element adoption MUST have a documented use case and comparative evaluation.
- **TRUST-009:** Trusted input/display claims MUST require complete-path protection and testing.
- **TRUST-010:** Biometrics MUST remain optional and MUST NOT replace primary credential/recovery.
- **TRUST-011:** Biometric samples/templates MUST be inaccessible to ordinary applications and cloud services by default.
- **TRUST-012:** Biometric key release MUST be bound to a documented, tested capture/matching trust boundary.
- **TRUST-013:** Attestation MUST be optional, purpose-limited, fresh, privacy-reviewed and independent of core local operation.
- **TRUST-014:** Provisioning MUST create unique per-device credentials without fleet-wide secrets.
- **TRUST-015:** Factory, repair, debug and RMA access MUST be authenticated, auditable and least-privilege.
- **TRUST-016:** Ownership transfer/reset MUST invalidate owner credentials and data keys without destroying immutable platform trust anchors.
- **TRUST-017:** Protected operations MUST define fail-closed or explicitly authorized degraded behavior.
- **TRUST-018:** Security claims MUST identify tested hardware/firmware, validation methods and exclusions.

### KEY

- **KEY-001:** Maintain an inventory of key classes, owners, purposes, protection and lifecycle.
- **KEY-002:** Device, owner-data, application/service, platform trust and update-signing keys MUST be purpose-separated.
- **KEY-003:** Production private signing keys MUST NOT be stored in source control, ordinary build artifacts or devices.
- **KEY-004:** Raw owner credentials and long-lived private keys MUST NOT be exposed to ordinary applications.
- **KEY-005:** Key operations MUST be mediated by an authenticated and authorized Key Broker or equivalent.
- **KEY-006:** Key APIs SHOULD prefer non-exportable keys and narrowly scoped operations.
- **KEY-007:** Key derivation MUST use reviewed standard KDFs with domain separation and explicit context.
- **KEY-008:** Creation, rotation, revocation, destruction, backup and recovery MUST have documented semantics.
- **KEY-009:** Hardware-backed and software-only protection MUST be distinguishable.
- **KEY-010:** Security-sensitive operations MUST NOT silently downgrade on provider failure.
- **KEY-011:** Key metadata and authorization policy MUST be protected against unauthorized modification.
- **KEY-012:** Key material MUST NOT appear in logs, telemetry, crash dumps or diagnostics.

## 15. Open decisions

SoC root-of-trust and fused-key model; TEE implementation and maintenance; secure-storage backend/RPMB; hardware key APIs and Key Broker implementation; exact cryptographic algorithm/key-size profile and provider-specific non-exportability proof; HSM and CA product/vendor; factory station topology; certificate validity and revocation freshness intervals; eSE/SE use cases; biometric modality and trusted capture path; trusted UI; assurance/certification scope. The logical identity roles, X.509 profile constraints, provisioning state machine, quarantine behavior and board-replacement policy are accepted in ADR-0034.

## 16. Exit criteria

Before implementation selection: document at least one candidate SoC boot trust chain and anti-rollback capability; evaluate TEE/key-storage interfaces and maintenance; review key inventory and Key Broker contracts; demonstrate BFU/AFU release without app exposure; test secure-storage rollback on hardware; define provisioning/debug/RMA; and record go/no-go evidence for optional TEE, SE, biometric and attestation features.

## 17. References

- [ADR-0004](decisions/ADR-0004-security-baseline.md)
- [ADR-0005](decisions/ADR-0005-data-identity.md)
- [07 — Security Architecture](07-security-architecture.md)
- [08 — Data and Identity Architecture](08-data-and-identity-architecture.md)
- [NIST SP 800-57 Part 1 Rev. 5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final)
- [NIST SP 800-193](https://csrc.nist.gov/pubs/sp/800/193/final)
- [OP-TEE Secure Storage](https://optee.readthedocs.io/en/latest/architecture/secure_storage.html)
- [OP-TEE Trusted Applications](https://optee.readthedocs.io/en/latest/architecture/trusted_applications.html)
- [GlobalPlatform TEE specifications](https://globalplatform.org/specs-library/)


## 18. Device lifecycle integration (Stage 24)

Manufacturing provisioning, owner enrollment, reset, transfer, service and retirement MUST use the key classes and authorization policy defined here. Per-device identity credentials, boot/update trust anchors, manufacturing credentials and owner-data keys remain purpose-separated.

Owner-data reset or transfer invalidates owner-specific key access and grants; it MUST NOT erase immutable production trust anchors or silently enroll a new boot authority. Recovery must preserve BFU/AFU and cannot act as a generic decryption or key-export path. A board or secure-storage replacement may change device identity and may make previous owner data unrecoverable; the service workflow must state that outcome rather than promise unsupported continuity.

The Key Broker remains the authority for key operations. The Device Setup & Lifecycle coordinator defined in [24 — Device Setup, Provisioning and Lifecycle](24-device-setup-provisioning-and-lifecycle.md) orchestrates state transitions but MUST NOT own or export raw keys.

Manufacturing station design, key injection, key revocation infrastructure, selected hardware protection and cryptographic erase proof remain OPEN. See ADR-0021 (PROPOSED), Issue #30 and Issue #120.
