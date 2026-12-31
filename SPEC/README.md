# TALKEN Specification

> **Status:** Draft — integrated architecture baseline candidate; not a hardware design freeze  
> **Product direction:** Smart phone  
> **Specification version:** 0.2.0

This directory contains the normative product and engineering specification for TALKEN.

The specification defines what TALKEN is intended to be, the constraints that shape it, the system architecture, and the requirements that implementation and validation must satisfy. It is the project's engineering source of truth; implementation notes, experiments, and learning material should link back to the relevant requirements and decisions.

## Documents

| Document | Scope | Status |
|---|---|---|
| [00 — Overview](00-overview.md) | Purpose, scope, terminology, status model | Draft |
| [01 — Vision and Principles](01-vision-and-principles.md) | Product philosophy and engineering principles | Draft |
| [02 — Product Definition](02-product-definition.md) | Product category, user experience, capability boundaries | Draft |
| [03 — System Architecture](03-system-architecture.md) | System decomposition, boundaries, interfaces, architecture constraints | Draft |
| [04 — Hardware Architecture](04-hardware-architecture.md) | Hardware subsystems, interfaces, constraints, and open selections | Draft |
| [05 — Software Architecture](05-software-architecture.md) | OS, build system, UI, services, applications, security, and updates | Draft |
| [06 — Power Architecture](06-power-architecture.md) | Power policy, runtime PM, suspend, wakeups, thermal behavior, and energy validation | Draft |
| [07 — Security Architecture](07-security-architecture.md) | Verified boot, access control, encryption, updates, privacy, lifecycle security and integrated threat-model register | Draft |
| [08 — Data and Identity Architecture](08-data-and-identity-architecture.md) | Owner profile, identity domains, authentication, DE/CE data, app data, privacy, and lifecycle | Draft |
| [09 — Application Architecture](09-application-architecture.md) | App classes, Flatpak runtime, sandboxing, permissions, lifecycle, distribution, and SDK | Draft |
| [10 — System Services Architecture](10-system-services-architecture.md) | Service boundaries, ownership, D-Bus/portal IPC, providers, workflows, and failure handling | Draft |
| [11 — User Experience Architecture](11-user-experience-architecture.md) | System shell, navigation, lock screen, notifications, telephony UX, accessibility, localization, and power-aware interaction | Draft |
| [12 — Display and Input Architecture](12-display-and-input-architecture.md) | Display pipeline, touch, physical controls, haptics, power states, security, and validation | Draft |
| [13 — Mechanical and Industrial Design Architecture](13-mechanical-and-industrial-design-architecture.md) | Enclosure, packaging, battery integration, RF/thermal/acoustic co-design, repairability, manufacturing, and mechanical verification | Draft |
| [14 — Battery, Charging and Energy Storage Architecture](14-battery-charging-and-energy-storage-architecture.md) | Battery pack, independent protection, charger and power path, USB-C/PD, fuel gauge, charging policy, health, and validation | Draft |
| [15 — Connectivity, Radio and RF Architecture](15-connectivity-radio-and-rf-architecture.md) | Cellular, SIM/eSIM, Wi-Fi, Bluetooth, GNSS, NFC, RF front-end, antennas, coexistence, privacy, and regional compliance | Draft |
| [16 — Audio and Acoustic Architecture](16-audio-and-acoustic-architecture.md) | ALSA/ASoC, PipeWire/WirePlumber, call audio, routing policy, acoustic hardware, privacy, power, and validation | Draft |
| [17 — Camera and Imaging Architecture](17-camera-and-imaging-architecture.md) | Sensors, optics, ISP, Linux camera pipeline, Camera Service, app permissions, image/video capture, privacy, power, thermal behavior, and validation | Draft |
| [18 — Location and Sensor Architecture](18-location-and-sensor-architecture.md) | GNSS, location providers, motion/environmental sensors, Linux IIO, Sensor and Location Services, permissions, fusion, privacy, power, calibration, and validation | Draft |
| [19 — Trusted Hardware and Key Management Architecture](19-trusted-hardware-and-key-management-architecture.md) | Hardware trust boundaries, key hierarchy, Key Broker, TEE/Secure Element evaluation, biometrics, attestation, provisioning, and validation | Draft |
| [20 — Connectivity and Network Security Architecture](20-connectivity-and-network-security-architecture.md) | Host firewall, app network grants, DNS privacy, VPN, Wi-Fi trust, hotspot isolation, credentials, network metadata, and validation | Draft |
| [21 — Privacy Controls, Permissions and Security Transparency](21-privacy-controls-permissions-and-security-transparency.md) | Privacy Dashboard, permission lifecycle, active-use indicators, clipboard controls, security events, BFU/AFU privacy surfaces, and validation | Draft |
| [22 — Accessibility, Assistive Technology and Inclusive Interaction](22-accessibility-assistive-technology-and-inclusive-interaction.md) | Semantic UI, screen reading, speech, visual/motor accessibility, multimodal feedback, accessible phone workflows, and validation | Draft |
| [23 — Internationalization, Localization and Regional Adaptation](23-internationalization-localization-and-regional-adaptation.md) | Language and locale model, Unicode, RTL/mixed text, formatting, translations, fonts, input methods, regional policy boundaries, and validation | Draft |
| [24 — Device Setup, Provisioning and Lifecycle](24-device-setup-provisioning-and-lifecycle.md) | Manufacturing provisioning, first boot, owner enrollment, migration, reset, recovery, ownership transfer, repair and retirement | Draft |
| [25 — Build System, CI/CD, Reproducible Builds and Release Engineering](25-build-system-ci-cd-reproducible-builds-and-release-engineering.md) | Yocto build inputs, CI/CD, build isolation, reproducibility, SBOM, provenance, signing and release promotion | Draft |
| [26 — Testing Strategy, Quality Assurance and Verification Engineering](26-testing-strategy-quality-assurance-and-verification-engineering.md) | Requirement traceability, test levels, kernel/Yocto/QEMU tests, HIL, fault injection, reliability, performance and release quality gates | Draft |
| [27 — Observability, Diagnostics, Logging and Crash Reporting](27-observability-diagnostics-logging-and-crash-reporting.md) | Structured logs, system health, metrics, traces, crash handling, diagnostic export, privacy and power-aware observability | Draft |
| [28 — System Reliability, Fault Tolerance and Recovery Engineering](28-system-reliability-fault-tolerance-and-recovery-engineering.md) | Failure domains, health supervision, bounded restart/retry, degraded modes, boot/update and data-preserving recovery | Draft |
| [29 — Performance, Responsiveness and Resource-Budget Architecture](29-performance-responsiveness-and-resource-budget-architecture.md) | Workload catalog, CPU/RAM/storage budgets, responsiveness, thermal/power behavior and performance evidence | Draft |
| [30 — Storage, Persistence and Data-Integrity Architecture](30-storage-persistence-and-data-integrity-architecture.md) | Storage classes, transactions, durability, flash endurance, corruption recovery, backup/restore and erasure | Draft |
| [31 — Hardware/Software Platform Integration Readiness](31-hardware-software-platform-integration-readiness.md) | Whole-platform qualification, Linux/Yocto BSP, drivers, firmware, vendor support and candidate selection gates | Draft |
| [32 — Product Safety, Regulatory and Compliance Readiness](32-product-safety-regulatory-and-compliance-readiness.md) | Hazard analysis, market applicability, standards, conformity evidence, battery/RF/thermal and lifecycle obligations | Draft |
| [33 — Architecture Integration and Consistency Review](33-architecture-integration-and-consistency-review.md) | Canonical ownership, cross-domain invariants, dependencies, traceability and architecture review | Draft |
| [34 — Prototype Readiness and Architecture Baseline](34-prototype-readiness-and-architecture-baseline.md) | P0–P3 prototype tiers, G0–G5 gates, evidence packages, blockers and next implementation sequence | Draft |
| [System-wide Security Threat Model](system-security-threat-model.md) | Companion asset inventory, trust-boundary map, STRIDE threat register, qualitative priorities, residual risks and verification plan; SPEC/07 remains normative | PROPOSED |\n| [Decisions](decisions/README.md) | Architecture Decision Records (ADRs) | Active |
| [System Data-Flow and Attack-Surface Map](system-data-flow-and-attack-surface-map.md) | Companion logical flow register, sensitivity classes, untrusted ingress and attack-surface inventory; not observed runtime paths | PROPOSED |
| [Security Control Allocation and Verification Matrix](security-control-allocation-and-verification-matrix.md) | Allocates all threat, data-flow and attack-surface records to logical controls, owners, requirements, verification scenarios and evidence; allocation is not implementation | PROPOSED |
| [Security Implementation Roadmap](security-implementation-roadmap.md) | Decomposes all security controls into gated work packages, dependencies, canonical issues, Definition of Done and evidence requirements; implementation remains blocked by G0 | PROPOSED |
| [G0 Decision and Sign-off Pack](g0-decision-and-signoff-pack.md) | Decision-ready human approval, authority appointment, maintainer staffing, UNSTAFFED risk disposition and G0 re-evaluation checklist; does not grant approval | PROPOSED — human decision required |
| [Requirement Traceability Gap Analysis](requirement-traceability-gap-analysis.md) | Inventories the 752 unmapped requirement IDs with source text and heuristic verification routes for domain-owner/QA review; not test evidence | PROPOSED — planning only |
| [Requirement Review Priority and Dependency Queue](requirement-review-priority-and-dependency-queue.md) | Heuristically orders the 752 unmapped requirements by consequence signals and earliest candidate evidence phase; requires domain-owner/QA review and does not authorize execution | PROPOSED — heuristic planning only |
| [H1 Security Requirement Review and Control Crosswalk](h1-security-review-and-gap-review.md) | Cross-references 414 corrected H1 triage rows against explicit SCA control requirement references; identifies 146 rows without an explicit matrix reference; planning-only | PROPOSED — domain review required |
| [Hardware-Domain H1 Gap Review and Assurance Routing](hardware-h1-subsystem-review-and-assurance-routing.md) | Routes 48 hardware-domain H1 rows without an explicit SCA reference into security-control candidate, safety/regulatory, functional integration and power/performance review lanes | PROPOSED — human review required |
| [Product Safety Hazard Review and Assurance Plan](product-safety-hazard-review-and-assurance-plan.md) | Preliminary hazard identification and assurance routing for the 23 hardware-H1 safety-lane requirements; not a complete safety case or risk approval | PROPOSED — assessment required |
| [Product Safety Hazard Register](product-safety-hazard-register.json) | Machine-readable catalogue of 12 initial hazard scenarios linked to source requirement IDs; risk remains unassessed | PROPOSED — assessment required |
| [Cross-System Hazard Review and Assurance Plan](cross-system-hazard-review-and-assurance-plan.md) | Reviews 12 interaction scenarios across power, charging, telephony, radio, updates, service, manufacturing, reliability, UX and diagnostics; links to parent subsystem hazards | PROPOSED — assessment required |
| [Cross-System Hazard Register](cross-system-hazard-register.json) | Machine-readable index of 12 cross-system scenarios linked to 11 parent hazard IDs; all risk remains unassessed | PROPOSED — assessment required |
| [Common-Cause Failure and Fault-Tree Analysis](common-cause-failure-and-fault-tree-analysis.md) | 9 unconfirmed common-cause hypotheses and 7 qualitative Boolean fault trees; no probabilities or independence assumptions | PROPOSED — engineering review required |
| [Common-Cause and Fault-Tree Register](common-cause-and-fault-tree-register.json) | Canonical machine-readable CCF hypotheses and 57 FTA nodes linked to subsystem hazards and requirements | PROPOSED — engineering review required |
| [Safety Control Allocation and Verification Traceability](safety-control-allocation-and-verification-traceability.md) | 40 candidate allocations across 12 subsystem hazards, 12 cross-system hazards, 9 CCF hypotheses and 7 fault trees; direct and inherited requirement references are distinguished | PROPOSED — human review required |
| [Safety Requirement Adequacy and Verifiability Review](safety-requirement-adequacy-and-verifiability-review.md) | Static text-level screen of 105 unique safety-linked requirements for applicability, decomposition, evidence route, acceptance criteria and ambiguous wording; no normative text changed | PROPOSED — human review required |
| [Safety Requirement Change Proposals](safety-requirement-change-proposals.md) | 21 temporary child-requirement drafts for battery/charging, thermal protection, emergency-call audio and caller-location; acceptance bases remain configuration/source dependent | DRAFT — not approved or normative |

