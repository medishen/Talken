# TALKEN security control allocation and verification matrix

- **Status:** PROPOSED; logical allocation only.
- **Purpose:** Connect every system threat, data flow and attack surface to an enforcing owner, normative requirement, verification scenario and release evidence.
- **Evidence boundary:** No control implementation, runtime verification, target-hardware validation, independent review or approval is claimed.
- **Gate:** G0 BLOCKED; ADR-0031 PROPOSED; P0 NOT STARTED.

## 1. How to use this matrix

This matrix is the traceability layer between [SPEC/07 Security Architecture](07-security-architecture.md), the [system-wide threat model](system-security-threat-model.md), the [data-flow/attack-surface map](system-data-flow-and-attack-surface-map.md), and the domain specifications.

It does **not** replace normative requirements or move ownership away from the responsible domain service. A named owner is a logical role, not a formally assigned person or approved project authority.

Each control records:
- objective and enforcement owner;
- components and receiver-side enforcement point;
- normative requirement IDs;
- linked threats, data/control flows and attack surfaces;
- existing planned verification cases;
- evidence required to accept the control;
- dependencies and applicability;
- separate allocation, implementation, verification and approval states.

## 2. Coverage result

| Coverage dimension | Total | Allocated |
|---|---:|---:|
| Threat scenarios | 20 | 20 |
| Data/control flows | 37 | 37 |
| Attack surfaces | 30 | 30 |
| Logical controls | 24 | 24 |
| Linked planned verification scenarios | 41 | 41 |

All threat, flow and attack-surface IDs in the current source registers have at least one logical control allocation. Coverage is a documentation/traceability result, not a security-effectiveness score.

## 3. Control allocation

