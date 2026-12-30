# 04 — Hardware Architecture

> **Status:** Draft  
> **Architecture maturity:** Functional partition defined; component selection OPEN  
> **Applies to:** TALKEN smart-phone platform

## 1. Purpose

This document defines the hardware subsystems, their responsibilities, major interfaces, dependencies, and selection constraints.

It is a functional architecture, not a bill of materials. It does not prescribe a specific vendor, part number, processor architecture, modem, display, battery chemistry, or PCB stack-up.

## 2. Hardware design objectives

The hardware platform MUST support the accepted product direction:

1. Smart-phone capability.
2. Simple and coherent physical design.
3. Low energy consumption.
4. Strong project-level control and observability.
5. Safe operation, maintainability, and a credible path from prototype to integrated device.

Hardware choices SHOULD be evaluated as a system. A low-power processor is not sufficient if its modem, display, memory, or power-conversion losses dominate total energy use.

## 3. Functional hardware topology

The logical topology is:

```text
                         ┌──────────────────────────┐
                         │       User Interface     │
                         │ Display / Touch / Keys   │
                         └────────────┬─────────────┘
                                      │
┌─────────────────────┐    ┌──────────┴───────────┐    ┌────────────────────┐
│ Cameras / Sensors   ├────┤ Main Compute Platform├────┤ Storage / Memory   │
└─────────────────────┘    │ SoC / Processor       │    └────────────────────┘
                           └──────┬─────────┬───────┘
                                  │         │
                         ┌────────┘         └──────────────┐
                         │                                 │
                ┌────────▼────────┐               ┌────────▼─────────┐
                │ Connectivity    │               │ Audio Subsystem  │
                │ Wi-Fi / BT / etc│               │ Codec / Mics /   │
                └─────────────────┘               │ Speaker / Output │
                                                  └──────────────────┘
                                  │
                         ┌────────▼────────┐
                         │ Cellular Modem  │
                         │ SIM / RF / Ant. │
                         └─────────────────┘

                ┌─────────────────────────────────────────┐
                │ Power System                             │
                │ Battery / Protection / Charger / PMIC    │
                │ Regulators / Fuel Gauge / Thermal Sense  │
                └─────────────────────────────────────────┘
                       Supplies and monitors all domains
```

This diagram is conceptual. Actual partitioning may combine functions into a single SoC, module, PMIC, or board, or split them across multiple devices.

## 4. Main compute platform

### 4.1 Responsibility

The main compute platform runs the operating environment, system services, user interface, and application workloads.

It is expected to coordinate:

- Memory and storage access.
- Display and touch.
- Audio processing and routing.
- Wired and wireless connectivity.
- Camera and sensor interfaces, if included.
- Cellular modem control and data exchange.
- Power-state coordination.
- Secure boot and system recovery.

### 4.2 Architecture options

The main compute platform may be:

- A mobile application processor / SoC.
- An embedded MPU platform.
- A more integrated platform with selected connectivity functions.
- A split design where a main processor cooperates with dedicated controllers.

A microcontroller-only design MUST NOT be assumed sufficient for the smart-phone product category. It may still be useful for dedicated control functions or early subsystem prototypes.

### 4.3 Selection criteria

Candidate platforms MUST be compared by:

- Supported operating systems and kernel maturity.
- CPU performance for defined workloads.
- GPU/display capabilities and graphics stack support.
- Memory capacity, bandwidth, and power.
- Hardware video and image capabilities if required.
- Peripheral interfaces.
- Suspend, idle, and wakeup behavior.
- Security features and secure boot chain.
- Documentation, SDK, toolchain, and debug access.
- Long-term availability and vendor support.
- Thermal design requirements.
- Package, PCB, and assembly complexity.

No processor family or model is selected in this document.

## 5. Memory subsystem

Memory is divided into distinct roles:

### 5.1 Volatile memory

Main system memory is used for the operating environment, services, applications, graphics buffers, and runtime data.

Selection must consider:

- Minimum and target capacity based on the software workload.
- Bandwidth and latency.
- Active, self-refresh, and retention power.
- Package and routing constraints.
- Availability and compatibility with the chosen processor.

### 5.2 Non-volatile storage