Additional electrical, power, mechanical, manufacturing, security, and validation specifications will be added as their requirements become sufficiently defined.

## Normative language

The terms **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** are used in their conventional requirements sense:

- **MUST / MUST NOT:** mandatory requirement.
- **SHOULD / SHOULD NOT:** strong recommendation; deviations require a documented reason.
- **MAY:** optional capability or implementation choice.

A requirement is not considered verified merely because it has been implemented. Verification evidence must be recorded.

## Decision status

- **ACCEPTED:** explicitly approved project decision.
- **PROPOSED:** recommended direction awaiting approval or validation.
- **OPEN:** unresolved; multiple viable choices remain.
- **DEFERRED:** intentionally postponed until a later phase.
- **REJECTED:** considered and explicitly not selected.

Do not silently promote a PROPOSED or OPEN item to ACCEPTED.

## Requirement identifiers

Requirements use stable identifiers:

- `PRD-xxx`: product requirements.
- `SYS-xxx`: system requirements.
- `HW-xxx`: hardware requirements, including display/input HW-070..HW-086, mechanical/industrial design HW-087..HW-112, battery/charging HW-113..HW-121, and radio/RF HW-122..HW-131.
- `RAD-xxx`: radio, connectivity, baseband, SIM/eSIM, privacy, coexistence, and regulatory requirements RAD-001..RAD-024.
- `SW-xxx`: software requirements.
- `PWR-xxx`: power and energy-management requirements, including battery/charging policy PWR-018..PWR-037, audio PWR-038..PWR-040, and camera PWR-041..PWR-043, and location/sensor PWR-044..PWR-046.
- `UX-xxx`: user-experience requirements.
- `SEC-xxx`: security and privacy requirements.
- `IDN-xxx`: data, identity, and owner-account requirements.
- `APP-xxx`: application platform, packaging, sandbox, permission, and lifecycle requirements, including camera access APP-024 and location/sensor access APP-025.
- `SRV-xxx`: system-service boundaries, APIs, authorization, and lifecycle requirements, including radio service contracts SRV-021..SRV-028, audio policy contracts SRV-029..SRV-032, camera service contracts SRV-033..SRV-038, location/sensor service contracts SRV-039..SRV-044, and connectivity contracts SRV-045..SRV-050.
- `PRV-xxx`: owner-facing privacy controls, dashboard, BFU/AFU privacy and transparency requirements.
- `PER-xxx`: application permission lifecycle, scope, duration and revocation requirements.
- `IND-xxx`: system-owned privacy indicator requirements.
- `CLIP-xxx`: clipboard access and sensitive-data handoff requirements.
- `SEV-xxx`: security event, privacy history, retention and export requirements.
- `AUD-xxx`: audio, acoustics, telephony audio, privacy, routing, and acoustic validation requirements AUD-001..AUD-026.
- `CAM-xxx`: camera hardware, imaging pipeline, capture, privacy, performance, and validation requirements CAM-001..CAM-024.
- `SNS-xxx`: physical sensor interfaces, sampling, calibration, permissions, power, and validation requirements SNS-001..SNS-022.
- `LOC-xxx`: GNSS, location providers, provenance, accuracy, permissions, emergency location, power, and validation requirements LOC-001..LOC-020.
- `VAL-xxx`: verification and validation requirements.
- `LIFE-xxx`: device lifecycle, manufacturing provisioning, first-run setup, migration, reset, recovery, ownership transfer, repair, retirement and lifecycle verification requirements (LIFE-001..LIFE-034).
- `BLD-xxx`: build inputs, build environment, CI/CD, test gates, reproducibility, SBOM, provenance, signing and release engineering requirements (BLD-001..BLD-034).
- `TST-xxx`: test strategy, requirement traceability, test environments, kernel/Yocto/emulator/HIL validation, security, performance, evidence and release quality requirements (TST-001..TST-040).
- `OBS-xxx`: observability, structured logs, health/readiness, metrics, traces, crash handling, diagnostic bundles, privacy, retention and resource-overhead requirements (OBS-001..OBS-040).

