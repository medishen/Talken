# 06 — Power Architecture

> **Status:** Draft  
> **Architecture decision:** Hierarchical, policy-driven power management  
> **Hardware implementation:** OPEN; dependent on SoC, modem, PMIC, battery, and display selection

## 1. Purpose

This document defines how TALKEN measures, allocates, controls, and validates energy use across the device.

Low power is a product-level requirement, not a late optimization. The architecture must treat energy, responsiveness, connectivity, thermal safety, and battery health as related system concerns.

This document selects the power-management architecture and software responsibilities. It does not select a battery, PMIC, charger, SoC, modem, display, or numerical battery-life target.

## 2. Design principles

1. **Measure before optimizing.** Decisions must be supported by repeatable current, power, energy, temperature, and workload measurements.
2. **Optimize the complete device.** CPU efficiency alone does not determine battery life; display, modem/RF, memory, conversion losses, sensors, and background activity matter.
3. **Use the deepest safe state.** Unused devices and domains should enter their lowest supported state without violating responsiveness, connectivity, safety, or data integrity.
4. **Prefer event-driven behavior.** Avoid periodic polling and unnecessary wakeups.
5. **Keep policy centralized and mechanisms layered.** The product policy is consistent, while Linux drivers and hardware execute device-specific transitions.
6. **Thermal and electrical safety override performance preferences.** No software policy may bypass hardware protection or platform thermal limits.
7. **Do not invent numeric targets.** Battery-life, current, temperature, and wake-latency targets must come from product workloads and hardware characterization.

## 3. Accepted architecture

TALKEN uses a three-layer power architecture:

### 3.1 Hardware and platform layer

Responsibilities include:

- Battery cell, protection, charger, power-path, fuel gauge, PMIC, and regulators.
- Rail sequencing, reset, power-domain gating, and retention.
- SoC low-power states and always-on domains.
- Hardware thermal sensors and protection.
- Modem and radio power states, including independent operation where supported.
- Hardware wake sources and interrupt routing.

Hardware must provide safe autonomous protection where software cannot be guaranteed to run.

### 3.2 Linux kernel layer

The Linux kernel owns device-level and system-level power mechanisms:

- Runtime Power Management for devices.
- System suspend and resume.
- CPU idle and CPU frequency scaling.
- Device frequency scaling for applicable GPU, memory, and peripheral domains.
- Wakeup-source accounting and wakeup-capable device handling.
- Thermal framework and cooling-device control.
- Power-supply interfaces for battery and charger information.
- Driver-level sequencing and dependency handling.

Drivers MUST implement the power behavior required by their hardware. User space MUST NOT replace missing driver power management with ad-hoc register access.

### 3.3 TALKEN Power Manager

A dedicated **TALKEN Power Manager** service is selected as the product-level policy coordinator.

It will:

- Observe battery, charger, thermal, display, modem, connectivity, and system activity state.
- Maintain the current device power profile and state.
- Coordinate entry into and exit from screen-off idle and system suspend.
- Apply background-work and wakeup policies.
- Request supported platform power transitions through documented system interfaces.
- Expose power and battery state to trusted system UI and services.
- Record transition failures, wake reasons, and diagnostic telemetry.
- Coordinate graceful low-battery behavior and orderly shutdown.

The service SHOULD expose a versioned D-Bus API. It MUST NOT directly manipulate PMIC registers or bypass kernel subsystem drivers.

## 4. Device power-state model

The product uses the following logical states. They describe system behavior, not a promise that every SoC exposes an identically named hardware state.

| State | Expected behavior | Typical entry/exit |
|---|---|---|
| Boot / Recovery | Only services required for boot, diagnosis, update, and repair are active | Boot, update, recovery |
| Active | Main compute, display, input, and requested radios are available | User activity or foreground work |
| Interactive Idle | UI remains ready; CPU/GPU and display activity are reduced | No immediate foreground workload |
| Screen-Off Connected Idle | Display is off; essential telephony, network reachability, alarms, and approved background work continue | Screen timeout or power button |
| System Suspend | User space is frozen; devices and domains enter platform low-power states; approved wake sources remain armed | No urgent work and suspend conditions satisfied |
| Charging | Charging and thermal policy are active; normal device states may coexist with charging | Charger attach/detach |
| Low Battery | Nonessential work is reduced and the user is warned; critical communication and safe shutdown are prioritized | Battery threshold or predicted reserve |
| Critical Battery | The system performs a controlled shutdown or another hardware-approved safe action | Critical reserve or protection event |
| Thermal Limited | Performance and charging are constrained to remain within safe limits | Thermal sensor threshold |