Persistent storage holds the boot chain, operating system, applications, configuration, and user data.

Candidate technologies may include managed flash storage or other supported non-volatile memory. Selection must consider:

- Capacity and endurance.
- Random and sequential performance.
- Power during read, write, and idle.
- Data integrity and error handling.
- Secure storage and encryption support.
- Recovery and update requirements.
- Replaceability and sourcing constraints.

### 5.3 Memory requirements

- **HW-001:** Memory capacity MUST be derived from an explicit software workload and resource budget.
- **HW-002:** Persistent storage MUST support the update, recovery, and data-integrity strategy.
- **HW-003:** Memory selection MUST account for low-power and retention states.
- **HW-004:** Storage failure and corruption behavior MUST be considered in the system recovery design.

## 6. Display and touch subsystem

Detailed display, touch, presentation, input-routing, haptic, and validation contracts are defined in [12 — Display and Input Architecture](12-display-and-input-architecture.md). That document extends this subsystem description without selecting a panel or controller.

### 6.1 Display responsibilities

The display subsystem provides the primary visual output. It includes the panel, timing/control electronics, backlight or emissive drive, connectors, and required power rails.

Candidate display technologies are OPEN.

Selection criteria:

- Readability indoors and outdoors.
- Brightness range and minimum usable brightness.
- Power at representative brightness and refresh settings.
- Resolution, pixel density, aspect ratio, and physical size.
- Refresh behavior and support for low-power modes.
- Color quality and viewing angles.
- Availability, cost, and mechanical integration.
- Interface and driver support.
- Durability and cover-glass requirements.

### 6.2 Touch responsibilities

The touch subsystem converts user contact into input events.

Selection criteria:

- Multi-touch capability if required by the UI.
- Accuracy, latency, and edge behavior.
- Noise immunity and performance while charging.
- Controller power and interrupt/wakeup behavior.
- Driver and firmware availability.
- Integration with the display stack.

### 6.3 Requirements

- **HW-010:** Display and touch MUST be treated as separate functional interfaces even if supplied as one module.
- **HW-011:** Display power MUST be controllable independently enough to support dimming and low-power states.
- **HW-012:** Touch input SHOULD support interrupt-driven wakeup rather than continuous polling.
- **HW-013:** Display selection MUST be evaluated using measured power at representative brightness and refresh workloads.

Additional display/input requirements are defined as HW-070..HW-086 in [12 — Display and Input Architecture](12-display-and-input-architecture.md).

Display size, resolution, panel technology, refresh rate, and touch controller remain OPEN.

## 7. Cellular modem and RF subsystem

### 7.1 Responsibility

The cellular subsystem provides access to mobile networks. Depending on the selected platform, it may be a discrete modem module, a chipset subsystem, or an integrated solution.

It includes or interfaces with:

- Baseband/modem processing.
- RF transceiver and front-end.
- Power amplifiers and filters where applicable.
- Antenna paths and matching networks.
- SIM or eSIM functionality.
- Host control and data interfaces.
- Voice and audio routing.
- Modem firmware and its update/recovery process.

### 7.2 Design boundary

The modem MUST be treated as a separately managed subsystem, even when physically integrated with the main processor.

The hardware architecture must provide for:

- Power sequencing and reset control.
- Host communication and status signals.
- SIM/eSIM interface and provisioning constraints.
- RF and antenna integration.
- Peak transmit-current handling.
- Thermal behavior.
- Fault detection and recovery.
- Vendor firmware and certification dependencies.

### 7.3 RF and antenna constraints

Antenna design is part of the complete mechanical and electrical system. It cannot be finalized independently of enclosure materials, display, battery, PCB geometry, hand position, and radio bands.

The design process MUST consider:

- Target regions and supported bands.
- Antenna placement and keep-out zones.
- Ground plane and RF return paths.
- Matching and tuning provisions.
- Coexistence between cellular, Wi-Fi, Bluetooth, GNSS, and other radios.
- Conducted and radiated performance.
- User-hand effects and enclosure effects.
- Applicable radio and regulatory certification.

### 7.4 Requirements

