# 14 — Battery, Charging and Energy Storage Architecture

> **Status:** Draft  
> **Architecture maturity:** Safety, control, power-path, telemetry, and validation boundaries proposed; cell chemistry, pack topology, capacity, charger, PMIC, USB power profile, and battery supplier remain OPEN  
> **Related decision:** [ADR-0011 — Hardware-Enforced Battery Safety and System-Managed Energy Policy](decisions/ADR-0011-battery-safety-and-energy-policy.md)

## 1. Purpose

This document defines the electrical and software architecture for storing, charging, protecting, monitoring, and distributing energy in TALKEN.

It connects the battery and charging hardware to the Linux power-supply subsystem, the TALKEN Power Manager, the mechanical service strategy, and the product's low-power and battery-life goals.

The architecture separates four functions that may be integrated physically but MUST remain distinct in responsibility:

1. Battery-pack safety and electrical protection.
2. Charging and system power-path control.
3. Battery measurement and state/health estimation.
4. Product-level power and charging policy.

This document does not select a cell, pack capacity, series/parallel topology, charger IC, PMIC, fuel gauge, connector, charging wattage, or fast-charging protocol.

## 2. Goals

The energy architecture MUST support:

- Safe charging and discharging within the selected cell/pack supplier's limits.
- Hardware protection that remains effective when Linux, user space, or the UI is unavailable.
- Efficient operation while external power is connected, whether the battery is charging, full, absent, or temporarily unavailable.
- Accurate and diagnosable battery state information.
- Predictable low-battery behavior and safe shutdown margin.
- Low-power operation across standby, screen-off, active use, charging, recovery, and thermal protection states.
- Battery replacement and long-term serviceability compatible with the mechanical architecture and target-market rules.
- Reproducible characterization of battery life, energy consumption, charging performance, and degradation.

## 3. Scope and non-goals

In scope:

- Cell and battery-pack boundary.
- Battery protection functions and thermal sensing.
- Fuel gauge and battery-monitoring functions.
- Charger, PMIC, and dynamic power-path responsibilities.
- Wired power input, connector protection, and USB-C / USB Power Delivery where applicable.
- Charging policy, charge limits, charge status, battery health, and cycle information.
- Suspend/off/recovery charging behavior and fault handling.
- Battery safety, regulatory inputs, and verification.

Not selected:

- Cell chemistry, cell supplier, pouch/prismatic/cylindrical format, cell count, or series/parallel topology.
- Rated voltage, minimum/maximum cell voltage, capacity, peak current, or temperature windows.
- Pack construction, protection IC, fuse, thermistor count, gauge location, or connector.
- Charger/PMIC, charging power, adapter profile, USB-PD revision, or proprietary fast-charge protocol.
- Wireless charging, reverse charging, or accessory power output.
- Battery-life target and numerical battery-health thresholds beyond applicable market requirements.

## 4. Functional architecture

### 4.1 Logical components

The battery and charging system contains these logical components:

| Component | Responsibility |
|---|---|
| Cell / cells | Electrochemical energy storage, with operating limits defined by the cell supplier. |
| Battery pack | Mechanical/electrical assembly, interconnect, identification, and any pack-level protective or monitoring functions. |
| Protection circuitry | Independent response to defined abnormal voltage, current, short-circuit, and temperature conditions. |
| Temperature sensing | Battery and charging-path temperature data used by hardware protection and charging control. |
| Fuel gauge / battery monitor | Measurement and estimation of voltage, current, temperature, state of charge, health, and cycle information where supported. |
| Charger | Executes the selected chemistry's charging profile and termination behavior within hardware limits. |
| Power-path controller / PMIC | Allocates available input power between system loads and battery charging and manages required power rails. |
| USB-C / power-input controller | Detects the connected source, negotiates supported input capabilities where required, and enforces port-level limits. |
| Linux power-supply drivers | Expose standardized power-source and battery properties and supported control operations to the kernel/userspace boundary. |
| TALKEN Power Manager | Applies product-level power, charging, thermal, and low-battery policy through approved system interfaces. |
| Settings / battery UI | Presents confirmed status, user settings, health information, warnings, and charge-limit controls. |

