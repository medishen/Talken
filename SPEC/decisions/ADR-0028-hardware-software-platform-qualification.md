# ADR-0028 — Evidence-Based Hardware/Software Platform Qualification

- Status: PROPOSED
- Date: 2026-12-30
- Decision owners: TALKEN maintainers

## Context

TALKEN requires a maintainable Linux/Yocto smartphone stack across boot, display, graphics, telephony, audio, camera, sensors, power, security, storage and radio. A SoC's CPU/GPU figures or a successful reference-board demo do not establish that the full stack is supportable, secure, low-power, repairable or commercially viable.

## Constraints

- Preserve the accepted Linux LTS, Yocto/OpenEmbedded, systemd, Wayland/Qt, D-Bus, PipeWire, NetworkManager, ModemManager and RAUC direction.
- Minimize vendor kernel patching and avoid dependence on unsupported Android-only stacks.
- Include firmware licensing, maintenance, security updates, supply, repair and regulatory constraints.
- Do not select hardware before mandatory integration gates are evidenced.
- Distinguish vendor claims, documentation, working subsystem prototypes and integrated hardware validation.

## Options considered

### Option A — Select the highest-performing SoC first

Advantages: quickly narrows the market. Disadvantages: can commit TALKEN to missing/closed drivers, proprietary BSPs, unsupported modem/audio/camera pipelines, high power or inaccessible firmware.

### Option B — Evidence-based whole-platform qualification

Advantages: assesses the full system stack and operational lifecycle before commitment. Disadvantages: more discovery and subsystem proof is required before selection.

### Option C — Select a development board as the product hardware

Advantages: accelerates software bring-up. Disadvantages: development boards rarely satisfy phone RF, antenna, acoustics, battery, enclosure, thermal and repair constraints.

## Decision

**PROPOSED: Option B.** TALKEN shall qualify candidate platforms as complete hardware/software systems. Each capability receives an evidence level E0–E6, with exact component revision, BSP/kernel/firmware identity, limitations and next validation step. Mandatory gates cannot be passed by weighted scoring. Only candidates that pass mandatory gates may be compared using published product priorities and a transparent evidence-based score.

No specific component or supplier is selected by this ADR.

## Consequences

- Platform selection occurs later than a CPU-only shortlist but with lower architectural lock-in risk.
- A reference board is an integration vehicle, not an automatic production design.
- Unsupported GPU, modem, camera/ISP, audio, secure boot, power management or firmware update paths can disqualify an otherwise attractive SoC.
- A selected platform will require a new accepted ADR and documented hardware/software baseline.

## Validation

- Complete the subsystem matrix for candidate platforms.
- Build the accepted Yocto stack and verify kernel/BSP maintenance path.
- Demonstrate essential user-facing and system paths on a reference platform.
- Validate power, suspend, display, audio, camera, telephony, radio, storage, security and update with evidence at the appropriate level.
- Review licensing, supply, repair, RMA and regional regulatory feasibility.

## References

- [SPEC/31 — Hardware/Software Platform Integration Readiness](../31-hardware-software-platform-integration-readiness.md)
- ADR-0002, ADR-0003, ADR-0004, ADR-0007, ADR-0012–ADR-0017, ADR-0022–ADR-0027
- Issues #23, #88, #91, #96–#103, #108–#120, #157 and #158