Charging and Thermal Limited are overlays that may apply while the device is Active, Idle, or Suspended. Low Battery may also coexist with other states.


### 4.1 State composition and authority

The Power Manager exposes one **base state** and zero or more orthogonal **overlays**. The base states are `BOOT_RECOVERY`, `ACTIVE`, `INTERACTIVE_IDLE`, `SCREEN_OFF_CONNECTED_IDLE`, and `SYSTEM_SUSPEND`. `CRITICAL_SHUTDOWN` is a terminal safety transition, not an ordinary user-selectable state.

The overlays are `CHARGING`, `LOW_BATTERY`, and `THERMAL_LIMITED`. They do not replace the base state. In particular, charging does not imply that the device is awake, and low battery may coexist with any supported operating state. Thermal protection may constrain every base state and overrides the user-selected power profile.

The user-selectable policy profiles are `NORMAL` and `LOW_POWER`. `THERMAL_PROTECTION` is an automatically imposed safety policy and MUST NOT be exposed as a user-selectable profile. The effective profile reported by the service is `THERMAL_PROTECTION` whenever thermal policy overrides the user's preference.

### 4.2 Allowed base-state transitions

The following graph and table define the logical policy transitions. They do not claim that every candidate SoC supports the same physical suspend mode.

```mermaid
stateDiagram-v2
    [*] --> BOOT_RECOVERY
    BOOT_RECOVERY --> ACTIVE: required services ready
    ACTIVE --> INTERACTIVE_IDLE: no urgent foreground work
    INTERACTIVE_IDLE --> ACTIVE: input or foreground work
    INTERACTIVE_IDLE --> SCREEN_OFF_CONNECTED_IDLE: display off
    SCREEN_OFF_CONNECTED_IDLE --> ACTIVE: interactive wake
    SCREEN_OFF_CONNECTED_IDLE --> SYSTEM_SUSPEND: all suspend guards pass
    SYSTEM_SUSPEND --> SCREEN_OFF_CONNECTED_IDLE: approved wake event
    ACTIVE --> BOOT_RECOVERY: authenticated update or recovery
    SCREEN_OFF_CONNECTED_IDLE --> BOOT_RECOVERY: authenticated update or recovery
    SYSTEM_SUSPEND --> BOOT_RECOVERY: platform reports failed resume
    ACTIVE --> CRITICAL_SHUTDOWN: critical battery or safety event
    INTERACTIVE_IDLE --> CRITICAL_SHUTDOWN: critical battery or safety event
    SCREEN_OFF_CONNECTED_IDLE --> CRITICAL_SHUTDOWN: critical battery or safety event
```

| From | Trigger | Required guard / arbitration | To |
|---|---|---|---|
| BOOT_RECOVERY | Boot or recovery completes | Critical platform services report ready; trust/update checks permit normal operation | ACTIVE |
| ACTIVE | No urgent interactive or foreground work remains | Idle policy permits reduced activity | INTERACTIVE_IDLE |
| INTERACTIVE_IDLE | Input or urgent foreground work arrives | The request is valid and the relevant services are available | ACTIVE |
| INTERACTIVE_IDLE | Display is turned off | Screen-off policy is active; critical services retain their required connectivity | SCREEN_OFF_CONNECTED_IDLE |
| SCREEN_OFF_CONNECTED_IDLE | Suspend becomes eligible | Every suspend guard below passes; no live inhibitor remains; required participants have prepared | SYSTEM_SUSPEND |
| SYSTEM_SUSPEND | Approved wake source fires | Kernel/platform reports a successful resume and wake reason | SCREEN_OFF_CONNECTED_IDLE |
| SCREEN_OFF_CONNECTED_IDLE | Owner interaction requires an interactive session | Input/session path is available | ACTIVE |
| ACTIVE or SCREEN_OFF_CONNECTED_IDLE | Authenticated update/recovery flow takes ownership | Update/recovery coordinator authorizes the transition and data-integrity guards pass | BOOT_RECOVERY |
| Any operating state | Critical battery reserve or independent safety event | Preserve critical functions only while this remains safe; hardware protection remains authoritative | CRITICAL_SHUTDOWN |