- **HW-020:** Cellular hardware MUST be selected against documented target-market bands and network requirements.
- **HW-021:** Modem power supply MUST tolerate documented transmit-current peaks and transients without destabilizing other rails.
- **HW-022:** Modem reset, enable, status, and recovery interfaces MUST be defined.
- **HW-023:** Antenna and RF design MUST be validated in the final mechanical configuration.
- **HW-024:** SIM/eSIM support MUST be evaluated against target operator and regional requirements.
- **HW-025:** Vendor-controlled modem firmware, update constraints, and support lifetime MUST be documented.

No cellular generation, modem vendor, module, band set, or SIM form factor is selected yet.

## 8. Wi-Fi, Bluetooth, and other connectivity

Connectivity may be integrated into the main compute platform or provided by separate components. Detailed radio, RF, SIM/eSIM, coexistence, and compliance contracts are defined in [15 — Connectivity, Radio and RF Architecture](15-connectivity-radio-and-rf-architecture.md).

Each technology must have a documented use case, interface, power policy, coexistence behavior, antenna requirement, and software support plan.

Potential technologies include:

- Wi-Fi for local network and internet access.
- Bluetooth for accessories and peripherals.
- GNSS for satellite-based positioning.
- NFC for proximity and short-range interactions.
- USB for charging, data, accessories, and development.

The inclusion of each technology remains subject to product requirements. Do not add a radio merely because it is common in commercial phones. The detailed product-scope and verification model is defined in [15 — Connectivity, Radio and RF Architecture](15-connectivity-radio-and-rf-architecture.md).

## 9. Audio subsystem

### 9.1 Functional blocks

The audio subsystem may include:

- Microphones and acoustic ports.
- Audio codec or integrated audio interface.
- Speaker and amplifier.
- Earpiece or receiver.
- Headset or USB audio path.
- Digital audio interfaces.
- Acoustic and echo/noise processing.

### 9.2 Requirements

- **HW-030:** Audio hardware MUST support the accepted communication and user-interface use cases.
- **HW-031:** Microphone and speaker placement MUST be evaluated together with enclosure acoustics.
- **HW-032:** Audio power states MUST be coordinated with system and call states.
- **HW-033:** Audio routing MUST account for call, media, notification, and accessibility use cases.

The number and placement of microphones, speaker configuration, analog/digital interfaces, and wired audio support remain OPEN.

## 10. Camera and imaging subsystem

Camera hardware is currently OPEN at product level.

If included, the subsystem may require:

- Image sensor modules.
- Lens and mechanical alignment.
- Sensor power and clocking.
- High-speed data interfaces.
- ISP support, whether integrated or external.
- Flash or auxiliary illumination.
- Calibration and image-processing software.

The decision must account for software support, memory bandwidth, power, mechanical depth, privacy indicators, and the cost of a complete image pipeline. Camera inclusion must not be assumed from the word “smart phone” alone.

## 11. Sensors and location

Potential sensors include accelerometer, gyroscope, ambient-light sensor, proximity sensor, magnetometer, barometer, and GNSS receiver.

Each sensor must have a defined user or system purpose. The hardware design should avoid unnecessary always-on sensing.

Requirements for sensor selection:

- **HW-040:** Every included sensor MUST have a documented use case.
- **HW-041:** Sensor power and sampling modes MUST be included in the power budget.
- **HW-042:** Sensor and location data paths MUST be reflected in the privacy model.

The sensor list remains OPEN.

## 12. Power subsystem

The power subsystem includes:

- Battery cell or pack.
- Battery protection.
- Charger and charge control.
- Power management IC or discrete regulators.
- Fuel gauge or battery-monitoring function.
- Power-path management.
- Rail sequencing and reset behavior.
- Thermal sensing and protection.
- USB input and power negotiation, where supported.

Power-system behavior and software/hardware responsibilities are governed by [06 — Power Architecture](06-power-architecture.md). Detailed battery-pack, protection, charging, power-path, USB-C/PD, and fuel-gauge contracts are defined in [14 — Battery, Charging and Energy Storage Architecture](14-battery-charging-and-energy-storage-architecture.md). This hardware document remains authoritative for physical power components, electrical constraints, and safety interfaces.

### 12.1 Architecture requirements

