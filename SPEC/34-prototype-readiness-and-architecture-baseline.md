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
4. Start P0 in parallel: pin the Yocto software baseline, build/test harness, service contracts and shell skeleton.
5. Run P1 on candidate development hardware; prove the kernel/BSP and critical Linux subsystem paths.
6. Update architecture requirements with measured hardware evidence; accept platform-specific ADRs.
7. Design and review integrated PCB, RF, battery, enclosure, thermal and acoustic system.
8. Build P2 and execute controlled HIL, reliability, privacy, accessibility and performance workloads.
9. Revisit open decisions and product scope using prototype evidence.
10. Only then plan P3 product qualification and production readiness.

P0 work can start without waiting for SoC selection. P1 requires a selected experiment platform. P2 requires the integrated hardware/safety and regional assumptions. P3 requires production-intent design and a conformity plan.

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
