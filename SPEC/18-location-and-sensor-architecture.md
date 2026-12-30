# 18 — Location and Sensor Architecture

> **Status:** Draft  
> **Architecture direction:** Brokered Location and Sensor services; Linux IIO preferred for supported physical sensors; GNSS provider integration remains platform-dependent  
> **Implementation maturity:** Logical boundaries and verification requirements defined; sensor inventory, GNSS hardware/provider, fusion algorithms, and target platform remain OPEN

## 1. Purpose

This document defines how TALKEN discovers, controls, samples, processes, authorizes and exposes location and physical sensor capabilities. It covers GNSS, network-assisted positioning, motion and environmental sensors, sensor fusion, Linux kernel interfaces, system services, app permissions, privacy, power, calibration and validation.

It does not select a GNSS receiver, modem, sensor hub, accelerometer, gyroscope, magnetometer, proximity sensor, ambient-light sensor, barometer, sampling rate or vendor.

## 2. Design objectives

The subsystem MUST provide trustworthy, timestamped and quality-described data; hide hardware/vendor protocols behind maintainable adapters; expose stable versioned APIs; enforce least privilege and bounded background access; coordinate sampling and tracking with Power Manager; preserve provenance, age, uncertainty and validity; minimize unnecessary activity; and be validated on physical hardware.

A sensor's availability does not automatically make it a required product capability. Every selected sensor needs a defined product or platform use case.

## 3. Scope and open hardware choices

In scope: GNSS position/velocity/time; network and fused location; accelerometer, gyroscope, magnetometer, proximity, ambient-light and optional pressure sensors; discovery, sampling, batching, timestamps, calibration and events; Linux IIO and other suitable kernel interfaces; Sensor Service, Location Service and permission portals; privacy, power, wakeup, suspend, RF coexistence and validation.

Not selected: GNSS receiver topology, constellations/frequencies, antenna, sensor count/models/placement/ranges/noise, dedicated sensor hub, exact fusion algorithms, always-on motion monitoring, external location provider, cloud dependency, or location-history policy. These remain OPEN until use cases, platform support, privacy, supplier lifecycle, power and physical measurements justify them.

## 4. Data and measurement model

### 4.1 Physical versus derived data

Sensor Service exposes supported physical measurements and events with units, coordinate frame, timestamp, accuracy/uncertainty where available, calibration state and validity. Orientation, gravity vector, linear acceleration, heading, step count and activity classification are derived outputs and MUST be identified as such, with algorithm/provider provenance and limitations.

A magnetometer reading is not itself a compass heading. A gyroscope reading is angular rate, not absolute orientation. An accelerometer measures specific force; it does not directly provide a gravity-free movement estimate.

### 4.2 Normalized location result

A location result SHOULD contain latitude/longitude, altitude only where valid, horizontal/vertical uncertainty where supported, source/provider class, fix timestamp and age, validity/stale/degraded state, and speed/bearing only where meaningful. GNSS, network-derived, assisted and sensor-fused estimates MUST remain distinguishable.

The API MUST distinguish unavailable, invalid, stale, approximate and precise states. A stale last-known position MUST NOT be presented as a fresh fix. Accuracy MUST NOT be fabricated when a provider cannot supply it.

### 4.3 Coordinate frames and time

Sensor contracts MUST define units, axis order, sign convention, coordinate frame, mounting orientation, range, resolution, scale, sampling mode and timestamp clock. Device-frame and world-frame values MUST be distinguished.

Timestamps from different devices/providers MUST have documented clock domains and synchronization behavior. Consumers must be able to detect missing samples, discontinuities, clock resets, dropped batches and excessive skew.

## 5. Physical sensor architecture