These functions MAY be integrated into one or more silicon components or located partly inside the battery pack. Integration MUST NOT remove the independent safety and policy boundaries.

### 4.2 Logical power path

A wired charging path is expected to follow this logical arrangement:

    USB-C receptacle / external DC input
        -> connector ESD and input protection
        -> port / USB-C / USB-PD controller, where required
        -> negotiated and hardware-limited input power
        -> charger and dynamic power-path controller
             -> regulated system power rails
             -> controlled battery charging path
        -> battery pack and its independent protection

    Battery pack
        -> pack protection / current path
        -> system power path
        -> regulated system rails

    Fuel gauge / voltage-current-temperature sensing
        -> kernel power-supply driver
        -> Linux power-supply class
        -> TALKEN system service / Power Manager
        -> UI and diagnostics

The external input MUST NOT be connected directly to the cell without the required chemistry-specific charging and protective circuitry.

The battery charger and the USB-PD controller are different functions. USB-PD negotiates what power the source may provide; the battery charger controls how the battery is charged. A negotiated USB-PD voltage is not a battery-cell charging voltage.

### 4.3 One logical battery domain

The first-generation software architecture SHOULD present one logical primary battery domain to the user and Power Manager, even if the eventual hardware has more than one cell or multiple monitoring devices.

Cell count, series/parallel topology, and internal pack arrangement remain OPEN. The software MUST NOT expose an unstable physical topology as if it were the product-level battery identity.

## 5. Battery pack architecture

### 5.1 Pack contract

Each candidate battery pack MUST have a supplier-backed specification covering:

- Cell chemistry and construction.
- Nominal, minimum, and maximum operating voltage.
- Rated capacity and its test conditions.
- Continuous and peak discharge current.
- Maximum charge current and permitted charge profile.
- Operating, charging, and storage temperature ranges.
- Internal resistance and expected variation over life.
- Cycle-life and storage-life data with defined conditions.
- Mechanical constraints, expansion allowance, shock/vibration limits, and retention requirements.
- Required protection functions and pack-level circuitry.
- Connector, pinout, polarity, sequencing, and identification.
- Applicable safety certifications, test reports, transport classification, and traceability.
- Supplier change-notification and product-support commitments.

The electrical and mechanical envelope MUST be based on the actual selected cell or pack specification. The architecture MUST NOT copy a generic lithium-ion voltage, current, or temperature threshold into a product design before cell selection.

### 5.2 Pack replacement boundary

The battery MUST have a documented service boundary. It MAY be an end-user-replaceable or professionally serviced pack, depending on target-market requirements and the selected mechanical design.

Cell-level repair is not assumed to be a user operation. Replacing a complete qualified pack and rebuilding a multi-cell pack are distinct service activities and MUST NOT be conflated.

The pack connector and identification mechanism MUST permit safe removal and installation, prevent incorrect polarity or unsafe connection where practical, and tolerate the defined service cycles.

### 5.3 Battery identification and compatibility

The platform MAY use pack identification or communication to obtain safe operating parameters and distinguish supported packs.

- Identification MUST NOT be treated as a substitute for electrical protection.
- Unknown or invalid pack data MUST lead to a documented safe response, not an unsafe default charge profile.
- A compatible replacement battery MUST NOT be disabled merely because it is not paired to a particular device serial number.
- Where software communication is needed for safety or correct monitoring, the design MUST document the required protocol and the behavior of compatible replacement packs.
- Any market-specific restriction on software-controlled battery replacement MUST be reviewed before production.

## 6. Independent protection architecture

### 6.1 Safety boundary

Battery protection MUST remain effective if the application processor is powered off, suspended, resetting, in recovery, or unable to execute user space.

The protection architecture MUST NOT depend solely on:

- The TALKEN shell or Settings UI.
- The TALKEN Power Manager.
- A userspace daemon or timer.
- A network connection or cloud service.
- A normal Linux shutdown path.

The selected cell/pack supplier's permitted operating limits and the applicable safety standards are authoritative inputs to circuit design and verification.

### 6.2 Protection functions

The hardware design MUST evaluate appropriate independent protection against:

- Cell over-voltage during charging.
- Cell under-voltage during discharge.
- Charge and discharge over-current.
- Short-circuit and abnormal load conditions.
- Battery and charger over-temperature.
- Unsafe input voltage or reverse-current conditions.
- Failure or disconnection of required temperature sensors.
- Charger-control lockup or abnormal charge termination behavior.

Not every function requires a separate discrete component. A suitable protection IC, charger, PMIC, thermal fuse, pack circuit, or integrated platform may implement multiple functions, provided the safety case demonstrates the required independent behavior.

### 6.3 Protection versus product policy

Hardware protection defines hard safety limits. The Power Manager and charging policy operate within those limits.

For example, the Power Manager may request a lower charging current or an 80% charge limit, but it MUST NOT be able to override a hardware over-temperature cutoff or raise current/voltage beyond the limits enforced by the charger and protection circuit.

Any software-set charging parameter MUST be range-limited by the hardware and validated against the cell's permitted profile.

## 7. Charging and power-path architecture

### 7.1 Charger responsibilities

The charger MUST implement a charging profile approved for the selected cell chemistry and pack.

For a selected lithium-ion chemistry, this commonly includes chemistry-specific precharge, constant-current/constant-voltage stages, current taper/termination, recharge conditions, temperature qualification, and safety timeouts. Exact thresholds and phase conditions MUST come from the selected cell/pack requirements and charger design, not from this generic architecture.

The charger hardware SHOULD provide watchdog or equivalent protection against a stalled charge-control path. Safe charge termination and thermal behavior MUST not depend exclusively on periodic user-space commands.

### 7.2 Dynamic power-path management

The power-path controller MUST support the required system workloads while external power is connected.

It MUST account for:

- Negotiated input voltage/current/power.
- USB-C cable and source capabilities.
- Port and input-protection limits.
- Charger input and thermal limits.
- Current system load and transient demand.
- Battery charge limits and state.
- Battery temperature and permitted charge profile.
- Thermal constraints on the device and enclosure.

The active input and charging allocation MUST be limited by the most restrictive applicable constraint.

The architecture SHOULD support the system running from an external source while charging the battery when supported by the selected hardware. Source removal or input collapse MUST trigger a controlled transition to battery power without corrupting persistent data or abruptly resetting the system under normal supported conditions.

### 7.3 Input and charge current limits

The USB input current limit and battery charge current are distinct values.

- USB input current MUST respect source advertisement/negotiation, cable rating, connector, protection, and charger limits.
- Battery charge current MUST respect the selected cell/pack charge profile, temperature, state of charge, and battery/charger thermal limits.
- System load MUST be accounted for before allocating remaining input capacity to charging.
- When input capability falls or thermal conditions worsen, the charger MUST reduce or stop charging safely.
- Recovery after an input or temperature fault MUST follow a controlled and documented requalification process.

### 7.4 USB-C and USB Power Delivery

USB-C remains a candidate connector in the existing Hardware Architecture. No connector or PD profile is selected solely by this document.

For a smartphone placed on the EU market and capable of wired charging, the applicable common-charger rules require a USB Type-C receptacle. Where wired charging is supported above 5 V, above 3 A, or above 15 W, USB Power Delivery support is required under the applicable Radio Equipment Directive provisions. Any additional charging protocol must preserve the required USB-PD functionality and interoperability.

Therefore:

- EU market applicability MUST be determined before connector freeze.
- A USB-C port MUST remain accessible and operational for the intended charging path.
- If USB-PD applies, the complete source negotiation and sink behavior MUST be validated with compatible sources and cables.
- Proprietary fast charging MUST NOT silently bypass input protection, cell limits, thermal policy, or required PD interoperability.
- Exact voltage, current, wattage, supported PDO/APDO profiles, and charge rate remain OPEN.
- Wireless charging and reverse charging are DEFERRED unless a user requirement justifies their cost, losses, volume, and thermal effects.

### 7.5 Charging while off, suspended, or in recovery

Charging MUST be safe when the main operating system is not running, including supported powered-off charging and recovery states.