- **HW-050:** Every major load MUST have documented voltage, current, sequencing, and transient requirements.
- **HW-051:** Power rails MUST be derived from the selected components' operating limits and system states.
- **HW-052:** The design MUST account for simultaneous peak loads, especially cellular transmission, display activity, CPU/GPU bursts, and charging.
- **HW-053:** Battery protection and charging MUST use components and processes appropriate to the selected cell and applicable safety requirements.
- **HW-054:** Battery state reporting MUST be sufficiently accurate for safe and predictable user-facing behavior.
- **HW-055:** The system MUST define behavior for low battery, thermal events, charger insertion/removal, and unexpected power loss.
- **HW-056:** Power measurements MUST be possible at subsystem or rail level during development.

Detailed battery/charging hardware requirements are defined as HW-113..HW-121 in [14 — Battery, Charging and Energy Storage Architecture](14-battery-charging-and-energy-storage-architecture.md).

### 12.2 Power-state model

At minimum, the hardware architecture must support evaluating these system states:

| State | Expected behavior |
|---|---|
| Active | Main compute, display, input, and required radios available |
| Interactive idle | UI available with reduced processing and display activity |
| Screen-off idle | Display off; essential background and network behavior controlled |
| Suspend / deep idle | Main platform in a low-power state with defined wake sources |
| Charging | Charge control active; system operation depends on thermal and power policy |
| Recovery | Minimum required hardware active for update/recovery |
| Critical battery | Controlled shutdown or safe low-power behavior |

Exact state definitions and current limits must be set after selecting candidate hardware.

## 13. USB and external interfaces

USB-C is a candidate physical connector, not yet an accepted selection.

The external interface specification must determine:

- Charging input requirements.
- Data roles and supported speeds.
- USB Power Delivery requirements, if any.
- Accessory and debugging behavior.
- Audio or display alternate modes, if needed.
- ESD and connector protection.
- Safe behavior when connected to unknown hosts or chargers.

Development-only debug access SHOULD be separated from end-user functions and disabled or restricted in production configurations.

## 14. PCB and board partitioning

The PCB architecture must account for:

- High-speed digital signal integrity.
- RF routing and antenna feeds.
- Power integrity and return paths.
- Sensitive analog audio paths.
- Thermal spreading.
- Connector placement and mechanical stress.
- Manufacturing tolerances and assembly process.
- Test points and production test access.
- Board stack-up, layer count, and routing density.

The number of boards is OPEN. A single-board design may reduce connectors but increase layout coupling; a multi-board design may improve modularity but add connectors, volume, cost, and failure points.

The board partition must be decided after the main component architecture and mechanical constraints are known.

## 15. Mechanical and thermal integration

Mechanical design is a hardware architecture concern, not a cosmetic phase at the end. The detailed packaging, enclosure, battery, RF, thermal, acoustics, ingress, serviceability, and manufacturing contracts are defined in [13 — Mechanical and Industrial Design Architecture](13-mechanical-and-industrial-design-architecture.md).

It affects:

- Antenna efficiency and RF tuning.
- Display and touch stack.
- Battery size and safety.
- Speaker and microphone acoustics.
- Connector accessibility.
- Heat spreading and skin temperature.
- Drop, torsion, ingress, and wear resistance.
- Repairability and assembly.

Requirements:

- **HW-060:** Mechanical design MUST preserve required RF clearances and antenna performance.
- **HW-061:** Thermal design MUST be validated under sustained and peak workloads.
- **HW-062:** Battery mounting and enclosure design MUST account for cell protection and safe service.
- **HW-063:** Critical connectors and components SHOULD be positioned with assembly and repairability in mind.

Detailed mechanical requirements are defined as HW-087..HW-112 in [13 — Mechanical and Industrial Design Architecture](13-mechanical-and-industrial-design-architecture.md).

Dimensions, materials, ingress protection, drop targets, and serviceability targets remain OPEN.

## 16. Debug, test, and manufacturing access

The prototype hardware SHOULD expose sufficient test access to diagnose:

- Power rails and current consumption.
- Boot and reset signals.
- Main processor debug interface.
- Storage and memory bring-up.
- Modem control and status.
- Serial logs and recovery mode.
- Key buses and subsystem interrupts.

