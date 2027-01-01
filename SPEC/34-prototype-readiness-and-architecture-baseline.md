# 34 — Prototype Readiness and Architecture Baseline

- Status: Draft
- Architecture decision: [ADR-0031 — Prototype Entry, Evidence and Exit Gates](decisions/ADR-0031-prototype-entry-and-exit-gates.md) (PROPOSED)
- Requirement namespace: `PROT-xxx`
- Baseline review: 2026-12-30
- Depends on: SPEC/00–33 and ADR-0001–ADR-0030
- Supersedes: none

## 1. Purpose

This document defines when TALKEN may move from architecture documentation into implementation prototypes, what each prototype stage must prove, what it must not claim, and the evidence required to advance. It turns the current specification into a gated engineering program rather than treating a large document set as proof that the phone is already buildable.

A prototype is an instrument for reducing risk. It is not a miniature production device by default. Software-only, development-board, integrated engineering handset and production-validation prototypes prove different things. Their evidence must never be conflated.

## 2. Current baseline state

At the 2026-12-30 review:
- 34 numbered subsystem/system specifications (SPEC/01–34) are indexed or being indexed in this repository.
- ADR-0001–ADR-0007 and ADR-0013–ADR-0015 are ACCEPTED.
- ADR-0008–ADR-0012 and ADR-0016–ADR-0031 remain PROPOSED unless an individual ADR explicitly says otherwise.
- Product direction is Smart Phone.
- The accepted software direction is Linux LTS + Yocto/OpenEmbedded with the service, UI, app, security, audio, camera and sensor architecture recorded in the accepted ADRs.
- Concrete SoC, modem, RF, battery, PMIC, storage, display, camera, audio hardware, target operator and launch market are not selected.
- Numeric product-level performance, battery-life, thermal, reliability and durability targets are not finalized.
- No production handset, certification or hardware qualification is claimed by this documentation baseline.

The documentation baseline is therefore a **candidate architecture baseline for prototype planning**, not a design freeze or production baseline. Proposed ADRs require explicit acceptance or superseding decisions before they become binding implementation constraints.

### Post-audit G0 disposition (2026-12-30)

The internal cross-spec review and its findings are recorded in [33 — Architecture Integration and Consistency Review](33-architecture-integration-and-consistency-review.md), Section 9.5.

- The relative Markdown-link check across SPEC/00–34, ADR-0001–0031 and both primary indexes found no broken links in the checked set.
- ADR-0001–ADR-0031 files are present and their status labels match the decision index; PROPOSED ADRs remain non-binding.
- Duplicate normative definitions were removed: PWR-018..PWR-032 now have SPEC/06 as their sole canonical definition, and the repeated HW-001..HW-004 / HW-010..HW-013 entries in SPEC/04's summary were converted to a non-normative coverage map. A machine-assisted scan of normative bullet/table requirement definitions across SPEC/00–34 found no remaining repeated identifier.
- **G0 is NOT PASSED (BLOCKED).** ADR-0031 remains PROPOSED and Issue #164 is open, so the prototype tiers and gate charter have not received explicit approval. Section 14 now defines a proposed decision-authority model, the dependency/impact/closure map for OPN-001..OPN-018 and a named-assignee protocol. Issue #165 remains open because no Product Owner, Architecture Decision Authority or qualified maintainers have been formally named/assigned.
- A deterministic local validator, canonical D-Bus contract checks and documentation-only GitHub Actions workflow are active under #163. The earlier successful run [#186](https://github.com/medishen/Talken/actions/runs/52832862396) recorded its then-current snapshot: 72 Markdown files, 585 relative links, 768 requirement definitions, 42 namespaces, 31 ADR entries, 89 same-repository Issue/PR references and 123 passing unit/static tests. The current 2027-01-01 repository snapshot contains 811 requirement definitions; `tests/traceability.csv` has 33 rows and maps 19 unique IDs, leaving 792 unmapped. The exact gap register and priority queue are regenerated from the canonical inventory. Planned scenarios are not executed test evidence. Issue #163 remains open for broader mappings, runtime tests and retained evidence. Structural automation does not replace semantic review.
- **P0 has not started.** The inspected repository contains no pinned Yocto manifest, TALKEN product build layer/scripts, bootable QEMU image, or P0 execution evidence. Track implementation under Issue #166.
- P0 does not require final phone hardware selection, but it must start under an explicitly approved prototype charter and preserve all hardware-dependent NOT VERIFIED statements.

Accordingly, this document remains a draft candidate baseline. Do not mark G0 passed, accept ADR-0031 implicitly, or describe TALKEN as buildable/bootable until the relevant approvals and retained evidence exist.


## 3. Prototype levels

### P0 — Host and emulated software integration

Purpose: validate architecture contracts and the first reproducible software integration loop before a target board is selected.

Candidate environment: developer workstation, cross-build container/build worker, QEMU or other suitable emulation. This is a software engineering environment only.

Minimum scope:
- pinned Yocto/OpenEmbedded build inputs and reproducible build recipe;
- kernel/userspace image boot in the supported emulator or host environment;
- systemd service lifecycle and D-Bus service contracts;
- Qt/Wayland shell and interaction prototypes at the level supported by emulation;
- owner identity/authentication and permission/portal API prototypes;
- Flatpak/runtime compatibility experiments;
- structured observability, test harness and artifact provenance;
- service restart, failure injection, storage transaction and update-workflow simulation.

P0 proves buildability and selected software contracts. It does NOT prove physical boot firmware, secure element/TEE, touch/display, cellular telephony, audio acoustics, camera ISP, RF, battery, charging safety, physical suspend, thermal behavior, or flash-controller durability.

### P1 — Candidate development-platform bring-up

Purpose: prove a candidate SoC/BSP/kernel/firmware and critical Linux subsystem paths on actual development hardware.

Entry conditions:
- candidate market/region assumptions are declared for the experiment;
- candidate platform passed mandatory INTG gates for the experiment's intended scope;
- exact board revision, BSP, kernel, firmware, licenses and known limitations are recorded;
- development-board use and test procedures are safe and permitted;
- a platform evaluation ADR is approved for the selected experiment, without implying production hardware selection.