Charging, low-battery and thermal events add or remove their corresponding overlays without pretending that the base state changed. A critical-battery event is different: it begins the controlled-shutdown path. Numerical battery thresholds, thermal limits, wake latency and inhibitor durations remain OPEN until candidate hardware, supplier limits and workload measurements justify them.

### 4.3 Suspend entry guards and arbitration

The Power Manager MUST reject or defer suspend unless all of the following are true:

1. The service and the kernel/platform power interfaces are ready and their current state is known.
2. No authenticated update, recovery, provisioning, owner-data reset, or other critical integrity transaction is inside a non-interruptible commit phase.
3. Each critical participant has reported that it is ready for suspend or has an explicitly supported suspend-preserving mode.
4. No unexpired, authorized suspend inhibitor remains.
5. Every enabled wake source has a declared purpose and a supported platform/driver path. An unvalidated wake source MUST NOT be assumed available.
6. The selected kernel/platform suspend mode is supported for the current board and configuration. The policy MUST NOT claim Suspend-to-RAM merely because a suspend request was accepted.

Participants report constraints through their owning system services. The Power Manager arbitrates policy; it does not infer call, audio, alarm, storage, or update state from UI visibility. An active call or audio route blocks suspend only when its authoritative service reports that continuity cannot be maintained by the selected modem/platform path. Otherwise, the relevant wake and continuity contract governs.

Arbitration order is: independent electrical/thermal protection; safe handling of critical battery; emergency communication and active critical telephony while safe; integrity-critical update/recovery/storage operations; owner interaction and foreground work; then deferrable background work. A lower-priority request MUST NOT override a higher-priority safety or integrity constraint. Thermal Protection always overrides Normal and Low Power preferences.

A suspend inhibitor is a **bounded lease**, not a permanent veto:
- Only allowlisted trusted system services may acquire one. Ordinary applications request background behavior through the Application Lifecycle / Portal policy and never call this privileged API directly.
- The service derives caller identity from the unique D-Bus sender and bus-supplied peer credentials, then checks D-Bus policy, SELinux and a service-side allowlist. Callers cannot supply an owner ID, process ID, privilege flag or trusted-service name as proof.
- Each lease records its caller, approved reason code, issue time and expiry against a monotonic clock. The requested duration is capped by the policy for that caller/reason class; the granted duration is returned to the caller. No indefinite lease is permitted.
- A lease is released by its issuing D-Bus sender or expires automatically. Disconnect, service restart and expiry cannot leave a permanent inhibitor.
- Numeric caps and per-service reason allowlists are configuration decisions for the implementation baseline; this specification intentionally does not invent them before workload and platform review.

### 4.4 Suspend sequence and failure recovery

Before entering System Suspend, the Power Manager closes admission for new nonessential work, snapshots the current transition generation, asks required participants to prepare, rechecks inhibitors and safety conditions, and only then asks the kernel/system sleep interface to perform the supported transition. If any participant rejects, times out, loses readiness, or changes a guard before the commit point, the request is cancelled and the device remains in Screen-Off Connected Idle. A cancellation MUST NOT be reported as a successful suspend.

On successful resume, the service verifies the platform result, records the wake reason where available, refreshes authoritative participant state, and returns to Screen-Off Connected Idle. The session/input layer may then request Active. The Power Manager MUST NOT invent a wake reason where the platform does not provide one.

Failure rules:

- **Prepare or suspend rejected:** remain in Screen-Off Connected Idle, record a bounded failure category, release temporary preparation state, and use bounded retry/backoff. Do not spin in a retry loop.
- **Resume fails or the platform cannot establish a trustworthy running state:** hand control to the platform's authenticated recovery/watchdog path. Do not claim that user space resumed successfully or blindly replay the suspend request.
- **Power Manager restarts:** start in a not-ready state, rediscover kernel and critical-service state, and reconcile active operations before allowing another suspend. Inhibitor leases do not survive as reusable tokens; connected clients must re-register any still-valid need after fresh authorization. Until reconciliation completes, suspend is denied.
- **A critical participant becomes unavailable:** fail closed for new suspend requests where its state is needed to protect data, calls, alarms or recovery. Do not weaken battery/thermal hardware protection.
- **Thermal or battery safety event:** hardware protection remains authoritative even if the Power Manager is unavailable. Software policy must not delay or override an independent cutoff.