- Charger safety and basic charge termination MUST be handled by hardware.
- The Power Manager MAY adjust supported policy while Linux is active.
- Suspend MUST not prevent required temperature monitoring or protection.
- Charger insertion/removal and battery faults MUST be handled through the platform's supported wake and power-state behavior.
- The powered-off charging UI, boot threshold, and user-facing behavior remain OPEN.

## 8. Battery measurement and fuel gauge

### 8.1 Measurement responsibilities

The monitoring system SHOULD provide, where supported and sufficiently accurate:

- Battery voltage.
- Battery current and charge/discharge direction.
- Battery temperature.
- Remaining charge or energy.
- State of charge (SoC).
- Full-charge capacity and design/rated capacity.
- State of health (SoH) or measured remaining capacity relative to rated capacity.
- Cycle count using a documented definition.
- Battery manufacture date and first-use date, where available and required.
- Battery presence, health/fault status, and identification.

A fuel gauge MAY be integrated into the pack, charger, PMIC, or a separate monitoring component. Its location is OPEN.

### 8.2 State of charge

State of charge is an estimate, not a direct measurement of remaining usable runtime.

The gauge and software MUST distinguish:
- Rated/design capacity.
- Current estimated full-charge capacity.
- Remaining charge/energy.
- Percentage state of charge.
- Charge current and status.

TALKEN MUST NOT imply that a displayed percentage guarantees a particular remaining runtime. Estimation quality MUST be characterized over load, temperature, aging, rest periods, and charge/discharge profiles.

The system SHOULD expose data quality, validity, stale-data, and unknown states so that the UI and shutdown policy do not act on invalid or misleading telemetry.

### 8.3 State of health and cycle count

State of health MUST use a documented definition tied to measured or estimated remaining full-charge capacity relative to rated capacity, where supported.

Cycle count MUST use a documented reference (for example, equivalent full cycles against rated capacity) and MUST NOT treat every partial charge as one full cycle.

The gauge's accuracy, learning behavior, calibration needs, persistence across power loss, and replacement-pack initialization MUST be validated.

### 8.4 Linux interface

The Linux power-supply class is the baseline kernel-to-userspace interface for batteries and external power sources.

- Kernel drivers MUST use standard power-supply properties and units where applicable.
- Charge and energy quantities MUST NOT be conflated.
- Properties not supported by hardware MUST remain unavailable or unknown rather than being fabricated.
- Vendor-specific properties MAY be used where no common property exists, but MUST be documented and kept behind the TALKEN service boundary.
- Applications MUST NOT read raw gauge buses or charger registers directly.
- A system service MUST provide versioned product-level APIs for UI, diagnostics, and authorized consumers.

The Power Manager and battery UI MUST use validated service data rather than independently interpreting vendor registers.

## 9. Product charging policy

### 9.1 Policy ownership

The charger and protection circuit enforce hardware limits. The TALKEN Power Manager owns product-level charging policy and requests supported configuration through the platform's approved kernel/driver interface.

The Settings UI may request policy changes; it is not the safety authority.

### 9.2 Charge-limit feature

A user-selectable charge limit MAY be provided as a battery-longevity feature.

For an EU smartphone within Commission Regulation (EU) 2023/1670, the product MUST include an optional user-selectable feature that automatically terminates charging when the battery reaches 80% of its full capacity. When enabled, periodic full charges MAY be performed to maintain accurate SoC estimates, and the user must be informed about the feature and its battery-lifetime purpose.

The feature MUST:
- Be clearly optional and user-controlled.
- Distinguish the charge limit from the battery's rated capacity or health.
- Show whether the limit is enabled and whether it is currently active.
- Avoid repeatedly cycling the battery around a narrow threshold.
- Allow policy-defined exceptions only when consistent with user choice and applicable requirements.
- Retain safety protection regardless of the configured target.

The charge-limit control, initial default, and any scheduling behavior remain OPEN outside mandatory market requirements.

### 9.3 Full-charge hold behavior

For an EU smartphone within scope of Commission Regulation (EU) 2023/1670, the power-management feature MUST by default ensure that once the battery is fully charged, no further charging power is supplied to the battery unless the charge level drops below 95% of its maximum charge capacity.