- `REL-xxx`: failure domains, health supervision, bounded recovery, degraded operation, watchdogs, boot/update recovery and reliability verification (REL-001..REL-035).
- `PERF-xxx`: workload-based responsiveness, CPU/memory/storage/network, thermal, energy, benchmark and resource-budget requirements (PERF-001..PERF-035).
- `DUR-xxx`: authoritative persistence, transaction durability, filesystem/database evaluation, flash endurance, data integrity, backup/restore and erasure requirements (DUR-001..DUR-035).
- `INTG-xxx`: evidence-based hardware/software platform qualification, BSP/kernel/driver/firmware, subsystem integration, vendor and supply requirements (INTG-001..INTG-035).
- `SAFE-xxx`: hazard analysis, electrical/battery/thermal/mechanical/RF safety, market law, standards, conformity and post-market requirements (SAFE-001..SAFE-035).
- `ARCH-xxx`: cross-spec ownership, invariants, ADR authority, requirement/test traceability, dependency and architecture-review requirements (ARCH-001..ARCH-035).
- `PROT-xxx`: P0–P3 prototype levels, G0–G5 entry/exit gates, evidence package, blockers and prototype change-control requirements (PROT-001..PROT-035).

- `TRUST-xxx`: trusted hardware, hardware roots of trust, boot-chain trust and platform assurance requirements (TRUST-001..TRUST-018).
- `KEY-xxx`: key hierarchy, key custody, provisioning, rotation, revocation and secure key-service requirements (KEY-001..KEY-012).
- `NET-xxx`: host firewall, network policy and connectivity security requirements (NET-001..NET-008).
- `APPNET-xxx`: per-application network authorization and sandbox network-access requirements (APPNET-001..APPNET-006).
- `DNS-xxx`: resolver selection, DNS privacy, encrypted transport and downgrade behavior requirements (DNS-001..DNS-007).
- `VPN-xxx`: VPN lifecycle, routing, kill-switch and failure behavior requirements (VPN-001..VPN-006).
- `WIFI-xxx`: Wi-Fi trust, auto-join, hotspot and client-isolation requirements (WIFI-001..WIFI-005).
- `PRIVNET-xxx`: network metadata minimization and connectivity privacy requirements (PRIVNET-001..PRIVNET-005).
- `A11Y-xxx`: accessibility, assistive technology, alternative input and inclusive workflow requirements (A11Y-001..A11Y-024).
- `L10N-xxx`: internationalization, localization, Unicode, bidirectional text, formatting and input-method requirements (L10N-001..L10N-030).