| Sensor class | Potential use cases | Important constraints |
|---|---|---|
| Accelerometer | Orientation assistance, motion and event detection | Specific force, axis alignment, vibration |
| Gyroscope | Angular rate, stabilization inputs, short-term motion | Bias drift, temperature, calibration |
| Magnetometer | Magnetic field and heading estimation | Hard/soft-iron distortion, nearby interference |
| Proximity | Screen behavior during calls, near/far events | Threshold, hysteresis, cover glass and hand behavior |
| Ambient light | Adaptive display brightness | Placement, spectral response, display/flash interference |
| Pressure/barometer | Relative altitude and pressure trends | Weather, venting and enclosure design |
| Temperature | Device/board/environment measurements | Safety thermal sensors remain governed by Power Architecture |

This is a candidate inventory, not a mandatory bill of materials. A sensor naturally represented by Linux input events MAY use the input subsystem instead of IIO. The kernel interface MUST match device semantics and maintained driver support.

### 5.1 Linux IIO

Linux Industrial I/O (IIO) is the preferred kernel-facing subsystem for supported measurement sensors such as accelerometers, gyroscopes, magnetometers, light, proximity and pressure devices.

IIO supports channel metadata, direct readings, events, triggers and buffered acquisition where implemented. Sensor Service MUST use documented channel scale/offset, scan layout, timestamps, event semantics and buffer capabilities rather than assuming a uniform device layout.

IIO is not mandatory for every sensor. Other maintained kernel interfaces MAY be used behind Sensor Service. Ordinary apps MUST NOT access raw IIO, input event nodes, sysfs or vendor sensor devices.

### 5.2 Sensor hub and offload

A sensor hub or always-on controller MAY be evaluated if it demonstrably reduces host wakeups, improves synchronization, supports batching/wake events or materially reduces energy. It is not selected by this architecture.

Any offload solution MUST define firmware provenance/update, protocol, data and buffer limits, timestamp synchronization, security boundary, fault recovery and behavior after reset. A separate controller MUST NOT be added solely because a platform vendor provides one.

## 6. Sensor Service

Sensor Service is the authoritative logical owner of physical sensor discovery, normalized measurement/event contracts, sampling arbitration, batching, calibration metadata, access control and lifecycle.

It MUST:
- Discover available physical sensors and supported channels/modes.
- Normalize units, coordinate frames, timestamps and validity.
- Validate and arbitrate requests from system components and authorized apps.
- Enforce per-client rate, duration, latency, batching, background and wakeup limits.
- Coordinate shared hardware streams without allowing one client to silently increase another client's access or energy cost.
- Publish availability, calibration state, provider failures and dropped samples.
- Bound buffers and report overflow/drop conditions.
- Release hardware and power references when no active policy requires them.
- Keep raw driver/provider interfaces private.

Sensor Service does not own product-level location policy or emergency caller-location behavior.

## 7. Location provider architecture

### 7.1 Provider types

Location Service MAY combine:
- GNSS, whether modem-integrated, combo-chip or dedicated receiver.
- Cellular/network-derived positioning.
- Wi-Fi positioning, if a maintained and privacy-reviewed provider exists.
- Sensor-assisted estimates such as inertial dead reckoning.
- External accessory location sources, if explicitly supported.

Each provider MUST be isolated behind an adapter with bounded parsing, timeouts, resource ownership, availability reporting and normalized output. Raw NMEA, vendor binary protocols, modem commands, assistance payloads and receiver registers MUST NOT be exposed as the application contract.

The Linux GNSS subsystem SHOULD be used when the selected receiver/driver supports it. A modem/vendor API or another maintained provider MAY be used behind Location Service. GPSD or GeoClue MAY be evaluated for suitable provider topologies; neither is an unconditional product dependency. External databases, network APIs, keys or third-party infrastructure require separate privacy, availability, licensing and offline-behavior review.

### 7.2 Location Service responsibilities

Location Service is the authoritative logical owner of provider discovery/health/arbitration, location requests/subscriptions, source selection/fusion policy, accuracy/availability policy, normalized metadata, permission coordination, power requests, stale-result handling and provider fallback.

The service MUST NOT silently substitute a less accurate source without updating provenance and quality metadata.

### 7.3 GNSS and assistance

GNSS hardware/provider selection remains OPEN. Evaluation MUST cover constellations/frequencies, sensitivity, antenna requirements, cold/warm/hot start, time-to-first-fix, availability, accuracy, multipath, update modes, power, thermal and coexistence.

