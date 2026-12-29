# ADR-0007 — Domain-Oriented, Brokered System Services

- **Status:** ACCEPTED
- **Date:** 2026-12-30
- **Decision owners:** TALKEN project

## Context

TALKEN now has an accepted embedded Linux platform, power architecture, defense-in-depth security baseline, local-first owner/data model, and Flatpak application model.

The next architectural requirement is a coherent system-service layer that allows the UI and applications to use device capabilities without directly controlling hardware, reading owner databases, or depending on vendor-specific interfaces.

## Options considered

### Monolithic privileged system daemon

Place most platform services, owner data, hardware control, and permissions in one long-lived process.

**Rejected.** It creates a large privilege and failure domain, complicates independent lifecycle, and makes data ownership and authorization harder to audit.

### One daemon per feature

Create a separate process for every logical service or feature.

**Rejected.** It creates excessive IPC, startup, memory, observability, and maintenance overhead, especially for a low-power device. Logical responsibilities do not always require independent processes.

### Domain-oriented logical services with selective process isolation

Define stable service APIs and data ownership by domain. Group logical services into processes only when their trust, lifecycle, and failure characteristics align. Keep separate processes/security domains where they materially reduce privilege or isolate failure.

**Selected.**

## Decision

TALKEN adopts a domain-oriented, brokered system-service architecture.

1. The D-Bus system bus is the internal control plane for privileged services.
2. The per-user session bus is used by session components and portal frontends; it is not treated as an isolation boundary between untrusted apps.
3. Installable apps access system capabilities through XDG portals or TALKEN-specific portal/broker APIs. They do not receive unrestricted system-bus access.
4. Every public TALKEN D-Bus API is versioned from its first release; introspection XML is its canonical machine-readable contract.
5. Each sensitive persistent dataset has one authoritative logical owner.
6. Service responsibilities are domain-oriented; logical services may share a process when trust, lifecycle, and failure boundaries align.
7. Privilege and failure boundaries that matter are implemented with separate processes, Unix identities, and SELinux domains.
8. systemd manages service lifecycle and dependency ordering.
9. NetworkManager and ModemManager remain the selected integration points for connectivity and cellular modem control.
10. PipeWire with WirePlumber is selected as the media transport and session/policy-management baseline; TALKEN owns phone-specific high-level audio policy.
11. Linux IIO is the preferred sensor backend interface. libcamera is the preferred camera abstraction candidate where the chosen hardware and maintained pipeline support it.
12. Services must define readiness, authorization, error, timeout, restart, and resynchronization behavior.

## Rationale

This design gives applications stable product-level capabilities while keeping privileged device control and owner data behind narrow interfaces. It avoids both a single large trusted daemon and an excessive microservice architecture.

Existing platform components are reused for mature low-level mechanisms; TALKEN adds product semantics, policy, privacy, and phone-specific coordination above them.

## Consequences

### Positive

- Hardware backends can change without rewriting application APIs.
- Sensitive data has clear logical ownership.
- Portal and broker authorization is testable.
- Service failures can be isolated and recovered.
- Process layout can be optimized for memory, boot time, and power without losing logical boundaries.
- APIs can evolve with explicit compatibility rules.

### Negative and risks

- D-Bus APIs become long-lived compatibility commitments.
- Portal frontends/backends and service policy require careful identity propagation.
- A custom service layer adds integration and maintenance work.
- Mobile audio, camera, modem, and location paths may require vendor-specific adapters.
- Incorrect process grouping can undermine privilege and failure boundaries.

## Explicitly OPEN

This ADR does not finalize the number of service processes, exact D-Bus XML/API definitions, per-service SELinux domains, Contacts/Messaging/Call History schemas, portal backends, location provider, camera pipeline, exact sensor inventory, or the final service startup graph.

## Validation

Validation requires API contract tests, system-bus authorization tests, portal identity tests, service restart/failure tests, owner-data isolation tests, telephony/audio workflow tests, hardware provider validation, and measurement of service memory/CPU/boot/idle-power overhead.

## References

- [03 — System Architecture](../03-system-architecture.md)
- [05 — Software Architecture](../05-software-architecture.md)
- [06 — Power Architecture](../06-power-architecture.md)
- [07 — Security Architecture](../07-security-architecture.md)
- [08 — Data and Identity Architecture](../08-data-and-identity-architecture.md)
- [09 — Application Architecture](../09-application-architecture.md)
- [10 — System Services Architecture](../10-system-services-architecture.md)
- [ADR-0004 — Defense-in-Depth Security Baseline](ADR-0004-security-baseline.md)
- [ADR-0006 — Flatpak Application Deployment and Sandbox Baseline](ADR-0006-flatpak-app-model.md)
