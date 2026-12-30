# 33 — Architecture Integration and Consistency Review

- Status: Draft
- Architecture decision: [ADR-0030 — Integrated Architecture Baseline and Change Control](decisions/ADR-0030-integrated-architecture-baseline-and-change-control.md) (PROPOSED)
- Requirement namespace: `ARCH-xxx`
- Review baseline: 2026-12-30
- Scope: SPEC/00–32 and ADR-0001–ADR-0029
- Supersedes: none

## 1. Purpose

This document consolidates the TALKEN architecture into one reviewable system baseline. It defines authority boundaries, cross-document consistency rules, dependency order, review evidence, known unresolved decisions and criteria for declaring the architecture ready to enter prototype work.

This is an architecture review, not a design verification report, hardware qualification, security audit, legal opinion or certification. A document can be internally consistent while its implementation is untested. All prototype and hardware claims remain subject to SPEC/26 and evidence from the exact selected configuration.

## 2. Architectural authority model

The repository uses these authority levels:
1. Product direction and accepted ADRs establish approved high-level constraints.
2. A subsystem specification owns requirements, interfaces, failure behavior and validation scope for its domain.
3. A proposed ADR records a candidate policy but does not silently override an accepted decision or close an OPEN question.
4. Versioned API contracts and machine-readable interface definitions are authoritative for implementation-level contracts once published.
5. Tests and evidence establish whether a requirement is verified; documentation alone does not.

When documents conflict, implementation must not infer the desired answer. The conflict is recorded, assigned to the correct owner and resolved by an ADR or a clearly scoped specification change. Accepted ADRs are not silently rewritten; material reversals use a new ADR that supersedes the earlier one.

## 3. Domain ownership and canonical sources

| Domain | Canonical source | Authority / integration boundary |
|---|---|---|
| Product category and priorities | ADR-0001; SPEC/01–02 | Smart phone; simplicity, design, low power and control |
| System decomposition | SPEC/03–04 | System and hardware boundaries; no selected hardware implied |
| OS and software platform | ADR-0002; SPEC/05 | Linux LTS, Yocto/OpenEmbedded, systemd, Wayland/Qt, D-Bus, PipeWire, NetworkManager, ModemManager, RAUC baseline |
| Power policy | ADR-0003; SPEC/06, 14 | Hardware protection + kernel PM + TALKEN policy; safety remains independent |
| Security and privacy architecture | ADR-0004; SPEC/07, 19–21 | Trust boundaries, boot, encryption, authorization and user controls |
| Data/identity | ADR-0005; SPEC/08 | One local owner profile v1; BFU/AFU and domain-owned data |
| Apps and permissions | ADR-0006; SPEC/09, 21–23 | Flatpak candidate baseline, app sandbox and portal/broker APIs |
| System services | ADR-0007; SPEC/10 | Logical service ownership, D-Bus contracts, readiness and lifecycle |
| UX/input/accessibility/localization | SPEC/11–12, 22–23 | Shell, interaction, accessibility, language/locale and regional policy |
| Mechanical/battery | SPEC/13–14 | Physical package, cell/pack, charging, serviceability and safety evidence |
| Radio/connectivity | SPEC/15, 20 | Baseband/radio boundary, RF, network trust, VPN, DNS and app network access |
| Audio/camera/location/sensors | SPEC/16–18 | Brokered services and subsystem-specific hardware candidates |
| Key management | SPEC/19; ADR-0016 | Hardware trust evaluation; TEE/SE/RPMB remain OPEN |
| Device lifecycle | SPEC/24 | Manufacturing, setup, owner enrollment, migration, reset, repair and retirement |
| Build/release | SPEC/25 | Pinned Yocto inputs, provenance, SBOM, signing and RAUC promotion |
| Verification | SPEC/26 | Test taxonomy, traceability, evidence and release gates |
| Observability | SPEC/27 | Bounded local signals, privacy, crash and diagnostic export |
| Reliability/recovery | SPEC/28 | Failure domains, bounded recovery, degraded modes and boot/update recovery |
| Performance/resource budgets | SPEC/29 | Workload catalog, resource allocation, measurement and regression |
| Persistence/durability | SPEC/30 | Storage classes, transaction semantics, integrity, backup and erase |
| Platform qualification | SPEC/31 | Full hardware/software platform evidence and selection gates |
| Safety/regulatory | SPEC/32 | Hazard analysis, market applicability, standards and conformity readiness |
| Architecture integration | SPEC/33 | Cross-domain consistency, dependency and baseline governance |
| Prototype readiness | SPEC/34 | Scope, prototype gates, open-risk disposition and evidence threshold |