Identifiers should remain stable when wording changes. Retired requirements should be marked as such rather than having their identifiers reused.

## Change control

Changes that affect product direction, system boundaries, major technology choices, safety, security, or compatibility SHOULD be recorded as an ADR in [decisions/](decisions/README.md).


## Automated specification validation

Run the standard-library validator and its unit tests from the repository root:

    python3 tools/validate_spec.py
    python3 -m unittest discover -s tests -v

The validator runs locally and in `.github/workflows/spec-validation.yml`. CI checks SPEC/ADR indexes, local relative links, registered namespaces, duplicate requirement IDs, ADR statuses, explicit same-repository Issue/PR URLs and the canonical traceability registry. The latest recorded successful run is [CI #196](https://github.com/medishen/Talken/actions/runs/52834814262): 73 Markdown files, 595 relative links, 768 requirement definitions, 42 namespaces, 31 ADR entries, 29 traceability rows and 131 unit/static tests passed. The canonical registry maps 16/768 unique requirement IDs; 752 remain unmapped. The exact gap set is indexed in [Requirement Traceability Gap Analysis](requirement-traceability-gap-analysis.md) and `tests/traceability-gap-register.csv`; candidate routes are planning heuristics, not test evidence. Structural PASS does not mean product requirements or runtime behavior are verified. See [Issue #163](https://github.com/medishen/Talken/issues/163).
