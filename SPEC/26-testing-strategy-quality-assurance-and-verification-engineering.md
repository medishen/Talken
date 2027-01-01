# 26 — Testing Strategy, Quality Assurance and Verification Engineering

> **Status:** Draft
> **Architecture decision:** ADR-0023 — PROPOSED
> **Scope:** Requirements verification, test architecture, quality gates, automation, emulation, hardware-in-the-loop, reliability, performance, security and release qualification
> **Implementation maturity:** Strategy and requirements documented. The repository does not yet contain a product build target, executable test suites, a test lab, candidate hardware or qualification evidence. No TALKEN test has been executed or passed by creating this specification.

## 1. Purpose

This document defines how TALKEN requirements and architecture claims become testable, repeatable and reviewable evidence.

The objective is not to maximize test count or achieve an arbitrary code-coverage percentage. It is to reduce product risk in a disciplined way: identify what must be true, choose the correct verification method, test at the cheapest valid level, validate cross-component behavior, exercise real hardware where necessary, and prevent a release from being declared qualified when evidence is missing or misleading.

TALKEN is a smartphone: software, hardware, radio, power, user interaction, safety, privacy and maintainability affect each other. A successful build, a passing unit-test suite, a QEMU boot, a datasheet claim or a screenshot is not enough to prove the finished product works.

## 2. Scope and inherited decisions

### 2.1 Inherited architecture

This stage composes the prior specifications and decisions:

- [05 — Software Architecture](05-software-architecture.md): Linux, Yocto/OpenEmbedded, systemd, Wayland, Qt 6 / Qt Quick, D-Bus, PipeWire/WirePlumber, NetworkManager, ModemManager, Flatpak and RAUC baseline.
- [06 — Power Architecture](06-power-architecture.md): hierarchical hardware/kernel/product power policy, suspend/resume, wakeup accounting and thermal safety.
- [07 — Security Architecture](07-security-architecture.md): verified boot, SELinux, data protection, app isolation, network security, privacy, supply-chain and lifecycle requirements.
- [10 — System Services Architecture](10-system-services-architecture.md): brokered services, authoritative data ownership, readiness, restart, failure and resynchronization semantics.
- Domain specifications 13–24: mechanical, battery, radio, audio, camera, sensors/location, trusted hardware, network, privacy, accessibility, localization and device lifecycle.
- [25 — Build System, CI/CD, Reproducible Builds and Release Engineering](25-build-system-ci-cd-reproducible-builds-and-release-engineering.md): build identity, immutable inputs, test outputs, provenance, SBOM, signing and release promotion.

### 2.2 Scope boundary

This document defines test strategy and evidence policy. It does not choose every test framework, testing service, test lab or hardware fixture. In particular, it does not select:
- A final test runner/orchestrator or reporting/traceability platform.
- A QEMU machine model before the target architecture and boot chain are known.
- LAVA, labgrid or another hardware automation framework.
- A code-coverage target before code, risk and baseline data exist.
- Numeric battery-life, boot-time, latency, thermal, reliability or acoustic targets before product requirements and representative measurements establish them.
- Production acceptance limits for radio, battery, charging, EMC, RF exposure or other regulated areas without applicable product classification, target-market and laboratory evidence.

A strategy, test plan or simulator result is not proof that the corresponding test has run.

## 3. Quality principles

1. **Requirements first:** every release-critical claim must map to a requirement, architecture decision or explicitly approved product policy.
2. **Risk-based depth:** test effort is proportional to impact, likelihood, exposure, uncertainty and detectability. Safety and security controls receive deeper negative/fault testing than low-risk presentation details.
3. **Test at the cheapest valid layer:** use unit or model-based tests for logic; integration tests for service boundaries; emulator tests for supported software behavior; hardware tests for physical behavior.
4. **No evidence laundering:** passing a lower-level test does not imply a higher-level claim. A QEMU test does not prove RF, battery safety or the final suspend state.
5. **Independent observation:** test results must be based on authoritative system state, not only the UI or the component under test reporting success.
6. **Repeatability:** a test must define inputs, setup, environment, procedure, expected result and evidence.
7. **Fail visibly:** skipped, blocked, inconclusive, flaky and not-applicable tests are not passes.
8. **No arbitrary thresholds:** establish performance and quality thresholds from requirements, user experience, safety margins, hardware measurements and workload evidence.
9. **Test the failure path:** startup, cancellation, timeout, malformed input, low battery, process crash, service restart, storage exhaustion and recovery are first-class test cases.
10. **Protect test environments:** test images, fixtures, logs and device credentials must not weaken production security or leak personal data.
11. **Preserve user experience:** tests must cover simplicity, usability, accessibility, localization, privacy and responsiveness, not just internal correctness.
12. **Keep the baseline honest:** open hardware, unsupported providers and unvalidated assumptions remain explicitly unverified.

## 4. Verification and validation terminology

TALKEN uses these verification methods:

| Method | Meaning | Example |
|---|---|---|
| Inspection | Review a defined artifact or physical property | Verify that a release manifest contains exact layer revisions |
| Analysis | Evaluate evidence, calculations or models | Analyze worst-case thermal margin or power budget |
| Demonstration | Show an operation under defined conditions | Demonstrate an owner setup flow in a prototype |
| Test | Execute a controlled procedure and compare observed results with expected results | Measure suspend current on the target board |

**Verification** asks whether the implementation meets its specified requirements. **Validation** asks whether the product fulfills the intended user and product needs in its actual use context. Both are required.

A test result MUST identify the exact requirement(s) it verifies. A product usability session can validate a workflow but does not replace a technical security test; a kernel unit test can verify a code path but does not validate the overall phone experience.

## 5. Requirements traceability

### 5.1 Traceability chain

Each requirement MUST be traceable through:

1. Product need or hazard/risk.
2. Requirement identifier and source specification.
3. Architecture decision and responsible subsystem, where applicable.
4. Verification method and acceptance criteria.
5. Test case or approved analysis/inspection record.
6. Test execution and exact environment.
7. Evidence artifact and result.
8. Defect, waiver or residual-risk record, if any.
9. Release(s) and hardware/software configurations to which the evidence applies.

Requirements may map to multiple test cases. One test case may verify multiple related requirements only when the expected results explicitly cover each requirement. Broad statements such as "system tested" are not sufficient traceability.

### 5.2 Requirement state

The project SHOULD distinguish at least these states:

- **Unplanned:** no verification method or evidence plan exists.
- **Planned:** verification method, test or analysis is defined.
- **Implemented:** the test exists and is runnable.
- **Executed:** the test ran against a recorded build/configuration.
- **Passed:** all acceptance criteria passed for that execution.
- **Failed:** one or more acceptance criteria failed.
- **Blocked:** execution was prevented by an identified dependency or missing capability.
- **Inconclusive:** the result cannot support a pass/fail conclusion.
- **Waived:** a specific release exception is approved with scope, rationale, mitigation, owner and expiry/review condition.
- **Not applicable:** the requirement does not apply to the specific configuration, with a documented justification.