A-GNSS or network assistance MAY reduce acquisition time. The system MUST document assistance source, transport, data retention, authentication, privacy, availability, roaming/data cost and offline behavior. Assistance MUST NOT create an unconditional cloud-account dependency.

A fusion algorithm MUST expose confidence/uncertainty and degradation behavior; it MUST NOT label dead-reckoned position as a current GNSS fix.

### 7.4 Emergency caller location

Emergency caller-location is a separate trusted system capability. It MUST NOT depend on an ordinary app's location permission, app lifecycle or owner-unlocked data. Telephony and Location Services MUST define the trusted path and verify it against modem, operator and applicable national requirements.

For EU deployment, Commission Delegated Regulation (EU) 2019/320 is relevant to caller location in emergency communications. Exact implementation and national emergency-service integration require market/operator validation; this architecture does not claim compliance.

## 8. Application access and privacy

Applications MUST request location and sensor capabilities through versioned TALKEN portal APIs backed by Permission Broker and the owning service. System bus access, direct IIO/input device access and provider sockets MUST NOT be granted to ordinary apps. The broker MUST authenticate app identity and bind grants to package/publisher identity.

Each request MUST declare capability, sampling/update rate, duration, precision class and foreground/background need. Policy MUST be enforced server-side.

Location grants MUST distinguish approximate/precise and foreground/background access where supported. Background location is denied by default; a previous foreground grant MUST NOT silently authorize indefinite tracking. The product SHOULD provide understandable active-use and last-use indication.

High-rate motion streams and derived activity data can reveal sensitive behavior. Access MUST be classified by data sensitivity and sampling rate. Narrow system functions such as display rotation, call proximity behavior or adaptive brightness MAY use scoped system APIs. Ordinary apps receive only the requested data class and rate; raw high-rate streams or activity inference require explicit policy/permission where warranted.

Sensor and location access for ordinary apps MUST be denied in BFU. AFU screen-lock behavior and approved background system functions MUST be explicit. No general always-on motion/location history is enabled by default.

Location history and raw sensor streams MUST NOT be persisted by default merely because a provider generated them. If a feature requires history, purpose, retention, deletion, export, backup and permission behavior must be defined first.

Logs/crash reports MUST redact coordinates, routes, cell identifiers, Wi-Fi observations, raw sensor samples and stable hardware identifiers by default. Diagnostic capture MUST be explicit, bounded and access-controlled.

## 9. Sampling, fusion and event policy

Sampling is a shared resource. Sensor Service MUST arbitrate concurrent requests and use the lowest sampling rate and shortest duration that satisfy authorized consumer needs. One client MUST NOT silently force a global high-rate mode.

Where hardware supports it, batching SHOULD reduce CPU wakeups. Threshold events, interrupts and hardware triggers SHOULD be preferred over polling for suitable use cases. Batch size, latency, overflow and wakeup semantics MUST be bounded and documented.

Sensor fusion MUST identify input sensors and algorithm/provider version; define coordinate frames, calibration and timestamp synchronization; detect missing, stale, saturated or implausible input; publish accuracy/uncertainty and degraded state; and avoid claiming absolute heading/position when only relative estimates are available.

Orientation and heading MUST account for magnetic interference, device rotation, temperature, calibration and nearby RF/current-carrying components. Magnetometer calibration MUST be validated in the assembled device, not only on a bare board.

## 10. Power, wakeup and thermal behavior

Sensor and GNSS hardware MUST use supported runtime power-management mechanisms. Sensor Service and Location Service MUST coordinate demand with Power Manager.

Policies MUST cover sensor off/idle/event-only/low-rate/active/batched modes; GNSS off/acquisition/tracking/on-demand/assisted modes; foreground/background quotas; suspend/resume and wake-on-motion; provider loss, timeout, retry backoff; and concurrent GNSS, cellular transmission, Wi-Fi/Bluetooth scans, camera, display and audio workloads.