A domain may expose data or APIs to another domain but does not transfer ownership merely by integration. A product-level policy service may coordinate kernel/vendor managers without becoming the owner of their low-level hardware state.

## 4. Cross-domain invariants

The following invariants must hold across every specification and implementation:

### 4.1 Trust, identity and data
- Device identity, owner identity, subscriber/SIM identity, service identity and application identity remain distinct.
- Privileged system services do not share an owner Unix identity with ordinary applications.
- Apps use portal/broker APIs; they do not get unrestricted system D-Bus or raw hardware access.
- Every sensitive dataset has one authoritative logical owner.
- BFU/AFU, CE/DE, key custody and service/recovery access boundaries remain consistent.
- Diagnostics, privacy history, security events and application logs remain distinct data classes.

### 4.2 Power, safety and performance
- Hardware-level battery protection is independent from host software.
- Thermal/safety policy can override app, UX and performance profiles.
- Background work and observability must be bounded and power aware.
- Resource protection must not create unlimited or unaccounted service allocations.
- A claimed deep suspend state or energy target requires physical evidence.

### 4.3 Service and failure semantics
- Service health is not equivalent to process existence.
- Service API versions, authorization, error semantics, async job handles and state ownership remain consistent.
- Optional provider failure does not cascade into unrelated core services.
- Retry, watchdog, rollback, restore and erasure are distinct operations.
- Diagnostics failure does not block essential operations.

### 4.4 Updates, storage and lifecycle
- OS image integrity/signature, mutable data schema, firmware updates and key state are separate rollback domains.
- RAUC slot success requires a post-boot health gate.
- Mutable owner data is not assumed to roll back with an OS slot.
- Storage API durability promises must match verified filesystem/controller behavior.
- Factory reset, app deletion, backup, restore, crypto-erasure and device retirement have distinct semantics.
- Every update or migration interruption has a defined recoverable state.

### 4.5 Compliance and change
- Hardware, radio, enclosure, battery, firmware and software changes trigger safety/regulatory impact assessment.
- A module certificate is not assumed to cover the final integrated handset.
- Target region, SKU, market date and operator profile are explicit inputs to applicability.
- No architecture document establishes actual certification or conformity.

## 5. Dependency and decision sequencing

The main technical dependency chain is:

1. Product requirements and target use cases.
2. Target market, radio/operator requirements and applicable legal constraints.
3. Platform candidate screening with mandatory Linux/Yocto, driver, firmware, security and lifecycle gates.
4. Reference-board subsystem proof.
5. Hardware/antenna/battery/display/mechanical integration and risk analysis.
6. Storage, key-management, boot/update and owner-data design validation.
7. System service and UX integration.
8. Workload-based power/performance/resource budget population.
9. End-to-end reliability, usability, security and safety verification.
10. Design baseline and prototype exit review.

Important dependency edges:
- SoC/BSP/kernel determines availability of display/GPU, ISP, codec, IIO, PMIC, runtime-PM and suspend behavior.
- Modem/region/operator determines telephony, emergency-call and radio certification feasibility.
- Enclosure/antenna/battery/display determine RF, SAR, thermal, mechanical, acoustic and repairability constraints together.
- Storage controller/filesystem determines commit durability, encryption integration, update rollback and endurance.
- Root-of-trust/key provider determines unlock/recovery/repair and data-at-rest guarantees.
- Workload and battery selection determine useful resource budgets; peak benchmark figures alone are insufficient.

Do not reverse this sequence by selecting parts before the requirements and hard gates are known.

## 6. ADR consistency review

ADR status remains authoritative as listed in SPEC/decisions/README.md. At the 2026-12-30 review baseline:
- ADR-0001 through ADR-0007 and ADR-0013 through ADR-0015 are ACCEPTED.
- ADR-0008 through ADR-0012 and ADR-0016 through ADR-0030 are PROPOSED unless their individual records explicitly state otherwise.
- Proposed choices are not implementation approvals. They require owner acceptance or new validation evidence before being treated as binding.
- Hardware selections, target market, operator profile, battery, display, modem, storage medium and security coprocessor are not closed by this review.