This is distinct from the optional 80% user-selected charge-limit feature. The two behaviors MUST be represented separately in requirements and tests.

### 9.4 Thermal and lifecycle-aware charging

The charging policy SHOULD reduce charge rate or suspend charging when required by battery temperature, charger temperature, enclosure temperature, cell limits, or thermal protection.

The system MAY use optimized charging based on user schedules only where it can be implemented locally, predictably, and without requiring a cloud account.

No fast-charging wattage or charge-time promise may be made before representative hardware testing. Battery longevity and safety take priority over an unsupported peak-charge marketing target.

### 9.5 User-visible battery information

The user interface SHOULD show:
- Charging, discharging, full, not charging, or unknown status.
- Battery percentage and charging source.
- Charge-limit setting and current target, if supported.
- Battery health and estimated capacity where reliable.
- Warnings for battery faults, temperature conditions, or unsupported chargers.
- Estimated remaining time only when the estimate is sufficiently reliable and clearly labelled.

For EU smartphones within scope, Settings or another end-user-accessible location MUST record and expose the required battery manufacture date, first-use date, full charge/discharge cycle count (referenced to rated capacity), and measured SoH (remaining full-charge capacity relative to rated capacity).

## 10. Replacement, compatibility, and software policy

Battery replacement requirements are coordinated with [13 — Mechanical and Industrial Design Architecture](13-mechanical-and-industrial-design-architecture.md).

Where compatible replacement batteries are supported:
- The pack and platform MUST define the electrical, thermal, mechanical, and identification requirements for compatibility.
- Safety communication MAY be used to reject an unsafe or genuinely incompatible pack.
- Software MUST NOT use device-specific part pairing to block a compatible replacement or silently remove essential functionality.
- A non-original battery warning MAY be shown when useful, but it MUST NOT prevent otherwise safe operation of a compatible replacement.
- Required diagnostic, firmware, service, and post-replacement calibration procedures MUST be documented.

If EU smartphone rules apply, spare-part availability, repair information, serialised-part procedures, and battery replacement routes MUST be checked against Regulation (EU) 2023/1670 Annex II B and the applicable Battery Regulation provisions.

## 11. Fault handling and degraded modes

| Fault | Required behavior |
|---|---|
| Battery absent | Do not attempt battery charging; continue external-power operation only if the power path supports it safely. |
| Invalid or stale gauge data | Mark telemetry unknown/degraded; do not make unsupported runtime or health claims. |
| Battery temperature sensor open/short or implausible | Inhibit charging or enter the supplier-defined safe behavior; report the fault. |
| Battery over/under-voltage | Hardware protection MUST act independently of Linux. |
| Battery over-current or short | Hardware protection MUST isolate or limit the unsafe path according to the design. |
| Charger or power-path fault | Stop or constrain charging; preserve safe system operation if possible. |
| USB source or cable unsupported | Use a safe supported input mode or reject charging; never exceed negotiated capability. |
| Input power removed | Transition to battery power without corruption under supported operating conditions. |
| Battery near depletion | Stage conservation and orderly shutdown before protection cutoff. |
| Linux/Power Manager unavailable | Hardware charger and protection remain safe; no user-space dependency for hard limits. |
| Battery replacement/identification failure | Avoid an unsafe charge profile; expose a diagnostic state and defined compatibility decision. |
| Excessive device or battery temperature | Hardware protection and thermal policy reduce or stop charging as required by component limits. |

## 12. Security and diagnostics

- Charger configuration and battery-monitor controls MUST be restricted to trusted platform components.
- Applications MUST NOT access raw I2C/SPI gauge buses, charger registers, PMIC controls, or battery protection interfaces.
- Calibration and pack configuration data MUST be authenticated or protected against unintended modification where applicable.
- Diagnostics MUST avoid recording user behavior or location information through power telemetry.
- Raw battery telemetry and charge history MUST be protected from unauthorized modification.
- Safety faults MUST be retained in a diagnosable form where practical, including the source, timestamp, and relevant measured values.
- Debug access to charging controls MUST be restricted in production.

## 13. Power, energy, and battery-life validation

### 13.1 Workload definition