Runtime fault-injection and board-specific suspend/resume tests belong to Issues #54, #146 and the platform qualification work. The contract tests added with the D-Bus interface are static inspection only and do not claim a running service or hardware validation.

### 4.5 Versioned Power Manager D-Bus contract

The canonical system-bus interface is [`org.talken.Power1.Manager.xml`](../interfaces/dbus/org.talken.Power1.Manager.xml), with authorization, transition, error and lease semantics in [the companion contract](../interfaces/dbus/power-manager-contract.md). It defines state inspection, user power-profile selection, bounded suspend-inhibitor leases, and a mediated suspend request. The Settings/shell layer is a client; only the Power Manager may request the corresponding privileged kernel/system power transition.

The interface is internal to trusted system components. The system bus is not an application API. Method-level authorization MUST be applied in D-Bus policy, SELinux and receiver-side checks. The caller identity is bound to the actual D-Bus sender and peer credentials, not to caller-supplied identity fields. The contract does not assign concrete Unix UIDs, SELinux type names, systemd units or numerical time budgets; those depend on the pinned platform and reviewed implementation.

## 5. Runtime power management

**Decision:** Runtime PM is the default mechanism for reducing power at device level.

Drivers SHOULD automatically suspend devices when they are not in use and resume them on demand. Parent/child dependencies, shared resources, and remote wake capabilities must be modeled correctly.

The product software MUST avoid keeping devices active merely because a service polls them. Services should subscribe to events and release device usage promptly.

Exceptions MUST be justified and documented, for example when a device is required to maintain a critical user-facing service or a wakeup path.

## 6. System suspend and wakeup

### 6.1 Primary target

**Decision:** Suspend-to-RAM (Linux deep suspend, when supported by the selected platform) is the target low-power state for extended screen-off idle.

The platform must retain required memory state and provide a reliable resume path. The modem and any always-on subsystem must continue the functions explicitly required during suspend and be able to wake the application processor for approved events.

### 6.2 Bring-up and fallback

Suspend-to-Idle (S2Idle) MAY be used during early bring-up, on platforms that do not support deeper suspend, or as a diagnostic fallback. It is not accepted as a substitute for proving the lowest practical screen-off power on the final hardware.

The final suspend mode must be selected by measurement on the chosen SoC and board.

### 6.3 Hibernation

Hibernation (suspend-to-disk) is **not part of the first-generation baseline**. Reconsider it only if validated product requirements show a concrete benefit that cannot be met through suspend-to-RAM, controlled shutdown, and reliable boot/recovery.

### 6.4 Wakeup sources

Every wakeup source MUST have:

- A documented product purpose.
- A hardware and driver capability path.
- A defined behavior and priority.
- A measured energy and wake-latency cost.
- A test covering both valid and spurious wake events.

Candidate wake sources include the power button, touch controller, modem events, RTC/alarm timer, charger insertion, and selected accessory events. The final set remains OPEN.

The system MUST record wake reasons where the platform exposes them. Wakeup locks or inhibitors MUST be bounded by purpose and duration, with diagnostics for long-held locks.

## 7. Modem and connectivity power boundary

The cellular modem is treated as an independently managed power domain whenever the selected hardware supports that partition. Radio power states, concurrent-radio energy, scan policy, and radio wake sources are specified in [15 — Connectivity, Radio and RF Architecture](15-connectivity-radio-and-rf-architecture.md).

The design must support the required cellular registration and incoming-event behavior while the application processor is asleep. The modem must signal the host for calls, messages, network events, and other explicitly supported functions.

TALKEN MUST define modem states and host wake behavior with the modem integration design. The modem MUST NOT be kept fully active merely because a user-space process is polling its state.

Wi-Fi, Bluetooth, GNSS, NFC, and other radios are controlled according to product use cases, connectivity policy, and measured energy cost. No radio is assumed to remain enabled in every idle state.

Whether a separate always-on microcontroller is needed remains OPEN. It must not be added without a measurable function that cannot be met by the SoC, PMIC, or modem.

## 8. CPU, GPU, memory, and display scaling