"Implemented" and "Executed" MUST NOT be displayed as "Verified". A single passing run MUST NOT automatically establish a permanent pass across different hardware, firmware, configurations or release versions.

### 5.3 Applicability and variants

The traceability system must track applicability by:
- Product release and source/build identity.
- Target machine/board revision and relevant hardware BOM.
- Bootloader, firmware, kernel and device-tree revision.
- Enabled feature/profile/configuration.
- Provider/operator/region where the test depends on one.
- Test environment, fixture revision and measurement equipment.

An optional feature that is not selected for a product build may be marked not applicable for that build, but its architecture decision and exclusion must remain documented.

### 5.4 Unmapped requirement inventory and review workflow

The current canonical inventory contains 811 requirement definitions. The canonical `tests/traceability.csv` maps 17 unique requirement IDs; the remaining 794 are recorded in the [Requirement Traceability Gap Analysis](requirement-traceability-gap-analysis.md) and [machine-readable gap register](../tests/traceability-gap-register.csv).

The gap register preserves each unmapped requirement's exact source line, source section and candidate verification route. Its method, level, phase and owner-role fields are **heuristic review suggestions**, not approved test plans or actual assignments. The register intentionally contains no test-case IDs, execution states, pass results or evidence references. `tests/test_traceability_gap_register.py` checks that it remains exactly the canonical requirement set minus IDs in `tests/traceability.csv`.

For every row, the domain owner and Verification/QA must confirm applicability, testability, acceptance criteria, target level, dependencies and evidence requirements. A real test or approved analysis/inspection record is added to the canonical traceability CSV only after that record exists. Pre-G0 work is limited to document analysis, inspection and review; the register does not authorize product build, QEMU execution, P0 implementation or hardware testing.


## 6. Test case and execution record

### 6.1 Minimum test case definition

Every maintained automated or manual test MUST define:

- Unique stable test ID and title.
- Requirement IDs, risk/hazard links and subsystem owner.
- Test level and verification method.
- Preconditions, configuration and required fixture/equipment.
- Inputs, setup sequence and controlled variables.
- Reproducible execution steps or automation entry point.
- Expected results with observable acceptance criteria.
- Timeout, cleanup and safe-abort behavior.
- Required evidence and data-redaction rules.
- Applicability, known limitations and dependencies.
- Test owner, review status and version.

For non-functional tests, expected results must specify the measured metric, unit, sampling method, uncertainty or tolerance where relevant, and the requirement-derived threshold. Thresholds must not be invented by the test author.

### 6.2 Minimum execution metadata

Every execution MUST record:

- Test ID, test definition revision and test-run ID.
- Source commit, resolved build manifest and artifact digest(s).
- Product version, image profile, machine and feature configuration.
- Kernel, bootloader, firmware and relevant application/service versions.
- Test framework, runner, host OS and environment/tool versions.
- Hardware/board/BOM revision and serial identity only where necessary and access-controlled.
- Fixture, power supply, RF setup and measurement instrument identities/calibration status where relevant.
- Start/end time and test operator/automation identity.
- Controlled conditions: ambient temperature, battery state, network/operator/RF condition, workload and other relevant variables.
- PASS, FAIL, BLOCKED, SKIPPED, INCONCLUSIVE or NOT APPLICABLE status.
- Logs, traces, measurements, screenshots or video only where necessary.
- Known deviations, environmental faults, flaky classification and linked defects.

Sensitive content, credentials, device identity secrets, subscriber secrets, contact/message data, and user personal data MUST NOT be included in test evidence unless strictly required, authorized and protected by a documented procedure. Prefer synthetic test data.

## 7. Test levels and portfolio

TALKEN uses a layered portfolio. It is not a rigid testing pyramid: radio, safety and physical power behavior need hardware evidence even when lower-level tests pass.

| Level | Target | Main purpose | Typical execution |
|---|---|---|---|
| Static and policy checks | Source, metadata and configuration | Detect invalid inputs, unsafe patterns and policy drift | Local/CI |
| Unit | Pure functions and isolated logic | Validate algorithms, parsers and state transitions | Host/CI |
| Component | A library, daemon or provider in isolation | Validate internal behavior and resource/error handling | Host/container/target |
| Contract | D-Bus XML, portal APIs, package/API compatibility | Verify stable interface semantics and authorization | Host/CI/target |
| Integration | A small set of real interacting components | Verify IPC, services, kernel/userspace and data ownership | Container/VM/QEMU/target |
| Image and boot | Complete OS image | Verify packaging, boot, startup, update, recovery and system configuration | Yocto testimage/QEMU/board |
| End-to-end | User workflow across multiple services | Validate real product outcomes | QEMU where meaningful, then target hardware |
| Hardware-in-the-loop | Real board and connected equipment | Verify physical interactions, power, RF, thermal and timing | Controlled lab |
| Qualification/compliance | Product-equivalent configuration and approved lab procedure | Verify release and market obligations | Approved test lab/production-intent hardware |
| Field/operational monitoring | Released software and supported devices | Detect regressions, update failures and real operational issues | Privacy-preserving supported telemetry and service data |

A test should be placed at the level where the claim is observable and controllable. If hardware is necessary, do not move the test to a fake/mock layer simply to make CI pass.

## 8. Host-side and component testing

Portable logic SHOULD be testable on a development host without booting the complete phone image.

Examples include:
- State machines and transition guards.
- Data parsing, serialization, validation and migration logic.
- Locale, formatting, Unicode and directionality helpers.
- Permission and authorization decision logic using controlled identities.
- Power-policy calculation and policy arbitration.
- Update manifest parsing and compatibility logic.
- D-Bus client/service wrappers and generated binding correctness.
- Error mapping, cancellation, timeout and retry/backoff behavior.
- Resource accounting and bounds checking.

Mocks and fakes MUST be explicit and narrowly scoped. A mock may verify client behavior against a service contract, but it does not establish that the real D-Bus service, SELinux policy, Linux driver or hardware behaves correctly.

Tests SHOULD include boundary values, invalid inputs, integer/size limits, empty/null values, ordering, concurrency, repeated requests and cleanup.

## 9. Kernel and low-level software testing

### 9.1 KUnit