| Control | Enforcement owner | Primary responsibility | Linked threats | Verification |
|---|---|---|---|---|
| SCA-BOOT-001 — Hardware-rooted boot chain and artifact authenticity | Platform security / boot-chain authority | At every boot-stage handoff before control is transferred; production boot policy and the root-integrity reference must be authenticated. | THR-BOOT-001 | TC-THREAT-RT-001, TC-FLOW-RT-001 |
| SCA-ROLLBACK-001 — Anti-rollback and security-version enforcement | Boot-chain authority and Update & Recovery Manager | Before accepting any independently versioned security-critical component or recovery image. | THR-BOOT-002, THR-UPDATE-001, THR-REC-001 | TC-THREAT-RT-002, TC-FLOW-RT-002, TC-FLOW-RT-003, TC-FLOW-RT-016 |
| SCA-UPDATE-001 — Signed update, A/B activation and recovery integrity | Update & Recovery Manager with boot-chain authority | Before writing an inactive slot, before selecting a candidate slot, and before marking an update successful. | THR-UPDATE-001, THR-UPDATE-002, THR-REC-001 | TC-THREAT-RT-003, TC-THREAT-RT-016, TC-FLOW-RT-003, TC-FLOW-RT-016, TC-FLOW-RT-017 |
| SCA-SUPPLY-001 — Source, dependency, build-worker and release provenance | Build/release engineering and release-signing authority | At source intake, build execution, artifact promotion and release signing; trust domains must be separated. | THR-UPDATE-002, THR-SUPPLY-001, THR-SUPPLY-002, THR-FACTORY-001 | TC-THREAT-RT-012, TC-THREAT-RT-013, TC-FLOW-RT-012, TC-FLOW-RT-013 |
| SCA-KERNEL-001 — Kernel, driver and core trusted-computing-base hardening | Kernel/BSP and platform security maintainers | At kernel build/configuration, driver/device-node exposure and hardware DMA configuration. | THR-KERN-001, THR-SVC-001, THR-APP-001, THR-MODEM-001 | TC-THREAT-RT-007, TC-THREAT-RT-009, TC-THREAT-RT-018, TC-FLOW-RT-007, TC-FLOW-RT-009, TC-FLOW-RT-022 |
| SCA-SERVICE-001 — Privileged service isolation and lifecycle containment | System-services architecture and platform security | At process creation, filesystem/device access, service startup/readiness and restart boundaries. | THR-SVC-001, THR-IPC-001, THR-IPC-002, THR-PRIV-001 | TC-THREAT-RT-007, TC-FLOW-RT-007, TC-FLOW-RT-015, TC-FLOW-RT-017 |
| SCA-IPC-001 — D-Bus caller identity and receiver-side authorization | Receiving privileged service; D-Bus/SELinux policy maintainers | At each privileged method handler before protected data or schema details are disclosed. | THR-IPC-001, THR-IPC-002, THR-APP-001 | TC-THREAT-RT-005, TC-FLOW-RT-005, TC-FLOW-RT-004, TC-FLOW-RT-007 |
| SCA-SESSION-001 — BFU/AFU, interactive lock and lock-barrier enforcement | Authentication Service, Session Manager and each enforcing data owner | At each operation admission, before secret/key access, and during LOCKING/LOCKED transitions. | THR-IPC-002, THR-APP-002, THR-DATA-001, THR-REC-001, THR-PRIV-001 | TC-THREAT-RT-006, TC-THREAT-RT-008, TC-THREAT-RT-016, TC-FLOW-RT-005, TC-FLOW-RT-006, TC-FLOW-RT-008, TC-FLOW-RT-021, TC-FLOW-RT-023 |
| SCA-APP-001 — Application package trust and default sandbox | Application platform and release engineering | Before install/update, at process launch and on every sandbox/host-resource boundary. | THR-APP-001, THR-SVC-001, THR-KERN-001, THR-SUPPLY-001 | TC-THREAT-RT-004, TC-THREAT-RT-007, TC-FLOW-RT-004, TC-FLOW-RT-007, TC-FLOW-RT-019 |
| SCA-PORTAL-001 — Portal mediation and capability authorization | Permission & Portal Broker and relevant domain service | At the portal request and again at the domain owner before resource use. | THR-APP-001, THR-APP-002, THR-IPC-001 | TC-THREAT-RT-004, TC-THREAT-RT-005, TC-THREAT-RT-006, TC-FLOW-RT-004, TC-FLOW-RT-005, TC-FLOW-RT-006 |
| SCA-CAPTURE-001 — Camera, microphone, location and sensor runtime authorization | Camera Service, Audio Policy, Location Service, Sensor Service and Permission Broker | At session creation, ongoing stream delivery, permission revocation, lock transition and provider failure. | THR-APP-002, THR-PRIV-001, THR-KERN-001 | TC-THREAT-RT-006, TC-THREAT-RT-015, TC-THREAT-RT-018, TC-FLOW-RT-006, TC-FLOW-RT-015, TC-FLOW-RT-022 |
| SCA-KEY-001 — Key custody, purpose separation and owner-data protection | Key Broker and Authentication Service; hardware key-provider authority | At key creation, provisioning, derivation, activation, use, rotation, revocation, recovery and destruction. | THR-DATA-001, THR-FACTORY-001, THR-REC-001 | TC-THREAT-RT-008, TC-THREAT-RT-013, TC-THREAT-RT-016, TC-FLOW-RT-008, TC-FLOW-RT-013, TC-FLOW-RT-016, TC-FLOW-RT-023 |
| SCA-STORAGE-001 — Authoritative data ownership, commit durability and recovery reconciliation | Each authoritative domain data owner; cross-service lifecycle coordinator for orchestration | At request validation, local commit, cross-service dispatch, restart reconciliation, migration and data erasure. | THR-DATA-001, THR-DATA-002, THR-UPDATE-001, THR-REC-001 | TC-THREAT-RT-008, TC-THREAT-RT-017, TC-FLOW-RT-008, TC-FLOW-RT-017, TC-FLOW-RT-023 |
| SCA-NET-001 — Host network exposure and interface firewall policy | Connectivity Service and logical Firewall Policy component | At every interface add/remove, link/handover, boot/resume and hotspot/tethering transition. | THR-NET-001, THR-MODEM-001 | TC-THREAT-RT-010, TC-FLOW-RT-010, TC-FLOW-RT-020, TC-FLOW-RT-011 |
| SCA-NETPOL-001 — Application network scope, DNS and VPN no-downgrade policy | Connectivity Service, resolver/VPN provider and app-network enforcement authority | At app launch/network-policy change, DNS profile import, VPN connect/disconnect and route/interface change. | THR-NET-001, THR-APP-001 | TC-THREAT-RT-011, TC-FLOW-RT-011, TC-FLOW-RT-020 |
| SCA-MODEM-001 — Modem/baseband host isolation and typed integration | Telephony Service and modem/BSP integration authority | At every modem control, unsolicited indication, data-channel and reset boundary. | THR-MODEM-001, THR-NET-001, THR-KERN-001 | TC-THREAT-RT-009, TC-FLOW-RT-009, TC-FLOW-RT-010 |
| SCA-PARSER-001 — Untrusted provider, protocol and accessory input validation | Owning adapter/service for each protocol; platform security for shared parser policy | At the first parser/decoder receiving bytes, metadata, event or buffer from outside its trust domain. | THR-MODEM-001, THR-NET-001, THR-APP-001, THR-KERN-001 | TC-THREAT-RT-009, TC-FLOW-RT-009, TC-FLOW-RT-019, TC-FLOW-RT-022 |
| SCA-PROVISION-001 — Unique device provisioning, factory role and lifecycle audit | Manufacturing/provisioning authority and Key Broker | At factory credential generation/injection, device enrollment, failure handling, repair and ownership transfer. | THR-FACTORY-001, THR-PHYS-001, THR-SUPPLY-002 | TC-THREAT-RT-013, TC-THREAT-RT-014, TC-FLOW-RT-013, TC-FLOW-RT-014 |
| SCA-PHYSICAL-001 — Production physical, debug, input and USB boundary control | Hardware/board security, boot-chain and device-service authorities | At production fuse/lock configuration, boot/debug entry, USB role enumeration and raw input-device access. | THR-PHYS-001, THR-REC-001, THR-FACTORY-001, THR-APP-001 | TC-THREAT-RT-014, TC-THREAT-RT-016, TC-FLOW-RT-014, TC-FLOW-RT-018 |
| SCA-PRIVACY-001 — Permission provenance, active-use indicators and privacy history | Permission & Portal Broker, domain service authorities and trusted shell | At permission grant/revoke, resource session start/stop, provider failure, event creation and UI presentation. | THR-PRIV-001, THR-APP-002 | TC-THREAT-RT-015, TC-FLOW-RT-006, TC-FLOW-RT-015, TC-FLOW-RT-021 |
| SCA-DIAG-001 — Diagnostic minimization, storage protection and export authorization | Diagnostics Service and each signal-producing service | Before emission, at collection/storage, at crash handling and before bundle export. | THR-PRIV-001, THR-SUPPLY-002, THR-DATA-001 | TC-THREAT-RT-008, TC-THREAT-RT-015, TC-FLOW-RT-008, TC-FLOW-RT-015 |
| SCA-RECOVERY-001 — Authenticated recovery and repair workflow | Update & Recovery Manager, Device Setup & Lifecycle coordinator and Key Broker | At recovery entry and before each partition, key, identity or owner-data operation. | THR-REC-001, THR-UPDATE-001, THR-DATA-002, THR-PHYS-001 | TC-THREAT-RT-016, TC-THREAT-RT-017, TC-FLOW-RT-016, TC-FLOW-RT-017, TC-FLOW-RT-023 |
| SCA-IMPORT-001 — Imported content, clipboard and notification payload containment | Document & Storage Broker, Clipboard integration, Notification Service and consuming domain owners | At file selection/import, archive extraction, clipboard read, notification submission and persistence. | THR-APP-001, THR-PHYS-001, THR-DATA-001, THR-PRIV-001 | TC-THREAT-RT-004, TC-THREAT-RT-008, TC-FLOW-RT-019, TC-FLOW-RT-021 |
| SCA-POWER-001 — Independent electrical safety and trusted power telemetry | Hardware/power architecture and Power Manager | At battery charge/discharge protection, rail/thermal cutoff and user-space response to telemetry. | THR-SVC-001 | TC-THREAT-RT-018, TC-FLOW-RT-018, TC-FLOW-RT-022 |