Wakeup-capable sensors MUST be explicitly allowlisted with purpose, owner, rate, suspend behavior and validation. No sensor may wake the host indefinitely due to a noisy interrupt or faulty provider.

Thermal and low-battery policy MUST override noncritical sampling/location preferences. Features MUST degrade gracefully without reporting stale data as fresh.

## 11. Mechanical, RF and calibration integration

Sensor location and orientation MUST be defined in the device coordinate system and recorded in hardware configuration. Mechanical design MUST account for rigid mounting/vibration for IMUs; magnetometer distance from speakers, magnets, inductors, motors, high-current paths and ferromagnetic parts; proximity/ambient-light apertures, cover glass and reflections; barometer venting and sealing if selected; GNSS antenna, ground plane, hand/head loading and RF coexistence; and thermal drift.

Calibration data MUST be traceable to device/module identity and hardware revision, stored securely, and invalidated or requalified when repair/replacement changes relevant geometry. Factory calibration and field recalibration MUST be distinguished.

## 12. Failure handling and diagnostics

Define behavior for missing sensor, driver/provider crash, GNSS timeout, invalid fix, stale timestamp, clock discontinuity, buffer overflow, calibration loss, implausible reading, bus error, hub reset, suspend failure and permission revocation.

Provider failure MUST NOT take down unrelated critical services. The service MUST mark data unavailable/degraded and release resources safely. It MUST NOT silently reuse stale data as live.

Diagnostics SHOULD include provider state, sensor identity class, driver/framework version, timestamps, error codes, buffer/drop counters and calibration status. Raw coordinates, route traces, raw sensor values and owner activity MUST NOT be logged by default.

## 13. Verification and validation

### 13.1 Sensor integration
- Enumeration, channel metadata, units, scale/offset, mounting matrix and driver lifecycle.
- Sampling rates, trigger/event behavior, batching, timestamps, buffer overflow and concurrent clients.
- Axis orientation, cross-axis sensitivity, noise, bias, drift, temperature behavior and repeatability.
- Proximity near/far thresholds, hysteresis, pocket/hand behavior and display interaction.
- Ambient-light response, spectral/angle response, display/flash interference and brightness stability.
- Magnetometer hard/soft-iron calibration and interference in final assembly.
- Suspend/resume, wake-on-motion, event storms, provider reset and failure recovery.

### 13.2 Location and GNSS
- Cold/warm/hot start, time-to-first-fix, fix availability, accuracy, age and stale-state behavior.
- Open-sky, urban canyon, indoor/near-window, motion, stationary and multipath scenarios.
- Constellation/frequency modes and assisted/offline behavior where supported.
- Speed/heading/altitude semantics and confidence reporting.
- GNSS under cellular transmit, Wi-Fi/Bluetooth activity, charging and other RF sources.
- Background permission, revocation, BFU denial, lock behavior and emergency-location separation.
- Power for acquisition, continuous tracking, periodic fix, background use and no-consumer idle.

### 13.3 Physical validation

Final acceptance requires selected physical sensors, GNSS antenna/provider, target board, final-intent enclosure and production calibration process. Simulators and development boards can validate API behavior but cannot establish final RF sensitivity, magnetic calibration, proximity/ambient-light behavior, mechanical interference or production accuracy.

Evidence MUST record board/enclosure revision, sensor/provider/module, antenna, firmware, kernel/driver, service/provider version, calibration state, environment, test route/setup, reference equipment and measured results.

## 14. Sensor requirements

