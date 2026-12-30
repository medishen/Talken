# TALKEN security implementation roadmap and dependency breakdown

- **Status:** PROPOSED planning artifact; no security implementation is started by this document.
- **Parent tracker:** [#169 — staged security implementation roadmap](https://github.com/medishen/Talken/issues/169)
- **G0:** BLOCKED · **ADR-0031:** PROPOSED · **P0:** NOT STARTED
- **Primary allocation:** 24 controls across 17 work packages.

## 1. Purpose and relationship to existing plans

This roadmap converts the [Security Control Allocation Matrix](security-control-allocation-and-verification-matrix.md) into a dependency plan. It does not replace the canonical P0 plan in [SPEC/34 §15](34-prototype-readiness-and-architecture-baseline.md#15-p0-implementation-breakdown-and-first-vertical-slice), and it does not create duplicate requirements or duplicate issue tracking.

Every SCA control has exactly one primary work-package allocation. The machine-readable companion is [security-implementation-roadmap.json](security-implementation-roadmap.json).

## 2. Hard execution boundary: G0

**Until G0 is formally passed, product implementation and P0 execution are prohibited.**

Remaining blockers:
- [#164](https://github.com/medishen/Talken/issues/164): explicit Product Owner approval or revision of ADR-0031 and the P0–P3 / G0–G5 charter.
- [#165](https://github.com/medishen/Talken/issues/165): named Product Owner, Architecture Decision Authority and actual maintainer assignments, or formally accepted UNSTAFFED risk dispositions.
- [#166](https://github.com/medishen/Talken/issues/166): parent P0 implementation remains NOT STARTED until G0 passes.

Before G0, permitted work is documentation, architecture review, issue/dependency preparation and static consistency testing only. Do not start the product Yocto build, create a runnable image, run P0 qualification or report P0 implementation progress.

## 3. Evidence levels and phase boundaries

| Phase | What it may prove | What it cannot prove |
|---|---|---|
| G0 preparation | Charter/authority readiness and documentation consistency | Product buildability or implementation |
| P0 host/QEMU | Locked software inputs, service contracts, synthetic session, shell/API behavior and software failure paths | Boot ROM/fuses, hardware key storage, modem/RF, physical display/touch, audio acoustics, camera ISP, battery/PMIC safety, physical suspend or flash power-loss behavior |
| P1 candidate board | Exact candidate SoC/BSP/boot/key/modem/storage/driver paths and approved fixture tests | Final integrated handset or production readiness |
| P2 integrated handset | Integrated physical device paths and engineering validation | Certification, manufacturing qualification or market release |
| P3 production intent | Production signing, manufacturing security, independent review and release evidence | Claims outside reviewed SKU/configuration/market |

P0 does not automatically pass G2 or G3. P1 requires a separate accepted platform experiment ADR. P2 physical fault tests require approved procedures and fixtures. Emergency-call tests require operator/lab coordination.

## 4. Work-package summary

| ID | Package | Phase | Primary controls | Canonical issues |
|---|---|---|---|---|
| SEC-RM-WP-00 | G0 governance, authority and staffing | G0_PREPARATION | Cross-cutting | #164, #165, #166 |
| SEC-RM-WP-01 | Locked build inputs, worker trust tiers and release provenance | P0_HOST_EMULATED_TO_P3_PRODUCTION | SCA-SUPPLY-001 | #139, #140, #141, #142 |
| SEC-RM-WP-02 | Security verification harness and evidence traceability | P0_HOST_EMULATED_THROUGH_P3 | Cross-cutting | #34, #143, #144 |
| SEC-RM-WP-03 | Privileged service boundary, D-Bus and readiness enforcement | P0_HOST_EMULATED_TO_P1_BOARD | SCA-SERVICE-001, SCA-IPC-001 | #41, #49, #54, #147 |
| SEC-RM-WP-04 | Owner authentication, session binding and lock barrier | P0_SYNTHETIC_THEN_G3_PRODUCTION_RELEVANT | SCA-SESSION-001 | #35, #36, #38, #41, #49 |
| SEC-RM-WP-05 | Key custody, owner-data encryption and crash-consistent storage | P0_CONTRACTS_TO_P1_HARDWARE | SCA-KEY-001, SCA-STORAGE-001 | #30, #35, #36, #38, #39, #116, #117, #119, #155, #156 |
| SEC-RM-WP-06 | Application sandbox, portals and imported-content containment | P0_EXPERIMENTS_TO_G3_ENFORCEMENT | SCA-APP-001, SCA-PORTAL-001, SCA-IMPORT-001 | #37, #42, #43, #44, #45 |
| SEC-RM-WP-07 | Host network exposure, resolver, VPN and app-network policy | P0_HOST_POLICY_TO_P1_RADIO | SCA-NET-001, SCA-NETPOL-001 | #55, #121, #122, #123, #124 |
| SEC-RM-WP-08 | Modem/baseband and external parser isolation | P1_CANDIDATE_BOARD_TO_P2_INTEGRATION | SCA-MODEM-001, SCA-PARSER-001 | #33, #55, #157, #158 |
| SEC-RM-WP-09 | Capture, location, sensor and privacy active-use enforcement | P1_CANDIDATE_BOARD_TO_P2_INTEGRATION | SCA-CAPTURE-001, SCA-PRIVACY-001 | #47, #52, #96, #97, #108, #109, #126, #128 |
| SEC-RM-WP-10 | Privacy-safe diagnostics, crash handling and export | P0_HOST_SCHEMA_TO_P1_IMAGE | SCA-DIAG-001 | #147, #148, #149, #150 |
| SEC-RM-WP-11 | Verified boot, rollback, kernel and driver attack-surface reduction | P1_CANDIDATE_BOARD | SCA-BOOT-001, SCA-ROLLBACK-001, SCA-KERNEL-001 | #19, #115, #117, #120, #157, #158 |
| SEC-RM-WP-12 | Signed update, authenticated recovery and immutable release promotion | P0_DEVELOPMENT_KEYS_TO_P1_BOARD_AND_P3_RELEASE | SCA-UPDATE-001, SCA-RECOVERY-001 | #31, #141, #142, #146, #152 |
| SEC-RM-WP-13 | Device identity provisioning and production physical/debug controls | P1_CANDIDATE_BOARD_TO_P3_MANUFACTURING | SCA-PROVISION-001, SCA-PHYSICAL-001 | #30, #31, #115, #120 |
| SEC-RM-WP-14 | Independent power, battery and thermal safety boundary | P1_CANDIDATE_BOARD_TO_P2_INTEGRATION | SCA-POWER-001 | #78, #80, #145, #161 |
| SEC-RM-WP-15 | Progressive security verification, fault injection and evidence campaign | P0_THROUGH_P3_PROGRESSIVE | Cross-cutting | #34, #120, #145, #146, #157, #158, #160, #161 |
| SEC-RM-WP-16 | Independent security review and production acceptance | P3_PRODUCTION_INTENT | Cross-cutting | #34, #142, #150, #159, #160, #161, #169 |

Coverage result: **24/24 unique primary control allocations**. All source controls are allocated.

## 5. Dependency graph

```mermaid
flowchart TD
  G0["WP-00: G0 governance and staffing"]
  BUILD["WP-01: locked build / provenance"]
  TEST["WP-02: verification harness"]
  SVC["WP-03: services / D-Bus / SELinux"]
  AUTH["WP-04: owner/session/lock"]
  DATA["WP-05: keys / storage / durability"]
  APP["WP-06: app sandbox / portals / import"]
  NET["WP-07: network / DNS / VPN"]
  MODEM["WP-08: modem / parser isolation"]
  PRIV["WP-09: capture / privacy"]
  DIAG["WP-10: diagnostics"]
  BOOT["WP-11: boot / kernel / rollback"]
  UPDATE["WP-12: update / recovery"]
  FACTORY["WP-13: provisioning / physical debug"]
  POWER["WP-14: power / hardware safety"]
  VERIFY["WP-15: progressive verification"]
  REVIEW["WP-16: independent review / G5"]
  G0 --> BUILD --> TEST --> SVC --> AUTH --> DATA
  DATA --> APP
  SVC --> NET --> MODEM
  AUTH --> PRIV
  SVC --> DIAG
  BUILD --> BOOT --> UPDATE --> FACTORY
  DATA --> UPDATE
  BUILD --> POWER
  BOOT --> POWER
  TEST --> VERIFY
  SVC --> VERIFY
  AUTH --> VERIFY
  DATA --> VERIFY
  APP --> VERIFY
  NET --> VERIFY
  MODEM --> VERIFY
  PRIV --> VERIFY
  DIAG --> VERIFY
  BOOT --> VERIFY
  UPDATE --> VERIFY
  FACTORY --> VERIFY
  POWER --> VERIFY
  VERIFY --> REVIEW
```

The JSON dependency graph is authoritative. Packages can be designed in parallel; execution dependencies and gate preconditions cannot be bypassed.

## 6. Detailed work packages

### SEC-RM-WP-00 — G0 governance, authority and staffing

- **Phase:** `G0_PREPARATION`
- **Required gate:** G0
- **Logical lead role:** TALKEN Product Owner and Architecture Decision Authority (proposed roles; not staffed)
- **Canonical issues:** [#164](https://github.com/medishen/Talken/issues/164), [#165](https://github.com/medishen/Talken/issues/165), [#166](https://github.com/medishen/Talken/issues/166)
- **Dependencies:** None
- **Primary controls:** Cross-cutting enabler/assurance

**Purpose:** Resolve charter approval, decision authority and accountable maintainer ownership before P0 implementation.

**Entry conditions**
- Documentation and static planning may proceed; product build and P0 qualification are prohibited.

**Activities**
- Obtain explicit approval/revision of ADR-0031 and P0–P3/G0–G5 charter in #164.
- Name Product Owner, Architecture Decision Authority, security decision authority and gate authority.
- Assign named maintainers to G0/P0-critical issues or record UNSTAFFED risk, impact and escalation authority.
- Record formal G0 disposition.

**Deliverables**
- Reviewed output 1: Obtain explicit approval/revision of ADR-0031 and P0–P3/G0–G5 charter in #164.
- Reviewed output 2: Name Product Owner, Architecture Decision Authority, security decision authority and gate authority.
- Reviewed output 3: Assign named maintainers to G0/P0-critical issues or record UNSTAFFED risk, impact and escalation authority.
- Reviewed output 4: Record formal G0 disposition.

**Definition of Done**
- #164 contains an explicit decision, not inferred acceptance.
- #165 records actual decision authorities and staffing/UNSTAFFED dispositions.
- G0 is formally re-evaluated and decision recorded.

**Evidence required**
- ADR-0031 approval/revision record.
- Named GitHub assignees or accepted UNSTAFFED risk records.
- G0 checklist with reviewer and residual blockers.

**Non-goals and limits**
- No product build, runnable image or P0 execution before G0.
- No hardware selection or individual appointment is implied.

**Planned verification references:** Use applicable cross-cutting verification cases.

**Risk if deferred:** All implementation remains blocked; unapproved authority would create uncontrolled risk acceptance.

**Current state:** PLANNED / NOT STARTED / NOT RUN / AWAITING FORMAL REVIEW; owner state `ROLE_DEFINED_UNASSIGNED`.

### SEC-RM-WP-01 — Locked build inputs, worker trust tiers and release provenance

- **Phase:** `P0_HOST_EMULATED_TO_P3_PRODUCTION`
- **Required gate:** G0 then P0; production signing at G5
- **Logical lead role:** Build/release engineering owner
- **Canonical issues:** [#139](https://github.com/medishen/Talken/issues/139), [#140](https://github.com/medishen/Talken/issues/140), [#141](https://github.com/medishen/Talken/issues/141), [#142](https://github.com/medishen/Talken/issues/142)
- **Dependencies:** SEC-RM-WP-00
- **Primary controls:** SCA-SUPPLY-001

**Purpose:** Create a repeatable, traceable build foundation while isolating untrusted CI, trusted builds and production signing.

**Entry conditions**
- G0 passed; development-only credentials and build roles assigned.

**Activities**
- Pin Yocto/layers/recipes/toolchain/patches/external inputs to immutable revisions and digests.
- Create minimal TALKEN development layer/image without selecting final SoC/BSP.
- Separate PR, trusted build, artifact and signer trust domains.
- Generate manifest, SBOM, license inventory, provenance and artifact digests.
- Compare independent clean builds for defined outputs.
- Design production signer/HSM/PKCS#11 authorization, rotation/revocation and immutable RAUC promotion.

**Deliverables**
- Reviewed output 1: Pin Yocto/layers/recipes/toolchain/patches/external inputs to immutable revisions and digests.
- Reviewed output 2: Create minimal TALKEN development layer/image without selecting final SoC/BSP.
- Reviewed output 3: Separate PR, trusted build, artifact and signer trust domains.
- Reviewed output 4: Generate manifest, SBOM, license inventory, provenance and artifact digests.
- Reviewed output 5: Compare independent clean builds for defined outputs.
- Reviewed output 6: Design production signer/HSM/PKCS#11 authorization, rotation/revocation and immutable RAUC promotion.

**Definition of Done**
- Clean environment builds declared development target from pinned inputs.
- Untrusted PR worker cannot access production secrets, trusted caches or signer endpoints.
- Artifact digests/provenance survive immutable promotion.
- Reproducibility scope and exceptions are explicit.
- Production private signing keys are absent from source control, ordinary CI/build workers and device images.

**Evidence required**
- Input manifest/digests and clean build logs.
- Independent-build comparison and SBOM/license/vulnerability output.
- CI permissions, isolation and secret-access test.
- Production signer ceremony and independent RAUC verification at P3.

**Non-goals and limits**
- Does not authorize builds before G0.
- P0 uses development-only keys.
- No hardware boot-chain or production-signing claim from host CI.

**Planned verification references:** TC-THREAT-RT-012, TC-THREAT-RT-013, TC-FLOW-RT-012, TC-FLOW-RT-013

**Risk if deferred:** Build provenance cannot be trusted and compromised build infrastructure may contaminate releases.

**Current state:** PLANNED / NOT STARTED / NOT RUN / AWAITING FORMAL REVIEW; owner state `ROLE_DEFINED_UNASSIGNED`.

### SEC-RM-WP-02 — Security verification harness and evidence traceability

- **Phase:** `P0_HOST_EMULATED_THROUGH_P3`
- **Required gate:** G0 for implementation; progressive G2–G5 evidence
- **Logical lead role:** QA/verification owner
- **Canonical issues:** [#34](https://github.com/medishen/Talken/issues/34), [#143](https://github.com/medishen/Talken/issues/143), [#144](https://github.com/medishen/Talken/issues/144)
- **Dependencies:** SEC-RM-WP-00, SEC-RM-WP-01
- **Primary controls:** Cross-cutting enabler/assurance

**Purpose:** Turn planned security scenarios into executable tests with correct evidence levels and retained results.

**Entry conditions**
- G0 passed for image-based test harness implementation.

**Activities**
- Extend host/contract harness with security fixtures and structured results.
- Add host/unit, service integration, QEMU, candidate-board, HIL and qualification layers progressively.
- Register tests only when procedure and expected result exist.
- Keep planned/implemented/executed/passed/failed/blocked/skipped/inconclusive/waived distinct.
- Add negative, malformed, stale, replay, restart, lock-race and resource-exhaustion cases.
- Retain minimized logs, artifacts, build digest, hardware/firmware and environment identity.

**Deliverables**
- Reviewed output 1: Extend host/contract harness with security fixtures and structured results.
- Reviewed output 2: Add host/unit, service integration, QEMU, candidate-board, HIL and qualification layers progressively.
- Reviewed output 3: Register tests only when procedure and expected result exist.
- Reviewed output 4: Keep planned/implemented/executed/passed/failed/blocked/skipped/inconclusive/waived distinct.
- Reviewed output 5: Add negative, malformed, stale, replay, restart, lock-race and resource-exhaustion cases.
- Reviewed output 6: Retain minimized logs, artifacts, build digest, hardware/firmware and environment identity.

**Definition of Done**
- Every executed test has stable ID, preconditions, procedure, expected result, cleanup and evidence location.
- Host/QEMU/HIL/board/qualification evidence levels are distinct.
- Blocked/skipped/inconclusive tests cannot be reported as passed.
- Failed tests fail their designated gate.
- Test data/logs contain no production secrets or personal content.

**Evidence required**
- Versioned test schema and harness source.
- Structured sample results tied to exact image.
- Negative fail/blocked behavior tests.
- Traceability and retained evidence report.

**Non-goals and limits**
- Static checks are not security proof.
- Not all 41 planned scenarios are immediately executable.
- No unsafe battery/RF/emergency-call fault injection.

**Planned verification references:** TC-THREAT-RT-001, TC-THREAT-RT-005, TC-FLOW-RT-001, TC-FLOW-RT-005, TC-FLOW-RT-017

**Risk if deferred:** Security claims cannot be traced to reproducible test execution and release evidence.

**Current state:** PLANNED / NOT STARTED / NOT RUN / AWAITING FORMAL REVIEW; owner state `ROLE_DEFINED_UNASSIGNED`.

### SEC-RM-WP-03 — Privileged service boundary, D-Bus and readiness enforcement

- **Phase:** `P0_HOST_EMULATED_TO_P1_BOARD`
- **Required gate:** G0 then P0; implementation review at G3
- **Logical lead role:** System-services architecture and platform security owners
- **Canonical issues:** [#41](https://github.com/medishen/Talken/issues/41), [#49](https://github.com/medishen/Talken/issues/49), [#54](https://github.com/medishen/Talken/issues/54), [#147](https://github.com/medishen/Talken/issues/147)
- **Dependencies:** SEC-RM-WP-00, SEC-RM-WP-01, SEC-RM-WP-02
- **Primary controls:** SCA-SERVICE-001, SCA-IPC-001

**Purpose:** Implement receiver-side authorization, canonical IPC contracts, process isolation and service lifecycle boundaries.

**Entry conditions**
- G0 passed; first D-Bus service slice selected.

**Activities**
- Inventory every D-Bus interface/method, caller class, data classification and authorization rule.
- Validate canonical introspection XML and client bindings.
- Implement D-Bus policy, Unix credential checks and receiver authorization for first service slice.
- Define service UID/domain and systemd sandbox profile.
- Implement readiness, dependency, restart, cancellation, stale-state and resynchronization semantics.
- Implement health/event schema and source-side field minimization.

**Deliverables**
- Reviewed output 1: Inventory every D-Bus interface/method, caller class, data classification and authorization rule.
- Reviewed output 2: Validate canonical introspection XML and client bindings.
- Reviewed output 3: Implement D-Bus policy, Unix credential checks and receiver authorization for first service slice.
- Reviewed output 4: Define service UID/domain and systemd sandbox profile.
- Reviewed output 5: Implement readiness, dependency, restart, cancellation, stale-state and resynchronization semantics.
- Reviewed output 6: Implement health/event schema and source-side field minimization.

**Definition of Done**
- Every protected method has receiver-side authorization and typed denial behavior.
- Unauthorized caller/spoofed identity/stale name/disallowed method are denied in the exact test image.
- Process/UID/SELinux mapping is explicit for the exact image.
- Readiness is not inferred from process existence.
- No service broadcasts credentials, keys or unrelated owner data.

**Evidence required**
- Canonical XML and API diff.
- Effective D-Bus policy, Unix identity, SELinux mode/policy hash and systemd unit files.
- Allow/deny IPC and restart/resync tests.
- Sensitive-data logging test.

**Non-goals and limits**
- Host tests do not prove target SELinux enforcement.
- No one-process-per-feature requirement.
- No universal broker or duplicate domain store.

**Planned verification references:** TC-THREAT-RT-005, TC-THREAT-RT-007, TC-FLOW-RT-005, TC-FLOW-RT-007

**Risk if deferred:** Unauthorized IPC or restart may cross boundaries or preserve stale access.

**Current state:** PLANNED / NOT STARTED / NOT RUN / AWAITING FORMAL REVIEW; owner state `ROLE_DEFINED_UNASSIGNED`.

### SEC-RM-WP-04 — Owner authentication, session binding and lock barrier

- **Phase:** `P0_SYNTHETIC_THEN_G3_PRODUCTION_RELEVANT`
- **Required gate:** G0 then P0; full G3 evidence
- **Logical lead role:** Identity, Authentication and Session Manager owners
- **Canonical issues:** [#35](https://github.com/medishen/Talken/issues/35), [#36](https://github.com/medishen/Talken/issues/36), [#38](https://github.com/medishen/Talken/issues/38), [#41](https://github.com/medishen/Talken/issues/41), [#49](https://github.com/medishen/Talken/issues/49)
- **Dependencies:** SEC-RM-WP-03
- **Primary controls:** SCA-SESSION-001

**Purpose:** Bind protected requests to current caller/session/auth state and prevent operations crossing lock completion.

**Entry conditions**
- G0 passed; private Session/Auth contract reviewed; synthetic secrets isolated.

**Activities**
- Implement a test-only synthetic P0 owner/session adapter.
- Bind live D-Bus sender via Session Manager and current Authentication snapshot.
- Invalidate cached authorization on lock, disconnect, restart and authority-generation change.
- Implement LOCKING/Drain/Complete barrier, deadlines and cancellation.
- Define BFU/AFU credential retry and DE allowlist after relevant decisions are approved.
- Define lock-screen redaction for approved service data.

**Deliverables**
- Reviewed output 1: Implement a test-only synthetic P0 owner/session adapter.
- Reviewed output 2: Bind live D-Bus sender via Session Manager and current Authentication snapshot.
- Reviewed output 3: Invalidate cached authorization on lock, disconnect, restart and authority-generation change.
- Reviewed output 4: Implement LOCKING/Drain/Complete barrier, deadlines and cancellation.
- Reviewed output 5: Define BFU/AFU credential retry and DE allowlist after relevant decisions are approved.
- Reviewed output 6: Define lock-screen redaction for approved service data.

**Definition of Done**
- P0 fixture cannot be mistaken for production authentication/enrollment.
- Actual sender/session/auth state, not caller claims, drives authorization.
- Protected operations are denied during LOCKING and settle/cancel before LOCKED completion.
- No commit/disclosure occurs after LOCKED completion in tested slice.
- Reconnect/restart requires fresh binding and state.

**Evidence required**
- Synthetic fixture source/config and secret-separation proof.
- Host/QEMU race/restart logs.
- Lock transitions and commit assertions.
- Production trusted-input/key-release gaps.

**Non-goals and limits**
- P0 does not prove production PIN/biometric security or hardware key release.
- Screen visibility is not authentication.
- Caller-chosen owner/session IDs never grant authority.

**Planned verification references:** TC-THREAT-RT-005, TC-THREAT-RT-006, TC-FLOW-RT-005, TC-FLOW-RT-006, TC-FLOW-RT-021

**Risk if deferred:** Lock races or stale bindings may disclose or modify owner data after lock.

**Current state:** PLANNED / NOT STARTED / NOT RUN / AWAITING FORMAL REVIEW; owner state `ROLE_DEFINED_UNASSIGNED`.

### SEC-RM-WP-05 — Key custody, owner-data encryption and crash-consistent storage

- **Phase:** `P0_CONTRACTS_TO_P1_HARDWARE`
- **Required gate:** G0 then P0 contracts; G1/G2 hardware; G3 data evidence
- **Logical lead role:** Key Broker, storage/platform and domain data owners
- **Canonical issues:** [#30](https://github.com/medishen/Talken/issues/30), [#35](https://github.com/medishen/Talken/issues/35), [#36](https://github.com/medishen/Talken/issues/36), [#38](https://github.com/medishen/Talken/issues/38), [#39](https://github.com/medishen/Talken/issues/39), [#116](https://github.com/medishen/Talken/issues/116), [#117](https://github.com/medishen/Talken/issues/117), [#119](https://github.com/medishen/Talken/issues/119), [#155](https://github.com/medishen/Talken/issues/155), [#156](https://github.com/medishen/Talken/issues/156)
- **Dependencies:** SEC-RM-WP-03, SEC-RM-WP-04
- **Primary controls:** SCA-KEY-001, SCA-STORAGE-001

**Purpose:** Protect purpose-separated keys and define authoritative data ownership, durability, recovery, DE/CE and erasure semantics.

**Entry conditions**
- G0 passed for P0; data-owner/DE-CE inventory reviewed; provider selected for board claims.

**Activities**
- Complete key inventory and Key Broker API/error semantics.
- Prototype mock/non-production key provider for host/emulator tests.
- Define per-domain stores, commit points, journals, schema, idempotency and migration.
- Evaluate fscrypt/block encryption and TEE/SE/RPMB on selected SoC/media.
- Test key-provider unavailable, locked state, full/read-only media, crash before/after commit and restore interruption.
- Define reset/transfer and cryptographic-erasure evidence limits.

**Deliverables**
- Reviewed output 1: Complete key inventory and Key Broker API/error semantics.
- Reviewed output 2: Prototype mock/non-production key provider for host/emulator tests.
- Reviewed output 3: Define per-domain stores, commit points, journals, schema, idempotency and migration.
- Reviewed output 4: Evaluate fscrypt/block encryption and TEE/SE/RPMB on selected SoC/media.
- Reviewed output 5: Test key-provider unavailable, locked state, full/read-only media, crash before/after commit and restore interruption.
- Reviewed output 6: Define reset/transfer and cryptographic-erasure evidence limits.

**Definition of Done**
- No raw key/credential exposed to ordinary apps or broad APIs.
- Hardware/software protection are distinguishable; no silent downgrade.
- Each dataset has one owner and commit/durability promise.
- Key unavailability never formats/recreates owner data.
- Power-loss/flash/erasure claims match tested hardware evidence.

**Evidence required**
- Key class/owner/purpose/protection inventory.
- Host crash-consistency/idempotency results.
- Candidate key isolation/rollback/power-cut tests.
- CE/DE, backup exclusion, reset/restore/erase evidence.

**Non-goals and limits**
- Mock provider is not hardware-backed security.
- QEMU does not prove flash durability.
- No universal DB/filesystem without evidence.
- Trim/discard/logical deletion do not prove erasure.

**Planned verification references:** TC-THREAT-RT-008, TC-THREAT-RT-016, TC-THREAT-RT-017, TC-FLOW-RT-008, TC-FLOW-RT-017, TC-FLOW-RT-023

**Risk if deferred:** Owner data may be exposed, corrupted, replayed or silently lost.

**Current state:** PLANNED / NOT STARTED / NOT RUN / AWAITING FORMAL REVIEW; owner state `ROLE_DEFINED_UNASSIGNED`.

### SEC-RM-WP-06 — Application sandbox, portals and imported-content containment

- **Phase:** `P0_EXPERIMENTS_TO_G3_ENFORCEMENT`
- **Required gate:** G0 then P0 experiments; G3 app/portal evidence
- **Logical lead role:** Application platform and Permission/Portal Broker owners
- **Canonical issues:** [#37](https://github.com/medishen/Talken/issues/37), [#42](https://github.com/medishen/Talken/issues/42), [#43](https://github.com/medishen/Talken/issues/43), [#44](https://github.com/medishen/Talken/issues/44), [#45](https://github.com/medishen/Talken/issues/45)
- **Dependencies:** SEC-RM-WP-01, SEC-RM-WP-02, SEC-RM-WP-03, SEC-RM-WP-04, SEC-RM-WP-05
- **Primary controls:** SCA-APP-001, SCA-PORTAL-001, SCA-IMPORT-001

**Purpose:** Constrain installable apps and route owner/device capabilities through identity-bound default-deny brokers.

**Entry conditions**
- G0 passed; Flatpak/Yocto path and app identity mapping reviewed.

**Activities**
- Evaluate Flatpak/OSTree/bubblewrap integration and maintenance.
- Bind package ID/publisher identity to Unix UID and SELinux domain.
- Implement restrictive sandbox defaults, no direct system bus, namespace/seccomp/device/filesystem controls.
- Implement portal caller binding, grant scope, permission-store and domain-owner reauthorization.
- Implement scoped file/document import and path/archive/content validation.
- Keep clipboard/notification mediation conditional on implementation.

**Deliverables**
- Reviewed output 1: Evaluate Flatpak/OSTree/bubblewrap integration and maintenance.
- Reviewed output 2: Bind package ID/publisher identity to Unix UID and SELinux domain.
- Reviewed output 3: Implement restrictive sandbox defaults, no direct system bus, namespace/seccomp/device/filesystem controls.
- Reviewed output 4: Implement portal caller binding, grant scope, permission-store and domain-owner reauthorization.
- Reviewed output 5: Implement scoped file/document import and path/archive/content validation.
- Reviewed output 6: Keep clipboard/notification mediation conditional on implementation.

**Definition of Done**
- Signed sample app runs in declared prototype runtime.
- App cannot access peer stores, privileged raw devices, system bus or owner DB directly.
- Portal binds app identity and domain owner rechecks sensitive access.
- Revocation removes future access and follows documented teardown.
- Imported content cannot traverse paths, expand without bounds or auto-execute.

**Evidence required**
- Pinned runtime manifest and SBOM/license.
- Effective sandbox/SELinux config.
- Cross-app/system negative tests.
- Portal spoofing/default-deny/revocation tests.
- Archive/path traversal tests.

**Non-goals and limits**
- Package signature does not prove an app benign.
- QEMU does not qualify production distribution.
- No broad filesystem/raw service handles.

**Planned verification references:** TC-THREAT-RT-004, TC-THREAT-RT-005, TC-THREAT-RT-006, TC-FLOW-RT-004, TC-FLOW-RT-019, TC-FLOW-RT-021

**Risk if deferred:** Malicious apps may escape isolation or become confused deputies.

**Current state:** PLANNED / NOT STARTED / NOT RUN / AWAITING FORMAL REVIEW; owner state `ROLE_DEFINED_UNASSIGNED`.

### SEC-RM-WP-07 — Host network exposure, resolver, VPN and app-network policy

- **Phase:** `P0_HOST_POLICY_TO_P1_RADIO`
- **Required gate:** G0 then P0 host tests; G1/G2 network stack; G3 app scope
- **Logical lead role:** Connectivity Service and network security owners
- **Canonical issues:** [#55](https://github.com/medishen/Talken/issues/55), [#121](https://github.com/medishen/Talken/issues/121), [#122](https://github.com/medishen/Talken/issues/122), [#123](https://github.com/medishen/Talken/issues/123), [#124](https://github.com/medishen/Talken/issues/124)
- **Dependencies:** SEC-RM-WP-01, SEC-RM-WP-02, SEC-RM-WP-03
- **Primary controls:** SCA-NET-001, SCA-NETPOL-001

**Purpose:** Ensure deny-by-default host exposure and accurately scoped DNS/VPN/app network grants.

**Entry conditions**
- G0 passed for image tests; candidate interface selected before hardware tests.

**Activities**
- Define listener inventory and IPv4/IPv6 deny-by-default policy.
- Evaluate nftables and interface lifecycle policy.
- Define authoritative resolver, DNSSEC/encrypted DNS and failure behavior.
- Evaluate VPN kill-switch across boot, suspend, reconnect and handover.
- Validate app network grants/revocation against actual sandbox.
- Document coarse Flatpak sharing separately from finer-grained policy.

**Deliverables**
- Reviewed output 1: Define listener inventory and IPv4/IPv6 deny-by-default policy.
- Reviewed output 2: Evaluate nftables and interface lifecycle policy.
- Reviewed output 3: Define authoritative resolver, DNSSEC/encrypted DNS and failure behavior.
- Reviewed output 4: Evaluate VPN kill-switch across boot, suspend, reconnect and handover.
- Reviewed output 5: Validate app network grants/revocation against actual sandbox.
- Reviewed output 6: Document coarse Flatpak sharing separately from finer-grained policy.

**Definition of Done**
- Unsolicited inbound is denied on tested IPv4/IPv6 interfaces except allowlist.
- Host control planes are not exposed to apps/hotspot clients.
- DNS/VPN failure cannot silently bypass strict policy.
- App network claims match actual enforcement granularity.
- Policy survives link change, modem reset, resume and firewall restart.

**Evidence required**
- Exact-image firewall/listener snapshot.
- Packet-level IPv4/IPv6 results.
- DNS downgrade/VPN leak results.
- App grant/revoke tests.
- Overhead and unsupported-path record.

**Non-goals and limits**
- No per-app/per-destination guarantee from coarse Flatpak permission.
- No chipset/regulatory profile inferred.
- No packet payload/full URL/DNS query logs by default.

**Planned verification references:** TC-THREAT-RT-010, TC-THREAT-RT-011, TC-FLOW-RT-010, TC-FLOW-RT-011, TC-FLOW-RT-020

**Risk if deferred:** Network peers may reach host services or apps may bypass policy.

**Current state:** PLANNED / NOT STARTED / NOT RUN / AWAITING FORMAL REVIEW; owner state `ROLE_DEFINED_UNASSIGNED`.

### SEC-RM-WP-08 — Modem/baseband and external parser isolation

- **Phase:** `P1_CANDIDATE_BOARD_TO_P2_INTEGRATION`
- **Required gate:** G1 market/platform then G2 board
- **Logical lead role:** Connectivity/RF and modem/BSP integration owners
- **Canonical issues:** [#33](https://github.com/medishen/Talken/issues/33), [#55](https://github.com/medishen/Talken/issues/55), [#157](https://github.com/medishen/Talken/issues/157), [#158](https://github.com/medishen/Talken/issues/158)
- **Dependencies:** SEC-RM-WP-01, SEC-RM-WP-02, SEC-RM-WP-03, SEC-RM-WP-07
- **Primary controls:** SCA-MODEM-001, SCA-PARSER-001

**Purpose:** Constrain vendor baseband and selected external parsers behind narrow host interfaces.

**Entry conditions**
- G1 market/operator assumptions and candidate modem/transport documented.

**Activities**
- Inventory modem control/data channels, firmware path, reset and DMA/shared-memory access.
- Keep vendor protocol access within trusted adapters.
- Define typed Telephony/Connectivity contracts.
- Bound payloads/rates/timeouts and validate protocol state.
- Fuzz malformed, truncated, oversized, replayed and out-of-state messages.
- Inventory other parsers only for selected features.

**Deliverables**
- Reviewed output 1: Inventory modem control/data channels, firmware path, reset and DMA/shared-memory access.
- Reviewed output 2: Keep vendor protocol access within trusted adapters.
- Reviewed output 3: Define typed Telephony/Connectivity contracts.
- Reviewed output 4: Bound payloads/rates/timeouts and validate protocol state.
- Reviewed output 5: Fuzz malformed, truncated, oversized, replayed and out-of-state messages.
- Reviewed output 6: Inventory other parsers only for selected features.

**Definition of Done**
- Apps cannot access modem ports or raw subscriber identifiers.
- Every modem channel has parser, owner, access rule and negative test.
- Malformed input cannot escape tested host boundary.
- DMA/IOMMU and firmware lifecycle risks are documented.

**Evidence required**
- Modem/module/firmware/transport identity.
- Fuzz logs and corpus.
- Privilege/device-node policy.
- Reset/hang/reconnect and firewall results.
- Vendor support/licensing assessment.

**Non-goals and limits**
- No claim of baseband source audit or complete modem trust.
- No emergency-call tests outside approved operator/lab process.
- Unselected radios are not qualified.

**Planned verification references:** TC-THREAT-RT-009, TC-FLOW-RT-009, TC-FLOW-RT-010

**Risk if deferred:** Malformed or compromised vendor input may compromise host services or exhaust resources.

**Current state:** PLANNED / NOT STARTED / NOT RUN / AWAITING FORMAL REVIEW; owner state `ROLE_DEFINED_UNASSIGNED`.

### SEC-RM-WP-09 — Capture, location, sensor and privacy active-use enforcement

- **Phase:** `P1_CANDIDATE_BOARD_TO_P2_INTEGRATION`
- **Required gate:** G1/G2 providers; G3 permissions; G4 handset
- **Logical lead role:** Permission Broker and Camera/Audio/Location/Sensor owners
- **Canonical issues:** [#47](https://github.com/medishen/Talken/issues/47), [#52](https://github.com/medishen/Talken/issues/52), [#96](https://github.com/medishen/Talken/issues/96), [#97](https://github.com/medishen/Talken/issues/97), [#108](https://github.com/medishen/Talken/issues/108), [#109](https://github.com/medishen/Talken/issues/109), [#126](https://github.com/medishen/Talken/issues/126), [#128](https://github.com/medishen/Talken/issues/128)
- **Dependencies:** SEC-RM-WP-03, SEC-RM-WP-04, SEC-RM-WP-06
- **Primary controls:** SCA-CAPTURE-001, SCA-PRIVACY-001

**Purpose:** Ensure grants, actual capture, revocation, lock and owner-facing privacy state derive from authoritative providers.

**Entry conditions**
- G0 passed for API work; selected provider/hardware needed before hardware claims.

**Activities**
- Implement scoped grants bound to app identity.
- Implement actual-use state and stream/subscription lifecycle per selected capability.
- Propagate lock/revoke to stream teardown and handle invalidation.
- Implement privacy-event provenance and separate it from operational logs.
- Validate BFU/AFU redaction and unavailable/unverified states.
- Test buffer/FD/DMA lifetime across cancellation, crash and restart.

**Deliverables**
- Reviewed output 1: Implement scoped grants bound to app identity.
- Reviewed output 2: Implement actual-use state and stream/subscription lifecycle per selected capability.
- Reviewed output 3: Propagate lock/revoke to stream teardown and handle invalidation.
- Reviewed output 4: Implement privacy-event provenance and separate it from operational logs.
- Reviewed output 5: Validate BFU/AFU redaction and unavailable/unverified states.
- Reviewed output 6: Test buffer/FD/DMA lifetime across cancellation, crash and restart.

**Definition of Done**
- Grant is not confused with active use.
- Only authoritative services assert active-use events.
- Revocation/lock stops or invalidates protected operation.
- Unknown state is unavailable/unverified, not falsely inactive.
- Raw capture/location/sensor payload absent from default logs/history.

**Evidence required**
- Per-feature grant/deny/revoke and lock tests.
- Provider/indicator comparison during restart/unavailable state.
- Buffer/descriptor lifetime tests.
- BFU redaction review.
- Exact provider/firmware/hardware identity.

**Non-goals and limits**
- Optional hardware is not presumed selected.
- No physical indicator guarantee without hardware/driver evidence.
- No quality/accuracy claims from mock UI.

**Planned verification references:** TC-THREAT-RT-006, TC-THREAT-RT-015, TC-FLOW-RT-006, TC-FLOW-RT-015, TC-FLOW-RT-021, TC-FLOW-RT-022

**Risk if deferred:** Apps may retain sensitive streams after revocation or owners may be misled about active capture.

**Current state:** PLANNED / NOT STARTED / NOT RUN / AWAITING FORMAL REVIEW; owner state `ROLE_DEFINED_UNASSIGNED`.

### SEC-RM-WP-10 — Privacy-safe diagnostics, crash handling and export

- **Phase:** `P0_HOST_SCHEMA_TO_P1_IMAGE`
- **Required gate:** G0 then P0 schema; image inspection before production
- **Logical lead role:** Diagnostics Service and signal-producing service owners
- **Canonical issues:** [#147](https://github.com/medishen/Talken/issues/147), [#148](https://github.com/medishen/Talken/issues/148), [#149](https://github.com/medishen/Talken/issues/149), [#150](https://github.com/medishen/Talken/issues/150)
- **Dependencies:** SEC-RM-WP-02, SEC-RM-WP-03, SEC-RM-WP-05
- **Primary controls:** SCA-DIAG-001

**Purpose:** Prevent credentials, keys and owner content leaking through logs, traces, crash records or export.

**Entry conditions**
- G0 passed for image implementation; event schema and storage policy reviewed.

**Activities**
- Implement versioned event codes and producer-side field redaction.
- Separate logs, security events, privacy history, metrics, traces and crashes.
- Bound journal rate/size/retention and restrict access.
- Disable raw production core dumps by default and protect symbol archives.
- Implement owner preview/consent/minimization and protected export.
- Test storage exhaustion and non-interference.

**Deliverables**
- Reviewed output 1: Implement versioned event codes and producer-side field redaction.
- Reviewed output 2: Separate logs, security events, privacy history, metrics, traces and crashes.
- Reviewed output 3: Bound journal rate/size/retention and restrict access.
- Reviewed output 4: Disable raw production core dumps by default and protect symbol archives.
- Reviewed output 5: Implement owner preview/consent/minimization and protected export.
- Reviewed output 6: Test storage exhaustion and non-interference.

**Definition of Done**
- Synthetic secrets/personal payloads do not enter default diagnostics.
- Ordinary apps cannot read privileged logs/bundles.
- Rate/storage exhaustion is bounded and does not block essentials.
- Export is owner-initiated, previewed and authorized.
- Remote telemetry remains disabled by default unless separately approved.

**Evidence required**
- Secret injection/source-redaction tests.
- Exact-image journal/crash config.
- Access denial/flood/retention/full-store results.
- Owner export/cancel/cleanup tests.
- Symbol archive policy.

**Non-goals and limits**
- Static schema does not prove redaction.
- Diagnostics cannot become general data export.
- No remote telemetry backend assumed.

**Planned verification references:** TC-THREAT-RT-008, TC-THREAT-RT-015, TC-FLOW-RT-008, TC-FLOW-RT-015

**Risk if deferred:** Secrets and personal content may leak through logs, dumps or support bundles.

**Current state:** PLANNED / NOT STARTED / NOT RUN / AWAITING FORMAL REVIEW; owner state `ROLE_DEFINED_UNASSIGNED`.

### SEC-RM-WP-11 — Verified boot, rollback, kernel and driver attack-surface reduction

- **Phase:** `P1_CANDIDATE_BOARD`
- **Required gate:** G1 platform experiment and G2 board evidence
- **Logical lead role:** Platform/BSP and security architecture owners
- **Canonical issues:** [#19](https://github.com/medishen/Talken/issues/19), [#115](https://github.com/medishen/Talken/issues/115), [#117](https://github.com/medishen/Talken/issues/117), [#120](https://github.com/medishen/Talken/issues/120), [#157](https://github.com/medishen/Talken/issues/157), [#158](https://github.com/medishen/Talken/issues/158)
- **Dependencies:** SEC-RM-WP-01, SEC-RM-WP-02
- **Primary controls:** SCA-BOOT-001, SCA-ROLLBACK-001, SCA-KERNEL-001

**Purpose:** Prove actual boot trust, rollback resistance, kernel hardening and driver/DMA boundaries on selected hardware.

**Entry conditions**
- G1 platform experiment accepted; exact board and firmware identities recorded.

**Activities**
- Trace ROM-to-bootloader-to-kernel-to-root chain and trust-anchor ownership.
- Evaluate hardware rollback protection and authenticated recovery exceptions.
- Review kernel config, patch baseline, modules and debug policy.
- Review driver/device-node exposure and DMA/IOMMU reachability.
- Test trust-anchor separation and tampered-stage rejection.
- Record residual TCB and unsupported features.

**Deliverables**
- Reviewed output 1: Trace ROM-to-bootloader-to-kernel-to-root chain and trust-anchor ownership.
- Reviewed output 2: Evaluate hardware rollback protection and authenticated recovery exceptions.
- Reviewed output 3: Review kernel config, patch baseline, modules and debug policy.
- Reviewed output 4: Review driver/device-node exposure and DMA/IOMMU reachability.
- Reviewed output 5: Test trust-anchor separation and tampered-stage rejection.
- Reviewed output 6: Record residual TCB and unsupported features.

**Definition of Done**
- Every boot transition and authenticated root reference identified.
- Tampered artifacts are rejected on candidate hardware.
- Rollback replay resistance tested where applicable.
- Production/debug policy and driver surface inspected on exact image.
- No hardware feature claimed without evidence.

**Evidence required**
- Board/SoC/bootloader/kernel/BSP/firmware/fuse identity.
- Boot/tampered artifact outputs.
- Rollback tests.
- Kernel config and SELinux/device-node snapshots.
- DMA/IOMMU review.

**Non-goals and limits**
- No SoC selected by roadmap.
- QEMU cannot prove ROM/fuse/TEE/eFuse/RPMB/physical debug.
- No absolute protection after full kernel compromise.

**Planned verification references:** TC-THREAT-RT-001, TC-THREAT-RT-002, TC-THREAT-RT-007, TC-FLOW-RT-001, TC-FLOW-RT-002, TC-FLOW-RT-007

**Risk if deferred:** Root of trust may be bypassed or old vulnerable code accepted as current.

**Current state:** PLANNED / NOT STARTED / NOT RUN / AWAITING FORMAL REVIEW; owner state `ROLE_DEFINED_UNASSIGNED`.

### SEC-RM-WP-12 — Signed update, authenticated recovery and immutable release promotion

- **Phase:** `P0_DEVELOPMENT_KEYS_TO_P1_BOARD_AND_P3_RELEASE`
- **Required gate:** G0 then P0 simulation; G1/G2 board; G5 production
- **Logical lead role:** Update & Recovery Manager, boot-chain and release-signing owners
- **Canonical issues:** [#31](https://github.com/medishen/Talken/issues/31), [#141](https://github.com/medishen/Talken/issues/141), [#142](https://github.com/medishen/Talken/issues/142), [#146](https://github.com/medishen/Talken/issues/146), [#152](https://github.com/medishen/Talken/issues/152)
- **Dependencies:** SEC-RM-WP-01, SEC-RM-WP-02, SEC-RM-WP-05, SEC-RM-WP-11
- **Primary controls:** SCA-UPDATE-001, SCA-RECOVERY-001

**Purpose:** Ensure updates/recovery preserve boot authenticity, version freshness, owner-data boundaries and crash-safe A/B behavior.

**Entry conditions**
- G0 passed for P0 workflows; RAUC/bootloader path evaluated.

**Activities**
- Define bundle manifest, compatibility and parser bounds.
- Test development-only signing and independent verification with non-production keys.
- Integrate RAUC inactive-slot write/verify, boot selection and post-boot health on board.
- Authenticate recovery artifacts and define service-role authorization.
- Test interruption, slot failure, mutable-data compatibility and recovery.
- Implement production signer/HSM approval/rotation/revocation only at production-intent stage.

**Deliverables**
- Reviewed output 1: Define bundle manifest, compatibility and parser bounds.
- Reviewed output 2: Test development-only signing and independent verification with non-production keys.
- Reviewed output 3: Integrate RAUC inactive-slot write/verify, boot selection and post-boot health on board.
- Reviewed output 4: Authenticate recovery artifacts and define service-role authorization.
- Reviewed output 5: Test interruption, slot failure, mutable-data compatibility and recovery.
- Reviewed output 6: Implement production signer/HSM approval/rotation/revocation only at production-intent stage.

**Definition of Done**
- Unsigned/modified/wrong-device/rollback-ineligible bundles are rejected.
- Trusted slot or authenticated recovery remains after interruption.
- Post-boot health precedes mark-good.
- Recovery cannot export CE data/keys without authorization.
- Production signer input is immutable, approved and independently verified.

**Evidence required**
- Bundle manifest/signature/digest and key class.
- Candidate board RAUC/bootloader/power-cut results.
- Recovery role denial tests.
- Signer audit and production key custody/rotation.

**Non-goals and limits**
- P0 dev keys are not production trust anchors.
- Ordinary CI/workstations do not sign release bundles.
- Hardware rollback not claimed before WP-11.

**Planned verification references:** TC-THREAT-RT-003, TC-THREAT-RT-016, TC-FLOW-RT-003, TC-FLOW-RT-016, TC-FLOW-RT-017

**Risk if deferred:** Malicious/stale artifacts may install or interruption may expose data or make device unbootable.

**Current state:** PLANNED / NOT STARTED / NOT RUN / AWAITING FORMAL REVIEW; owner state `ROLE_DEFINED_UNASSIGNED`.

### SEC-RM-WP-13 — Device identity provisioning and production physical/debug controls

- **Phase:** `P1_CANDIDATE_BOARD_TO_P3_MANUFACTURING`
- **Required gate:** G1/G2 hardware; G5 manufacturing readiness
- **Logical lead role:** Manufacturing/provisioning and platform security owners
- **Canonical issues:** [#30](https://github.com/medishen/Talken/issues/30), [#31](https://github.com/medishen/Talken/issues/31), [#115](https://github.com/medishen/Talken/issues/115), [#120](https://github.com/medishen/Talken/issues/120)
- **Dependencies:** SEC-RM-WP-11, SEC-RM-WP-12
- **Primary controls:** SCA-PROVISION-001, SCA-PHYSICAL-001

**Purpose:** Protect per-device identity and prevent factory, repair, USB, UART/JTAG and service paths bypassing production trust.

**Entry conditions**
- Candidate board/provisioning interface selected; roles and fixtures approved.

**Activities**
- Define unique per-device identity injection/read-back/quarantine flow.
- Separate device identity, boot/update, factory and owner-data key classes.
- Define authenticated, auditable, least-privilege repair/RMA operations.
- Inventory JTAG/UART/test pads/USB bootloader/service ports and production fuse/lock settings.
- Test unauthorized debug/factory-role access.
- Define post-repair revalidation and identity replacement.

**Deliverables**
- Reviewed output 1: Define unique per-device identity injection/read-back/quarantine flow.
- Reviewed output 2: Separate device identity, boot/update, factory and owner-data key classes.
- Reviewed output 3: Define authenticated, auditable, least-privilege repair/RMA operations.
- Reviewed output 4: Inventory JTAG/UART/test pads/USB bootloader/service ports and production fuse/lock settings.
- Reviewed output 5: Test unauthorized debug/factory-role access.
- Reviewed output 6: Define post-repair revalidation and identity replacement.

**Definition of Done**
- No fleet-wide private key or universal factory credential.
- Partial provisioning is quarantined from owner enrollment.
- Production debug is disabled or authenticated, scoped and audited.
- Reset/repair does not erase immutable trust anchors or restore old owner access.
- Board/fuse state identified for hardware claims.

**Evidence required**
- Provisioning role/audit records.
- Per-device uniqueness/key custody results.
- Board debug/USB/bootloader denial tests.
- Repair/RMA/ownership-transfer outputs.

**Non-goals and limits**
- No manufacturing partner or board assumed.
- No production key injection before approved design.
- Software policy cannot prove physical debug lockdown.

**Planned verification references:** TC-THREAT-RT-013, TC-THREAT-RT-014, TC-FLOW-RT-013, TC-FLOW-RT-014, TC-FLOW-RT-016

**Risk if deferred:** Factory compromise or retained debug paths may clone identity or bypass root of trust.

**Current state:** PLANNED / NOT STARTED / NOT RUN / AWAITING FORMAL REVIEW; owner state `ROLE_DEFINED_UNASSIGNED`.

### SEC-RM-WP-14 — Independent power, battery and thermal safety boundary

- **Phase:** `P1_CANDIDATE_BOARD_TO_P2_INTEGRATION`
- **Required gate:** G1 candidate board; G4 integrated handset
- **Logical lead role:** Power/battery/mechanical owners and qualified safety reviewers
- **Canonical issues:** [#78](https://github.com/medishen/Talken/issues/78), [#80](https://github.com/medishen/Talken/issues/80), [#145](https://github.com/medishen/Talken/issues/145), [#161](https://github.com/medishen/Talken/issues/161)
- **Dependencies:** SEC-RM-WP-01, SEC-RM-WP-02, SEC-RM-WP-11
- **Primary controls:** SCA-POWER-001

**Purpose:** Keep electrical/thermal protection independent of userspace while validating telemetry and fault behavior.

**Entry conditions**
- Candidate board and supplier limits identified; qualified safety review approves test scope.

**Activities**
- Map independent cell/pack/charger protection against Power Manager policy.
- Review PMIC/gauge/thermal input validity and freshness.
- Test faulty telemetry using approved safe fixtures.
- Measure power/thermal under representative workloads.
- Validate powered-off/suspend/recovery/OS-unavailable protection.
- Document service/replacement effects on calibration.

**Deliverables**
- Reviewed output 1: Map independent cell/pack/charger protection against Power Manager policy.
- Reviewed output 2: Review PMIC/gauge/thermal input validity and freshness.
- Reviewed output 3: Test faulty telemetry using approved safe fixtures.
- Reviewed output 4: Measure power/thermal under representative workloads.
- Reviewed output 5: Validate powered-off/suspend/recovery/OS-unavailable protection.
- Reviewed output 6: Document service/replacement effects on calibration.

**Definition of Done**
- Critical protection does not depend only on userspace/network.
- Power Manager cannot bypass hardware protection.
- Faulty/stale telemetry invokes conservative behavior.
- Physical fault tests use approved fixtures and supplier/lab limits.
- Numeric thresholds are evidence-derived and approved.

**Evidence required**
- Schematic and supplier data.
- Approved fixture/instrument/calibration identity.
- Hardware fault/powered-off results.
- Workload-correlated power/thermal reports.

**Non-goals and limits**
- No live battery fault test without safe fixture.
- No component selection implied.
- No safety claim from simulation.

**Planned verification references:** TC-THREAT-RT-018, TC-FLOW-RT-018, TC-FLOW-RT-022

**Risk if deferred:** Userspace or telemetry failure could obscure unsafe power states.

**Current state:** PLANNED / NOT STARTED / NOT RUN / AWAITING FORMAL REVIEW; owner state `ROLE_DEFINED_UNASSIGNED`.

### SEC-RM-WP-15 — Progressive security verification, fault injection and evidence campaign

- **Phase:** `P0_THROUGH_P3_PROGRESSIVE`
- **Required gate:** P0/G2/G3/G4/G5 according to evidence level
- **Logical lead role:** QA/verification owner with relevant domain owners
- **Canonical issues:** [#34](https://github.com/medishen/Talken/issues/34), [#120](https://github.com/medishen/Talken/issues/120), [#145](https://github.com/medishen/Talken/issues/145), [#146](https://github.com/medishen/Talken/issues/146), [#157](https://github.com/medishen/Talken/issues/157), [#158](https://github.com/medishen/Talken/issues/158), [#160](https://github.com/medishen/Talken/issues/160), [#161](https://github.com/medishen/Talken/issues/161)
- **Dependencies:** SEC-RM-WP-02, SEC-RM-WP-03, SEC-RM-WP-04, SEC-RM-WP-05, SEC-RM-WP-06, SEC-RM-WP-07, SEC-RM-WP-08, SEC-RM-WP-09, SEC-RM-WP-10, SEC-RM-WP-11, SEC-RM-WP-12, SEC-RM-WP-13, SEC-RM-WP-14
- **Primary controls:** Cross-cutting enabler/assurance

**Purpose:** Execute linked security scenarios progressively at the correct evidence level and retain exact candidate evidence.

**Entry conditions**
- Test harness/procedure and exact build/board identity exist for the target level.

**Activities**
- Run host/QEMU tests for software contracts and state machines.
- Run candidate-board boot/key/debug/modem/storage/power tests when available.
- Run integrated privacy/radio/update/recovery cases at P2.
- Run production signing/vulnerability/repair evidence at P3.
- Triage failures and maintain residual-risk/NOT VERIFIED registers.
- Repeat regressions after image/firmware/driver/contract/board changes.

**Deliverables**
- Reviewed output 1: Run host/QEMU tests for software contracts and state machines.
- Reviewed output 2: Run candidate-board boot/key/debug/modem/storage/power tests when available.
- Reviewed output 3: Run integrated privacy/radio/update/recovery cases at P2.
- Reviewed output 4: Run production signing/vulnerability/repair evidence at P3.
- Reviewed output 5: Triage failures and maintain residual-risk/NOT VERIFIED registers.
- Reviewed output 6: Repeat regressions after image/firmware/driver/contract/board changes.

**Definition of Done**
- Every execution ties to exact commit/build/artifact/board/firmware and harness.
- Planned/blocked/skipped/inconclusive/passed remain distinct.
- Host/QEMU is never promoted to physical proof.
- Critical failures block gate progression absent formal exception.
- Applicable tests run and residual gaps are acknowledged.

**Evidence required**
- Structured result bundle and minimized logs.
- Fixture/instrument identity and calibration.
- Failure reproduction/remediation/retest.
- Coverage and residual-risk report.

**Non-goals and limits**
- Not all scenarios are immediately executable.
- Unavailable features are not passed/N/A without scope evidence.
- No hazardous tests outside approved process.

**Planned verification references:** TC-FLOW-RT-001, TC-FLOW-RT-002, TC-FLOW-RT-003, TC-FLOW-RT-004, TC-FLOW-RT-005, TC-FLOW-RT-006, TC-FLOW-RT-007, TC-FLOW-RT-008, TC-FLOW-RT-009, TC-FLOW-RT-010, TC-FLOW-RT-011, TC-FLOW-RT-012, TC-FLOW-RT-013, TC-FLOW-RT-014, TC-FLOW-RT-015, TC-FLOW-RT-016, TC-FLOW-RT-017, TC-FLOW-RT-018, TC-FLOW-RT-019, TC-FLOW-RT-020, TC-FLOW-RT-021, TC-FLOW-RT-022, TC-FLOW-RT-023, TC-THREAT-RT-001, TC-THREAT-RT-002, TC-THREAT-RT-003, TC-THREAT-RT-004, TC-THREAT-RT-005, TC-THREAT-RT-006, TC-THREAT-RT-007, TC-THREAT-RT-008, TC-THREAT-RT-009, TC-THREAT-RT-010, TC-THREAT-RT-011, TC-THREAT-RT-012, TC-THREAT-RT-013, TC-THREAT-RT-014, TC-THREAT-RT-015, TC-THREAT-RT-016, TC-THREAT-RT-017, TC-THREAT-RT-018

**Risk if deferred:** Controls may appear covered on paper while critical paths remain untested.

**Current state:** PLANNED / NOT STARTED / NOT RUN / AWAITING FORMAL REVIEW; owner state `ROLE_DEFINED_UNASSIGNED`.

### SEC-RM-WP-16 — Independent security review and production acceptance

- **Phase:** `P3_PRODUCTION_INTENT`
- **Required gate:** G5
- **Logical lead role:** Formally appointed independent reviewer and product/gate authority
- **Canonical issues:** [#34](https://github.com/medishen/Talken/issues/34), [#142](https://github.com/medishen/Talken/issues/142), [#150](https://github.com/medishen/Talken/issues/150), [#159](https://github.com/medishen/Talken/issues/159), [#160](https://github.com/medishen/Talken/issues/160), [#161](https://github.com/medishen/Talken/issues/161), [#169](https://github.com/medishen/Talken/issues/169)
- **Dependencies:** SEC-RM-WP-15
- **Primary controls:** Cross-cutting enabler/assurance

**Purpose:** Assess production-intent design, implementation, supply chain and evidence before release claims.

**Entry conditions**
- Production-intent config and independent reviewer formally appointed.

**Activities**
- Review residual TCB, hardware root, modem/baseband, app sandbox, service policy, key custody and recovery.
- Review signing, SBOM, provenance, vulnerability response and security maintenance.
- Review manufacturing, debug, RMA, repair, transfer, diagnostics and erasure.
- Review each waiver for rationale, owner, mitigation, expiry, release scope and retest trigger.
- Record formal accept/reject/conditional decision.

**Deliverables**
- Reviewed output 1: Review residual TCB, hardware root, modem/baseband, app sandbox, service policy, key custody and recovery.
- Reviewed output 2: Review signing, SBOM, provenance, vulnerability response and security maintenance.
- Reviewed output 3: Review manufacturing, debug, RMA, repair, transfer, diagnostics and erasure.
- Reviewed output 4: Review each waiver for rationale, owner, mitigation, expiry, release scope and retest trigger.
- Reviewed output 5: Record formal accept/reject/conditional decision.

**Definition of Done**
- Independent reviewer has exact production artifacts/evidence.
- No unreviewed critical finding remains for declared scope.
- Waivers have authorized owner, mitigation, expiry and release scope.
- Production signer/update promotion independently verified.
- Release claims match tested SKU/configuration/market.

**Evidence required**
- Exact product image/firmware/board/manufacturing revision.
- Independent findings/remediation/retest.
- SBOM/provenance/signing/vulnerability response.
- Hardware security/privacy/recovery/diagnostics/safety evidence.

**Non-goals and limits**
- Documentation CI does not satisfy independent review.
- Host/QEMU cannot qualify production handset.
- No certification/conformity approval inferred.

**Planned verification references:** TC-THREAT-RT-018

**Risk if deferred:** Production security claims may be made without independent assessment.

**Current state:** PLANNED / NOT STARTED / NOT RUN / AWAITING FORMAL REVIEW; owner state `ROLE_DEFINED_UNASSIGNED`.


## 7. Sequenced execution waves

1. **Wave 0 — unblock governance:** complete WP-00. No build/P0 execution until G0 is formally passed.
2. **Wave 1 — P0 substrate:** WP-01 build inputs and WP-02 test/evidence harness; then WP-03 service/API trust boundary.
3. **Wave 2 — software trust path:** WP-04 synthetic owner/session and lock behavior, WP-05 host data/transaction semantics and WP-10 source-side diagnostics. Integrate the Settings slice under #167/#168.
4. **Wave 3 — scoped software experiments:** WP-06 app sandbox/portal, WP-07 host network policy and development-only update workflow portions of WP-12.
5. **Wave 4 — candidate-board security:** after G1, run WP-11 boot/kernel, WP-08 modem/parser, hardware parts of WP-05/WP-07/WP-12, and WP-13 provisioning/debug.
6. **Wave 5 — integrated device security:** WP-09 capture/privacy, WP-14 power safety and P2/G4 work in WP-15.
7. **Wave 6 — production qualification:** production signing/manufacturing stages of WP-01/WP-12/WP-13 and WP-16 independent review against G5.

## 8. Control-to-work-package allocation

| Control | Primary package | Main stage |
|---|---|---|
| SCA-SUPPLY-001 | SEC-RM-WP-01 | P0_HOST_EMULATED_TO_P3_PRODUCTION |
| SCA-SERVICE-001 | SEC-RM-WP-03 | P0_HOST_EMULATED_TO_P1_BOARD |
| SCA-IPC-001 | SEC-RM-WP-03 | P0_HOST_EMULATED_TO_P1_BOARD |
| SCA-SESSION-001 | SEC-RM-WP-04 | P0_SYNTHETIC_THEN_G3_PRODUCTION_RELEVANT |
| SCA-KEY-001 | SEC-RM-WP-05 | P0_CONTRACTS_TO_P1_HARDWARE |
| SCA-STORAGE-001 | SEC-RM-WP-05 | P0_CONTRACTS_TO_P1_HARDWARE |
| SCA-APP-001 | SEC-RM-WP-06 | P0_EXPERIMENTS_TO_G3_ENFORCEMENT |
| SCA-PORTAL-001 | SEC-RM-WP-06 | P0_EXPERIMENTS_TO_G3_ENFORCEMENT |
| SCA-IMPORT-001 | SEC-RM-WP-06 | P0_EXPERIMENTS_TO_G3_ENFORCEMENT |
| SCA-NET-001 | SEC-RM-WP-07 | P0_HOST_POLICY_TO_P1_RADIO |
| SCA-NETPOL-001 | SEC-RM-WP-07 | P0_HOST_POLICY_TO_P1_RADIO |
| SCA-MODEM-001 | SEC-RM-WP-08 | P1_CANDIDATE_BOARD_TO_P2_INTEGRATION |
| SCA-PARSER-001 | SEC-RM-WP-08 | P1_CANDIDATE_BOARD_TO_P2_INTEGRATION |
| SCA-CAPTURE-001 | SEC-RM-WP-09 | P1_CANDIDATE_BOARD_TO_P2_INTEGRATION |
| SCA-PRIVACY-001 | SEC-RM-WP-09 | P1_CANDIDATE_BOARD_TO_P2_INTEGRATION |
| SCA-DIAG-001 | SEC-RM-WP-10 | P0_HOST_SCHEMA_TO_P1_IMAGE |
| SCA-BOOT-001 | SEC-RM-WP-11 | P1_CANDIDATE_BOARD |
| SCA-ROLLBACK-001 | SEC-RM-WP-11 | P1_CANDIDATE_BOARD |
| SCA-KERNEL-001 | SEC-RM-WP-11 | P1_CANDIDATE_BOARD |
| SCA-UPDATE-001 | SEC-RM-WP-12 | P0_DEVELOPMENT_KEYS_TO_P1_BOARD_AND_P3_RELEASE |
| SCA-RECOVERY-001 | SEC-RM-WP-12 | P0_DEVELOPMENT_KEYS_TO_P1_BOARD_AND_P3_RELEASE |
| SCA-PROVISION-001 | SEC-RM-WP-13 | P1_CANDIDATE_BOARD_TO_P3_MANUFACTURING |
| SCA-PHYSICAL-001 | SEC-RM-WP-13 | P1_CANDIDATE_BOARD_TO_P3_MANUFACTURING |
| SCA-POWER-001 | SEC-RM-WP-14 | P1_CANDIDATE_BOARD_TO_P2_INTEGRATION |

Detailed requirement, threat, flow, surface and planned-test links remain in the [control allocation matrix](security-control-allocation-and-verification-matrix.md).

## 9. Progress and state semantics

- All packages: **PLANNED**, implementation **NOT STARTED**, verification **NOT RUN**.
- All 24 controls: **NOT_IMPLEMENTED** and **NOT_RUN** in the allocation source.
- All 41 linked verification scenarios: **PLANNED_NOT_EXECUTED**.
- G0: **BLOCKED**; ADR-0031: **PROPOSED**; P0: **NOT STARTED**.
- Individual work-package owner: **UNASSIGNED** until a named maintainer is recorded in GitHub.

Green documentation CI validates structure, dependencies and traceability only. It is not security-control execution or product evidence.

## 10. Change control

- Reuse canonical issue references; create new issues only after duplicate search.
- Assign one named accountable maintainer per canonical issue; otherwise record UNSTAFFED and escalation authority.
- Dependency/control-owner/evidence-level/gate changes update JSON and static tests together.
- Promotion to implemented/verified requires code/configuration, exact-image or hardware evidence and reviewer sign-off.
- Hardware, trust-anchor, signing, key hierarchy or service-boundary changes require ADR/change-control review.
- No numeric schedule, effort estimate or acceptance threshold is invented.

## 11. Normative sources

- [SPEC/34 — Prototype Readiness](34-prototype-readiness-and-architecture-baseline.md)
- [SPEC/07 — Security Architecture](07-security-architecture.md)
- [Security Control Allocation Matrix](security-control-allocation-and-verification-matrix.md)
- [System-wide Threat Model](system-security-threat-model.md)
- [System Data-Flow and Attack-Surface Map](system-data-flow-and-attack-surface-map.md)
- [#169 — roadmap tracker](https://github.com/medishen/Talken/issues/169)