- CPU frequency and idle behavior MUST use the Linux CPUFreq/CPUIdle interfaces supported by the platform.
- Applicable GPU, memory, and peripheral scaling SHOULD use the Linux Devfreq or vendor-supported kernel framework.
- The initial product MUST prefer maintained kernel drivers and platform-supported governors over a TALKEN-specific kernel governor.
- Display brightness, refresh behavior, panel self-refresh, and display power rails MUST be controllable independently where the panel and SoC permit.
- The UI MUST avoid unnecessary animation, rendering, timers, and frame production while the display is off or the interface is visually idle.
- Frequency and performance policy MUST respect kernel thermal limits and hardware operating constraints.

Exact governors, frequency tables, voltage domains, GPU policy, memory scaling, and display refresh modes are OPEN until the SoC and panel are selected and measured.

## 9. Background execution and wakeup policy

The application and system-service architecture MUST distinguish:

- Foreground interactive work.
- User-visible time-sensitive background work.
- Deferrable background work.
- Periodic maintenance.
- Work that is prohibited during deep suspend.

Services SHOULD use event notifications, batching, bounded retries, and deferred execution. Periodic tasks MUST justify their interval and expected energy cost.

The Power Manager MAY defer or coalesce noncritical jobs to reduce wakeups. It MUST NOT silently delay emergency communication or another function explicitly classified as critical.

Applications MUST NOT be permitted to hold unbounded system wake locks or request privileged power transitions directly.

## 10. Battery, charging, and power telemetry

Battery pack retention, expansion allowance, physical protection, replacement path, and enclosure service constraints are defined in [13 — Mechanical and Industrial Design Architecture](13-mechanical-and-industrial-design-architecture.md).

The detailed battery-pack, protection, charger, power-path, USB-C/PD, gauge, charge-limit, and regulatory requirements are defined in [14 — Battery, Charging and Energy Storage Architecture](14-battery-charging-and-energy-storage-architecture.md).

The Linux power-supply subsystem is the baseline kernel interface for reporting battery and external power-supply properties.

The TALKEN Power Manager will normalize this information for system policy and UI. The hardware design must provide suitable battery voltage, current, temperature, state-of-charge, charge status, and health information to the extent supported by the selected fuel gauge and cell system.

User-facing battery percentage MUST be calibrated and validated against real discharge and charge behavior. It must not be treated as an exact measurement of remaining runtime.

The power path must account for simultaneous loads, including cellular transmit peaks, CPU/GPU bursts, display activity, audio, and charging. Battery protection and charger safety must remain effective independently of the operating system.

## 11. Thermal architecture

Thermal management is a safety boundary. The physical heat paths, thermal interfaces, battery isolation, and user-contact surface integration are defined in [13 — Mechanical and Industrial Design Architecture](13-mechanical-and-industrial-design-architecture.md).

- Hardware protection MUST remain effective even if Linux or user space is unavailable.
- The Linux thermal framework and supported cooling devices SHOULD be used for platform thermal control.
- Thermal limits MUST take priority over performance profiles and user preferences.
- CPU/GPU performance, charging current, display brightness, and other controllable loads MAY be reduced under thermal pressure.
- The device MUST provide predictable user-visible behavior when sustained thermal limits affect operation.
- Temperature sensors and thermal zones MUST cover the battery and relevant high-power components as required by the final design.

Sensor placement, trip points, hysteresis, skin-temperature limits, charging derating, and emergency cutoff behavior remain OPEN until components, enclosure, and applicable safety constraints are known.

## 12. Power profiles

The first-generation baseline uses three internal policy profiles:

| Profile | Purpose | Policy |
|---|---|---|
| Normal | Default everyday behavior | Balance responsiveness, connectivity, and energy |
| Low Power | Extend remaining battery life | Reduce nonessential background work, display load, and optional radio activity |
| Thermal Protection | Protect device and user | Enforce thermal limits, reduce performance, and constrain charging |

These are policy profiles, not promises of a particular battery-life gain. Thermal Protection always overrides the other profiles. A user-facing “maximum performance” mode is not included in the baseline.

## 13. Low-battery behavior

The device MUST use staged low-battery handling:

1. **Warning:** communicate low reserve and estimated state clearly.
2. **Conservation:** reduce nonessential background work and optional high-energy activity.
3. **Critical reserve:** preserve only explicitly critical functions for as long as safely supported.
4. **Safe shutdown:** close or sync critical state where possible and shut down before the battery protection circuit is forced to cut power.

