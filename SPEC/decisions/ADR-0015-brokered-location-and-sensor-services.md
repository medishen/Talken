# ADR-0015 — Brokered Location and Sensor Services with Linux IIO Baseline

- Status: ACCEPTED
- Date: 2026-12-30
- Decision owners: TALKEN maintainers

## Context

Location and sensor capabilities rely on different kernel interfaces, vendor protocols, sampling models, power characteristics and data-quality semantics. Direct app access would fragment hardware dependencies, bypass sampling/power policy and weaken privacy enforcement.

## Constraints

- TALKEN uses a Linux LTS kernel and Yocto/OpenEmbedded.
- Privileged services use D-Bus internally; applications use permission-mediated portals/brokers.
- SELinux Enforcing and least privilege are the production baseline.
- Sensor and GNSS hardware/provider choices remain unselected.
- Emergency caller-location is a trusted telephony capability, not an ordinary app permission.
- Sampling, GNSS acquisition/tracking and wakeups must coordinate with Power Manager.

## Options considered

### Option A — Applications access kernel sensor and GNSS interfaces directly

Rejected. This leaks device paths and provider protocols, fragments permissions, prevents centralized sampling arbitration, and complicates power and revocation enforcement.

### Option B — One combined Location/Sensor service

Not selected as the baseline. Location and physical sensor measurement have different data models, provider lifecycles, permission semantics and failure modes. They may share implementation/process resources when trust and lifecycle permit, but remain distinct logical authorities.

### Option C — Separate brokered services with provider adapters

Selected. Sensor Service owns physical sensor discovery, normalized measurements/events, sampling arbitration, batching, calibration metadata and lifecycle. Location Service owns location requests, provider arbitration, provenance, accuracy/availability policy and location permissions.

## Decision

1. TALKEN MUST provide logical Sensor Service and Location Service boundaries. They MAY share a process when trust, lifecycle and resource isolation permit.
2. Linux IIO is the preferred kernel-facing interface for supported measurement sensors. Other maintained kernel interfaces MAY be used when they better match device semantics, with hardware details hidden behind Sensor Service.
3. Applications MUST NOT access raw IIO, input event, sysfs, GNSS, modem or vendor provider interfaces. Access MUST use versioned TALKEN portal/broker APIs.
4. Sensor Service owns discovery, normalized physical measurements/events, sampling arbitration, batching, calibration metadata and lifecycle.
5. Location Service owns normalized location requests, provider arbitration, source/quality metadata, location permissions, fallback and lifecycle.
6. GNSS integration remains hardware-dependent. The Linux GNSS subsystem SHOULD be used when supported; modem/vendor adapters or other maintained providers MAY be used behind Location Service.
7. GNSS, network-derived, assisted and sensor-fused location MUST remain distinguishable. APIs MUST expose source, timestamp/age, validity and accuracy/uncertainty where supported.
8. Background location and high-rate motion access are denied by default and require explicit purpose-limited policy where supported.
9. Emergency caller-location MUST use a trusted Telephony/Location path independent of ordinary app permission and lifecycle.
10. Sensor/GNSS sampling, batching, wakeups and tracking MUST coordinate with Power Manager. No always-on sensor hub or continuous location tracking is selected.
11. No sensor model, GNSS receiver, antenna, constellation, sampling rate, fusion algorithm, external location service or sensor hub is selected by this ADR.

## Consequences

### Positive
- Applications receive stable product APIs instead of hardware-specific interfaces.
- Permission, sampling, location provenance, privacy and power policy have clear logical owners.
- Multiple providers can be integrated without changing application contracts.
- Hardware choices remain open until supported by use-case and platform evidence.

### Negative and risks
- Service and portal backends add implementation/integration work.
- Candidate hardware may lack maintained IIO/GNSS drivers or useful upstream support.
- Fusion quality depends on calibration, timestamp synchronization, placement and algorithms.
- Network location may introduce external service, licensing, availability and privacy dependencies.

## Validation

Before platform commitment:
- Inventory candidate sensors and demonstrate maintained kernel driver support.
- Verify IIO/input semantics, units, scale, mounting matrix, buffers, events and timestamps.
- Demonstrate GNSS provider integration and document assistance, offline behavior and firmware dependencies.
- Test permission grants, rate limits, background denial, BFU policy and revocation.
- Validate timestamp synchronization, stale/degraded semantics and provider failure recovery.
- Measure idle, sampling, batching, acquisition, tracking, suspend and wake energy.
- Validate GNSS RF performance and sensor calibration in final-intent assembly.
- Test emergency caller-location through target modem/operator workflows where applicable.

## References

- [18 — Location and Sensor Architecture](../18-location-and-sensor-architecture.md)
- [Linux IIO subsystem](https://docs.kernel.org/driver-api/iio/index.html)
- [Linux GNSS subsystem](https://docs.kernel.org/driver-api/gnss.html)
- [15 — Connectivity, Radio and RF Architecture](../15-connectivity-radio-and-rf-architecture.md)
- [10 — System Services Architecture](../10-system-services-architecture.md)
- [06 — Power Architecture](../06-power-architecture.md)
- [07 — Security Architecture](../07-security-architecture.md)