Battery-life and charging claims MUST use reproducible workload profiles. At minimum, the validation plan SHOULD account for:

- Standby with cellular registration.
- Screen-off connected idle.
- Messaging and notifications.
- Voice calls and cellular transmission.
- Web or application interaction.
- Media playback and audio output.
- Navigation/location, if included in the product.
- Camera capture, if included.
- Charging while powered off.
- Charging during interactive use.
- Suspend, wake, recovery, and low-battery shutdown.
- Thermal protection and low-temperature charging restrictions.

Each workload MUST define screen brightness/refresh behavior, network conditions, radio activity, audio level, CPU/GPU activity, background services, ambient temperature, and test duration.

### 13.2 Required measurements

The prototype SHOULD permit measurement of:
- Battery voltage and current.
- Charge input voltage/current/power.
- System load and major rail power.
- Battery and charger temperature.
- Charge time and energy from defined SoC ranges.
- SOC/SOH estimation error against controlled reference measurements.
- Charge/discharge efficiency and idle drain.
- Input negotiation and cable/source compatibility.
- Protection and fault response timing.
- Capacity retention and cycle endurance.

### 13.3 Safety and lifecycle testing

The test plan MUST include supplier-backed and applicable-standard safety tests for the selected cell/pack, along with system-level tests for charging, thermal, mechanical, protection, and service integration.

The current IEC catalogue lists IEC 62133-2:2017+A1:2021 as the consolidated lithium-cell/battery safety publication. The selected cell/pack and market-specific certification plan MUST confirm the applicable edition, national adoption, amendments, and any newer edition before design freeze or certification. This document does not claim that a component or finished TALKEN device is certified.

For EU smartphone scope, battery cycle endurance MUST be validated against the applicable smartphone requirements, including at least 800 cycles at 80% remaining capacity under the specified test conditions. If the professional/generalist alternative battery-replacement route is used, its separate 83% at 500 cycles, 80% at 1,000 cycles, and IP67 conditions must also be assessed.

## 14. Conditional regulatory requirements

Target markets are not yet selected. The following requirements apply only after product classification and market applicability are confirmed.

### 14.1 EU smartphone ecodesign

If TALKEN is placed on the EU market as a smartphone within Commission Regulation (EU) 2023/1670 scope, Annex II B includes requirements for:

- Smartphone battery endurance of at least 800 cycles with at least 80% remaining capacity.
- Optional user-selectable charging termination at 80% of full capacity, with the required user information.
- Default behavior that supplies no further charging power to the battery after full charge until charge level drops below 95%.
- End-user-accessible battery manufacture date, first-use date, full charge/discharge cycle count, and measured SoH.
- Battery and other spare-part availability and repair information.
- Battery replacement by a layperson in a use environment using no tools, supplied tools, or basic tools with reusable/resupplied fasteners; or the alternative generalist/workshop repair route with the specified tool, durability, and IP67 conditions.
- Rules concerning serialised replacement parts and access to required software/firmware tools.

The two battery replacement routes MUST NOT be conflated. The alternative route is a generalist-capable workshop process under the repair criteria referred to by Annex II B 1.1(5)(c)(ii), plus the specified battery endurance and IP67 requirements; it is not simply an unrestricted professional-only replacement path.

The European Commission's Notice C/2026/5531, dated 22 October 2026, explains the interaction between the smartphone-specific ecodesign regime and the general Battery Regulation removability rules. It states that Regulation (EU) 2023/1670 battery replacement provisions prevail for smartphones within its scope, while other relevant requirements such as spare-part availability and serialised-part software access must also be considered.

### 14.2 EU common charger

For a smartphone placed on the EU market and capable of wired charging, the common-charger provisions require USB Type-C. Where wired charging is supported above 5 V, above 3 A, or above 15 W, USB Power Delivery is required under the applicable rules. Additional charging protocols must preserve the required USB-PD functionality.

### 14.3 Lithium battery safety

Where a portable sealed rechargeable lithium cell or battery is selected, IEC 62133-2 is a key safety-standard input. Other battery, transport, product safety, electromagnetic compatibility, radio, charger, and national market requirements MUST be identified for the final product and supply chain.