Thresholds and actions MUST be based on measured battery behavior, cell limits, load transients, and shutdown margin. Fixed percentages MUST NOT be invented before characterization.

Unexpected power loss and battery protection cutoff MUST be treated as fault conditions and included in data-integrity testing.

## 14. Instrumentation and energy validation

Power optimization MUST use repeatable measurement methods.

The validation setup SHOULD measure:

- Total battery-input voltage, current, and energy.
- Major subsystem rails where practical.
- Peak and transient current.
- Average power over defined workloads.
- Sleep current and wakeup energy.
- Resume latency and failed-resume rate.
- Battery and component temperatures.
- Wakeup counts, reasons, and duration.
- CPU, GPU, modem, display, and radio activity correlated with energy use.

Measurements SHOULD use external instrumentation during development; software telemetry alone is insufficient for final power claims.

Every benchmark MUST state hardware revision, firmware, kernel/build revision, battery state and temperature, radio conditions, display brightness/refresh, workload steps, measurement interval, and test environment.

Power regressions SHOULD be detectable in automated or repeatable hardware-in-the-loop tests.

## 15. Power requirements

- **PWR-001:** TALKEN MUST use a hierarchical power architecture spanning hardware, Linux kernel mechanisms, and product-level policy.
- **PWR-002:** A dedicated TALKEN Power Manager MUST coordinate product power policy and expose a versioned system API.
- **PWR-003:** Linux Runtime PM MUST be the default device-level power-management mechanism where supported.
- **PWR-004:** Suspend-to-RAM MUST be the target deep screen-off state when supported by the selected platform.
- **PWR-005:** S2Idle MAY be used as a bring-up or platform fallback but MUST NOT be assumed to meet final deep-idle targets.
- **PWR-006:** Hibernation MUST NOT be part of the first-generation baseline without a new decision.
- **PWR-007:** All enabled wakeup sources MUST have a documented purpose, capability path, and validation test.
- **PWR-008:** System and service behavior MUST minimize unnecessary polling and wakeups.
- **PWR-009:** Modem power behavior and host wake signaling MUST support the accepted telephony requirements during screen-off states.
- **PWR-010:** CPU/GPU/memory scaling MUST use supported kernel and platform mechanisms and MUST respect thermal limits.
- **PWR-011:** Battery and charger state MUST be exposed through a documented kernel-to-userspace interface.
- **PWR-012:** Hardware battery protection and charging safety MUST NOT depend on user-space availability.
- **PWR-013:** Thermal protection MUST override all non-safety performance and power preferences.
- **PWR-014:** Low-battery behavior MUST follow a staged conservation and safe-shutdown policy.
- **PWR-015:** Power and energy claims MUST be backed by reproducible workload measurements.
- **PWR-016:** The product MUST provide diagnostic evidence for suspend failures, wake reasons, and power regressions where the platform supports it.
- **PWR-017:** A separate always-on controller MUST NOT be added without a documented requirement and measured benefit.
- **PWR-018:** Battery safety protection MUST remain effective without Linux, user space, or a network connection.
- **PWR-019:** Charging MUST follow the selected cell/pack chemistry and supplier limits.
- **PWR-020:** The system MUST use a controlled power path between external input, system rails, and battery charging.
- **PWR-021:** Input and battery charge current MUST respect the most restrictive source, cable, connector, charger, cell, thermal, and system limit.
- **PWR-022:** Battery and external-source telemetry MUST be exposed through documented kernel-to-userspace interfaces.
- **PWR-023:** SoC, SoH, capacity, and cycle information MUST have documented definitions, accuracy, validity, and unknown-state behavior.
- **PWR-024:** Battery charge/health information MUST be available through a trusted system API and user-facing surface.
- **PWR-025:** Charging MUST remain safe in supported powered-off, suspend, recovery, and OS-failure states.
- **PWR-026:** If EU smartphone scope applies, the product MUST provide an optional user-selectable feature to terminate charging at 80% of full capacity.
- **PWR-027:** If EU smartphone scope applies, once the battery is full the default power-management behavior MUST stop supplying further charge power until charge falls below 95% of maximum charge capacity.
- **PWR-028:** If EU smartphone scope applies, required battery manufacture, first-use, full-cycle, and measured SoH information MUST be end-user accessible.
- **PWR-029:** Compatible replacement batteries MUST NOT be blocked by software part-pairing that impedes replacement, subject to legitimate safety compatibility checks and applicable law.
- **PWR-030:** USB-C/USB-PD behavior MUST meet applicable target-market charging requirements and preserve safe source/cable negotiation.
- **PWR-031:** The prototype MUST permit reproducible measurement of battery, input, and major system power behavior.
- **PWR-032:** Charging policy MUST reduce or stop charge as required by battery and system thermal limits.
- **PWR-033:** Each selected radio MUST define idle, active, scan, low-power, suspend, wake, and fault power states.
- **PWR-034:** Radio scanning, discovery, registration maintenance, GNSS tracking, and NFC polling MUST be bounded by documented purpose and energy policy.
- **PWR-035:** Radio wake sources and periodic modem/network maintenance MUST be documented and measured against suspend and standby targets.
- **PWR-036:** Power Manager MUST coordinate radio state with thermal, low-battery, airplane-mode, and emergency policies without bypassing radio safety/regulatory limits.
- **PWR-037:** Concurrent-radio energy and peak-current workloads MUST be included in system power budgeting and battery-life validation.
- **PWR-038:** Unused audio codec, amplifier, clock, and signal paths MUST be power-gated through supported DAPM/runtime-PM mechanisms.
- **PWR-039:** Audio idle streams, graph wakeups, and background processing MUST be minimized and measured.
- **PWR-040:** Active telephony and emergency-call audio MUST be preserved against noncritical media power-saving policies, subject to hardware safety and thermal protection.
- **PWR-041:** Camera sensors, receiver, ISP, actuators, flash, and encoders MUST use supported runtime power-management mechanisms and MUST be inactive when no authorized session requires them.
- **PWR-042:** Camera capture MUST acquire and release performance/power constraints according to active workload; continuous idle camera/ISP operation MUST NOT be used without a documented requirement.
- **PWR-043:** Sustained camera workloads MUST be included in thermal and energy validation, and thermal safety MUST override image-quality and frame-rate preferences.
- **PWR-044:** Sensor and GNSS devices MUST use supported runtime power-management and low-power modes; unused sensors/providers MUST NOT remain active without a documented requirement.
- **PWR-045:** Sensor sampling, batching, GNSS acquisition/tracking, background location, and wakeup requests MUST be bounded and coordinated with Power Manager.
- **PWR-046:** Sensor and location energy claims MUST be measured across idle, event-only, sampling, acquisition, tracking, suspend/resume, and concurrent-radio workloads.

