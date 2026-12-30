# ADR-0018 — Privacy Controls and Permission Transparency

- Status: PROPOSED
- Date: 2026-12-30
- Decision owners: TALKEN maintainers

## Context

TALKEN already defines a brokered application permission model, domain-specific service ownership for camera/audio/location/connectivity, BFU/AFU data boundaries, and security logging. These controls need one coherent owner-facing experience.

Without an explicit integration architecture, the UI could become a misleading second authority, access indicators could reflect grants rather than actual use, and diagnostics could accumulate sensitive behavioral data.

## Constraints

- Permission / Portal Broker remains authoritative for app grants.
- Domain services remain authoritative for actual resource/session state.
- UI is a client and must not enforce permissions by itself.
- BFU/AFU and DE/CE boundaries remain unchanged.
- Emergency trusted system paths remain separate from ordinary app permissions.
- Logs and access history must be metadata-minimized and bounded.
- No cloud account, remote telemetry, hardware privacy switch or specific visual design is assumed.

## Options considered

### Option A — Keep controls fragmented in each subsystem

Each service exposes its own settings and history independently.

Advantages: smaller integration effort and clear local ownership.
Disadvantages: inconsistent UX, poor owner visibility, duplicated controls and difficult cross-domain review.

### Option B — Central owner-facing privacy layer over existing authorities

A system-owned dashboard and indicator surface aggregates authorized state while grants and domain enforcement remain with existing services.

Advantages: consistent owner experience without creating a competing policy engine; supports attribution and cross-domain review.
Disadvantages: requires stable event/state contracts, careful data minimization and failure reconciliation.

### Option C — Move all permission and resource policy into the shell

The shell becomes the central policy engine.

Advantages: superficially simple UI integration.
Disadvantages: violates service ownership, increases privilege and couples security enforcement to UI availability. Rejected.

## Decision

**PROPOSED:** Adopt Option B.

TALKEN should provide a system-owned Privacy Dashboard, consistent permission review/revocation surfaces, authoritative camera/microphone/location indicators, mediated clipboard controls where enforceable, and a bounded security-event experience.

The Permission / Portal Broker continues to own app grants. Camera, Audio Policy, Location, Sensor, Connectivity and other domain services continue to own their actual resource state and enforcement. The shell renders trusted state and submits owner actions to those authorities; it is not a security boundary or policy authority.

Access history, security events, diagnostics and analytics remain logically and access-control separated. Event payloads are minimized; no content capture, cloud upload or remote telemetry is implied.

BFU/AFU behavior remains as previously specified. No new hardware, key hierarchy, permission technology or exact retention period is selected by this ADR.

## Consequences

- Owner-facing privacy behavior becomes consistent across system capabilities.
- Existing services need versioned state/event contracts and revocation acknowledgements.
- UI must distinguish authorization from actual use and represent uncertainty honestly.
- Event storage and access history require bounded retention and privacy review.
- Clipboard mediation depends on compositor/portal capabilities and remains conditional.
- Indicators cannot prove absence of malicious lower-level capture or compromise.

## Validation

- Verify every permission action against broker/domain enforcement, not UI state.
- Test active capture indicators against real camera/microphone sessions and failure/revocation.
- Test location active-use reporting against provider/subscription state.
- Test clipboard isolation and data leakage across supported apps.
- Test BFU/AFU redaction, event access control, bounded storage and export minimization.
- Validate accessibility, localization and RTL behavior.
- Revisit this ADR if implementation requires a new policy authority or hardware privacy control.

## References

- [21 — Privacy Controls, Permissions and Security Transparency](../21-privacy-controls-permissions-and-security-transparency.md)
- ADR-0004 — Defense-in-Depth Security Baseline
- ADR-0005 — Local-First Single-Owner Identity and Data Model
- ADR-0006 — Flatpak Application Deployment and Sandbox Baseline
- ADR-0007 — Domain-Oriented, Brokered System Services
- ADR-0014 — Brokered Camera Capture
- ADR-0015 — Brokered Location and Sensor Services
- ADR-0017 — Brokered Connectivity Policy and Default-Deny Network Security
