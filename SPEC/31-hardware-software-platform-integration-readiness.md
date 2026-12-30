# 31 — Hardware/Software Platform Integration Readiness

- Status: Draft
- Architecture decision: [ADR-0028 — Evidence-Based Hardware/Software Platform Qualification](decisions/ADR-0028-hardware-software-platform-qualification.md) (PROPOSED)
- Requirement namespace: `INTG-xxx`
- Depends on: 03–07, 10–20, 25–30
- Supersedes: none

## 1. Purpose

This document defines the evidence and integration work required before TALKEN selects a hardware platform. The objective is to select a complete, supportable phone platform rather than a processor in isolation. A candidate is viable only when the required Linux/Yocto software, drivers, firmware, radio, security, display, audio, camera, sensors, power management, mechanical package, supply and regulatory constraints can be integrated and maintained.

This document does not select a SoC, modem, memory, storage, display, camera sensor, battery, PMIC, antenna, board vendor or module. It defines what evidence must exist before a candidate can be shortlisted, selected, designed into a board or declared ready for prototype.

## 2. Platform qualification principle

The unit of evaluation is the complete platform stack:
- silicon and board-level reference design;
- boot ROM, bootloader, secure boot and key-provisioning interfaces;
- vendor BSP, kernel branch, device tree and out-of-tree patch set;
- CPU, GPU, display controller, memory and storage interfaces;
- modem/baseband, RF transceiver, front-end, antennas and regulatory evidence;
- PMIC, charger, fuel gauge, battery protection and thermal sensors;
- audio codec, amplifiers, microphones, speakers and call-audio path;
- camera sensor, lens, ISP, image processing and codec pipeline;
- sensors, GNSS and connectivity controllers;
- firmware blobs, update mechanisms, licenses and maintenance commitments;
- physical integration, serviceability, test access and manufacturing path.

A data sheet or reference-board demo is not sufficient. Every claimed capability needs evidence at an appropriate level and must be tied to the exact silicon revision, board revision, BSP, kernel and firmware.

## 3. Evidence levels

Every matrix entry is assigned an evidence state:
- E0 — unknown / not investigated;
- E1 — vendor statement or marketing claim;
- E2 — public datasheet, reference manual or formal interface documentation;
- E3 — maintained driver/kernel/BSP evidence and a reproducible build path;
- E4 — working component or subsystem prototype with captured test results;
- E5 — integrated TALKEN prototype evidence across representative workloads;
- E6 — production qualification, regulatory evidence or approved manufacturing evidence as applicable.

Evidence is not a single score. Each claim records source, date, exact part/revision, software version, test conditions, limitation, reviewer and next evidence step. A vendor promise is not treated as an implemented capability.

## 4. Linux and Yocto platform compatibility

### 4.1 Kernel and BSP

Candidate evaluation shall establish:
- supported kernel versions and LTS maintenance window;
- whether the vendor BSP is based on a supported upstream/LTS tree or a heavily modified fork;
- size and nature of out-of-tree patches and expected rebase burden;
- upstream status and maintainers for required drivers;
- device-tree bindings and validation;
- pinctrl, clocks, resets, regulators, interconnects, power domains and thermal integration;
- DMA/IOMMU and memory coherency requirements;
- IRQ behavior, wakeup sources and suspend/resume support;
- kernel configuration and security hardening compatibility;
- Yocto/OpenEmbedded layer availability, licensing, maintainership and reproducibility.

The preferred path is a maintained LTS kernel with minimal vendor patching. A large proprietary fork, abandoned BSP or driver available only in an unsupported Android tree is a major platform risk. Android HALs or proprietary Android-only userspace are not assumed compatible with the accepted native TALKEN stack.

### 4.2 Build and firmware supply chain

Each binary firmware component must identify source/provider, version, license/redistribution terms, signing/authentication model, update path, rollback constraints, vulnerability reporting process and lifecycle commitment. Firmware required for boot, radio, GPU, camera, audio, secure world or power management is included in SBOM/provenance where technically applicable.

Build integration must support pinned sources, source mirrors, patch review, build provenance and reproducible artifacts to the level defined in SPEC/25. A binary blob that cannot be legally redistributed or securely updated can block product viability even if a lab demo works.

## 5. Subsystem integration matrix

Each candidate shall be evaluated against all applicable rows. Not-applicable must be justified; unknown is not a pass.

