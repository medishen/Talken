# ADR-0019 — Accessibility and Inclusive Interaction

- Status: PROPOSED
- Date: 2026-12-30
- Decision owners: TALKEN maintainers

## Context

TALKEN's UX, display/input, audio, application and service specifications already identify accessibility as a product requirement, but do not yet define a coherent cross-platform architecture. Without explicit contracts, accessibility can become a collection of visual settings with inconsistent semantics, incomplete phone workflows and unclear security boundaries.

## Constraints

- Linux, Wayland and Qt 6 / Qt Quick remain the selected software baseline.
- The system shell owns global accessibility presentation and policy.
- Applications use the existing sandbox and brokered capability model.
- Audio Policy Service owns audio routing and priority.
- Power Manager owns product-level power policy.
- BFU/AFU and lock-screen privacy restrictions remain unchanged.
- No hardware, screen-reader engine, speech provider, Braille device or physical control is selected by this ADR.

## Options considered

### Option A — Treat accessibility as application-specific behavior

Advantages: minimal platform work and freedom for each application.
Disadvantages: inconsistent behavior, inaccessible system surfaces and duplicated implementations.

### Option B — Platform accessibility contracts with replaceable assistive providers

Advantages: consistent system semantics, shared global settings, replaceable speech/device providers and explicit security boundaries.
Disadvantages: integration effort across Qt, Wayland, Linux accessibility interfaces and target Yocto image; provider compatibility must be validated.

### Option C — Build a proprietary accessibility stack

Advantages: full control over implementation.
Disadvantages: duplicates established interfaces, creates ecosystem lock-in and increases maintenance burden.

## Decision

**PROPOSED:** Adopt Option B.

TALKEN should provide a platform-level accessibility architecture built on standard toolkit and Linux accessibility interfaces where supported, with replaceable assistive providers and TALKEN-owned global settings/policy. Qt Quick accessibility semantics are the initial integration path to evaluate, not a claim that the full stack is already selected or validated.

System UI and first-party applications must expose semantic controls. The platform should support screen reading, configurable speech, visual adaptation, alternative input, multimodal feedback and accessible phone workflows. Ordinary applications must not gain unrestricted cross-application observation or input injection through accessibility interfaces.

Accessibility is a first-class product workload. Power policy may coordinate its resource use but must not silently disable an explicitly enabled critical assistive function. BFU/AFU, lock-screen redaction and existing permission boundaries remain authoritative.

## Consequences

- Accessibility becomes a cross-cutting requirement rather than a late UI feature.
- Custom controls and system surfaces need semantic implementation and tests.
- Qt/Linux accessibility bridge and provider compatibility must be prototyped.
- Speech, Braille, switch devices and voice control remain conditional on maintained provider and hardware support.
- Accessibility preferences require persistence, safe recovery and privacy protection.
- Power, thermal and responsiveness tests must include assistive workloads.

## Validation

- Prototype Qt Quick accessibility integration on the Yocto target.
- Validate screen reader and speech workflows across setup, lock, calls, notifications and settings.
- Test keyboard/switch navigation, scaling, contrast, reduced motion and focus behavior.
- Verify BFU/AFU speech redaction and privileged-provider authorization.
- Measure power and latency with representative assistive workloads.
- Conduct usability testing with people who use assistive technologies.

## References

- SPEC/22-accessibility-assistive-technology-and-inclusive-interaction.md
- SPEC/11-user-experience-architecture.md
- SPEC/12-display-and-input-architecture.md
- SPEC/09-application-architecture.md
- SPEC/10-system-services-architecture.md
- SPEC/16-audio-and-acoustic-architecture.md
- SPEC/06-power-architecture.md
- SPEC/07-security-architecture.md
