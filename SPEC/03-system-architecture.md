# 03 — System Architecture

> **Status:** Draft  
> **Architecture maturity:** Conceptual baseline; implementation platform OPEN

## 1. Purpose

This document defines the major subsystems of TALKEN, their responsibilities, and the boundaries that must remain explicit while implementation choices are evaluated.

It does not select a processor, kernel, operating system, modem, or UI framework. Those decisions require measurable requirements and documented trade-offs.

## 2. Architecture goals

The architecture MUST support:

- A coherent smart-phone user experience.
- Low-power operation across active, idle, suspend, and charging states.
- Strong separation between hardware-specific code and higher-level product behavior.
- Reliable communication between the application processor and communication subsystem.
- Secure boot, storage, communication, and system updates.
- Useful diagnostics and recovery.
- Reproducible development and testing.
- Incremental prototyping without locking the final design to temporary hardware.

## 3. Conceptual system decomposition

The system is divided into the following logical areas. These are responsibility boundaries, not a requirement that each area be a separate process or executable.

### 3.1 User Experience Layer

Responsibilities:

- Home/launcher experience.
- Navigation and system interaction.
- Notifications and status presentation.
- Settings and device configuration.
- Visual design system, typography, motion, and accessibility.
- Input handling and feedback.

Constraints:

- UI behavior SHOULD remain independent of specific display and touch controller hardware.
- UI rendering and animation MUST respect power and performance budgets.
- Critical system state MUST be communicated clearly.

### 3.2 Application Layer

Responsibilities:

- Built-in applications.
- Third-party or user-installed applications, if supported.
- Application lifecycle and permissions.
- Application-facing APIs.
- Resource and background execution policies.

Open design questions:

- Native application model versus managed runtime.
- Process isolation and sandboxing model.
- Application packaging, signing, installation, and removal.
- Compatibility guarantees and supported APIs.

### 3.3 System Services Layer

Potential responsibilities include:

- Telephony and messaging integration.
- Connectivity management.
- Contacts and personal information services.
- Audio routing.
- Location and sensor services.
- Storage and media services.
- Notification delivery.
- Power policy and battery reporting.
- Time, locale, and input methods.
- Update and recovery coordination.

The final service set depends on accepted product requirements.

### 3.4 Operating Environment / Kernel

Responsibilities depend on the selected platform and may include:

- Process or task scheduling.
- Memory management and protection.
- Interrupt handling.
- Device access and driver framework.
- Inter-process communication.
- Timers and synchronization.
- Filesystem and storage interfaces.
- Power-state coordination.
- Security isolation.

**OPEN:** The operating environment may be based on a general-purpose OS, an RTOS, a hybrid architecture, or a more specialized design. No choice is accepted yet.

A custom kernel is not automatically the best way to achieve control. The decision must account for modem integration, application requirements, driver availability, security maintenance, power behavior, and development cost.

### 3.5 Hardware Abstraction and Drivers

Responsibilities:

- Provide stable software interfaces to hardware.
- Encapsulate device-specific protocols and registers.
- Manage device initialization, interrupts, errors, and power states.
- Expose diagnostics without leaking unnecessary hardware details into applications.

Driver interfaces SHOULD be explicit and versioned where compatibility matters.

### 3.6 Hardware Platform

The physical system is expected to contain these functional subsystems:

- Main processing platform.
- Volatile and non-volatile memory.
- Display and touch input.
- Cellular modem and SIM/eSIM subsystem.
- Antenna and RF path.
- Audio input/output.
- Battery, charger, protection, and power regulation.
- Wired and wireless connectivity.
- Optional sensors, cameras, and location hardware.
- PCB, connectors, enclosure, and thermal/mechanical structures.

The exact component partitioning remains OPEN.

## 4. Communication subsystem boundary

Cellular communication is a major architectural boundary and must be treated separately from ordinary application processing.

The design must determine:

- Whether the modem is an independent module or integrated subsystem.
- The host interface and command/control protocol.
- How voice, messaging, data, SIM state, network registration, and emergency functions are exposed.
- Audio routing and timing requirements.
- Power sequencing and peak-current requirements.
- Firmware ownership, update policy, and vendor dependencies.
- Recovery behavior when the modem becomes unresponsive.