| Subsystem | Required evidence and integration questions |
|---|---|
| SoC/CPU | Supported Linux LTS, CPU topology, frequency/idle states, thermal limits, memory map, virtualization/security features, long-term availability |
| Boot/trust | Boot ROM chain, signed boot artifacts, key provisioning, lock state, recovery, anti-rollback and debug disable |
| GPU/display | Maintained DRM/KMS driver, userspace compositor/Wayland, Qt Quick acceleration, display bridge/panel support, suspend and brightness control |
| Touch/input | Kernel input driver, gesture/interrupt behavior, wake gestures if selected, calibration, accessibility and robust suspend |
| RAM/interconnect | Memory type and topology, bandwidth, DMA/coherency, IOMMU, reserved memory, camera/GPU/audio buffer interactions |
| Storage | eMMC/UFS interfaces, controller firmware, flush/cache semantics, health reporting, encryption and filesystem compatibility |
| Modem/baseband | Linux control path, ModemManager integration feasibility, voice/IMS/emergency-call capability, firmware update/security boundary, regional/operator support |
| RF/antenna | RF front-end control, antenna feeds/tuning, SAR/EMC coexistence, concurrent radio support and certification path |
| Wi-Fi/Bluetooth | Maintained drivers/firmware, NetworkManager/BlueZ integration, suspend/wakeup, coexistence and security updates |
| Audio | ALSA/ASoC, codec/amp support, PipeWire/WirePlumber, modem call-audio transport, routing, acoustic measurement |
| Camera/ISP | Kernel sensor driver, ISP control, libcamera maintained support or documented alternative, image tuning, codec and security boundaries |
| GNSS/location | Linux GNSS interface or documented provider adapter, antenna/reference clock, assistance path, provenance and suspend/power behavior |
| Sensors | IIO or appropriate maintained subsystem, calibration, timestamping, interrupt/wakeup and sampling power |
| PMIC/power | Regulators, sequenced rails, suspend states, charger/power path, fuel gauge, thermal sensors, brownout/reset and watchdog capability |
| Battery safety | Cell/pack qualification, independent protection, charger safety, thermal path, transport documentation and replaceability/repair constraints |
| Mechanical | Board/enclosure stack-up, antenna clearance, thermal spreading, battery access, sealing, drop/vibration and serviceability |
| Manufacturing/test | Programming, secure provisioning, RF calibration, end-of-line tests, traceability, repair and recovery fixtures |

The matrix is a starting point, not an exhaustive substitute for electrical schematics, RF design, acoustic, thermal, mechanical or safety engineering.

## 6. Subsystem-specific acceptance

### 6.1 Display and graphics

Prove the full path from panel interface through controller/DRM/KMS to Wayland compositor and Qt Quick. Identify proprietary userspace, acceleration dependencies, color/brightness controls, display power sequencing, suspend/resume and fallback behavior. A working framebuffer demo does not qualify the composited UI.

### 6.2 Modem and radio

Prove a lawful and maintainable control path for registration, SIM/eSIM, packet data, voice/call state, audio routing, emergency call behavior and firmware updates. Identify which features depend on operator profiles, carrier certification, IMS, regional bands or vendor NDA. Do not equate an AT-command demo with supported mobile telephony.

### 6.3 Audio

Prove ALSA/ASoC machine driver, codec routes, PipeWire/WirePlumber integration, call-audio transport and controls, microphones/speakers, echo/noise processing ownership, privacy mute and power states. Do not accept playback-only evidence as call-audio qualification.

### 6.4 Camera

Prove sensor/ISP/CSI path, media-controller graph, kernel driver maintenance, libcamera support where selected, tuning controls, encode/decode, camera privacy and thermal/power behavior. If libcamera is unavailable, an alternative requires explicit ADR and a maintainable security/permission model.

### 6.5 Power and thermal

Prove regulators, clock/power-domain control, runtime PM, CPU/device idle states, suspend/resume, wake-source inventory, charger and fuel-gauge interfaces, thermal zones and shutdown path. A software-reported low-power state must be reconciled with external current measurement on hardware.

### 6.6 Security and update

Prove signed boot chain, production lock state, key provisioning/custody, secure storage or evaluated substitute, rollback policy, RAUC integration, firmware update and recovery. If a security primitive is absent, document compensating controls and residual risk; never label vendor marketing as hardware-backed trust evidence.

## 7. Vendor and supply qualification

A viable candidate requires written answers and evidence for:
- datasheet/reference manual access and revision control;
- BSP access and distribution rights;
- driver source or long-term binary maintenance;
- kernel upgrade and security patch expectations;
- firmware vulnerability notification and update process;
- licensing, redistribution and export restrictions;
- supply availability, lifecycle/EOL notice and second-source constraints;
- engineering support, escalation and defect-response expectations;
- production test/calibration tools and failure-analysis access;
- repair, replacement, RMA and secure deprovisioning interfaces.

Commercial terms, NDA restrictions and supply forecasts are recorded as constraints, not treated as engineering evidence. No supplier commitment is assumed until documented.

## 8. Qualification workflow and gates