## 16. Open decisions and required validation

1. Target battery-life goals and workload definitions.
2. Selected SoC support for deep suspend, CPUIdle, CPUFreq, Devfreq, wake routing, and retention.
3. Modem low-power modes and wake signaling during application-processor suspend.
4. Required wakeup-source list and priority.
5. Whether an auxiliary always-on controller is justified.
6. Battery chemistry, capacity, fuel gauge, PMIC, charger, and power-path architecture (detailed in [14 — Battery, Charging and Energy Storage Architecture](14-battery-charging-and-energy-storage-architecture.md)).
7. Thermal sensor placement, trip points, and enclosure temperature limits.
8. Display self-refresh, variable refresh, brightness, and panel-off behavior.
9. Radio coexistence and background connectivity policy.
10. Power instrumentation and production battery validation method.

## 17. Exit criteria

The power architecture can be promoted to an implementation baseline when:

- Product workloads and battery-life targets are accepted.
- A candidate SoC demonstrates stable suspend/resume with required wake sources.
- The modem can maintain required network behavior and wake the host as specified.
- Runtime PM is implemented and measured for critical devices.
- Battery, charger, thermal, and wakeup telemetry are available.
- Low-battery and thermal responses are validated.
- Total and subsystem power are measured under reproducible workloads.
- The design meets the accepted safety, thermal, responsiveness, and battery-life requirements.


## 18. References

The following upstream documentation describes the kernel and service mechanisms selected by this architecture. Platform support and measured behavior must still be verified for the chosen hardware.