Minimum scope:
- boot chain and verified boot behavior as supported by board;
- maintained kernel/BSP and reproducible Yocto image;
- storage mount/encryption and power-loss semantics appropriate to the test device;
- DRM/KMS + Wayland + Qt Quick + input where supported;
- Wi-Fi/Bluetooth/network path as applicable;
- modem/network/voice feasibility on the actual module and supported operator/lab setup;
- ALSA/ASoC, PipeWire/WirePlumber and call-audio path where supported;
- camera/ISP/libcamera or justified maintained alternative;
- sensor/IIO/GNSS interfaces where supported;
- runtime PM, suspend/resume, wake sources, thermal and power measurement;
- RAUC update, post-boot health and rollback on the development platform.

P1 is not an integrated handset. A carrier/module demo is not proof of final antenna, RF exposure, SAR, certification or commercial operator approval.

### P2 — Integrated engineering handset prototype

Purpose: evaluate the complete physical phone architecture in an integrated board, enclosure, battery, display, antennas, acoustic path and firmware/software system.

Entry conditions:
- target-market/region strategy is sufficiently defined to select required radio and compliance assumptions;
- candidate platform is selected through an accepted ADR and evidence review;
- electrical, battery, RF, thermal, mechanical and manufacturing reviews approve the prototype design;
- safety analysis identifies controlled test limits and lab procedures;
- board and enclosure revision, component provenance and firmware are traceable.

Minimum scope, adjusted to the intended first SKU:
- secure boot and owner setup/unlock flow;
- integrated display, touch, shell, buttons and accessible fallback inputs;
- battery/charging path, independent cell/pack protection and battery-state reporting;
- cellular registration and voice-call path, including call audio and supported operator profile;
- network connectivity and messaging path where supported;
- audio capture/playback and microphone privacy controls;
- camera capture and media storage if included in first SKU;
- GNSS/location/sensor paths if included in first SKU;
- suspend/resume, screen-off idle and wake behavior;
- update/recovery, boot-failure, storage-full and power-interruption handling;
- thermal, RF, acoustic, mechanical, ingress, repair and serviceability evaluation;
- reproducible build, SBOM, provenance, signed test artifacts and diagnostic export.

Emergency services must never be tested by casually placing live emergency calls. Emergency-call validation requires coordination with the relevant operator, regulator/lab and permitted test procedures. Prototype call success in one country/operator is not universal emergency-service capability.

### P3 — Design verification / production-intent validation

Purpose: demonstrate that the production-intent design and processes meet approved product, regulatory, safety, reliability, serviceability and quality requirements.

P3 requires a defined manufacturing plan, representative production-intent hardware/software, approved suppliers, calibrated fixtures, test coverage, release signing and quality controls. It includes regulatory/conformity activities, production test, operator approvals, reliability/aging, repair, field update and post-market readiness.

P3 is outside the present documentation-completion milestone. It is not started merely by reaching P2.

## 4. Prototype product boundary

The prototype scope shall be controlled by a release-specific capability matrix. Every feature is tagged:
- required to prove the current milestone;
- included but non-blocking;
- optional experiment;
- deferred;
- not supported;
- hardware-/market-dependent.

A feature marked optional/deferred must not be allowed to block a milestone unless it is a dependency of a required capability. Conversely, a required capability cannot be declared complete through a mock UI or stub provider if it is intended to validate the real end-to-end path.

For the first integrated handset, the minimum product definition should be a useful phone, not merely a Linux handheld: local owner setup/unlock, responsive shell and touch, safe charging/power management, cellular service and voice calling for the target market, reliable call audio, local contacts/call state, connectivity, signed update/recovery and bounded diagnostics. Messaging, camera, GNSS, sensors and app catalog scope should be set from user requirements and hardware feasibility; their inclusion must be explicit.

## 5. Entry gates

### Gate G0 — Documentation baseline review

Required:
- SPEC/README and ADR index complete and link-valid;
- domain ownership and cross-domain invariants reviewed under SPEC/33;
- all newly introduced requirement namespaces registered;
- every proposed/open ADR clearly labeled;
- known product-critical unknowns have an owner, issue, impact and resolution trigger;
- Stage 26 test evidence framework and initial workload catalogue exist;
- prototype levels and evidence boundaries are accepted.

G0 permits prototype planning and P0 work. It does not permit hardware selection or product claims.

### Gate G1 — Experiment market and platform assumptions

Required:
- experiment purpose and product/market assumptions documented;
- radio/operator capabilities needed for the experiment identified;
- candidate platform evidence matrix completed to the required level;
- mandatory platform blockers reviewed;
- firmware licensing/redistribution and support constraints documented;
- platform experiment ADR approved;
- safety risks and test limits reviewed.

G1 permits using a chosen candidate development platform for the declared experiment, not final production component selection.

### Gate G2 — Reproducible platform bring-up

Required:
- pinned Yocto inputs, source mirrors and build configuration;
- reproducible or explainably controlled build evidence;
- artifact digest, SBOM and provenance;
- repeatable boot on exact board revision;
- kernel/BSP/firmware inventory and license review;
- test reports tied to exact artifacts and environment;
- recovery from failed build/flash/boot.

G2 permits subsystem integration work on that platform.

### Gate G3 — Core phone software vertical slice

Required:
- local owner enrollment and unlock with security boundaries;
- shell/display/input vertical path appropriate to platform;
- D-Bus/portal permissions and service contracts;
- one complete user-facing workflow across service boundaries;
- service failure/restart/recovery and observability path;
- persistent-data transaction and restore test;
- app sandbox/runtime evidence for selected app model;
- power-aware background behavior and performance workload baselines.

G3 proves core software architecture feasibility, not radio or battery certification.

### Gate G4 — Integrated engineering handset

Required:
- accepted platform and board/enclosure revisions;
- integrated battery, charging, display, input, modem, antennas and audio path;
- supported cellular call and data paths for the declared test market/operator or lab simulation boundary;
- safe and repeatable boot, suspend/resume, update/recovery and data migration;
- representative workload power, thermal and resource measurements;
- required accessibility, RTL/localization, privacy and permission workflows;
- FMEA/hazard log updated from hardware test;
- controlled RF, acoustic, mechanical, battery and thermal test evidence;
- no unresolved critical safety/security/data-integrity failure.

G4 permits engineering evaluation and design iteration, not market release.

### Gate G5 — Product qualification and release readiness

Requires full product-specific conformity, safety and regulatory evidence; production-intent manufacturing controls; signed release process; security support and vulnerability response; repair/spare parts; recovery and RMA; field update; customer support and post-market surveillance. Quantitative acceptance thresholds must be approved and evidenced. G5 is not implied by P2.