1. **Capability discovery:** create a complete matrix; unresolved entries stay E0.
2. **Document review:** verify datasheets, kernel drivers, BSP provenance, licensing and lifecycle evidence.
3. **Risk screening:** reject candidates with fatal blockers (unsupported essential modem path, no maintainable boot/security, unavailable drivers, impossible compliance path, unacceptable supply or thermal/power constraints).
4. **Subsystem proof:** build and test each critical path on a reference board or development module.
5. **Integrated prototype:** run TALKEN Yocto image, display/compositor, input, connectivity, telephony, audio, camera, sensors, power and update paths as applicable.
6. **Design decision:** compare candidates against approved product requirements and risk; record selection in a new accepted ADR.
7. **Board integration:** schematics/layout review, EVT-style bring-up and hardware safety checks.
8. **Qualification:** DVT/PVT or equivalent release stages only when manufacturing plan is defined; not assumed to be current project phase.

A platform is not selected by weighted scoring if it fails a mandatory gate. Weighted scoring may rank candidates that pass all mandatory gates, but criteria, weighting and conflicts of interest must be published before scoring.

## 9. Requirements

- **INTG-001** Platform selection shall evaluate a complete hardware/software stack, not SoC specifications alone.
- **INTG-002** Every candidate claim shall carry an evidence level E0–E6.
- **INTG-003** Evidence shall identify exact part, revision, BSP, kernel, firmware and test conditions.
- **INTG-004** Unknown and not-applicable states shall be distinguished.
- **INTG-005** Candidate kernel/LTS support and patch burden shall be documented.
- **INTG-006** Required drivers shall have an identified maintenance and upstreaming path.
- **INTG-007** Device-tree bindings and board integration shall be validated.
- **INTG-008** Clocks, regulators, resets, pinctrl and power domains shall be mapped.
- **INTG-009** DMA, IOMMU, coherency and reserved-memory interactions shall be assessed.
- **INTG-010** Suspend/resume and wakeup behavior shall be demonstrated for required components.
- **INTG-011** Yocto layers and build inputs shall be pinned, licensed and maintainable.
- **INTG-012** Every required firmware blob shall have provenance, version, license and update policy.
- **INTG-013** Unsupported Android-only userspace dependencies shall be treated as a platform risk.
- **INTG-014** GPU/display evaluation shall cover DRM/KMS, compositor and Qt Quick end-to-end.
- **INTG-015** Touch/input evaluation shall cover kernel, UX, accessibility and suspend behavior.
- **INTG-016** Storage evaluation shall include cache/flush durability and endurance evidence.
- **INTG-017** Modem evaluation shall include voice, data, SIM/eSIM and emergency-call feasibility.
- **INTG-018** Radio evaluation shall include regional bands, RF coexistence and certification path.
- **INTG-019** Wi-Fi/Bluetooth evaluation shall include driver, firmware, power and security maintenance.
- **INTG-020** Audio evaluation shall include call path, codec routes, privacy and low-power behavior.
- **INTG-021** Camera evaluation shall include maintained sensor/ISP pipeline and permission boundary.
- **INTG-022** GNSS and sensor evaluation shall include Linux interface, provenance and power behavior.
- **INTG-023** PMIC/charger/fuel-gauge integration shall be supported by board-level evidence.
- **INTG-024** Independent battery protection shall not depend solely on host software.
- **INTG-025** Thermal design shall cover sustained load, charging, radio and enclosure conditions.
- **INTG-026** Security evaluation shall cover signed boot, lock state, keys, debug and rollback.
- **INTG-027** Firmware and OS update/recovery paths shall be demonstrated together.
- **INTG-028** Vendor maintenance, security disclosure and lifecycle commitments shall be documented.
- **INTG-029** Licensing/redistribution and NDA restrictions shall be reviewed before selection.
- **INTG-030** Supply availability, EOL, repair and RMA constraints shall be recorded.
- **INTG-031** No candidate may pass a mandatory gate solely through weighted scoring.
- **INTG-032** Candidate selection shall cite approved product requirements and measured evidence.
- **INTG-033** A platform choice shall be recorded in an accepted ADR after qualification.
- **INTG-034** Host/QEMU evidence shall not substitute for hardware-specific integration proof.
- **INTG-035** Missing subsystem support shall be recorded as a blocker, workaround or accepted residual risk with owner.

## 10. Open decisions

All concrete hardware choices remain OPEN, including SoC, board vendor, modem, RF, PMIC, battery, display, touch, cameras, audio codec/amplifiers, memory, storage, sensors and antennas. Also OPEN: first target region/operator profile, supply and repair strategy, development-board shortlist, exact LTS/BSP, and vendor support agreements.

## 11. Related work

- Issues: #23, #88, #91, #96–#103, #108–#120, #157 and #158.
- Related requirements: HW, RAD, AUD, CAM, SNS, LOC, PWR, SEC, BLD, TST, REL, PERF and DUR.
- Next: SPEC/32 — Product Safety, Regulatory and Compliance Readiness.
