# ADR-0023 — Testing Strategy, Quality Assurance and Verification Engineering

- Status: PROPOSED
- Date: 2026-12-30
- Decision owners: TALKEN maintainers

## Context

TALKEN's requirements span Linux software, hardware, security, privacy, power, radios, acoustics, user workflows and regulatory/market obligations. A build passing CI cannot establish that the phone works. The project needs a consistent method to map requirements to verification procedures, execute tests at suitable levels, retain evidence and gate releases without confusing simulation, host tests and hardware qualification.

Stage 25 establishes the build/release pipeline but deliberately does not define the complete test methodology. Existing issues already cover subsystem validation and security release gates; they need a common verification model.

## Constraints

- Preserve the existing architecture and requirement namespaces.
- Keep host/unit, integration, QEMU, HIL and external qualification evidence distinct.
- Use maintained kernel and Yocto test mechanisms where appropriate.
- Avoid arbitrary performance/coverage/quality thresholds without product and hardware evidence.
- Hardware-dependent claims require the relevant board, fixtures, measurement method and recorded conditions.
- Test-only instrumentation and permissive configurations must not leak into production.
- Untrusted test code must not access production signing or provisioning secrets.
- Release evidence must be tied to exact source, build, artifact, board and environment identities.

## Options considered

### Option A — Ad hoc subsystem-specific testing

Let each issue and subsystem team define its own test method, result format and evidence.

Advantages: low coordination cost, fast local experimentation.

Disadvantages: inconsistent results, missing cross-service coverage, duplicated tooling, poor requirement traceability and ambiguous release readiness.

### Option B — Shared verification architecture with domain-owned test suites

Define common requirement traceability, test case/result metadata, test levels, evidence classes, release gates, HIL safety and defect handling. Let each subsystem own its test procedures while reusing the shared policy and infrastructure.

Advantages: consistent evidence, clear ownership, reuse without centralizing all tests, and an honest distinction between emulator and physical validation.

Disadvantages: requires initial process and schema work; subsystem teams must maintain traceability and metadata.

### Option C — One centralized test framework and mandatory device lab from day one

Select a single runner/orchestrator, test language, result store and hardware lab for all tests before prototypes exist.

Advantages: apparent uniformity and one control plane.

Disadvantages: premature tool lock-in, high operational cost, poor fit for different test domains, and risk of building infrastructure before hardware and test requirements are understood.

## Decision

**Proposed: Option B.**

TALKEN SHOULD adopt a shared, risk-based verification architecture with domain-owned suites.

The common model MUST define:
- stable requirement-to-test traceability;
- test IDs, acceptance criteria, execution metadata and evidence records;
- distinct verification states and test levels;
- host, component, kernel, Yocto package/image, QEMU, end-to-end, HIL and qualification classes;
- repeatability, test failure/flakiness, defect severity and release-gate policy;
- privacy/security controls for test data, workers, fixtures and device access.

The project SHOULD use the maintained test capabilities closest to each layer: host tests for portable logic; KUnit for isolated kernel internals; kselftest for kernel userspace-facing behavior; Yocto ptest/testimage/testsdk where appropriate; QEMU for supported system workflows; and controlled HIL/external laboratory tests for physical behavior.

The HIL automation provider is deliberately OPEN. Labgrid and LAVA are candidates to evaluate, not selected dependencies. The final choice must be based on supported hardware, recovery behavior, access isolation, CI integration, maintenance and operational cost.

No one test framework is declared sufficient for all TALKEN testing. No code coverage percentage, timing, power, thermal or reliability target is chosen by this ADR without product/hardware evidence.

A passing result applies only to the tested software/hardware configuration. Missing, skipped, blocked, flaky or inconclusive evidence is not a pass. Critical safety, security, data-integrity and recovery failures block release by default.

## Consequences

### Positive

- Every release claim can be tied to exact requirements and evidence.
- Host, emulation, HIL and external qualification results are not conflated.
- Subsystem owners retain domain-specific test expertise while sharing common metadata and gates.
- Test investment can grow incrementally with the actual product and hardware.
- Quality gates include privacy, accessibility, localization, power and lifecycle, not only compilation and unit tests.

### Negative and risks

- A traceability/result model and evidence maintenance require sustained discipline.
- HIL fixtures and safe lab operation require real hardware, instrumentation and operational support.
- Tests can become slow/flaky; tiering, quarantine and ownership are necessary.
- Full coverage across multiple board, firmware, operator and regional variants may be expensive.

### Deferred

- Test runner, result storage, test-management platform and reporting/dashboard provider.
- Initial host language frameworks and test ID/result interchange schema.
- QEMU machine model, kernel test configs and exact Yocto test features.
- Labgrid/LAVA choice and lab topology.
- HIL instrumentation, fixtures, external test lab selection and safety process details.
- Numeric performance, energy, thermal, usability and coverage thresholds.
- Formal defect severity taxonomy and release exception authority.

## Validation

1. Demonstrate a requirement-to-test mapping from specification through execution and release evidence.
2. Run representative host tests and contract tests with structured results.
3. Build a minimal Yocto image and run ptest/testimage/SDK tests where supported.
4. Execute kernel KUnit and kselftest on appropriate virtual/physical targets.
5. Demonstrate QEMU tests with explicit virtual hardware identity and documented limitations.
6. Evaluate labgrid and LAVA using the same representative HIL workflow and compare device control, recovery, result capture, access isolation and maintenance.
7. Run service failure/fault-injection tests and verify independent recovery.
8. Demonstrate that blocked/skipped/flaky tests cannot be reported as passed.
9. Generate a release evidence report tied to source commit, build manifest, artifact digest and hardware identity.
10. Verify the HIL safety and production-credential isolation controls before real device operations.

No validation result is implied by approving this ADR or creating the architecture document.

## References

- [26 — Testing Strategy, Quality Assurance and Verification Engineering](../26-testing-strategy-quality-assurance-and-verification-engineering.md)
- [ADR-0002 — Linux-Based Embedded Software Platform](ADR-0002-linux-platform.md)
- [ADR-0003 — Hierarchical Power Management Architecture](ADR-0003-power-architecture.md)
- [ADR-0004 — Defense-in-Depth Security Baseline](ADR-0004-security-baseline.md)
- [ADR-0022 — Build System, CI/CD and Release Engineering](ADR-0022-build-and-release-engineering.md)
- [05 — Software Architecture](../05-software-architecture.md)
- [06 — Power Architecture](../06-power-architecture.md)
- [07 — Security Architecture](../07-security-architecture.md)
- [25 — Build System, CI/CD, Reproducible Builds and Release Engineering](../25-build-system-ci-cd-reproducible-builds-and-release-engineering.md)
- [Linux Kernel Testing Guide](https://docs.kernel.org/dev-tools/testing-overview.html)
- [Yocto Project Test Manual](https://docs.yoctoproject.org/dev/test-manual/)
- [LAVA](https://lava.readthedocs.io/en/latest/)
- [labgrid](https://labgrid.readthedocs.io/en/latest/)