## 6. Mandatory release blockers

The following conditions block progression to the next gate:
- unresolved critical battery, electrical, thermal, RF-exposure or mechanical safety risk;
- verified-boot/key/recovery bypass or unauthorized owner-data exposure;
- corruption or silent loss of authoritative owner data in a critical workflow;
- a critical service failure that causes uncontrolled retry/reboot loop or breaks essential recovery;
- failed or unverifiable production signing/update trust;
- missing licensing/redistribution rights for essential proprietary firmware/software;
- mandatory platform feature without maintained driver/firmware support path;
- untested assumptions presented as verified evidence;
- no clear owner or safe method for a destructive/high-risk test.

A blocker can be closed only by evidence, a new accepted design decision with approved residual risk where legitimate, or a formally narrowed product capability/market scope. Renaming a blocker or moving it to a later milestone does not close it.

## 7. Prototype evidence package

Each milestone produces a traceable package:
- milestone charter and capability matrix;
- product/system/subsystem requirements in scope;
- approved ADRs and deviations;
- board, BOM, schematic, enclosure and revision identity where applicable;
- kernel, BSP, firmware, Yocto manifest, image and app versions;
- SBOM, build provenance, signing identity and artifact digests;
- test cases, execution results, logs and minimized diagnostic bundles;
- power/thermal/RF/acoustic/mechanical instruments and calibration where applicable;
- known defects, risks, waivers, blocked tests and evidence limitations;
- owner approval and next-gate recommendation.

A test status must be one of planned, implemented, executed, passed, failed, blocked, skipped, inconclusive, waived or not applicable. A skipped/blocked/inconclusive test is never a pass. A waiver has owner, scope, rationale, mitigation, expiration/review date and affected artifact/configuration.

## 8. Proposed implementation sequence after documentation baseline

1. Close G0 review findings and register the remaining OPEN decisions.
2. Select an experiment market/operator assumption and define the first essential phone workflows.
3. Build the candidate-platform matrix and shortlist; reject unsupported mandatory paths early.
4. Prepare the P0 backlog, work-package dependencies and evidence contracts while G0 is pending; begin P0 implementation only after the G0 baseline and entry authority are explicitly approved. After G0, P0 may run in parallel with G1 market/platform evidence work.
5. Run P1 on candidate development hardware; prove the kernel/BSP and critical Linux subsystem paths.
6. Update architecture requirements with measured hardware evidence; accept platform-specific ADRs.
7. Design and review integrated PCB, RF, battery, enclosure, thermal and acoustic system.
8. Build P2 and execute controlled HIL, reliability, privacy, accessibility and performance workloads.
9. Revisit open decisions and product scope using prototype evidence.
10. Only then plan P3 product qualification and production readiness.

After G0 is accepted, P0 implementation can proceed without waiting for SoC selection. Before G0, only planning, specification and non-executing preparation are authorized. P0 host/emulator evidence does not satisfy G2: G2 explicitly requires repeatable boot on the exact candidate board revision. P1 requires an approved experiment platform. P2 requires integrated hardware/safety and regional assumptions. P3 requires production-intent design and a conformity plan.

## 9. Decision and change control

Every prototype deviation records:
- affected requirements and ADRs;
- reason and alternative considered;
- whether the deviation is temporary or permanent;
- user/product/security/safety/privacy/power/maintenance impact;
- evidence required to accept or remove the deviation;
- owner and review/expiry milestone.

A prototype shortcut must not quietly become production architecture. Temporary debug interfaces, unsigned test keys, permissive SELinux policies, app sandbox relaxations, mocked hardware services and placeholder radio behavior must be explicitly confined to a development configuration and demonstrably absent/locked in production.

## 10. Requirements

- **PROT-001** Prototype work shall use explicit P0–P3 levels and G0–G5 gates.
- **PROT-002** Every prototype milestone shall declare purpose, scope, non-goals and evidence boundary.
- **PROT-003** Host/emulation evidence shall not be represented as physical-device validation.
- **PROT-004** Prototype capability states shall distinguish required, optional, deferred, unsupported and hardware-dependent.
- **PROT-005** G0 shall verify documentation indexes, ownership, traceability and open-decision assignment.
- **PROT-006** G1 shall declare experiment market/operator assumptions and platform candidate evidence.
- **PROT-007** G1 shall require review of mandatory platform blockers and licensing constraints.
- **PROT-008** G2 shall produce pinned, reproducible or explainably controlled Yocto build evidence.
- **PROT-009** G2 shall bind test results to board, BSP, kernel, firmware and artifact digest.
- **PROT-010** G2 shall validate repeatable boot and recovery from failed flash/boot.
- **PROT-011** G3 shall demonstrate owner setup/unlock and required security boundaries.
- **PROT-012** G3 shall demonstrate a complete service-to-user workflow, not only isolated daemons.
- **PROT-013** G3 shall demonstrate permission/broker and app isolation behavior.
- **PROT-014** G3 shall exercise service restart, dependency loss and degraded-mode recovery.
- **PROT-015** G3 shall verify durable data commit and a recoverable restore path.
- **PROT-016** G3 shall include workload-based responsiveness/resource/energy methodology.
- **PROT-017** G4 shall use traceable integrated board, enclosure, battery, display and RF revisions.
- **PROT-018** G4 shall prove cellular and call-audio feasibility for the declared market/operator scope.
- **PROT-019** Emergency-call testing shall use approved operator/lab procedures, not casual live calls.
- **PROT-020** G4 shall verify charge, battery protection, suspend/resume and wake behavior on hardware.
- **PROT-021** G4 shall include the required privacy, accessibility and localization workflows.
- **PROT-022** G4 shall complete representative physical power and thermal measurements.
- **PROT-023** G4 shall exercise update, recovery, rollback and power-interruption behavior.
- **PROT-024** G4 shall update hazard analysis and demonstrate no unresolved critical safety risk.
- **PROT-025** P3 shall require production-intent hardware, suppliers and manufacturing controls.
- **PROT-026** P3 shall require market-specific conformity and safety evidence.
- **PROT-027** Critical safety, security, owner-data and trust failures shall block gate progression.
- **PROT-028** No unverified or skipped test shall be represented as passed.
- **PROT-029** Every waiver shall have owner, rationale, mitigation, expiry and artifact scope.
- **PROT-030** Prototype shortcuts shall be confined to development configurations.
- **PROT-031** Production signing keys and production credentials shall not be exposed to prototype workers.
- **PROT-032** Every milestone shall publish an evidence package and known-issues register.
- **PROT-033** Every accepted deviation shall trace to requirements, ADRs and review date.
- **PROT-034** Hardware/market selections shall be based on mandatory gates and evidence, not premature scoring.
- **PROT-035** Documentation baseline completion shall not be represented as design freeze, certification or product release.

