# ADR-0020 — Internationalization and Localization Baseline

- Status: PROPOSED
- Date: 2026-12-30
- Decision owners: TALKEN maintainers

## Context

TALKEN already requires RTL/LTR support, mixed-direction rendering, localization-ready strings and locale-aware formatting. These requirements need a shared data model and explicit boundaries so that language, region, time zone, calendar, measurement preferences and input methods are not conflated.

## Constraints

- Linux, Qt 6 / Qt Quick and the existing application/runtime baseline remain in force.
- System services own canonical data and domain semantics.
- Applications must not mutate global owner preferences.
- BFU/AFU, privacy, accessibility and sandbox rules remain authoritative.
- Radio, emergency calling and regional certification remain under their existing domain specifications.
- Initial locales, fonts, input methods and translation providers are not yet selected.

## Options considered

### Option A — Locale behavior implemented independently by each application

Advantages: local flexibility and low initial platform integration.
Disadvantages: inconsistent formatting, duplicated data, different fallback behavior and difficult system-wide testing.

### Option B — Shared platform locale contracts with toolkit/provider integration

Advantages: consistent preference semantics, shared formatting and fallback rules, reusable input-method integration, and language-neutral service APIs.
Disadvantages: requires platform integration, locale-data lifecycle and compatibility testing.

### Option C — One fixed global locale with no independent preferences

Advantages: simpler implementation and fewer settings.
Disadvantages: excludes multilingual households and users who need a different UI language, calendar, time zone, keyboard or measurement preference.

## Decision

**PROPOSED:** Adopt Option B.

TALKEN should define shared, explicit locale and language preference contracts, use maintained Unicode/locale facilities, and integrate them through the selected Qt/Linux platform. The system shell owns global presentation preferences; applications receive documented APIs; domain services preserve canonical typed data.

Locale identifiers should use BCP 47. ICU/CLDR are candidates for evaluation, not selected dependencies. Translation resources and language/font packages must be versioned and authenticated. Input methods remain replaceable providers and are independent of UI language.

A device's locale must not be treated as verified location, nationality, residence or regulatory market. Region-sensitive behavior must use the authoritative domain source and explicit policy.

## Consequences

- Locale preferences become explicit and independently configurable.
- Applications and services need typed, locale-neutral contracts.
- RTL, mixed-direction text, Unicode shaping and input composition require systematic testing.
- Translation and font resource lifecycle becomes part of release/update integrity.
- The initial locale list and specific providers remain open until evidence supports commitments.

## Validation

- Test BCP 47 matching and fallback.
- Validate RTL/LTR/mixed text, bidi isolation and spoofing resistance.
- Test date/time/DST, calendar, number, currency and unit formatting.
- Validate IME composition and secure-field behavior.
- Validate fonts, shaping, license compliance and offline fallback.
- Test locale changes with accessibility, BFU/AFU, app sandbox and system workflows.

## References

- SPEC/23-internationalization-localization-and-regional-adaptation.md
- SPEC/11-user-experience-architecture.md
- SPEC/08-data-and-identity-architecture.md
- SPEC/09-application-architecture.md
- SPEC/10-system-services-architecture.md
- SPEC/12-display-and-input-architecture.md
- SPEC/22-accessibility-assistive-technology-and-inclusive-interaction.md