The application processor MUST NOT assume that the modem is always available or that its state changes synchronously.

The modem interface SHOULD be isolated behind a dedicated system service or equivalent boundary.

## 5. Data and control flows

The architecture must explicitly document at least these flows:

1. Touch/input event → input driver → input subsystem → UI/application.
2. Application request → system API → system service → driver or hardware.
3. Network request → connectivity service → modem or wireless subsystem.
4. Incoming call/message → modem → communication service → notification/UI/audio.
5. Battery/power event → power subsystem → operating environment → services/UI.
6. Update package → verification → installation → reboot/recovery.
7. User data → storage service → filesystem/block device → physical storage.

The detailed protocols and sequence diagrams will be added in subsystem specifications.

## 6. Power architecture as a cross-cutting system

Power management is not confined to a battery driver. It affects every layer.

The system SHOULD coordinate:

- CPU frequency and idle states.
- Display brightness and refresh behavior.
- Memory retention and suspend.
- Radio/modem states and network activity.
- Sensor sampling and wakeup sources.
- Background application scheduling.
- Storage activity.
- Charging and thermal policy.

Each subsystem must document its power states, transitions, wakeup behavior, and failure handling.

## 7. Security architecture as a cross-cutting system

Security boundaries must be defined across:

- Boot ROM and bootloader.
- Firmware and operating environment.
- Application isolation and permissions.
- User and system data storage.
- Network and radio interfaces.
- Debug and manufacturing interfaces.
- Update signing, rollback protection, and recovery.
- Physical access and device reset.

The security model must be designed with the selected processor and OS capabilities in mind. It must not be postponed until after the software architecture is fixed.

## 8. Development architecture

Development SHOULD proceed through replaceable layers:

1. Host-side simulation for UI and application behavior.
2. Hardware-independent services and interfaces.
3. Development boards or subsystem prototypes.
4. Integrated prototype hardware.
5. Production-intent hardware and validation.

The simulator is a development and test tool, not the product architecture itself. It SHOULD reuse portable application and service logic where practical, while clearly marking simulated hardware behavior.

## 9. Architecture constraints

- **SYS-001:** Major subsystems MUST have documented responsibilities and interfaces.
- **SYS-002:** Hardware-specific implementation SHOULD be isolated behind drivers or equivalent interfaces.
- **SYS-003:** The system MUST define behavior for unavailable, reset, or failed hardware subsystems.
- **SYS-004:** Power-state coordination MUST be represented in the architecture.
- **SYS-005:** Security boundaries MUST be documented before production-intent implementation.
- **SYS-006:** The modem integration boundary MUST be explicit.
- **SYS-007:** Development simulation MUST NOT be treated as proof of hardware behavior.
- **SYS-008:** Critical architecture choices MUST be recorded in ADRs.
- **SYS-009:** The architecture MUST provide a diagnosable and recoverable update path.
- **SYS-010:** Component selection MUST be traceable to requirements and validated constraints.

## 10. Major decisions still OPEN

| Decision | Status | Required evidence |
|---|---|---|
| Main processor class and architecture | OPEN | Workload, power, memory, I/O, software support |
| OS / kernel / RTOS strategy | OPEN | Driver availability, app model, security, power, maintainability |
| Modem integration strategy | OPEN | Regional network requirements, interfaces, certification, power |
| Application model | OPEN | Target apps, isolation, compatibility, resource budget |
| Display and input subsystem | OPEN | UX, visibility, power, availability, mechanical constraints |
| Storage technology | OPEN | Capacity, endurance, performance, security, power |
| Battery architecture | OPEN | Workload budget, peak current, safety, charging |
| Wireless connectivity set | OPEN | Use cases, standards, coexistence, certification |
| Secure boot and update chain | OPEN | Hardware root of trust, key ownership, recovery |
| Mechanical architecture | OPEN | Dimensions, materials, antenna, thermal, repairability |

## 11. Architecture completion criteria

This architecture can be promoted from conceptual baseline when:

- Product use cases and capability priorities are defined.
- Major hardware/software partitions have been compared.
- The processor, OS, and modem strategy have evidence-backed decisions.
- Interface contracts exist for the critical subsystem boundaries.
- Power and memory budgets are allocated.
- Security and update architecture are defined.
- Prototype and validation plans can demonstrate the critical assumptions.
