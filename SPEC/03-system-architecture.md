# 03 — System Architecture

> **Status:** Draft  
> **Architecture maturity:** Logical architecture accepted; hardware implementation OPEN

## 1. Purpose

This document defines the major subsystems of TALKEN, their responsibilities, and the boundaries that must remain explicit while implementation choices are evaluated.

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

## 3. Logical system decomposition

The system is divided into responsibility areas. These are not necessarily separate processes or executables.

### 3.1 User Experience Layer

Responsibilities include the TALKEN shell, launcher, navigation, notifications, settings, visual design system, accessibility, input handling, and feedback.

UI behavior SHOULD remain independent of specific display and touch hardware. Rendering and animation MUST respect power and performance budgets.

### 3.2 Application Layer

Responsibilities include built-in applications, the application lifecycle, application-facing APIs, permissions, and background execution policy.

The first-generation baseline uses native Linux applications. Core platform components and privileged services are delivered in the Yocto image; installable first-party and third-party user applications use the Flatpak baseline and the versioned TALKEN runtime. Access to owner data and hardware is mediated through portals and TALKEN service APIs. Android APK compatibility is not promised. See [09 — Application Architecture](09-application-architecture.md).

### 3.3 System Services Layer

Services provide telephony, connectivity, audio, contacts, messaging, notifications, storage, media, sensors, location, power policy, updates, and diagnostics.

The detailed service inventory, data ownership, IPC rules, and failure contracts are defined in [10 — System Services Architecture](10-system-services-architecture.md).

### 3.4 Operating System

**ACCEPTED:** Linux is the primary operating-system kernel. The product image is a purpose-built embedded Linux distribution built with Yocto Project / OpenEmbedded.

The baseline userspace uses systemd, Wayland, Qt 6 / Qt Quick, D-Bus, NetworkManager, and the selected service integrations documented in [05 — Software Architecture](05-software-architecture.md).

A custom kernel or RTOS-only platform is not the primary product architecture. A dedicated microcontroller/RTOS MAY be added for a clearly justified auxiliary function.

### 3.5 Hardware Abstraction and Drivers

Responsibilities:

- Provide stable software interfaces to hardware.
- Encapsulate device-specific protocols and registers.
- Manage device initialization, interrupts, errors, and power states.
- Expose diagnostics without leaking unnecessary hardware details into applications.

### 3.6 Hardware Platform

The physical system contains functional subsystems for processing, memory, display/touch, cellular modem/SIM/RF, audio, power, connectivity, storage, optional sensors/cameras, PCB, and mechanical structures.

Exact components and board partitioning remain OPEN.

## 4. Cellular subsystem boundary

Cellular communication is a separately managed subsystem, even when physically integrated with the main processor.

The modem interface SHOULD be isolated behind a TALKEN telephony service. The application processor MUST NOT assume that the modem is always available or that its state changes synchronously.

The service must normalize modem state, calls, messaging, data connectivity, SIM state, and errors without exposing raw vendor commands as the permanent application API. The full cellular, SIM/eSIM, multi-radio, RF, and regional compliance architecture is defined in [15 — Connectivity, Radio and RF Architecture](15-connectivity-radio-and-rf-architecture.md).

## 5. Data and control flows

The architecture must document at least:

1. Touch/input → driver → input subsystem → UI/application.
2. Application request → system API → system service → driver/hardware.
3. Network request → connectivity service → modem or wireless subsystem.
4. Incoming call/message → modem → telephony service → notification/UI/audio.
5. Battery/power event → power subsystem → operating system → services/UI.
6. Update package → verification → installation → reboot/recovery.
7. User data → storage service → filesystem/block device → physical storage.

The detailed [System Data-Flow and Attack-Surface Map](system-data-flow-and-attack-surface-map.md) records 37 logical flows, sensitivity classes, untrusted ingress points, trust-boundary crossings, authorization owners, persistence/logging constraints and planned negative tests. Its JSON companion is the structured register. It is architecture-only, and hardware-dependent paths remain conditional.

## 6. Cross-cutting concerns

### Power

Power management coordinates CPU states, display, memory, radios, sensors, background execution, storage, charging, and thermal policy. Each subsystem must document its power states and wakeup behavior.

### Security

Security boundaries cover boot, firmware, operating system, applications, user data, network interfaces, debug access, updates, recovery, and physical access. The normative threat model and control baseline are defined in [07 — Security Architecture](07-security-architecture.md). Owner, device, application, service, and subscriber identity boundaries and data ownership are defined in [08 — Data and Identity Architecture](08-data-and-identity-architecture.md).

### Diagnostics and recovery

Critical services and hardware subsystems must expose useful health information and defined failure/recovery behavior. Updates must be diagnosable and recoverable.

## 7. Development architecture

Development SHOULD proceed through replaceable layers:

1. Host-side simulation for UI and application behavior.
2. Hardware-independent services and interfaces.
3. Development boards or subsystem prototypes.
4. Integrated prototype hardware.
5. Production-intent hardware and validation.

The simulator is a development and test tool, not proof of hardware behavior.

## 8. Architecture constraints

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

## 9. Remaining architecture decisions

The logical software platform is accepted. The following hardware-dependent decisions remain OPEN:

| Decision | Status | Required evidence |
|---|---|---|
| Main processor / SoC | OPEN | Workload, power, memory, I/O, Linux support |
| Modem and telephony stack | OPEN | Regional network requirements, voice/SMS/emergency support, power |
| Application distribution model | OPEN | Target users, app needs, security and maintenance cost |
| Display and touch | OPEN | UX, visibility, power, availability, mechanical constraints |
| Storage and memory sizing | OPEN | Software workload, endurance, security, power |
| Secure boot implementation | OPEN | SoC root of trust, key ownership, recovery |
| Battery and power design | OPEN | Workload budget, peak current, safety, charging |
| Mechanical architecture | OPEN | Dimensions, materials, antenna, thermal, repairability |

## 10. Architecture completion criteria

The architecture can be promoted to an implementation baseline when:

- A candidate SoC boots the selected software stack with maintained drivers.
- Critical hardware/software interface contracts exist.
- Cellular registration, data, voice, SMS, and emergency-call feasibility are validated for the target region.
- Power and memory budgets are allocated.
- Security, update, and recovery architecture are demonstrated on hardware.
- Prototype and validation plans cover critical assumptions.


## Architecture completion and prototype integration

The cross-domain architecture ownership map, invariants, dependency sequence and review checklist are maintained in [33 — Architecture Integration and Consistency Review](33-architecture-integration-and-consistency-review.md), ADR-0030 (PROPOSED). System reliability and degraded recovery are defined in [28 — System Reliability](28-system-reliability-fault-tolerance-and-recovery-engineering.md); workload-based resource planning in [29 — Performance and Resource Budgets](29-performance-responsiveness-and-resource-budget-architecture.md); persistence and transaction guarantees in [30 — Storage and Data Integrity](30-storage-persistence-and-data-integrity-architecture.md).

Hardware selection must follow [31 — Hardware/Software Platform Integration Readiness](31-hardware-software-platform-integration-readiness.md) and its evidence gates. Safety and market applicability are governed by [32 — Product Safety and Regulatory Readiness](32-product-safety-regulatory-and-compliance-readiness.md). The path from documentation to prototype is defined in [34 — Prototype Readiness](34-prototype-readiness-and-architecture-baseline.md). These documents do not select hardware or assert physical validation.