The review does not promote any proposal to ACCEPTED. Open decisions must remain visible and be assigned to an owner and evidence-producing issue.

## 7. Traceability model

The complete traceability path is:

`Product goal → PRD/SYS/HW/SW requirement → subsystem requirement → ADR/spec/interface → implementation item → test case → execution result → evidence → release decision`

Every requirement must be:
- uniquely identified and never reused;
- assigned to one canonical source document;
- linked to its parent product/system requirement where applicable;
- connected to at least one verification method or marked explicitly as analysis/inspection/test/qualification;
- given a verification state distinct from implementation state;
- mapped to the exact source commit, build manifest, artifact digest and hardware/test environment when executed.

A test result may not satisfy two conflicting interpretations of a requirement. Derived requirements must preserve parent traceability. Duplicate or obsolete requirements are marked superseded/retired, not silently deleted or renumbered.

## 8. Architecture review checklist

A full review for a product baseline shall verify:
1. No subsystem has two competing authoritative owners for the same sensitive state.
2. No app API crosses a declared trust boundary without a broker, permission or authorization rule.
3. Every public API has versioning, errors, lifecycle/readiness and cancellation semantics.
4. Critical dependencies, failure domains and common-mode resources are mapped.
5. Failure and power interruption have explicit safe/recovery states.
6. Data commit, backup, migration, rollback and erasure semantics are consistent.
7. Power/performance budgets account for background, radio, display, media and diagnostics workloads.
8. Security, privacy, accessibility and localization are not optional afterthoughts.
9. Hardware capabilities are marked by evidence level, not assumed from marketing material.
10. Safety/legal requirements are mapped to target market, exact SKU and date.
11. Build, signing, update, SBOM, test and diagnostics evidence are reproducible and release-linked.
12. All unresolved decisions have owner, impact, resolution trigger and target gate.

## 9. Review findings at this baseline

### 9.1 Stable architectural decisions

The accepted core provides a coherent direction for product category, Linux/Yocto software foundation, hierarchical power management, defense-in-depth security, local-first single-owner data, Flatpak app sandbox baseline, brokered system services, layered audio and brokered camera/location/sensor services.

The architecture consistently favors product-level policy and brokered interfaces over direct app access to low-level subsystems. It also distinguishes logical service boundaries from process count and avoids prescribing a microservice per feature.

### 9.2 Material open items

The following are legitimate blockers to a final product design, but not reasons to invent values in documentation:
- target market, launch SKU, operator and cellular/IMS/emergency-call capability;
- SoC/board/BSP, boot ROM and bootloader, kernel branch and supported driver set;
- GPU/display/touch, modem/baseband, RF/antenna, codec/audio, camera/ISP and sensors;
- PMIC, charger, fuel gauge, battery chemistry/pack and thermal/mechanical envelope;
- storage medium/controller/filesystem and physical power-loss guarantees;
- trusted hardware/key provider and exact key hierarchy;
- final app distribution/update/support model;
- numeric performance, battery life, thermal, acoustic, durability and reliability targets;
- applicable standards editions, test labs, conformity route and supplier evidence.

### 9.3 Corrected regulatory date dependency

The RF specification's earlier RED/CRA timing was corrected in the Stage 32 integration update. Current EU timing must be checked against the exact placing-on-market date: Regulation (EU) 2026/339 repeals RED Delegated Regulation 2022/30 effective 11 December 2027; CRA Article 14 reporting applies from 11 September 2026 and the CRA's main application date is 11 December 2027. See SPEC/32 and its dated sources.

### 9.4 Evidence limitation

No physical TALKEN board, production image, modem/operator qualification, battery safety report, SAR/EMC report, certification or production manufacturing evidence is asserted by this review. A complete document set is not equivalent to a working phone.

## 10. Review outcome and exit criteria