KUnit is the preferred kernel-native unit test framework to evaluate for isolated kernel logic. It is designed for white-box tests of internal kernel code, can report results using KTAP and has a test tool capable of running supported targets under QEMU/UML. It is not a substitute for kernel/userspace or hardware integration tests. See [Linux KUnit documentation](https://docs.kernel.org/dev-tools/kunit/).

KUnit test configurations SHOULD be separate from production kernel configurations. Test-only options, modules and debug instrumentation MUST NOT accidentally leak into production images.

### 9.2 kselftest

Linux kselftest SHOULD be evaluated for kernel behavior exposed through user-space interfaces, such as system calls, filesystems, device nodes and kernel features. It complements KUnit rather than replacing it: KUnit targets internal implementation; kselftest exercises user-visible kernel interfaces and broader feature behavior. See [Linux kernel testing overview](https://docs.kernel.org/next/dev-tools/testing-overview.html).

### 9.3 Kernel dynamic analysis and fault tools

As applicable to the selected architecture/configuration, evaluate:
- KASAN for memory errors.
- KCSAN for data races.
- UBSAN for undefined behavior.
- KFENCE and kmemleak for selected memory-error classes.
- KCOV for coverage-guided fuzzing support.
- Kernel fault-injection facilities for error-path testing.
- lockdep and relevant debug assertions for locking/locking-order errors.

These facilities carry configuration, memory, CPU and runtime overhead. Their test configurations must be clearly separated from performance measurements and production builds. They are detectors with specific coverage, not proof that a kernel is bug-free. See [Kernel Testing Guide](https://docs.kernel.org/next/dev-tools/testing-overview.html) and [KASAN documentation](https://docs.kernel.org/dev-tools/kasan.html).

### 9.4 Drivers and hardware interfaces

Driver validation must distinguish:
- Probe and initialization.
- Resource allocation and release.
- Normal operation and boundary conditions.
- Suspend/resume and runtime PM.
- Interrupt, DMA and concurrency behavior.
- Device removal, reset and hotplug where applicable.
- Error injection, timeout and partial failure.
- Recovery after kernel/userspace restart.

A successful driver probe does not establish that the full device function works. Sensor readings, RF performance, audio quality, camera output, battery safety and display behavior require subsystem-specific evidence.

## 10. Yocto/OpenEmbedded package and image testing

### 10.1 ptest

Yocto's ptest mechanism SHOULD be evaluated for packages that ship maintained runtime tests. A ptest package contains tests and a run-ptest entry point; results include PASS, FAIL and SKIP semantics. ptest support is enabled/configured through the relevant distribution/image features and only applies to recipes with suitable test support.

TALKEN must select which test packages are useful for development/test images. Shipping all test suites in a production image is not the default and requires an explicit footprint/security reason. See [Yocto ptest documentation](https://docs.yoctoproject.org/dev/test-manual/ptest.html).

### 10.2 testimage

Yocto's testimage class SHOULD be evaluated for automated runtime tests against built images. It can start images under QEMU or on actual hardware and execute tests over SSH, subject to the target setup and test environment. It is a useful integration point, not the complete TALKEN acceptance suite. See [Yocto testimage class](https://docs.yoctoproject.org/current/ref-manual/classes.html#testimage).

### 10.3 testsdk and package validation

The SDK/cross-toolchain should receive its own validation. Application runtime/package feeds and Flatpak runtime need separate compatibility and security tests. Package/image checks should include:
- Expected packages present and prohibited packages absent.
- Package/license metadata and runtime dependencies.
- Service users, groups, systemd unit hardening and SELinux labeling.
- File ownership, permissions and immutable/read-only paths.
- Startup targets and dependency ordering.
- Image size and partition fit.
- Debug/test interface exclusion from production profile.
- Recovery image and update metadata consistency.

The exact Yocto test features and enabled suites depend on the chosen release and machine configuration; their availability must be verified during implementation.

## 11. Emulator and virtual-platform testing

QEMU SHOULD be used for software behaviors supported by the selected machine model, including:
- Kernel and userspace boot smoke tests.
- Rootfs/package/service integration.
- Service restart and dependency failure.
- D-Bus/portal contract and authorization tests where equivalent credentials and policy can be exercised.
- Update/recovery state-machine logic and compatible virtual storage.
- Data migration/import validation.
- Locale/RTL/accessibility semantic checks that do not depend on physical display/touch quality.
- Fault injection, corrupted configuration, storage-full and process-crash scenarios.
- Basic performance trends only when the virtual environment is stable and the claim is limited to that environment.

Every emulator result MUST identify the machine model, virtual device configuration, QEMU version, firmware and limitations. Emulation MUST NOT be represented as proof of:
- RF transmit/receive, antenna tuning, SAR or operator acceptance.
- Cellular modem/baseband behavior or real SIM/eSIM activation.
- Physical battery, charger, fuel gauge or independent protection safety.
- Final display, touch, acoustic, camera or sensor quality.
- Real suspend-to-RAM, platform wake sources or physical deep-idle power.
- Thermal design, enclosure, manufacturing or repairability.
- Hardware-rooted key isolation or physical flash sanitization.

If a test depends on a device feature that the emulator does not model, it must be moved to a suitable test target or remain blocked.

## 12. Service, API and cross-component integration tests

### 12.1 Service contracts

Every versioned TALKEN D-Bus/portal API SHOULD have:
- XML/schema validation and generated-client consistency.
- Method, signal and property semantic tests.
- Authorization success and denial cases.
- Input validation and bounds tests.
- D-Bus error mapping and timeout/cancellation tests.
- Idempotency and duplicate-request tests.
- Restart, reconnection, state resynchronization and stale-cache tests.
- Compatibility tests for supported API versions.

### 12.2 Failure isolation

The service graph must be tested under:
- Dependency unavailable at startup.
- Provider absent, degraded or reporting malformed data.
- D-Bus disconnect and system/session bus restart where applicable.
- Process crash, forced termination and restart loops.
- Slow requests, timeout, cancellation and client disappearance.
- Storage failure or full filesystem.
- Permission/key provider unavailable.
- Concurrent clients and duplicate/contradictory requests.

A media, camera or optional sensor failure must not take down authentication, core telephony, recovery or unrelated critical services. Test the user-visible degraded mode and confirm that stale state is not shown as current.

### 12.3 Domain workflow examples

Integration suites SHOULD cover real cross-service scenarios:
- Incoming call from modem event to telephony, audio routing, notification, lock screen and wake policy.
- Owner requests a contact through a portal; service authorization and data ownership remain intact.
- Camera/microphone permission grant, active-use state, revocation and stream termination.
- Network change across Wi-Fi/cellular, firewall/VPN policy, DNS and power coordination.
- Owner setup, BFU/AFU, screen lock, reset and recovery.
- Update install, first boot, health confirmation and rollback after failure.
- Sensor/location request arbitration, permission revocation, provider loss and wakeup release.
- Application install/update, runtime compatibility, sandbox denial and uninstall cleanup.

## 13. End-to-end product workflows

Testing must include the complete user-visible product path, not only isolated functions.

Core workflow groups include:
- First boot, offline owner setup, authentication and recovery.
- Lock/unlock, BFU/AFU notification privacy and emergency access.
- Incoming/outgoing calls, active call controls, route changes and call recovery.
- Contacts, messaging, call history, import/export and storage exhaustion.
- Wi-Fi/cellular setup, roaming/handover, airplane mode, hotspot and network failure.
- Camera, audio, location and sensor use with permissions and privacy indicators where the capability is selected.
- App installation, permission management, update, crash, background lifecycle and removal.
- Update notification, download, install, reboot, health validation, rollback and recovery.
- Battery warning, charging, thermal limiting, suspend/resume and critical shutdown.
- Accessibility workflows using supported assistive input/output.
- Language/locale switch, RTL/LTR/mixed content and critical translated prompts.
- Factory reset, ownership transfer, repair/service and retirement.

For each workflow, test normal, boundary, denial, interruption, recovery and degraded-provider paths. Usability validation with representative users is required for claims about simplicity and ease of use; automated UI tests cannot prove that the design is understandable.

## 14. Hardware-in-the-loop (HIL) validation

### 14.1 Purpose

HIL tests exercise a real TALKEN board or subsystem together with controlled power, boot, serial, network, RF, audio, sensor, thermal or measurement equipment.

HIL is required for claims that depend on physical hardware, electrical timing, analog behavior, radios, real sensors, thermal design, battery safety or the actual boot/power platform.

### 14.2 Candidate lab capabilities

The future lab may require:
- Controlled power supply and safe power-cycle/disconnect control.
- Battery emulator or approved battery/charger test fixtures.
- Serial console, debug probe and controlled boot/recovery interface.
- Programmable reset and device-selection/power multiplexing.
- USB/network switching and controllable network services.
- RF shield box, conducted RF setup, attenuators and approved test infrastructure when radio tests are required.
- Audio measurement interface and acoustic test fixtures.
- Display/touch automation or optical measurement where useful.
- Camera/lighting/chart fixtures if camera is selected.
- Sensor stimulus/calibration equipment where the requirement calls for it.
- Temperature chamber or controlled thermal fixtures.
- Synchronized timestamps, power analyzers and external instrumentation.
- Device/board revision tracking, safe test interlocks and emergency stop.

This is a capability list, not a purchased equipment list. Exact fixtures depend on selected hardware, risks, regulatory requirements and the value of automation.

### 14.3 HIL safety and isolation

- Electrical, battery and thermal test procedures MUST be reviewed before automation.
- Destructive fault tests must use dedicated fixtures and approved samples, not ordinary owner devices.
- The lab must prevent uncontrolled battery short, overcharge, overheating, unexpected RF transmission and unsafe power cycling.
- RF transmission tests must use legally permitted conducted/shielded arrangements and approved lab procedures.
- A test fixture MUST default to a safe state after controller loss, network outage or script crash.
- Automated flashing/reset/power operations must verify target identity before execution.
- Device keys, owner data and subscriber credentials MUST NOT be exposed through test automation.
- Production signing and provisioning secrets MUST not be stored on general test controllers.
- Calibration status and uncertainty must be recorded for measurement instruments.

### 14.4 Labgrid and LAVA evaluation

Labgrid is a candidate for board-control automation. Its documentation describes it as a board-control/automation library integrated with pytest, not a test framework itself; supported capabilities include serial/SSH interaction and power/reset control via drivers. LAVA is a candidate validation orchestration system for deploying images to virtual or physical targets and running project-defined tests. LAVA is not itself the test suite, build farm or full test lab.

These tools address different parts of HIL automation and are not mutually exclusive by definition. TALKEN MUST compare operational complexity, security, device support, job/result interface, recoverability, maintenance, integration with Stage 25 CI and resource cost before selecting one. See [labgrid documentation](https://labgrid.readthedocs.io/en/latest/) and [LAVA concepts](https://lava.readthedocs.io/en/latest/introduction/concepts.html).

## 15. Subsystem-specific verification matrix

Every subsystem specification remains authoritative for its detailed engineering requirements. Stage 26 defines shared test-quality and evidence policy. The following minimum validation classes apply when the capability is selected:

| Domain | Required evidence classes |
|---|---|
| Boot, kernel and root filesystem | Boot chain, verified image, dm-verity, anti-rollback, startup, crash, memory, update and recovery |
| Power and battery | Idle/active/suspend/wakeup energy, brownout, charging, protection, thermal faults, gauge accuracy and aging |
| Display and input | Modes, brightness, touch accuracy/latency, orientation, suspend/resume, accessibility and power |
| Mechanical/thermal | Assembly and tolerance verification, drop/vibration/environmental tests where required, thermal paths, repairability |
| Cellular/radio | Registration, voice/SMS/data, operator profiles, roaming, emergency behavior, RF, antenna, SAR and coexistence as applicable |
| Audio | Capture/playback/call routes, acoustic quality, echo, latency, privacy, suspend and energy |
| Camera/imaging | Capture pipeline, controls, image/video quality, timestamps, thermal, power, privacy and recovery |
| Sensors/location | Calibration, units, accuracy/uncertainty, sampling, stale data, permissions, wakeups and power |
| Trusted hardware/keys | Boot trust, key isolation, rollback, provisioning uniqueness, authorization, reset, repair and key-provider failure |
| Network security | IPv4/IPv6 firewall, VPN/DNS behavior, credentials, hotspot isolation, transitions and leak testing |
| Privacy/permissions | Grant scope, indicators based on authoritative state, revocation, data minimization, BFU/AFU and diagnostics |
| Accessibility | Semantic tree, screen reader, speech, keyboard/switch paths, workflow usability, RTL and privacy |
| Localization | Locale fallback, Unicode, bidi spoofing, font/IME behavior, dates/numbers and critical prompt review |
| Setup/lifecycle | Offline first boot, atomic owner creation, migration, reset interruption, recovery, transfer, RMA and retirement |
| Build/release | Locked inputs, test integrity, reproducibility, SBOM, provenance, signing, immutability and recovery compatibility |

No capability is considered validated solely because a driver loads, daemon starts, package installs or UI control is visible.

## 16. Fault injection, negative testing and fuzzing

### 16.1 Fault injection

Tests SHOULD deliberately exercise failure conditions using controlled and reversible methods:
- Process kill, forced restart, dependency loss and D-Bus disconnection.
- Slow/hung provider, dropped event, duplicate event and stale cache.
- Storage full, read-only filesystem, I/O error and corrupted non-secret fixture.
- Network loss, DNS failure, captive portal, packet loss and interface flapping.
- Invalid, missing, delayed or contradictory hardware telemetry.
- Low battery, power interruption and thermal-limiting states.
- Invalid signatures, incompatible image, interrupted update and rollback attempt.
- Key provider unavailable, authorization denied or integrity error.
- Malformed application packages, file imports, protocol messages and service arguments.

The test must define the expected fail-safe state, recovery path and acceptable user-visible outcome. Do not inject a physical safety fault into live battery hardware without a qualified procedure and dedicated fixture.

### 16.2 Fuzzing and property-based tests

Parsers, archive/import handlers, binary protocols, D-Bus methods, network-facing interfaces, image metadata and privileged service boundaries SHOULD receive fuzzing or property-based tests proportionate to exposure and impact.

Fuzzing must run in disposable environments with bounded CPU, memory, storage, execution time and network access. Crashes, hangs, memory-safety violations and unexpected state transitions must produce reproducible test artifacts after minimization. A fuzzing campaign without documented inputs, coverage/limits and results is not evidence that an interface is robust.

### 16.3 Security-specific testing

Security tests include both positive and negative authorization cases:
- SELinux denials and domain separation.
- App sandbox and portal/broker escape attempts.
- D-Bus policy and caller identity spoofing.
- BFU/AFU data access and notification redaction.
- Secret handling in logs, crash dumps, temporary files and diagnostics.
- Signed update/recovery rejection and rollback protection.
- Network exposure and IPv4/IPv6 parity.
- Credential/key lifecycle, throttling and reset/transfer isolation.
- Privacy indicator correctness and revocation latency.
- Bidi/confusable spoofing in security-sensitive UI.
- Supply-chain workflow and signer isolation tests.

Security testing must respect the defined threat model. The same-account malicious-process limitation documented for local IPC must not be reinterpreted as a general platform security guarantee.

## 17. Performance, resource and responsiveness testing

Performance is a product requirement and must be measured under defined workloads.

### 17.1 Metrics

Where meaningful, measure:
- Boot milestones and time to usable state.
- Service readiness and restart/recovery latency.
- UI input-to-frame latency, frame pacing, dropped frames and jank.
- App launch, resume and lifecycle transition latency.
- Memory high-water marks, reclaim pressure, swap/zram activity and OOM behavior.
- CPU/GPU utilization, frequency residency and thermal throttling.
- Storage size, write amplification where measurable, I/O latency and update footprint.
- Network throughput, latency, handover interruption and background traffic.
- Audio/camera/location request startup and session latency.
- Suspend entry latency, residency, wake reason, false wakeups and resume time.
- Battery/system rail power, energy per workload, peak/transient current and thermal response.

### 17.2 Workload design

Each benchmark must define:
- Exact actions and duration.
- App/system state and background workload.
- Display brightness/refresh/touch conditions.
- Radio/network/operator/signal conditions.
- Battery state, temperature and charger condition.
- Hardware/software revision.
- Instrumentation, sampling frequency and uncertainty.
- Repetition count, statistical treatment and outlier policy.

Benchmarks SHOULD cover normal use, low-power, degraded network, high load and sustained/thermal equilibrium workloads where appropriate.

### 17.3 Threshold policy

No universal numeric target is invented by this document. Targets must come from product requirements, user experience studies, hardware capability, safety margins, regulatory obligations and measured baselines.

Once a threshold is accepted, the test must define tolerance and regression policy. A change that improves one metric while materially degrading another (for example, launch latency versus suspend residency) requires an explicit trade-off review.

## 18. Power and energy regression

Energy regression tests MUST use the workload and measurement policy in [06 — Power Architecture](06-power-architecture.md) and Issue #26.

- Measure input/battery and relevant subsystem rails where instrumentation allows.
- Correlate energy traces with system state, wake reason, CPU/device residency, radio activity and service workload.
- Separate active, connected-idle, screen-off, suspend, charging and thermal-limited cases.
- Capture both average energy and transient/peak current when relevant.
- Repeat on the same board revision and comparable battery, temperature, signal and ambient conditions.
- Record calibration and measurement uncertainty.
- Do not compare results from different instruments/conditions without normalization and a documented method.
- Treat power regressions as release-relevant even if functional tests pass.

A virtual-machine power result cannot establish physical phone power consumption.

## 19. Reliability, durability and soak testing

Long-running tests SHOULD exercise:
- Continuous and repeated service operation.
- Call/session cycles and radio reconnect/handover.
- Audio capture/playback and camera sessions where selected.
- Repeated suspend/resume and wake-source transitions.
- Repeated app install/update/remove and storage pressure.
- Large contact/message/media libraries using synthetic data.
- Update/recovery cycles and interrupted operations.
- Repeated charging/thermal state changes where safe and supported.
- Reboot, process restart, service restart and provider disappearance.
- Long idle and connected-standby intervals.

Track crash rates, hangs, restart loops, memory growth, file descriptor/resource leaks, battery drain, data integrity, recovery success and user-visible degradation. Soak duration and repetition counts must be selected by risk and use case, not copied blindly from generic test plans.

## 20. Usability, accessibility and localization validation

Automated tests are necessary but insufficient for human-facing claims.

- Core workflows must undergo usability review with task success, error recovery, discoverability, comprehension and user feedback recorded.
- Accessibility must be verified with automation and representative assistive-technology users for critical workflows.
- Screen reader, switch, keyboard, touch and speech paths must be tested where supported.
- BFU/AFU spoken-content and lock-screen redaction must be checked.
- RTL, LTR and mixed-direction text must be tested with realistic content and spoofing corpus.
- Critical security, emergency, reset and recovery strings require translation review.
- Localization testing must verify semantic data rather than only rendered screenshots.
- Tests must distinguish missing provider, unsupported feature and test-environment failure from product behavior.

See SPEC/22 and SPEC/23 and their linked issues for authoritative domain requirements.

## 21. Update, recovery and lifecycle qualification

Update and lifecycle tests are release-critical:
- Valid/invalid signature, missing key and expired/revoked trust.
- Incompatible device variant and minimum updater/bootloader checks.
- Interrupted download, write, slot switch, first boot and health check.
- Fallback to the previous slot and interaction with anti-rollback policy.
- User-data and application compatibility after update.
- Recovery of failed image and offline recovery where supported.
- Reset/update concurrency and storage integrity.
- BFU/AFU and owner-data key state after update, recovery, reset and service.
- First boot and owner enrollment interruption.
- Migration/import malformed data and duplicate retry.
- Ownership transfer, service mode and debug lockdown.

A test must record the exact artifact digest, RAUC manifest, boot metadata and hardware version. A simulated A/B slot test does not prove a candidate bootloader's real fallback and anti-rollback behavior.

## 22. Test environments and data management

### 22.1 Environment tiers

TALKEN SHOULD maintain separate environments for:
- Developer local execution.
- Disposable CI/unit test execution.
- Yocto build and image test environments.
- Emulator/virtual-platform execution.
- Shared HIL and engineering prototype hardware.
- Production-equivalent qualification hardware.
- Approved external compliance/operator laboratories.

Environment separation protects test reliability and prevents test credentials or permissive configurations from leaking into production.

### 22.2 Synthetic and controlled test data

- Use synthetic owner profiles, contacts, messages, credentials and app data by default.
- Any real user data must require explicit authorization, minimization, access control, retention limit and secure deletion.
- Test subscriber identities and SIM/eSIM profiles must be controlled and never copied into public logs.
- Test signing keys/certificates must be distinct from production trust anchors.
- Test image debug interfaces and instrumentation must be clearly marked and must not be treated as production behavior.

### 22.3 Evidence retention

Retain test definitions, environment identity, results, logs, measurements, artifacts and traceability references for the supported maintenance period and any longer applicable compliance requirement. The duration, storage service and privacy/access policy remain OPEN and must align with Stage 25 artifact retention.

## 23. CI and test execution tiers

The test execution schedule SHOULD be risk- and cost-aware:

| Tier | Trigger | Typical content | Release effect |
|---|---|---|---|
| T0 — Local/fast | Developer change | Format, lint, unit, static policy, quick contract checks | Developer feedback |
| T1 — Pull request | Proposed change | Unit/component, API contract, metadata/recipe QA, relevant security checks | Merge gate |
| T2 — Trusted merge | Main branch | Broader integration, image tests, ptest/testimage, emulator boot, regression suite | Main-branch health |
| T3 — Scheduled/nightly | Time-based | Long tests, fuzzing, soak, full matrix, vulnerability refresh, nondeterminism/performance trend | Regression detection |
| T4 — HIL | Hardware available/change or schedule | Board boot, power, reset, radio, audio, sensors, display, thermal and suspend | Hardware qualification gate |
| T5 — Release candidate | Immutable candidate | Full required test matrix, security/recovery, SBOM, provenance, reproducibility and approval | Release authorization |
| T6 — External qualification | Product/market milestone | Compliance, operator, RF, battery transport/safety and other approved lab tests | Market/release gate |

Not every test runs on every pull request. The test selection must be linked to changed components and dependencies, while scheduled/full regression and release qualification cover the complete critical matrix.

## 24. Failure handling, flakiness and quarantine

- A failed test MUST create or link to a defect with reproducible context and impact.
- Retries may diagnose intermittent infrastructure issues but MUST NOT convert an unexplained failure into a pass.
- A flaky test remains failed/inconclusive until the cause is understood or the test is explicitly quarantined.
- Quarantine requires a named owner, linked issue, scope, risk classification, expiry/review date and temporary mitigation.
- Release-critical tests MUST NOT be quarantined without explicit release authority and an exception record.
- Infrastructure failure must be distinguished from product failure; both remain visible.
- Tests that produce inconsistent results under controlled conditions must be investigated for race conditions, environment drift, measurement instability or test defects.
- Skipped/blocked tests must state the dependency and expected resolution milestone.

## 25. Defect severity and release gates

The project SHOULD classify defects by user/product impact, security/safety exposure, data integrity and recovery possibility. Severity names and response times remain to be formalized, but these release rules apply:

### Release-blocking by default

- Safety-critical battery, charging, thermal, mechanical or electrical hazard.
- Unauthorized boot, update, key release, privilege escalation or data disclosure.
- Loss/corruption of owner data or failure of required recovery/update fallback.
- Broken emergency/critical communication capability required by the intended release.
- A critical system crash/restart loop or inability to complete first boot.
- False privacy/security indicator that materially misleads the owner about sensitive resource use.
- Release artifact signature/provenance/compatibility verification failure.
- Missing evidence for a mandatory regulatory, operator or production qualification gate.
- An unexplained failure in a test classified as release-critical.

### Potentially waivable

A noncritical defect may be waived only when:
- Its scope and affected configuration are known.
- Impact and exploitability/harm are assessed.
- A mitigation or workaround is documented.
- A named authority accepts the risk for a bounded release/time period.
- The exception has an owner and expiry/review condition.
- The public/internal release notes accurately disclose the limitation where relevant.

Safety-critical, unlawful or critical security defects MUST NOT be waived merely to meet a release date.

## 26. Coverage and quality metrics

TALKEN SHOULD monitor:
- Requirements with planned verification / total applicable requirements.
- Requirements with executed evidence / total applicable requirements.
- Requirements verified on emulator versus actual hardware.
- Critical requirements blocked, failed, waived or missing evidence.
- Test cases mapped to requirements and risks.
- Defect discovery and escape trends by subsystem and release.
- Test flakiness, runtime, infrastructure failure and quarantine age.
- Unit/component coverage for code where the metric is meaningful.
- Fuzzing duration, corpus/version, discovered defects and coverage limitations.
- Performance and power regression trends.
- Update/recovery/boot failure rate in controlled validation.
- Open high-risk defect count and age.

Code coverage is a diagnostic metric, not proof of correctness, test quality or safety. A 100% line/branch coverage result can still omit invalid requirements, wrong expected behavior, hardware faults or dangerous interactions. Numeric targets remain OPEN until representative code and risk data exist.

## 27. Security and integrity of the test system

The test infrastructure is itself part of the software supply chain.

- Test runner code and device-control infrastructure must be versioned and reviewed.
- Untrusted contributions must not control privileged lab devices, production-like credentials or release signing.
- Test workers and device networks must be segmented; devices must be uniquely identified before flash/reset/power commands.
- Lab access must be authenticated and auditable.
- Results must be protected against accidental/tampered association with the wrong source commit or device.
- The test system must not silently lower security policy to make a test pass.
- Production signing, device provisioning secrets and owner data keys must not be stored in normal test infrastructure.
- Debug/instrumented test kernels and images must be identifiable and excluded from production release.
- Security findings must be handled under the policy in SPEC/07 and Stage 25.

## 28. Operational ownership

Each test suite, fixture, lab resource and release gate must have an accountable owner. Ownership includes:
- Requirement/test mapping.
- Test review and maintenance.
- Supported environment and fixture versions.
- Failure triage and flaky-test cleanup.
- Hardware reservation and safe operation.
- Evidence storage and access control.
- Release gate classification and exception policy.
- Periodic review when architecture, toolchain, hardware, provider or market changes.

A test without a maintained owner or reproducible procedure should not be a silent release gate.

## 29. Requirements

### Strategy and traceability
- **TST-001:** Every applicable requirement MUST have a defined verification method or a documented reason why verification is deferred.
- **TST-002:** Release-critical requirements MUST map to one or more test cases or approved inspection/analysis records with explicit acceptance criteria.
- **TST-003:** Requirement state MUST distinguish planned, implemented, executed, passed, failed, blocked, inconclusive, waived and not-applicable.
- **TST-004:** Test evidence MUST identify source/build, artifact, hardware/configuration and environment identity.
- **TST-005:** Test definitions MUST include preconditions, procedure, expected result, cleanup, owner and evidence requirements.
- **TST-006:** Verification claims MUST be scoped to the tested hardware/software configuration and MUST NOT be generalized beyond the evidence.

### Test levels and kernel/image
- **TST-007:** TALKEN MUST maintain distinct unit, component, contract, integration, image, end-to-end, HIL and qualification test classes.
- **TST-008:** Host-side unit tests SHOULD cover portable logic and state machines without requiring a full device image.
- **TST-009:** KUnit and kselftest SHOULD be evaluated for their appropriate kernel test scopes.
- **TST-010:** Applicable kernel dynamic-analysis and fault-injection facilities SHOULD be evaluated in dedicated test configurations.
- **TST-011:** Yocto ptest, testimage and SDK test capabilities SHOULD be evaluated and used where their scope matches the requirement.
- **TST-012:** Emulator tests MUST identify the virtual hardware model and MUST NOT claim physical hardware validation.
- **TST-013:** Service and D-Bus contracts MUST test authorization, errors, idempotency, cancellation, restart and resynchronization.

### HIL and physical validation
- **TST-014:** Hardware-dependent requirements MUST identify required board, fixture, instrument and external-lab evidence.
- **TST-015:** HIL procedures MUST record hardware revision, fixture identity, instrument calibration and relevant environmental conditions.
- **TST-016:** Automated power/reset/flash operations MUST verify target identity and fail to a safe state on controller loss.
- **TST-017:** RF, battery, charging and thermal fault tests MUST use approved safe procedures and suitable dedicated equipment.
- **TST-018:** Lab automation and test orchestration tools MUST be evaluated against TALKEN's workflow, security and maintenance needs before selection.

### Failure, security and resilience
- **TST-019:** Critical service tests MUST exercise dependency loss, timeout, crash, restart, stale state and resynchronization.
- **TST-020:** Security-sensitive boundaries MUST include positive and negative authorization tests.
- **TST-021:** Parsers and exposed protocol boundaries SHOULD receive bounded fuzzing/property-based testing proportionate to risk.
- **TST-022:** Fault-injection tests MUST define expected safe state, cleanup and recovery behavior.
- **TST-023:** Privacy and resource indicators MUST be tested against authoritative subsystem state, not UI appearance alone.
- **TST-024:** BFU/AFU, reset, recovery, update and owner-data isolation MUST be tested across reboot/interruption paths.

### Performance, power and usability
- **TST-025:** Performance benchmarks MUST define workload, environment, measurement method, uncertainty and requirement-derived threshold.
- **TST-026:** Power/energy tests MUST correlate electrical measurements with system state, workload and hardware/software identity.
- **TST-027:** No numeric performance, battery or thermal target may be invented without product/hardware evidence and documented approval.
- **TST-028:** Critical user workflows MUST receive end-to-end and usability validation.
- **TST-029:** Accessibility and localization workflows MUST include relevant human, RTL/LTR and privacy checks where applicable.
- **TST-030:** Reliability/soak tests MUST monitor resource leaks, crashes, recovery and data integrity for representative workloads.

### Evidence and release quality
- **TST-031:** Every test execution MUST emit a structured result and retain required logs/measurements with sensitive data minimized.
- **TST-032:** Skipped, blocked, inconclusive or flaky results MUST NOT be reported as passed.
- **TST-033:** Test quarantine MUST have an owner, issue, risk, mitigation and expiry/review condition.
- **TST-034:** Release-blocking failures MUST block promotion unless a permitted, documented exception is authorized.
- **TST-035:** Test reports MUST preserve traceability to exact release candidate and artifact digest.
- **TST-036:** Test infrastructure and device-control access MUST use least privilege and segmented trust domains.
- **TST-037:** Test-only instrumentation/configuration MUST NOT silently enter production artifacts.
- **TST-038:** Code coverage MUST be treated as a diagnostic metric, not proof of requirement correctness or product quality.
- **TST-039:** HIL/emulator/host/qualification evidence MUST be clearly distinguished in release reports.
- **TST-040:** TALKEN MUST NOT claim a test, requirement or product capability is verified without retained supporting evidence.

## 30. Implementation and adoption plan

Adopt the strategy incrementally in this order:

1. **Traceability foundation:** define test ID format, requirement-to-test mapping, test case template, result schema and evidence location.
2. **Host baseline:** create a minimal test harness for portable code, service contracts and static/policy checks.
3. **Yocto integration:** when the first build target exists, evaluate ptest, testimage, testsdk and image/package checks.
4. **Kernel validation:** select applicable KUnit, kselftest and diagnostic configurations for the chosen kernel and machine.
5. **Virtual platform:** create a supported QEMU boot and system integration suite with a known testable machine configuration.
6. **HIL prototype:** evaluate labgrid/LAVA and build a safe first fixture for flashing, boot, serial and controlled power/reset.
7. **Subsystem expansion:** add radio, power, audio, display, camera, sensor, security and lifecycle qualification as the corresponding hardware/providers exist.
8. **Release gates:** map critical requirements and tests into Stage 25 CI/CD and define explicit candidate promotion criteria.
9. **Operational maintenance:** track flakes, escaped defects, coverage gaps, evidence retention and historical regression trends.

The first useful implementation milestone is not a vast device farm. It is a small, reliable pipeline that can build a known image, boot it in a supported environment, execute a traceable test, preserve evidence and clearly report limitations.

## 31. Open decisions

- Test management/traceability and structured result storage.
- Stable test ID naming and test-result interchange format.
- Host-side unit/component test frameworks by implementation language.
- Initial Yocto test configuration and ptest/testimage/testsdk scope.
- QEMU machine model and supported peripheral set.
- Kernel KUnit/kselftest and sanitizer configuration.
- Coverage tooling and meaningful coverage targets.
- HIL orchestration: labgrid, LAVA, custom scripts or combination.
- Device-lab network, access, reservation, isolation and data-retention model.
- Test fixture design, instrumentation, calibration and safety procedures.
- Hardware matrix, prototype board revisions and production-equivalent samples.
- Performance/power/thermal targets and statistical regression tolerances.
- Defect severity taxonomy, release-blocking classifications and exception authority.
- External compliance/operator test labs and required qualification evidence.
- Evidence retention, dashboard and reporting services.

## 32. Related specifications and decisions

- [05 — Software Architecture](05-software-architecture.md)
- [06 — Power Architecture](06-power-architecture.md)
- [07 — Security Architecture](07-security-architecture.md)
- [10 — System Services Architecture](10-system-services-architecture.md)
- [13 — Mechanical and Industrial Design Architecture](13-mechanical-and-industrial-design-architecture.md)
- [14 — Battery, Charging and Energy Storage Architecture](14-battery-charging-and-energy-storage-architecture.md)
- [15 — Connectivity, Radio and RF Architecture](15-connectivity-radio-and-rf-architecture.md)
- [16 — Audio and Acoustic Architecture](16-audio-and-acoustic-architecture.md)
- [17 — Camera and Imaging Architecture](17-camera-and-imaging-architecture.md)
- [18 — Location and Sensor Architecture](18-location-and-sensor-architecture.md)
- [19 — Trusted Hardware and Key Management Architecture](19-trusted-hardware-and-key-management-architecture.md)
- [20 — Connectivity and Network Security Architecture](20-connectivity-and-network-security-architecture.md)
- [21 — Privacy Controls, Permissions and Security Transparency](21-privacy-controls-permissions-and-security-transparency.md)
- [22 — Accessibility, Assistive Technology and Inclusive Interaction](22-accessibility-assistive-technology-and-inclusive-interaction.md)
- [23 — Internationalization, Localization and Regional Adaptation](23-internationalization-localization-and-regional-adaptation.md)
- [24 — Device Setup, Provisioning and Lifecycle](24-device-setup-provisioning-and-lifecycle.md)
- [25 — Build System, CI/CD, Reproducible Builds and Release Engineering](25-build-system-ci-cd-reproducible-builds-and-release-engineering.md)
- [ADR-0023 — Testing Strategy, QA and Verification Engineering](decisions/ADR-0023-testing-qa-and-verification-engineering.md)
- [Issue #26 — Power measurement and energy regression](https://github.com/medishen/Talken/issues/26)
- [Issue #34 — Security verification and release gates](https://github.com/medishen/Talken/issues/34)
- [Issue #54 — Service health, readiness and fault recovery](https://github.com/medishen/Talken/issues/54)
- [Issue #63 — UX and hardware validation matrix](https://github.com/medishen/Talken/issues/63)
- [Issue #143 — Test traceability and quality gates](https://github.com/medishen/Talken/issues/143)
- [Issue #144 — Host, Yocto and QEMU automated test harness](https://github.com/medishen/Talken/issues/144)
- [Issue #145 — HIL lab automation and safe test fixtures](https://github.com/medishen/Talken/issues/145)
- [Issue #146 — End-to-end reliability and regression suite](https://github.com/medishen/Talken/issues/146)


## 35. Machine-readable requirement-to-test registry

The machine-readable registry is maintained at [tests/traceability.csv](../tests/traceability.csv), with its row contract documented in [tests/README.md](../tests/README.md). Each row links a real, stable test case to a canonical requirement, verification method/level, status, accountable owner and (when executed) retained evidence.

The validator checks row structure, canonical requirement IDs, test-case ID format, verification method/level, status, duplicate mappings and evidence requirements. It also reports how many canonical requirements still have no test-case mapping.

The initial registry intentionally contains only its header. No product test cases are fabricated before runnable P0 test assets exist. Current test-case mapping coverage is therefore 0%; this is an explicit open gap, not a passing verification claim. Populate the registry as real test cases are implemented and executed. See Issue #163.

## 33. External technical references

- [Linux Kernel Testing Guide](https://docs.kernel.org/dev-tools/testing-overview.html)
- [KUnit — Linux Kernel Unit Testing](https://docs.kernel.org/dev-tools/kunit/)
- [KUnit FAQ: distinction between unit, integration and end-to-end tests](https://docs.kernel.org/dev-tools/kunit/faq.html)
- [Yocto Project — ptest](https://docs.yoctoproject.org/dev/test-manual/ptest.html)
- [Yocto Project — testimage class](https://docs.yoctoproject.org/current/ref-manual/classes.html#testimage)
- [Yocto Project — testsdk class](https://docs.yoctoproject.org/current/ref-manual/classes.html#testsdk)
- [LAVA — Concepts and CI integration](https://lava.readthedocs.io/en/latest/introduction/concepts.html)
- [labgrid — Documentation](https://labgrid.readthedocs.io/en/latest/)
- [labgrid — pytest plugin usage](https://labgrid.readthedocs.io/en/latest/usage.html)


## 34. Observability and diagnostic verification (Stage 27)

Testing must verify that observability itself is private, bounded, reliable and useful.

Required test classes include source-side secret/personal-data redaction; journal rate limits and storage exhaustion; app/system access separation; BFU/AFU behavior; service readiness and dependency health; low-cardinality metrics; trace context propagation and drop behavior; crash-storm handling; production raw-coredump suppression; exact-build symbolication; offline diagnostic collection; owner preview/consent/encryption; cancellation and expiry; service/RMA authorization; and CPU/RAM/storage/wakeup/power overhead.

Diagnostic failures must not break emergency calling, authentication, safety controls, update/recovery or unrelated system services. Results map to OBS-001..OBS-040 and retain exact artifact/hardware/environment identity.

Normative source: [27 — Observability, Diagnostics, Logging and Crash Reporting](27-observability-diagnostics-logging-and-crash-reporting.md), ADR-0024 (PROPOSED), Issues #148..#150.


## Stage 28–34 verification integration

The test schema and traceability matrix shall register the additional requirement namespaces:
- REL-001..REL-035 — reliability, fault containment and recovery;
- PERF-001..PERF-035 — workload performance, responsiveness and resource budgets;
- DUR-001..DUR-035 — persistence, transaction durability and data integrity;
- INTG-001..INTG-035 — platform and hardware/software integration readiness;
- SAFE-001..SAFE-035 — hazard, safety, regulatory and conformity readiness;
- ARCH-001..ARCH-035 — architecture ownership, invariants and traceability review;
- PROT-001..PROT-035 — prototype levels and gate evidence.

Map each requirement to an analysis, inspection, host/QEMU, development-board, integrated-handset, HIL or external qualification method. Evidence categories must remain distinct. Prototype gates G0–G5 and levels P0–P3 are defined in [34 — Prototype Readiness](34-prototype-readiness-and-architecture-baseline.md).


## Security control allocation (Stage 35)

The [Security Control Allocation and Verification Matrix](security-control-allocation-and-verification-matrix.md) links each threat, data flow and attack surface to its logical enforcing owner, receiver-side enforcement point, normative requirements, planned tests and evidence package. `tests/test_security_control_allocation.py` checks that the matrix covers all source threat/flow/surface IDs and that test references and evidence boundaries are consistent. It is static repository validation only; it does not execute security controls or mark any planned runtime case passed.