- **SNS-001:** Physical sensor capabilities MUST be exposed through Sensor Service rather than direct application access to kernel/vendor interfaces.
- **SNS-002:** Linux IIO SHOULD be the preferred kernel interface for supported measurement sensors; other maintained interfaces MAY be used where semantics fit better.
- **SNS-003:** Sensor APIs MUST define units, axis order, coordinate frame, scale, range, timestamp clock and validity.
- **SNS-004:** Discovery MUST expose supported capabilities/modes without leaking privileged device paths.
- **SNS-005:** Sampling requests MUST be arbitrated with explicit rate, duration, latency, batching and wakeup limits.
- **SNS-006:** Sensor Service MUST report dropped samples, buffer overflow, stale data and provider errors.
- **SNS-007:** Sensor timestamps MUST have documented clock domains and synchronization behavior.
- **SNS-008:** Calibration state, mounting orientation and hardware revision MUST be traceable.
- **SNS-009:** Derived orientation, gravity, heading, motion or activity outputs MUST identify provenance and uncertainty.
- **SNS-010:** High-rate motion and derived activity access MUST follow sensitivity-based permission policy.
- **SNS-011:** Ordinary apps MUST NOT access raw IIO, input event, sysfs or vendor sensor interfaces.
- **SNS-012:** Batching and event-driven acquisition SHOULD reduce CPU wakeups where supported.
- **SNS-013:** Sensor runtime power and wakeup behavior MUST be coordinated with Power Manager.
- **SNS-014:** Wakeup-capable sensors MUST have an allowlisted purpose, rate, suspend policy and validation.
- **SNS-015:** Provider failures MUST be isolated and MUST NOT silently present stale/invalid measurements as current.
- **SNS-016:** Magnetometer calibration/interference MUST be validated in final assembly.
- **SNS-017:** Proximity and ambient-light behavior MUST be tested with final display, cover glass and enclosure.
- **SNS-018:** Calibration MUST be revalidated when repair/replacement changes physical alignment.
- **SNS-019:** Diagnostics MUST NOT retain raw personal activity streams by default.
- **SNS-020:** A dedicated sensor hub/always-on controller MUST NOT be selected without documented measured benefit.
- **SNS-021:** Sensor inventory and sampling requirements MUST derive from accepted use cases, not component availability alone.
- **SNS-022:** Physical sensor accuracy and power claims MUST be backed by repeatable hardware tests.

## 15. Location requirements

- **LOC-001:** Location Service MUST own normalized requests, provider arbitration, permission enforcement and lifecycle.
- **LOC-002:** Results MUST expose source, timestamp/age, validity and accuracy/uncertainty where supported.
- **LOC-003:** GNSS, network-derived, assisted and sensor-fused estimates MUST remain distinguishable.
- **LOC-004:** Stale, invalid, approximate and unavailable states MUST be distinguishable; stale results MUST NOT be represented as fresh.
- **LOC-005:** Raw NMEA, vendor protocols, modem commands and receiver registers MUST remain behind provider adapters.
- **LOC-006:** Applications MUST access location through versioned TALKEN broker/portal APIs.
- **LOC-007:** Grants MUST distinguish precision and foreground/background use where supported.
- **LOC-008:** Background location MUST be denied by default and require explicit purpose-limited grant if supported.
- **LOC-009:** Revocation MUST stop the affected app's updates and invalidate its subscription.
- **LOC-010:** Location history MUST NOT be retained by default solely because a fix was generated.
- **LOC-011:** Diagnostics MUST redact coordinates, routes, cell/Wi-Fi observations and identifiers by default.
- **LOC-012:** A-GNSS/network assistance MUST document source, transport, privacy, availability, data cost and offline behavior.
- **LOC-013:** Emergency caller-location MUST use a trusted Telephony/Location path independent of ordinary app permission/lifecycle.
- **LOC-014:** Emergency location MUST be validated against each applicable market, operator and emergency-service requirement.
- **LOC-015:** Provider fallback MUST update source/quality metadata and MUST NOT overstate precision.
- **LOC-016:** Requests MUST be arbitrated by purpose, precision, interval, duration and foreground/background policy.
- **LOC-017:** GNSS acquisition/tracking MUST obey documented power and wakeup policy.
- **LOC-018:** Provider errors, clock discontinuities and stale fixes MUST be reported as degraded/unavailable.
- **LOC-019:** Wi-Fi/cellular location providers MUST undergo privacy, security, availability, licensing and offline review.
- **LOC-020:** Accuracy, time-to-fix, RF coexistence and energy claims MUST be supported by repeatable physical-device tests.

## 16. Open decisions and required validation