This review may mark the **architecture documentation baseline** as coherent only when:
- all documents and ADRs are indexed and linked;
- all new requirement namespaces are registered;
- ownership and dependencies are explicit;
- known inconsistencies are corrected or recorded as open;
- no proposal has been silently promoted;
- every product-critical open decision has an owner and a future evidence gate;
- prototype scope and test evidence requirements are defined by SPEC/34.

It does not authorize hardware design freeze, production release, regulatory conformity or product launch.

## 11. Requirements

- **ARCH-001** Every architecture domain shall identify one canonical specification and owner.
- **ARCH-002** Every major cross-domain decision shall link to its ADR and source requirements.
- **ARCH-003** Accepted ADRs shall not be silently changed by a proposed document.
- **ARCH-004** Proposed decisions shall remain explicitly non-binding until accepted.
- **ARCH-005** Conflicts shall be recorded, assigned and resolved through controlled change.
- **ARCH-006** Each requirement namespace shall be registered in the specification index.
- **ARCH-007** Requirement identifiers shall remain stable and never be reused.
- **ARCH-008** Requirements shall identify parent/source rationale where applicable.
- **ARCH-009** Every requirement shall have a verification method or explicit rationale for analysis/inspection.
- **ARCH-010** Verification state shall be independent from implementation state.
- **ARCH-011** Test evidence shall identify exact source, build, artifact, hardware and environment.
- **ARCH-012** Sensitive datasets shall have one authoritative logical owner.
- **ARCH-013** Service APIs shall define version, authorization, error, lifecycle and cancellation semantics.
- **ARCH-014** App-to-system access shall respect broker and permission boundaries.
- **ARCH-015** Service/process boundaries shall account for trust, lifecycle and failure coupling.
- **ARCH-016** Critical service dependencies and common-mode resources shall be documented.
- **ARCH-017** Failure, degraded and recovery states shall be consistent across specifications.
- **ARCH-018** Retry, watchdog, reboot, rollback, restore and erase shall remain distinct actions.
- **ARCH-019** Hardware safety shall not depend solely on host software.
- **ARCH-020** Power and thermal authorities shall override non-critical performance policy.
- **ARCH-021** Performance budgets shall be workload-based and evidence-driven.
- **ARCH-022** Storage durability promises shall match target filesystem/controller evidence.
- **ARCH-023** Mutable data rollback behavior shall be explicit for every update strategy.
- **ARCH-024** BFU/AFU, key custody and recovery boundaries shall be consistent across lifecycle and service docs.
- **ARCH-025** Diagnostic signals shall preserve privacy and shall not block essential operation.
- **ARCH-026** Security, privacy, accessibility and localization requirements shall be part of integration review.
- **ARCH-027** Hardware capabilities shall be labeled by evidence level.
- **ARCH-028** A vendor claim or development-board demo shall not be treated as integrated-product validation.
- **ARCH-029** Legal applicability shall identify jurisdiction, SKU and market date.
- **ARCH-030** Standards editions and harmonised status shall be time-stamped.
- **ARCH-031** Hardware/software change impact shall include safety, security, radio, power and compliance review.
- **ARCH-032** Every open decision shall have owner, impact, evidence trigger and target gate.
- **ARCH-033** Prototype entry shall have explicit scope, test plan and stop conditions.
- **ARCH-034** Architecture documentation completion shall not be described as product qualification.
- **ARCH-035** The integration review shall be repeated after material platform or product-baseline changes.

## 12. Related work

- Issues: #162–#163, #23, #34, #143, #146 and #157–#161.
- Canonical records: SPEC/README.md and SPEC/decisions/README.md.
- Next: SPEC/34 — Prototype Readiness and Architecture Baseline.


## 13. Open-decision accountability

The complete initial decision register, responsible role, evidence needed and target prototype gate is maintained in [34 — Prototype Readiness](34-prototype-readiness-and-architecture-baseline.md), Section 13. The architecture review shall not close a decision merely because its issue exists. In particular, P0 software work can proceed now, while market/operator assumptions, platform qualification, key hardware, battery safety and integrated RF/telephony remain evidence-gated.

At this baseline, the consistency/index work is represented by Issues [#162](https://github.com/medishen/Talken/issues/162), [#163](https://github.com/medishen/Talken/issues/163) and [#165](https://github.com/medishen/Talken/issues/165). These remain OPEN until reviewed and accepted; this document is not a completed independent external architecture audit.