## 11. Open decisions and immediate blockers

- First launch market/operator and emergency-call requirement set.
- P0 build host/worker and pinned Yocto release/layer set.
- Candidate development platform shortlist and vendor access.
- First mandatory v1 hardware feature set: modem/voice, display/input, audio, camera, GNSS/sensors and connectivity.
- Numeric workload, latency, memory, energy, thermal, acoustic, durability and reliability acceptance thresholds.
- Product enclosure, battery repairability, target thickness/weight and service model.
- Trusted hardware/key provider and exact key hierarchy.
- Conformity route, qualified labs and manufacturer/economic-operator responsibilities.

These are not to be silently guessed. They become owned tasks in the issue tracker and are resolved when the required market, hardware, supplier or prototype evidence exists.

## 12. Related work

- Issues: #23, #143, #146, #157–#166.
- Related specifications: SPEC/25–33.
- Related ADRs: ADR-0022–ADR-0030.


## 13. Initial open-decision and risk register

The following register is the initial accountable backlog at the 2026-12-30 documentation baseline. `OPEN` means the question is not resolved; an issue being created does not mean the underlying engineering work is complete. Responsible entries identify the role that should own the result; they are not claims that a person has already been assigned.

| ID | Open decision / risk | Accountable role | Evidence needed to close | Target gate | Canonical work |
|---|---|---|---|---|---|
| OPN-001 | Initial launch market, manufacturer role, radio/operator profile and v1 legal scope | Product/market owner | Market decision, operator capability matrix, current legal applicability and emergency-call requirements | G1 | [#60](https://github.com/medishen/Talken/issues/60), [#159](https://github.com/medishen/Talken/issues/159) |
| OPN-002 | Candidate SoC, board, BSP and kernel support | Platform integration owner | E0–E6 platform matrix, kernel/BSP maintenance, driver and firmware evidence, mandatory gate results | G1 | [#157](https://github.com/medishen/Talken/issues/157), [#158](https://github.com/medishen/Talken/issues/158) |
| OPN-003 | Modem/baseband, voice/IMS, SIM/eSIM, radio bands and antenna/RF design | Connectivity/RF owner | Target operator/lab evidence, supported modem control path, final antenna and radio test plan | G1–G4 | [#60](https://github.com/medishen/Talken/issues/60), [#88](https://github.com/medishen/Talken/issues/88), [#157](https://github.com/medishen/Talken/issues/157) |
| OPN-004 | Boot root of trust, TEE/SE/RPMB and production key hierarchy | Security/platform owner | Candidate boot chain, provisioning and rollback proof, key lifecycle/RMA analysis | G1–G3 | [#30](https://github.com/medishen/Talken/issues/30), [#115](https://github.com/medishen/Talken/issues/115), [#116](https://github.com/medishen/Talken/issues/116), [#117](https://github.com/medishen/Talken/issues/117) |
| OPN-005 | Display/GPU/touch controller and complete Wayland/Qt Quick path | Display/input owner | Maintained driver and firmware, compositor/input integration, power and accessibility evidence | P1–G3 | [#157](https://github.com/medishen/Talken/issues/157), [#158](https://github.com/medishen/Talken/issues/158) |
| OPN-006 | PMIC, charger, cell/pack, fuel gauge, battery access and thermal/mechanical envelope | Power/battery/mechanical owner | Schematics, protection analysis, cell evidence, thermal and charging tests, repairability/legal review | G1–G4 | [#80](https://github.com/medishen/Talken/issues/80), [#83](https://github.com/medishen/Talken/issues/83), [#161](https://github.com/medishen/Talken/issues/161) |
| OPN-007 | Storage media/controller, filesystem, mount policy, key integration and endurance | Storage/platform owner | Candidate-media durability, flush/cache, power-cut, fscrypt, repair and endurance tests | P1–G3 | [#155](https://github.com/medishen/Talken/issues/155), [#156](https://github.com/medishen/Talken/issues/156) |
| OPN-008 | Per-service database and durable commit implementation | System-services/data owners | Per-domain API and schema contracts, transaction crash tests, idempotency and migration evidence | G3 | [#51](https://github.com/medishen/Talken/issues/51), [#156](https://github.com/medishen/Talken/issues/156) |
| OPN-009 | Audio codec/amp, microphone/speaker topology and modem call-audio transport | Audio/telephony owner | ASoC/BSP proof, complete call path, acoustic/privacy/power test evidence | P1–G4 | [#90](https://github.com/medishen/Talken/issues/90), [#91](https://github.com/medishen/Talken/issues/91), [#92](https://github.com/medishen/Talken/issues/92) |
| OPN-010 | Camera/ISP/sensor/optics and maintained capture pipeline | Camera owner | Exact sensor/ISP/driver/firmware and libcamera or justified alternative, privacy/power/thermal evidence | P1–G4 | [#96](https://github.com/medishen/Talken/issues/96), [#97](https://github.com/medishen/Talken/issues/97) |
| OPN-011 | GNSS, sensor selection, antenna and location-provider stack | Sensor/location owner | Linux provider support, calibration/provenance, suspend and energy evidence | P1–G4 | [#108](https://github.com/medishen/Talken/issues/108), [#109](https://github.com/medishen/Talken/issues/109) |
| OPN-012 | Numeric performance, memory, energy, thermal and endurance budgets | Performance/power owner | Representative workload results, repeatability, uncertainty and owner-approved targets | G3–G4 | [#153](https://github.com/medishen/Talken/issues/153), [#154](https://github.com/medishen/Talken/issues/154) |
| OPN-013 | Watchdog hardware, reset-cause reporting, service restart and boot-attempt policy | Reliability/platform owner | Candidate driver/reset semantics, fault-injection and RAUC post-boot health evidence | P1–G3 | [#151](https://github.com/medishen/Talken/issues/151), [#152](https://github.com/medishen/Talken/issues/152) |
| OPN-014 | Failure recovery and end-to-end fault regression coverage | Reliability/QA owner | Test cases for service, provider, storage, power, update, BFU/AFU and recovery paths | P0–G4 | [#146](https://github.com/medishen/Talken/issues/146), [#152](https://github.com/medishen/Talken/issues/152) |
| OPN-015 | Accessibility, RTL/localization, input methods and permission UX on final device | UX/accessibility owner | Semantic UI, assistive technology, RTL, IME, workflow and power tests | G3–G4 | [#129](https://github.com/medishen/Talken/issues/129), [#133](https://github.com/medishen/Talken/issues/133), [#134](https://github.com/medishen/Talken/issues/134) |
| OPN-016 | Vulnerability reporting, update-support period, repair information and post-market process | Security/product compliance owner | Market/date-specific legal assessment, supplier and support commitments, incident workflow | G1–G5 | [#159](https://github.com/medishen/Talken/issues/159), [#160](https://github.com/medishen/Talken/issues/160), [#161](https://github.com/medishen/Talken/issues/161) |
| OPN-017 | Build worker, pinned Yocto release/layers, SBOM, provenance and production signing isolation | Build/release owner | Reproducible build loop, license/SBOM evidence, isolated signing and release promotion | P0–G2 | [#139](https://github.com/medishen/Talken/issues/139), [#140](https://github.com/medishen/Talken/issues/140), [#141](https://github.com/medishen/Talken/issues/141), [#142](https://github.com/medishen/Talken/issues/142), [#166](https://github.com/medishen/Talken/issues/166) |
| OPN-018 | Cross-spec review and automated consistency/traceability checks | Architecture/QA owner | Reviewed findings register, link/ID/ADR consistency checks and G0 disposition | G0 | [#162](https://github.com/medishen/Talken/issues/162), [#163](https://github.com/medishen/Talken/issues/163), [#165](https://github.com/medishen/Talken/issues/165) |

### Immediate work that can proceed now

- **P0 planning:** prepare the work breakdown, review dependencies and specify test/evidence contracts through #166 and #23. This planning may proceed while G0 approval is pending; it does not authorize product builds, image execution or P0 test claims.
- **G0 approval:** obtain explicit prototype-charter approval in #164 and named decision authority/maintainer disposition in #165. Only after G0 is recorded as passed may P0 implementation begin.
- **After G0:** start the pinned build, harness, service-contract, shell and vertical-slice work packages in Section 15. This work does not wait for final SoC/modem/battery/display/camera selection.
- **Evidence boundary:** P0 host/QEMU results do not prove physical display/input, RF, modem/voice, battery/charging, acoustic/audio, camera/ISP, GNSS, thermal, deep suspend or flash-controller durability. P0 does not pass G2, which requires boot on an exact candidate board revision.
- **Do not start P2** until G1 platform/market assumptions and safety design review are approved.

The accountable role must be assigned in GitHub before a work item is treated as actively owned. If the role is not staffed, record that as an explicit project risk rather than assigning a fictitious owner.


## 14. Decision accountability, authority and disposition protocol

- Status: **PROPOSED — requires project-owner approval**
- Scope: OPN-001..OPN-018 and G0 accountability
- Current baseline: role-level responsibility is documented; individual staffing and decision authority are not yet ratified.

This section turns the open-decision register into an executable ownership and decision process. It does not appoint people, accept product risks, approve ADRs, or change G0 status.

### 14.1 Role, assignee, reviewer and approver are different

TALKEN shall distinguish four responsibilities:

1. **Accountable role:** the engineering or product discipline responsible for producing a decision and its evidence. This is what the current OPN register identifies.
2. **Named assignee:** the actual maintainer accountable for moving the canonical GitHub issue, coordinating contributors and publishing the result. A role label alone is not an assignee.
3. **Technical reviewer:** a competent reviewer who checks the evidence, assumptions, alternatives, cross-domain effects and verification limits.
4. **Decision approver:** the person or explicitly delegated authority permitted to accept the product trade-off or approve the relevant ADR/gate.

One individual may cover more than one role only when capacity and conflict-of-interest implications are explicit. Safety, regulatory and security-critical decisions MUST receive review appropriate to their risk; a person merely implementing a subsystem must not be treated as independent qualification evidence.

### 14.2 Proposed decision-authority model

The following separation is proposed and remains non-binding until accepted by the project owner.

| Decision class | Proposal/evidence lead | Required review | Approval authority proposed |
|---|---|---|---|
| Product direction, v1 scope, market, user priorities | Product/market owner | Architecture and relevant domain owners | TALKEN Product Owner |
| Cross-domain architecture, service/API boundaries, requirement ownership | Architecture maintainer | Affected domain owners and QA | TALKEN Architecture Decision Authority |
| SoC, BSP, kernel, firmware and platform experiment | Platform integration owner | Security, power, display, connectivity and build owners as applicable | Product Owner after architecture and evidence review |
| Modem, RF, operator and emergency-call capability | Connectivity/RF owner | Platform, safety/compliance and qualified operator/lab parties | Product Owner for product scope; external/market approval where legally required |
| Battery, charging, thermal, electrical and mechanical safety | Power/battery/mechanical owner | Qualified safety reviewer, supplier evidence and approved lab as applicable | Product Owner may accept product scope only; cannot waive law or replace required conformity assessment |
| Trusted boot, key custody, BFU/AFU and security boundaries | Security/platform owner | Independent security review and platform evidence | Security decision authority designated by project; product approval for residual product risk |
| Verification plan, test evidence, release gate | QA/verification owner | Relevant subsystem owner and independent review for critical claims | Named gate authority under the approved prototype charter |
| Regulatory applicability, conformity and post-market obligations | Product compliance owner | Qualified legal/regulatory specialist and notified/approved lab where applicable | Manufacturer/economic-operator authority as determined for the target market |

The roles TALKEN Product Owner, TALKEN Architecture Decision Authority, security decision authority and named gate authority have not yet been assigned to named people. Their existence in this proposal is not evidence that these authorities are staffed.

### 14.3 OPN dependency, impact and closure map

| OPN | Accountable role from Section 13 | Critical prerequisite / dependency | Impact while unresolved | Closure trigger and required evidence |
|---|---|---|---|---|
| OPN-001 | Product/market owner | Explicit v1 product scope, intended launch markets, manufacturer/economic-operator role | Radio/operator, legal, emergency-calling and product-qualification assumptions cannot be finalized | Product Owner records market/SKU/manufacturer assumptions; compliance review provides dated applicability and operator capability evidence |
| OPN-002 | Platform integration owner | OPN-001 experiment/market assumptions; supportable candidate board and vendor BSP evidence | P1 cannot select a defensible development platform | Completed E0–E6 platform matrix, kernel/BSP maintenance record, driver/firmware/licensing evidence and approved experiment ADR |
| OPN-003 | Connectivity/RF owner | OPN-001 market/operator requirements and OPN-002 platform/modem interfaces | Commercial cellular/voice capability, antenna design and RF validation remain unproven | Modem control/voice path evidence, band/operator matrix, RF/antenna plan and approved lab/operator test procedures |
| OPN-004 | Security/platform owner | OPN-002 SoC boot-chain capabilities; provisioning and manufacturing model | Production trust, hardware-backed key storage and device lifecycle claims remain open | Boot-chain and rollback evidence, key hierarchy, provisioning/RMA/revocation analysis and security review |
| OPN-005 | Display/input owner | OPN-002 SoC GPU/display/input support and candidate panel/controller | Physical UI responsiveness, touch and accessibility cannot be qualified | Maintained driver/firmware evidence and integrated compositor/input/power/accessibility test results on the named board |
| OPN-006 | Power/battery/mechanical owner | Candidate board power tree, battery/charger/PMIC supplier data, enclosure and thermal constraints | Safe charging, battery life, thermal limits and physical serviceability remain unproven | Protection and charging analyses, approved cell/pack evidence, power-path/thermal tests, mechanical/service review and applicable market evidence |
| OPN-007 | Storage/platform owner | OPN-002 storage controller/media; OPN-004 key custody and encryption interfaces | Durability, encryption, recovery and update persistence cannot be claimed | Candidate-media/controller characterization, flush/power-cut/endurance/repair tests, mount/encryption and recovery evidence |
| OPN-008 | System-services/data owners | OPN-007 persistence semantics and authoritative service/data ownership contracts | Contacts, messages, call history and other persistent records may not meet durability/migration expectations | Per-domain store/schema/transaction contracts, crash-interruption/idempotency/migration tests and owner-reviewed recovery behavior |
| OPN-009 | Audio/telephony owner | OPN-002 SoC/codec/BSP; OPN-003 modem call-audio path | Voice calling cannot be demonstrated as an end-to-end usable phone workflow | Host/modem audio transport evidence, ASoC/codec integration, acoustics, privacy, power and call workflow tests |
| OPN-010 | Camera owner | OPN-002 ISP/driver support and selected camera sensor/optics | Camera feature scope and image quality/power claims remain unverified | Exact sensor/ISP/driver/firmware support and capture pipeline tests, with privacy, thermal and power evidence |
| OPN-011 | Sensor/location owner | OPN-002 supported IIO/GNSS paths, selected sensors and antenna placement | Location, sensor availability, accuracy and suspend/power behavior remain unverified | Provider and hardware inventory, provenance/calibration evidence, permissions and suspend/energy tests |
| OPN-012 | Performance/power owner | Representative product workloads, OPN-002 hardware and OPN-006 thermal/power envelope | Numeric RAM, latency, responsiveness, battery and thermal budgets cannot be approved | Reproducible workload suite, measured distributions/uncertainty, thermal and power data, and explicit Product Owner approval of thresholds |
| OPN-013 | Reliability/platform owner | P0 service supervision first; hardware watchdog/reset semantics require OPN-002 | Software recovery policy can be prototyped, but hardware reset guarantees remain unknown | Service/boot-loop/fault-injection evidence in P0, then target watchdog driver/reset/RAUC health evidence on P1 hardware |
| OPN-014 | Reliability/QA owner | P0 test harness, OPN-008 persistence, OPN-013 supervision and security/lifecycle contracts | End-to-end recovery and data integrity claims remain unverified | Versioned test cases covering service/provider/storage/update/BFU-AFU/power failure, executed results and retained evidence for each target level |
| OPN-015 | UX/accessibility owner | UI shell, locale/font/IME direction, permission/service APIs and target input hardware | Core workflows may be inaccessible or incomplete on the integrated device | Semantic UI and assistive-technology tests, RTL/localization/IME, alternative input, permission UX and representative workflow evidence |
| OPN-016 | Security/product compliance owner | OPN-001 market/manufacturer role, supplier commitments, security support policy | Support-period, vulnerability-reporting, repair and post-market claims cannot be set | Market/date-specific legal review, incident/disclosure process, supplier/support commitments and approved repair information |
| OPN-017 | Build/release owner | Host build environment and pinned upstream/layer inputs; production signing remains isolated | P0 cannot produce a reproducible, traceable software image or trustworthy release artifacts | Pinned manifest/layers/source mirrors, repeatable build evidence, SBOM/provenance, license records and protected signing/promotion design |
| OPN-018 | Architecture/QA owner | SPEC/33 audit; active validator; P0 test portfolio for meaningful test traceability | Structural checks are active, but full requirement-to-test verification coverage is not established | Validator and issue URL checks remain green; each applicable requirement gains a real test/analysis mapping or reviewed deferred/not-applicable disposition with evidence |

### 14.4 Assignment protocol

For every canonical issue linked from OPN-001..OPN-018:

- Assign one named accountable maintainer before treating the work as actively staffed. Contributors may be added without diluting the single accountable owner.
- Record the actual assignee in GitHub; keep the OPN role in this specification as the responsibility boundary.
- If no qualified maintainer is available, mark the item **UNSTAFFED** in its issue and identify the impact, blocking gate, required competence and escalation/acceptance authority. Do not silently leave a role label as if it were a person.
- Set a review trigger based on a dependency or milestone (for example, before G1 platform selection), not an invented calendar deadline.
- Record the decision, rejected alternatives, evidence and residual risk in the canonical ADR/specification. Close the issue only when its acceptance criteria and evidence are met.
- Changes to an accepted ADR require the repository's normal superseding-ADR/change-control process; assignment or issue closure does not itself approve a technical decision.

### 14.5 G0 accountability disposition

| Gate finding | Current state | Required action |
|---|---|---|
| G0-001 — duplicate requirement ownership | RESOLVED | Keep one canonical definition per requirement ID |
| G0-002 — local documentation links | PASS in the audited set; automated on relevant changes | Maintain the structural CI check |
| G0-003 — ADR file/index/status consistency | PASS in the audited set; automated | Keep ADR status/index changes in the same reviewed change |
| G0-004 — prototype charter approval | BLOCKED | Product Owner must explicitly approve or revise ADR-0031 / #164 |
| G0-005 — actual human ownership | BLOCKED | Name the Product Owner/decision authorities and assign named maintainers to canonical issues, or record accepted UNSTAFFED risks |
| G0-006 — validator and traceability | PARTIAL | Structural/Issue URL checks and static D-Bus contract tests are active; 33 CSV rows represent 21 implemented static mappings plus 12 planned authorization scenarios. 19/811 requirement IDs are mapped; 792 remain unmapped. Planned cases do not count as executed coverage; runtime evidence is outstanding |
| G0-007 — P0 execution evidence | NOT STARTED | Begin #166 only after G0 entry authority and milestone boundary are approved |

**G0 remains NOT PASSED.** This section provides a proposed accountability mechanism, not the missing human assignments or product-owner approval. No individual is assigned by this document.

### 14.6 Immediate execution order

1. The project owner names the Product Owner and the architecture/ADR decision authority.
2. The Product Owner approves or revises ADR-0031 and #164; record the exact scope and any deviations.
3. Maintainers are assigned to OPN-001, OPN-002, OPN-017, OPN-018 and the P0-critical test/build/service work before P0 is declared staffed.
4. Hardware/market-dependent OPN items remain evidence-gated for G1–G4; do not force premature component choices.
5. Update the OPN register and issue assignees together, then re-evaluate G0 using the G0 table above.


The human decision, authority appointment, maintainer assignment and G0 re-evaluation mechanics are consolidated in the [G0 Decision and Sign-off Pack](g0-decision-and-signoff-pack.md), with a machine-readable companion. The pack is preparatory only: its approval fields remain blank, the G0 findings remain unchanged, and it does not authorize P0.

The G0-006 requirement coverage gap is inventoried separately in the [Requirement Traceability Gap Analysis](requirement-traceability-gap-analysis.md) and [792-row gap register](../tests/traceability-gap-register.csv). These are planning artifacts with heuristic candidate routes; only domain-owner/QA-reviewed real test or analysis/inspection records may be added to `tests/traceability.csv`. No pre-G0 execution is authorized by this planning work.

## 15. P0 implementation breakdown and first vertical slice

- Status: **PLANNING BASELINE — implementation is blocked until G0 is explicitly passed**
- Parent work: [#166 — P0 reproducible software integration](https://github.com/medishen/Talken/issues/166)
- Broad prototype integration: [#23](https://github.com/medishen/Talken/issues/23)
- Charter/authority blockers: [#164](https://github.com/medishen/Talken/issues/164), [#165](https://github.com/medishen/Talken/issues/165)

This section decomposes P0 into reviewable packages. It is an execution plan, not evidence that a build, emulator image, service or UI exists.

### 15.1 P0 authorization boundary

Before G0 passes, permitted work is limited to documentation, backlog preparation, architecture review, interface design and non-executing engineering planning. Do not begin a product Yocto build, create a runnable product image, execute P0 qualification tests or report P0 implementation progress as started.

P0 implementation entry requires:
- explicit approval or revision of ADR-0031 and the P0–P3/G0–G5 charter in #164;
- a recorded G0 disposition showing the required approval authority and owner-accountability blockers addressed under #165;
- named maintainers for the build, verification and software-integration work packages, or an explicitly accepted unstaffed-risk disposition;
- development-only credentials/trust material and a clear separation from production signing, provisioning and owner secrets.

Once G0 passes, P0 may proceed in parallel with G1 market and platform evidence collection. It does not require final handset SoC, modem, battery, display or enclosure selection.

### 15.2 P0 evidence goal and limits

P0 shall produce a repeatable **build → boot → interact → test → preserve evidence** software loop on a declared host/emulator configuration.

P0 completion is not a pass of G2. The current G2 definition requires repeatable boot on an exact candidate board revision, in addition to the build, inventory, artifact, SBOM, provenance and recovery evidence. QEMU/host results are lower-level software evidence and must remain separately labeled.

P0 also does not by itself satisfy G3. G3 requires the core phone software vertical path, including real owner enrollment/unlock and the relevant security boundaries, permission/portal contracts, app sandbox/runtime evidence, persistent-data transaction/restore behavior and workload/power-aware behavior at the evidence level applicable to that gate. A synthetic P0 test identity is not production owner enrollment.

### 15.3 Work-package map

| Package | Purpose and bounded output | Canonical work |
|---|---|---|
| P0-WP-00 — approval and staffing | Approve the charter, define decision authority, assign maintainers and document accepted unstaffed risks. No product implementation before completion. | #164, #165, #166 |
| P0-WP-01 — locked build foundation | Evaluate/pin the initial Yocto/OpenEmbedded inputs, host environment, source mirrors, minimal TALKEN layer/image target and development-only artifact identity. Do not select target SoC/BSP through this work. | #139 |
| P0-WP-02 — automation and test substrate | Define trusted/untrusted CI boundaries, host/contract/image/QEMU test harness and machine-readable test/evidence records. Current documentation CI is not a product build workflow. Populate traceability only when real test cases exist. | #140, #143, #144 |
| P0-WP-03 — service contract substrate | Establish the first canonical D-Bus XML contract, authorization policy, typed errors, readiness/restart/resync semantics and privacy-safe event/health schema. Start with only the service interfaces required by the vertical slice. | #41, #49, #54, #147 |
| P0-WP-04 — session shell | Bring up a minimal Qt 6 / Qt Quick session shell over a documented Wayland compositor in the emulated image, with systemd/session lifecycle and a Settings entry. This is not a production UI or physical display qualification. | [#167 — Qt Quick session shell](https://github.com/medishen/Talken/issues/167) |
| P0-WP-05 — owner Settings vertical slice | Demonstrate a synthetic development-owner session changing one low-risk profile-scoped preference through the shell and the versioned Identity & Profile Service API; that service owns the preference record and its commit/recovery behavior. No separate Settings Service is introduced. | [#168 — owner Settings persistence slice](https://github.com/medishen/Talken/issues/168), [#35 — owner profile API](https://github.com/medishen/Talken/issues/35) |
| P0-WP-06 — persistence and resilience evidence | Add scoped crash-consistency, failure-injection, restart and regression scenarios. Emulator results must be labeled as software/model evidence, not flash-controller or physical power-loss qualification. | #146, #156, #54, #144 |
| P0-WP-07 — broader architecture experiments | Record bounded results for owner-enrollment state transitions, app identity/sandbox mapping, portal APIs and Flatpak/runtime compatibility. These experiments must not be silently treated as production security qualification; their full G3 requirements remain. | #37, #43, #137, #23 |

### 15.4 Dependency order

The minimum dependency order for the first vertical slice is:

1. **Governance:** #164 and #165 establish G0 approval, decision authority and staffed ownership.
2. **Build inputs:** #139 defines the locked input set and minimal buildable image target.
3. **Automation and evidence:** #140, #143 and #144 establish the pipeline/harness and test-result contract around the real build target.
4. **Service contract:** #41, #49, #54 and #147 define the security, interface, lifecycle and health semantics used by the first service.
5. **Session shell:** #167 consumes the build image, session lifecycle and canonical service contracts.
6. **Owner profile API:** #35 supplies the Identity & Profile Service owner/profile contract; #49 supplies its versioned introspection XML and authorization/compatibility rules.
7. **Vertical workflow:** #168 integrates shell, synthetic test-owner context, Identity & Profile Service preference API, service-owned persistence and recovery behavior.
8. **Resilience regression:** #146 and #156 verify failure boundaries and transaction recovery, with evidence typed to host/emulator limits.

Packages may be designed in parallel. Their implementation dependencies must not be bypassed merely to make a demonstration appear earlier.

### 15.5 First P0 vertical slice — authoritative Settings workflow

The first end-to-end proof is intentionally narrow:

- The emulator boots an image whose exact source manifest, tool versions, configuration and artifact digest are recorded.
- systemd starts the declared D-Bus and graphical session components.
- The TALKEN shell starts automatically and presents a system-owned Settings view.
- A synthetic development-owner session is established using test-only identity material. It must not expose real personal data or production credentials.
- The user changes one low-risk owner-profile-scoped preference (for example a shell appearance preference) through the canonical, versioned Identity & Profile Service D-Bus API.
- Identity & Profile Service is the sole logical owner/writer of that preference record and acknowledges success only after its documented commit point. Device Configuration Service remains responsible for device-wide configuration policy and device-level configuration state; it is not duplicated as a second profile-preference store.
- The client resynchronizes after the service is restarted; after emulator reboot it observes the authoritative value within the documented virtual-storage model.
- A failure injected before commit preserves the previous committed value. A failure after commit recovers the new committed value without a partial or duplicate update.
- Logs, structured test results and evidence references identify the exact build, emulator configuration and test execution.

The first setting and backing-store implementation are selected during implementation review. This prototype does not select the final product database, filesystem, storage medium or transaction engine.

### 15.6 QEMU and architecture selection boundary

The P0 emulator machine is a development/test target, not a product hardware decision. Evaluate available Yocto machine models (for example, x86-64 and AArch64 QEMU targets) against layer/toolchain support, Qt/Wayland behavior, test availability, build cost and relevance to software compatibility. Record the chosen target, alternatives, limitations and a migration/retest strategy.

Do not infer a production CPU architecture, SoC, BSP, board, GPU, display controller or kernel vendor from the selected emulator target. A later P1 platform ADR must independently qualify the candidate board.

### 15.7 Required P0 deliverables

- Immutable build-input manifest and documented build environment.
- Minimal development image and reproducible build instructions; reproducibility claims require independent clean-build comparison.
- Emulator boot record with machine model, QEMU version, virtual devices and limitations.
- Canonical D-Bus XML, authorization rules, generated client/build artifacts where used, and compatibility tests.
- Minimal shell/session implementation and readiness diagnostics.
- The completed Settings vertical-slice test cases and execution records.
- Relevant SBOM, package/license inventory, source/build provenance and artifact digests.
- Failure/restart/persistence test results with test IDs and retained evidence.
- A requirement-to-test traceability update based only on real test cases; no fabricated pass status.
- Updated risk register separating host/emulator-proven software behavior from all NOT VERIFIED hardware claims.

### 15.8 P0 exclusions and NOT VERIFIED register

P0 does not qualify or prove:
- physical boot ROM, secure boot fuses, TEE/SE/RPMB, production key custody or anti-rollback hardware;
- production owner enrollment, real biometric/PIN security, CE key availability or BFU/AFU guarantees on hardware;
- production SELinux enforcement and per-app Flatpak isolation unless the exact image policy and adversarial tests demonstrate that specific claim;
- physical display panel, touch controller, buttons, input latency, brightness or color behavior;
- modem registration, SIM/eSIM, cellular voice/IMS, emergency calling, RF, antenna, SAR or operator acceptance;
- codec, microphone, speaker, acoustic performance or physical call-audio path;
- camera sensor, ISP, optics or capture quality;
- GNSS RF, physical sensor accuracy or calibration;
- PMIC, battery, charging safety, thermal design, electrical/mechanical safety or measured device energy;
- physical suspend residency, wake sources, flash-controller endurance, physical power-cut durability or integrated RAUC rollback on target hardware.

Any emulator representation of these capabilities must be labeled mock, virtual, unavailable or NOT VERIFIED as appropriate.

### 15.9 P0 completion review

Recommend P0 complete only when the required P0 deliverables exist, the Settings vertical slice and defined failure/restart/persistence tests have retained results, traceability rows reference actual test executions, and known limitations/risks are reviewed by the designated project authority.

P0 completion is a software-integration milestone recommendation. It does not automatically pass G2 or G3, approve a hardware platform, close G1/G4/G5, or change any PROPOSED ADR to ACCEPTED.



### 15.10 Security implementation roadmap integration

The security-specific implementation sequence is maintained in [SPEC/security-implementation-roadmap.md](security-implementation-roadmap.md) and tracked by [Issue #169](https://github.com/medishen/Talken/issues/169). It allocates all 24 controls from the security control matrix to 17 work packages and makes their dependencies, canonical issues, entry gates, activities, Definition of Done and evidence packages explicit.

This is a planning companion to Sections 15.1–15.9, not a relaxation of the P0 authorization boundary. **G0 remains BLOCKED:** #164 still requires explicit Product Owner approval/revision of ADR-0031 and #165 still requires actual decision-authority/maintainer assignments or accepted UNSTAFFED dispositions. No product build, runnable image or P0 qualification may start until G0 passes. Hardware-dependent work remains gated by G1 and exact candidate-platform evidence; P0 host/QEMU results do not qualify hardware security.