The exact legal and standards matrix remains OPEN until target markets, product classification, cell/pack, and charger are selected. This section is an engineering design input, not legal advice or a compliance determination.

## 15. Requirements

### 15.1 Power-management requirements

| ID | Requirement | Verification direction |
|---|---|---|
| PWR-018 | Battery safety protection MUST remain effective without Linux, user space, or a network connection. | Hardware fault and power-removal tests |
| PWR-019 | Charging MUST follow the selected cell/pack chemistry and supplier limits. | Charger profile and cell-supplier review |
| PWR-020 | The system MUST use a controlled power path between external input, system rails, and battery charging. | Power-path transition and load test |
| PWR-021 | Input and battery charge current MUST respect the most restrictive source, cable, connector, charger, cell, thermal, and system limit. | Electrical and thermal characterization |
| PWR-022 | Battery and external-source telemetry MUST be exposed through documented kernel-to-userspace interfaces. | Driver and power-supply ABI test |
| PWR-023 | SoC, SoH, capacity, and cycle information MUST have documented definitions, accuracy, validity, and unknown-state behavior. | Gauge characterization |
| PWR-024 | Battery charge/health information MUST be available through a trusted system API and user-facing surface. | API, privacy, and UI tests |
| PWR-025 | Charging MUST remain safe in supported powered-off, suspend, recovery, and OS-failure states. | State-transition and fault-injection tests |
| PWR-026 | If EU smartphone scope applies, the product MUST provide an optional user-selectable feature to terminate charging at 80% of full capacity. | Regulatory and user-setting test |
| PWR-027 | If EU smartphone scope applies, once the battery is full the default power-management behavior MUST stop supplying further charge power until charge falls below 95% of maximum charge capacity. | Charging-policy test |
| PWR-028 | If EU smartphone scope applies, required battery manufacture, first-use, full-cycle, and measured SoH information MUST be end-user accessible. | Data and Settings verification |
| PWR-029 | Compatible replacement batteries MUST NOT be blocked by software part-pairing that impedes replacement, subject to legitimate safety compatibility checks and applicable law. | Replacement-pack and software authorization test |
| PWR-030 | USB-C/USB-PD behavior MUST meet applicable target-market charging requirements and preserve safe source/cable negotiation. | Compatibility and regulatory test |
| PWR-031 | The prototype MUST permit reproducible measurement of battery, input, and major system power behavior. | Instrumentation review and measurement test |
| PWR-032 | Charging policy MUST reduce or stop charge as required by battery and system thermal limits. | Temperature-chamber and fault tests |

### 15.2 Battery and charging hardware requirements

| ID | Requirement | Verification direction |
|---|---|---|
| HW-113 | Battery pack ratings, cell topology, limits, and mechanical/electrical interface MUST be documented from the selected supplier. | Supplier datasheet and interface review |
| HW-114 | Independent battery protection MUST cover the required abnormal voltage, current, short-circuit, and temperature conditions. | Protection design review and safety tests |
| HW-115 | Charger and power-path hardware MUST support controlled battery charging and system-load allocation. | Charger/power-path characterization |
| HW-116 | Fuel-gauge or battery-monitor hardware MUST expose the required measured/estimated battery properties with documented accuracy. | Gauge data and calibration test |
| HW-117 | Battery and charger temperature sensing MUST cover the required thermal limits and sensor-failure behavior. | Thermal and sensor fault test |
| HW-118 | Wired input hardware MUST provide the required connector, ESD/input protection, source detection, and negotiated power limits for the target market. | Electrical, interoperability, and regulatory tests |
| HW-119 | Prototype hardware SHOULD provide safe test access for battery current, input power, charger state, and temperature measurement. | Test-point and instrumentation review |
| HW-120 | Battery service connection and pack identification MUST support safe removal, replacement, and defined compatible-pack behavior. | Service and replacement-pack tests |
| HW-121 | Battery and charging assemblies MUST have supplier, revision, safety, and lifecycle traceability. | Supply-chain and production audit |

## 16. Open decisions

The following decisions remain OPEN:

1. Target markets, product classification, and final regulatory profile.
2. Cell chemistry, format, count, series/parallel topology, and battery-pack supplier.
3. Rated capacity, voltage range, continuous/peak current, and battery-life target.
4. Pack-level versus board-level location of protection and fuel-gauge functions.
5. Primary/secondary protection architecture and required redundancy.
6. Charger, PMIC, power-path, gauge, temperature sensor, and port-controller components.
7. USB-C connector and supported USB-PD voltage/current/power profiles.
8. Charging rate, time target, thermal behavior, and fast-charging protocol.
9. User charge limit, optimized charging, and charging-schedule controls outside mandatory market rules.
10. Wireless charging and reverse/accessory power requirements.
11. Battery replacement model, pack authentication/identification, and spare-part strategy.
12. Battery calibration, cycle-count definition, SoH algorithm, and user-visible data accuracy.
13. System behavior for battery removal, gauge loss, charger fault, and powered-off charging.
14. Battery-life, charging, safety, and lifetime verification profiles.

## 17. Exit criteria

The battery and charging architecture is ready to enter component trade studies when:

- A workload-based battery-life and peak-power budget exists.
- Target markets and applicable charging/battery rules are identified.
- Candidate cell/pack suppliers provide complete electrical, thermal, mechanical, and safety data.
- Independent protection, charging, power-path, and telemetry responsibilities are mapped to candidate hardware.
- USB input and charging profiles can be evaluated against source, cable, thermal, and regulatory limits.
- The battery replacement path is reconciled with the mechanical service architecture.
- Test instrumentation and repeatable safety, charge, power, and aging test plans exist.
- No cell, pack, PMIC, charger, gauge, or charging profile is treated as selected without supporting evidence and a recorded decision.

## 18. Implementation issues

- [#76 — Battery cell chemistry, pack topology, and supplier candidates](https://github.com/medishen/Talken/issues/76)
- [#77 — Charger, dynamic power-path, and USB-C/Power Delivery integration](https://github.com/medishen/Talken/issues/77)
- [#78 — Independent battery protection, temperature sensing, and fault responses](https://github.com/medishen/Talken/issues/78)
- [#79 — Fuel-gauge telemetry, battery health, and charging policy](https://github.com/medishen/Talken/issues/79)
- [#80 — Battery safety, charging, lifetime, and market-compliance verification](https://github.com/medishen/Talken/issues/80)

## 19. References

- Linux power-supply class: https://docs.kernel.org/power/power_supply_class.html
- Linux Charger Manager: https://docs.kernel.org/power/charger-manager.html
- Linux power-supply ABI: https://docs.kernel.org/admin-guide/abi-testing.html
- USB-IF — USB Power Delivery: https://usb.org/usb-charger-pd
- Directive (EU) 2022/2380 — Common charger requirements: https://eur-lex.europa.eu/eli/dir/2022/2380/oj/eng
- Commission Regulation (EU) 2023/1670 — Smartphone ecodesign requirements: https://eur-lex.europa.eu/eli/reg/2023/1670/oj/eng
- Commission Notice C/2026/5531 — Battery removability and replaceability guidance: https://eur-lex.europa.eu/eli/C/2026/5531/oj
- IEC 62133-2:2017+A1:2021 — Safety requirements for portable sealed secondary lithium cells and batteries: https://webstore.iec.ch/en/publication/70017

These references describe interfaces, standards, or legal requirements. They do not prove that a future TALKEN design has been tested, certified, or found compliant.


## Platform, performance and regulatory integration

Battery/charger/PMIC selection and integration must pass the complete platform evidence process in [31 — Hardware/Software Platform Integration Readiness](31-hardware-software-platform-integration-readiness.md). Workload-based battery, power and thermal measurements are defined in [29 — Performance and Resource Budgets](29-performance-responsiveness-and-resource-budget-architecture.md), while independent protection, hazard analysis, battery standards, repairability and market obligations are addressed in [32 — Product Safety and Regulatory Readiness](32-product-safety-regulatory-and-compliance-readiness.md).

Cell chemistry, pack topology, charger/PMIC, capacity and replaceability strategy remain OPEN until candidate hardware and market-specific assessment provide evidence. A software power-management policy is not a substitute for independent battery protection.