The JSON companion contains the complete mappings to requirements, flows, attack surfaces, control rules, dependencies and evidence.

## 4. Receiver-side enforcement principle

A request may cross several services, but authorization must be performed by the component that owns the protected operation or data. For example:

- Session Manager binds a live D-Bus sender to the current interactive shell session; Authentication supplies current lock/auth state; the receiving owner service still enforces its own gate.
- Permission & Portal Broker validates application identity and owner grant; Camera, Audio, Location, Sensor or another domain owner independently authorizes actual resource use.
- Update Manager verifies the bundle and compatibility; the boot chain independently enforces boot authenticity and rollback.
- Lifecycle coordinator orchestrates reset/transfer; Identity, domain data owners and Key Broker commit their own invalidation and key changes.
- Diagnostics Coordinator limits export; producers must already minimize sensitive fields before logging or tracing.

Process grouping may change implementation topology, but it cannot merge security authority or dataset ownership.

## 5. Normative requirement mapping

The control records use existing requirement namespaces, including SEC, TRUST, KEY, BLD, APP, SRV, IDN, PER, IND, PRV, SEV, OBS, NET, APPNET, DNS, VPN, WIFI, PRIVNET, RAD, AUD, CAM, SNS, LOC, LIFE, REL, DUR, PWR, HW and TST.