Production hardware MUST define how debug access is secured, restricted, or disabled. Test pads and factory interfaces must not create an avoidable security vulnerability.

## 17. Hardware requirements coverage summary

The normative requirement definitions are located in the subsystem sections above or in the linked domain specifications. This table is a non-normative coverage map only; it intentionally does not redefine or repeat individual requirement identifiers.

| Coverage area | Requirement summary | Verification direction |
|---|---|---|
| Memory and persistent storage | Capacity, integrity, recovery compatibility, and low-power behavior derived from software workloads | Resource analysis, workload tests, fault injection, and recovery tests |
| Display and touch | Independent functional interfaces, controllable low-power behavior, interrupt-based wake where feasible, and measured display energy | Architecture/interface review, rail/state measurement, wakeup test, and power characterization |
| Cellular modem and RF (HW-020–025) | Cellular, RF, SIM, modem power and recovery constraints | Modem integration and RF validation |
| Audio (HW-030–033) | Audio use cases, acoustics, routing and power | Audio measurements and user tests |
| Sensors (HW-040–042) | Sensor use cases, privacy and power treatment | Requirements and power tests |
| Power (HW-050–056) | Core power rails, battery/charging safety and measurement | Power integrity and safety tests |
| Battery and charging (HW-113–121) | Battery pack, protection, power-path, gauge, thermal sensing, wired input and traceability | Supplier, hardware, safety, interoperability and service validation |
| Radio and RF (HW-122–131) | Cellular modem, RF front-end, antenna, Wi-Fi, Bluetooth, GNSS, NFC, SIM/eSIM and coexistence hardware where selected | Regional/operator, driver, RF, OTA, coexistence and certification validation |
| Mechanical (HW-060–063) | Initial mechanical, RF, thermal and repair constraints | Mechanical, RF, thermal validation |
| Mechanical and industrial design (HW-087–112) | Detailed packaging, battery, RF, thermal, enclosure, serviceability and manufacturing requirements | CAD, prototype, regulatory, repair, environmental, and production validation |
| Display and input (HW-070–086) | Display presentation, touch, input routing, physical controls, haptics, and failure behavior | Driver/compositor integration, physical usability, power, and fault-injection tests |

## 18. Open hardware decisions

The following decisions must remain OPEN until supported by requirements and evidence:

1. Main processor and SoC family.
2. Volatile memory type and capacity.
3. Persistent storage technology and capacity.
4. Display technology, size, resolution, refresh behavior, and touch controller.
5. Cellular modem architecture, supported bands, and SIM/eSIM strategy.
6. Wi-Fi, Bluetooth, GNSS, NFC, and other radio requirements (detailed in [15 — Connectivity, Radio and RF Architecture](15-connectivity-radio-and-rf-architecture.md)).
7. Audio architecture and acoustic design.
8. Camera inclusion and imaging architecture.
9. Sensor set.
10. Battery chemistry, capacity, form factor, and replaceability.
11. Charger, PMIC, power rails, and USB capabilities.
12. PCB count, stack-up, and board partition.
13. Enclosure materials, dimensions, and thermal strategy.
14. Debug, test, and manufacturing interfaces.

## 19. Required inputs before component selection

Before a component shortlist is approved, the project must produce:

- A prioritized feature and workload list.
- Target region and cellular requirements.
- Preliminary UI/display envelope.
- Software platform and application requirements.
- RAM and storage budget.
- Active, idle, suspend, and peak power budgets.
- Battery-life target with representative usage scenarios.
- Mechanical envelope and antenna constraints.
- Security, update, and recovery requirements.
- Cost, sourcing, lifecycle, and development-tool constraints.

## 20. Exit criteria

The hardware architecture is ready to enter component trade studies when:

- Every subsystem has a defined purpose and interface.
- Mandatory versus optional capabilities are identified.
- Critical electrical, thermal, RF, mechanical, and software dependencies are recorded.
- Initial resource and power budgets exist, even if expressed as ranges.
- Candidate component classes can be compared using the same evaluation criteria.
- No unresolved product-level decision is being hidden inside a component choice.