- [Linux Runtime Power Management Framework](https://www.kernel.org/doc/html/latest/power/runtime_pm.html)
- [Linux Device Power Management Basics](https://www.kernel.org/doc/html/latest/driver-api/pm/devices.html)
- [Linux System Sleep States](https://www.kernel.org/doc/html/latest/admin-guide/pm/sleep-states.html)
- [Linux CPU Frequency Scaling](https://www.kernel.org/doc/html/latest/admin-guide/pm/cpufreq.html)
- [Linux Device Frequency Scaling](https://www.kernel.org/doc/html/latest/driver-api/devfreq.html)
- [Linux Power Supply Class](https://www.kernel.org/doc/html/latest/power/power_supply_class.html)
- [Linux Thermal Sysfs Interface](https://www.kernel.org/doc/html/latest/driver-api/thermal/sysfs-api.html)
- [systemd Sleep and Hibernation Configuration](https://www.freedesktop.org/software/systemd/man/latest/sleep.conf.d.html)


## 19. Network security and power coordination

Network security policy and requirements are defined in [20 — Connectivity and Network Security Architecture](20-connectivity-and-network-security-architecture.md).

- **PWR-047:** Wi-Fi scans, network keepalives, VPN rekey/heartbeat and background DNS activity MUST be bounded and measured.
- **PWR-048:** VPN and firewall policy MUST remain correct through suspend/resume and radio handover; power-saving MUST NOT silently weaken security.
- **PWR-049:** Network policy MUST define degraded behavior under low battery and thermal constraints while preserving required emergency communication.


## Accessibility workload policy

Accessibility workloads MUST be included in power, thermal and responsiveness validation. Power policy may coordinate speech/provider resource use, but MUST NOT silently disable an explicitly enabled critical assistive function. Suspend/resume must restore configured accessibility state. Any resource-related degradation must be surfaced accessibly where possible. See [22 — Accessibility, Assistive Technology and Inclusive Interaction](22-accessibility-assistive-technology-and-inclusive-interaction.md).


## 20. Verification and energy-regression integration (Stage 26)

Power and energy claims must follow the common test/evidence rules in [26 — Testing Strategy, Quality Assurance and Verification Engineering](26-testing-strategy-quality-assurance-and-verification-engineering.md).

Each power benchmark must record the exact hardware/software revision, workload, system/radio/display state, battery condition, temperature, RF/network environment, instrument identity/calibration and sampling method. Average energy and peak/transient current must be treated as different metrics. Power traces SHOULD be correlated with wake reasons, CPU/device residency, radio activity, service state and suspend/resume transitions.

Host or QEMU measurements cannot establish physical handset battery life, transient current, real suspend-to-RAM residency or thermal behavior. Hardware-dependent power gates remain blocked until a suitable board and measurement fixture exist. Numeric targets and regression tolerances must come from accepted requirements and measured baselines, not arbitrary values. See Issues #26 and #132 and ADR-0023 (PROPOSED).


## 21. Observability overhead and diagnostic power policy (Stage 27)

Logging, metrics, tracing and profiling are workloads subject to the same power budget as other platform functions. Normal production observation MUST be event-driven and bounded. Avoid high-frequency polling, continuous profiling, repeated exporter retries and unbounded crash/log writes.

The Power Manager may provide power-state context and coordinate when noncritical diagnostic work is paused, batched or deferred. It does not own log content or diagnostic authorization. Thermal and electrical protection always take precedence. Critical safety/security events must not be silently suppressed, but their recording path must remain bounded.

Diagnostic mode MUST have an explicit purpose, authorization, duration and resource budget and must end automatically on expiry/reboot or invalid authorization. Power overhead must be measured on target hardware. See [27 — Observability, Diagnostics, Logging and Crash Reporting](27-observability-diagnostics-logging-and-crash-reporting.md); OBS-015..OBS-027, OBS-036 and OBS-038.


## Reliability, resource budgets and safety integration

Power policy must coordinate with [28 — System Reliability](28-system-reliability-fault-tolerance-and-recovery-engineering.md) for brownout, shutdown and recovery behavior, and [29 — Performance and Resource Budgets](29-performance-responsiveness-and-resource-budget-architecture.md) for workload-based CPU, memory, storage, wakeup, energy and thermal budgets. Safety authority and independent protection are governed by [32 — Product Safety and Regulatory Readiness](32-product-safety-regulatory-and-compliance-readiness.md); platform runtime-PM and suspend claims require evidence under [31 — Hardware/Software Platform Integration Readiness](31-hardware-software-platform-integration-readiness.md).

No numerical energy or battery-life target is introduced by these links. Targets require representative workload and hardware evidence.