1. First-generation sensor inventory and product use cases.
2. GNSS inclusion, receiver topology, antenna, constellations/frequencies and modem integration.
3. Linux GNSS subsystem/provider, ModemManager/vendor adapter, GPSD or other integration candidate.
4. Sensor drivers and maintained kernel support for candidate SoCs.
5. Sensor hub/offload requirement, firmware and timestamp synchronization.
6. Location sources, assistance service and offline strategy.
7. Sensor-fusion algorithms, calibration and accuracy targets.
8. Sampling rates, batching, wake-on-motion and background quotas.
9. Approximate/precise and foreground/background permission UX.
10. Location retention, diagnostic export and deletion policy.
11. Emergency caller-location requirements for launch markets/operators.
12. Mechanical placement, magnetometer interference, optical apertures and GNSS antenna layout.
13. Power budgets for idle, event-only, sampling, acquisition and tracking.
14. Repair/replacement calibration and production test procedure.

## 17. Exit criteria

Progress to platform implementation requires a justified sensor inventory and GNSS use cases; maintained driver/provider paths demonstrated; versioned and permission-tested service contracts; tested units, coordinate frames, timestamps, uncertainty and stale/degraded semantics; demonstrated BFU/background/revocation/emergency boundaries; measured sampling, batching, wakeup, suspend and GNSS energy; physical calibration/RF validation in final-intent assembly; and documented firmware, licensing, security and lifecycle dependencies.

## 18. References

- [Linux IIO subsystem](https://docs.kernel.org/driver-api/iio/index.html)
- [Linux IIO buffers](https://docs.kernel.org/driver-api/iio/buffers.html)
- [Linux IIO triggers](https://docs.kernel.org/driver-api/iio/triggers.html)
- [Linux GNSS subsystem](https://docs.kernel.org/driver-api/gnss.html)
- [Linux input subsystem](https://docs.kernel.org/input/index.html)
- [GeoClue project](https://wiki.freedesktop.org/Software/GeoClue/)
- [GPSD documentation](https://gpsd.io/)
- [15 — Connectivity, Radio and RF Architecture](15-connectivity-radio-and-rf-architecture.md)
- [10 — System Services Architecture](10-system-services-architecture.md)
- [06 — Power Architecture](06-power-architecture.md)
- [07 — Security Architecture](07-security-architecture.md)
- [08 — Data and Identity Architecture](08-data-and-identity-architecture.md)
- [09 — Application Architecture](09-application-architecture.md)

These references describe upstream interfaces and candidates. They do not prove that a future TALKEN board, sensor, GNSS receiver, antenna or provider is supported, accurate, power-efficient or compliant.


## 19. Privacy Dashboard and active-use reporting

Location Service and Sensor Service remain authoritative for active subscriptions, sampling sessions, requesting identity and provider state. They SHOULD expose privacy-preserving active-use metadata to the system dashboard without exposing measurement payloads. The UI MUST distinguish a standing permission from actual active location determination or sensor sampling.

Background location, high-rate motion and derived activity access require clear attribution and capability-specific policy. Emergency caller-location remains a trusted Telephony/Location system path, separate from ordinary app grants.

See [21 — Privacy Controls, Permissions and Security Transparency](21-privacy-controls-permissions-and-security-transparency.md). Provider-specific reporting fidelity must be validated on selected hardware; unavailable state must not be presented as confirmed inactivity.


## 19. Privacy Dashboard and active-use reporting

Location Service and Sensor Service remain authoritative for active subscriptions, sampling sessions, requesting identity and provider state. They SHOULD expose privacy-preserving active-use metadata to the system dashboard without exposing measurement payloads. The UI MUST distinguish a standing permission from actual active location determination or sensor sampling.

Background location, high-rate motion and derived activity access require clear attribution and capability-specific policy. Emergency caller-location remains a trusted Telephony/Location system path, separate from ordinary app grants.

See [21 — Privacy Controls, Permissions and Security Transparency](21-privacy-controls-permissions-and-security-transparency.md). Provider-specific reporting fidelity must be validated on selected hardware; unavailable state must not be presented as confirmed inactivity.