Ranges such as `SEC-001..SEC-004` are references to existing source requirements, not newly defined requirements. Any requirement change remains governed by its source SPEC and normal change control.

## 6. Verification cases and evidence

The matrix reuses the planned verification scenarios from the threat model and data-flow map. It does not mark those cases implemented or executed.

A release-quality test record must include the exact source commit, build manifest and image digest, hardware/firmware identity, test harness and input corpus, test level, preconditions, expected and observed result, outcome, retained artifact, limitations and residual risk.

Static repository tests can validate identifiers, coverage, consistency and evidence schema only. They cannot prove SELinux enforcement, successful key isolation, secure boot, runtime portal authorization, network firewall behavior, parser robustness or physical-device safety.

## 7. Evidence package

| Evidence ID | Package | Minimum content |
|---|---|---|
| EV-01 | Configuration identity | Source/build/image digests, kernel/BSP/firmware, board revision and test harness identity |
| EV-02 | Effective control configuration | Actual D-Bus, SELinux, Unix identity, systemd, firewall, sandbox, boot/update and diagnostic settings |
| EV-03 | Test execution record | Test ID, setup, input, expected/observed results, level, outcome and minimized logs/artifacts |
| EV-04 | Hardware-specific evidence | Exact component/firmware/fuse state, DMA/IOMMU, measurements and test-equipment identity |
| EV-05 | Review and residual risk | Authorized reviewer, decision/date, deviations, expiry, residual risks and retest triggers |

Evidence must be tied to the exact candidate. A host or QEMU pass cannot replace board/HIL evidence for boot ROM, fuses, key storage, radio, DMA, flash durability, PMIC or physical debug behavior.

## 8. Release acceptance gates

1. **GATE-SEC-01 — Architecture allocation:** all in-scope threats/flows/surfaces have a control and a logical enforcement point. This stage completes the documentation allocation only; formal approval remains blocked by G0.
2. **GATE-SEC-02 — Implementation inspection:** inspect effective configuration in the exact image and resolve critical bypasses.
3. **GATE-SEC-03 — Runtime verification:** execute critical positive/negative, race, restart, parser, replay, storage and network tests on the exact candidate.
4. **GATE-SEC-04 — Target-hardware validation:** prove boot, rollback, debug, key custody, DMA, modem, storage, power and privacy claims on selected hardware.
5. **GATE-SEC-05 — Independent review:** a formally authorized reviewer assesses residual TCB, supply chain, recovery and evidence completeness.

None of these release gates is marked passed by this document.

## 9. Open decisions and change control

The matrix deliberately leaves SoC, boot chain, key provider, storage layout, modem interface, IOMMU/DMA topology, firewall/resolver/VPN implementation, service process map, SELinux identities, portal APIs, manufacturing workflow and optional hardware capabilities OPEN.

Do not change `implementation_state` or `verification_state` based on plans, static tests or documentation alone. Promotion requires the corresponding retained evidence and formal review. No individual owner or approval signature is invented here.

## 10. Source references

- [07 — Security Architecture](07-security-architecture.md)
- [19 — Trusted Hardware and Key Management](19-trusted-hardware-and-key-management-architecture.md)
- [20 — Connectivity and Network Security](20-connectivity-and-network-security-architecture.md)
- [21 — Privacy Controls and Permissions](21-privacy-controls-permissions-and-security-transparency.md)
- [24 — Device Setup and Lifecycle](24-device-setup-provisioning-and-lifecycle.md)
- [25 — Build and Release Engineering](25-build-system-ci-cd-reproducible-builds-and-release-engineering.md)
- [26 — Testing and Verification](26-testing-strategy-quality-assurance-and-verification-engineering.md)
- [27 — Observability and Diagnostics](27-observability-diagnostics-logging-and-crash-reporting.md)
- [28 — Reliability and Recovery](28-system-reliability-fault-tolerance-and-recovery-engineering.md)
- [30 — Storage and Data Integrity](30-storage-persistence-and-data-integrity-architecture.md)
- [System-wide Security Threat Model](system-security-threat-model.md)
- [System Data-Flow and Attack-Surface Map](system-data-flow-and-attack-surface-map.md)

The full machine-readable allocation is `security-control-allocation-and-verification-matrix.json`.
