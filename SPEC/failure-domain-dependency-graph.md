# TALKEN Logical Failure-Domain and Dependency Graph

**Status:** Proposed logical architecture graph. Physical topology, named ownership and runtime isolation are not established.

This companion register makes the service-to-domain relationships explicit. It is derived from SPEC/28, the accepted service-readiness matrix, the proposed common-cause/fault-tree register and the cross-service recovery contract.

## Coverage

- 25 logical services.
- 24 failure-domain/provider categories.
- 148 service-to-domain links.
- 19 logical service-to-service links.
- 9 common-cause hypotheses.
- 7 qualitative fault trees with 57 event nodes.

The machine-readable graph is canonical: [failure-domain-dependency-graph.json](failure-domain-dependency-graph.json).

## Interpretation

- A service-to-domain link means the service depends on or may share that failure domain. It does not establish actual physical coupling.
- Service-to-service links are logical readiness/dependency relationships, not blanket systemd `Requires=` or `After=` ordering.
- Logical services are not presumed to run in separate processes. The deployed process, cgroup, systemd unit and watchdog map remains OPEN.
- The Settings UI/API and trusted shell remain client facades, not independent policy/data owners.
- CCF/FTA material remains unconfirmed/qualitative; no probability, cut set, barrier effectiveness or hardware independence is asserted.

## Failure-domain coverage

The graph covers software process/lifecycle, IPC, kernel/driver, modem/baseband/RF, audio, camera/ISP, GNSS, sensor acquisition, filesystem/block storage, CE owner storage, battery/PMIC/rails, thermal acquisition, clock/reset/wakeup, boot slots/update engine, signing trust, TEE/key provider, SELinux/permissions, session shell, diagnostics, manufacturing/supplier configuration and mechanical/external stress.

## Open decisions

1. Resolve process hosting, cgroups and watchdog ownership from deployable unit files.
2. Resolve physical power, reset, clock, bus, controller, sensor, modem and storage topology from selected schematics/BSP.
3. Assign named owners and independent reviewers.
4. Allocate each fault-tree basic event to a verification owner, fixture and evidence artifact.
5. Assign coordinator and participant ownership for each multi-service workflow.

No implementation, runtime verification, hardware qualification or risk acceptance is claimed by this graph.
