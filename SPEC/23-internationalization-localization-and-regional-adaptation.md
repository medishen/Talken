# 23 — Internationalization, Localization and Regional Adaptation

> **Status:** Draft  
> **Architecture decision:** ADR-0020 — PROPOSED  
> **Implementation maturity:** Logical architecture and requirements only; supported locales, providers, fonts, input methods and regional product commitments remain OPEN.

## 1. Purpose

This specification defines how TALKEN represents, formats, enters, stores and presents multilingual and region-sensitive information. It covers language preferences, writing systems, bidirectional text, locale formatting, calendars, time zones, input methods, fonts, translation lifecycle, application APIs and regional policy boundaries.

Internationalization is a platform capability. Localization is the adaptation of a particular user experience or content package. Regional compliance and radio certification remain governed by their dedicated specifications; selecting a UI locale does not select a market or legal jurisdiction.

## 2. Goals and non-goals

TALKEN MUST:
- Separate language, script, region, locale, time zone, calendar and measurement preferences.
- Support Unicode text end-to-end in system services, storage, IPC, applications and UI.
- Support LTR, RTL and mixed-direction text without corrupting logical content.
- Format dates, times, numbers, currencies and units according to explicit locale preferences while preserving underlying semantic values.
- Support multilingual input and replaceable input-method providers.
- Provide font fallback and shaping for supported scripts.
- Allow translation updates without changing service APIs or application data semantics.
- Keep locale behavior deterministic, testable, privacy-preserving and usable offline.

This document does not select the initial supported language list, default locale, font family, IME, translation vendor, calendar preference, region, time zone or market.

## 3. Distinct concepts and preference model

The implementation MUST NOT collapse the following concepts into one implicit "language" setting:

- **UI language:** language used for system and application interface strings.
- **Preferred content languages:** ordered preferences for content selection, where supported.
- **Locale:** conventions for formatting and collation, typically represented using a BCP 47 language tag with applicable script/region/extension subtags.
- **Script and writing direction:** writing system and directional behavior; not reliably inferred from country alone.
- **Region:** geographic or policy context used by explicitly region-dependent features.
- **Time zone:** civil-time rules for interpreting local wall-clock times; independent of language and region preference.
- **Calendar:** calendar system used for presentation and user interaction; underlying timestamps and event semantics remain stable.
- **Numbering system:** preferred digits and numeric conventions where supported.
- **Measurement system:** unit presentation preferences; conversion must preserve the underlying quantity.
- **Input method:** keyboard layout, IME, handwriting or other text-entry provider, independent of UI language.

The owner MUST be able to change UI language and formatting preferences independently where the product exposes those controls. Applications MUST NOT silently change global preferences. App-specific content-language preferences MAY be supported without changing system UI locale.

## 4. Locale identifiers and negotiation

- Locale identifiers SHOULD use well-formed BCP 47 language tags.
- Locale matching MUST have deterministic fallback behavior: exact match, appropriate language/script fallback, then a documented product fallback.
- A fallback MUST NOT silently substitute a different script when that changes readability or meaning.
- Unsupported locale requests MUST be reported as unsupported and resolved using an explicit fallback, not an arbitrary device region.
- The system MUST preserve user preference order where multiple languages are configured.
- Locale aliases and deprecated identifiers SHOULD be normalized using a maintained locale data implementation.
- Locale negotiation MUST be versioned/testable because locale data can change across releases.

The exact locale data provider and versioning strategy remain OPEN. ICU/CLDR are candidates to evaluate, not an accepted dependency decision.

## 5. Unicode, text storage and processing

### 5.1 Unicode baseline

All user-visible text APIs and persistent text fields MUST support Unicode. Services MUST define text encoding at API boundaries; UTF-8 SHOULD be the default encoding for text interchange where the API permits byte strings.

The system MUST distinguish text from opaque identifiers, byte sequences and protocol fields. Locale formatting MUST NOT rewrite canonical identifiers, cryptographic material, protocol tokens or machine-readable data.

### 5.2 Normalization and comparison

- Services MUST NOT destructively normalize user-authored text merely to simplify search or comparison.
- Where canonical-equivalence matching is needed, the service SHOULD use a documented normalization strategy for derived indexes while preserving the original stored text.
- Case folding, collation, sorting and search behavior MUST be locale-aware only when the operation is explicitly a human-language operation.
- Security-sensitive identifiers, package IDs, account keys and protocol tokens MUST use their specified canonical comparison rules, not locale-sensitive case conversion.
- User-visible truncation MUST operate on grapheme clusters or equivalent safe text boundaries, not arbitrary bytes or code units.
- Cursor movement, selection and deletion SHOULD respect grapheme boundaries and script shaping.

### 5.3 Bidirectional text

- Mixed LTR/RTL text MUST preserve logical storage order and use Unicode bidirectional rendering behavior.
- Untrusted or embedded directional content MUST be isolated at presentation boundaries to prevent adjacent UI labels, numbers or controls from being visually reordered.
- Phone numbers, email addresses, URLs, serials, IDs, code, dates and numeric values embedded in RTL text MUST remain legible and selectable in the intended order.
- Directional formatting controls MUST be handled safely in UI and logs; invisible controls MUST NOT be allowed to spoof trusted labels or system prompts.
- Layout direction and text direction are separate: an RTL layout does not imply every embedded string is RTL.
- Directional icons MAY mirror only when their semantics are directional. Logos, photos, maps and non-directional artwork MUST NOT be mirrored automatically.

## 6. Formatting and semantic data

### 6.1 Dates, times and time zones

Persistent events MUST store an unambiguous instant or domain-specific temporal value, not only a formatted display string. For events representing an instant, UTC-based storage is RECOMMENDED, with the applicable time-zone context retained when needed for user intent or auditability.

- UI formatting MUST use the owner's selected locale and time zone unless a workflow explicitly requires another context.
- Daylight-saving transitions, ambiguous/nonexistent local times and time-zone database updates MUST be handled explicitly.
- Calendar presentation MUST NOT change the underlying instant or silently reinterpret stored dates.
- All-day dates and recurring civil-time events MUST be represented as date/time-zone-aware domain values, not naïve UTC midnight timestamps.
- System logs SHOULD use stable machine-readable timestamps and separately localized presentation.

### 6.2 Numbers, currency and units

- Numeric values MUST remain typed values in APIs and storage; localized strings are presentation only.
- Decimal/group separators, digit systems and plural rules MUST follow the active formatting locale where appropriate.
- Currency values MUST retain an explicit currency code; a locale change MUST NOT convert currency or alter the amount.
- Physical quantities MUST retain a value and unit; unit preferences affect presentation and explicit conversions only.
- Parsing user-entered numbers MUST use the active input/formatting context and reject ambiguous input rather than guessing.
- Financial, medical, safety and system-critical values MUST remain unambiguous and include units/currency where applicable.

### 6.3 Collation and pluralization

Sorting, search, grammatical gender, plural forms and message interpolation MUST use maintained locale-aware facilities. Concatenating translated fragments to construct sentences SHOULD be avoided; translators must be able to reorder complete messages and placeholders.

## 7. Translation architecture and lifecycle

- All user-visible first-party strings MUST be externalizable from UI logic.
- Translation keys MUST be stable within a documented resource lifecycle; they are not user data identifiers or public service API identifiers.
- Translatable messages MUST support plural rules, context, placeholders and translator comments where ambiguity exists.
- Format strings MUST be type-checked and MUST NOT permit untrusted content to become executable markup or code.
- Missing translations MUST fall back deterministically and MUST NOT render blank or expose raw internal keys in production.
- System-critical prompts, emergency-related labels, security warnings, permission prompts and recovery instructions require explicit translation review and fallback testing.
- Translation resources MUST be versioned, attributable and included in signed platform/application update artifacts.
- A translation update MUST NOT alter executable code or silently change policy semantics.
- Applications MUST declare supported UI languages and fallback behavior. The catalog SHOULD expose language coverage and known untranslated surfaces.
- Machine translation MAY assist authoring but MUST NOT be treated as approved for critical system, safety, security or emergency content without human review.

The translation file format, localization workflow, tooling, translation vendor and release cadence remain OPEN.

## 8. Fonts, shaping and rendering

The platform MUST validate font coverage and shaping for each committed language/script. Font fallback MUST be deterministic and MUST preserve combining marks, ligatures, contextual shaping, emoji and mixed-script runs where supported.

- Font fallback MUST avoid tofu/missing-glyph output for committed critical UI strings.
- Font packaging MUST account for license obligations and redistribution rights.
- System UI and applications SHOULD use shared font roles/tokens rather than hard-coded font file paths.
- Text scaling and accessibility settings MUST remain effective across fallback fonts and scripts.
- Font substitution MUST not change the meaning of icons or replace text with ambiguous glyphs.
- Font and shaping dependencies MUST be included in SBOM and update review.

No font family or font license is selected by this specification.

## 9. Input methods and keyboards

Input methods are separate providers behind a stable platform integration boundary.

- The system SHOULD support multiple keyboard layouts and language-specific input methods.
- Users MUST be able to switch input method/layout without changing UI language or locale.
- IMEs MUST expose composition, candidate selection, commit, cancellation and focus behavior through documented toolkit interfaces.
- Applications MUST correctly handle pre-edit/composition text and not persist uncommitted composition as final content.
- Password, PIN and secure authentication fields MUST use trusted input paths and MUST NOT expose sensitive composition/candidate content to untrusted observers.
- IME providers MUST be sandboxed and granted only the input capabilities they require.
- Third-party IMEs, if supported, require explicit owner enablement and clear security/privacy explanation.
- Voice, handwriting and hardware keyboard input remain optional provider classes, not assumptions.

The initial IME, keyboard layouts, handwriting support and third-party IME policy remain OPEN.

## 10. Regional adaptation and policy boundaries

A device locale is not proof of physical location, nationality, legal residence or regulatory market. Region-sensitive behavior MUST use the appropriate authoritative source and explicit product policy.

- Radio bands, emergency numbers, operator profiles, SAR, certification and market restrictions remain owned by the connectivity/radio and regulatory specifications.
- Locale selection MUST NOT change radio configuration, SIM identity or legal compliance state.
- Emergency numbers and emergency calling behavior MUST come from a maintained, validated regional/telephony source, not a UI translation table.
- Date, time, number and unit formatting MUST NOT be used as a substitute for jurisdictional legal rules.
- Region-sensitive features MUST state their source, precedence and fallback when data conflicts.
- Location-based regional adaptation MUST respect Location Service permissions and privacy policy.
- Network-derived region hints MUST NOT silently override owner preferences or be treated as verified identity.
- Offline behavior MUST remain predictable when regional data is unavailable.

## 11. Service and application boundaries

- The system shell owns system UI language, formatting preferences and presentation policy.
- A locale/configuration component MAY provide a shared service/API, but should remain a focused logical responsibility rather than a new daemon by default.
- Applications receive documented locale, formatting and input-method APIs through the runtime/toolkit.
- Applications MUST NOT read private locale databases or modify global locale state directly.
- Each authoritative data service owns canonical data semantics and storage; it MUST NOT persist locale-formatted display strings as the sole representation of dates, amounts, quantities or identifiers.
- Messaging, Contacts, Telephony, Call History, Notifications and Settings MUST preserve original user content and expose typed values/metadata needed for correct localized rendering.
- Accessibility providers MUST receive correctly localized accessible names and announcements; locale changes MUST not break focus or semantics.
- System service APIs MUST remain language-neutral and MUST NOT expose translated human-readable strings as machine protocol values.

## 12. Privacy, security and data integrity

- Locale, language and input preferences are owner settings and MUST be protected from unauthorized modification.
- Applications MUST receive only the locale preferences needed for their documented behavior.
- Input-method providers MUST NOT gain unrestricted access to other apps' data, clipboard or secure fields.
- Typed content, IME composition, speech transcripts and keystroke traces MUST NOT be logged by default.
- Logs and diagnostics SHOULD use stable machine-readable values and redact personal content.
- Untrusted text MUST be rendered as text, not interpreted as markup or trusted system content.
- Bidi controls and confusable characters MUST be considered in security-sensitive display contexts such as publisher identity, URLs, device identity, permission prompts and security events.
- Localization MUST NOT weaken authentication, authorization, permission or confirmation semantics.
- Critical prompts MUST be reviewed for translation equivalence; fallback text must remain understandable and safe.

## 13. Power, performance and offline behavior

- Locale formatting and translation lookup SHOULD be local and event-driven.
- The system MUST NOT require network access to render core system UI in a committed locale.
- Language packs and fonts MAY be optional downloadable components, but the system MUST retain a complete usable fallback locale.
- Installing or updating language resources MUST be authenticated and atomic.
- Locale switching SHOULD avoid unnecessary full-system restart; where restart is unavoidable, the user must be informed and the operation must be recoverable.
- Font shaping, IME and translation workloads MUST be included in responsiveness and memory testing.
- Background language downloads MUST obey Connectivity and Power Manager policy and must not wake the device unnecessarily.

## 14. Requirements

### Preference model and identifiers
- **L10N-001:** The platform MUST distinguish UI language, content-language preferences, locale, region, time zone, calendar, numbering system, measurement system and input method.
- **L10N-002:** Locale identifiers SHOULD use BCP 47 language tags with deterministic matching and fallback.
- **L10N-003:** Applications MUST NOT silently modify global language or formatting preferences.
- **L10N-004:** Unsupported locale requests MUST use documented fallback behavior.

### Unicode and bidirectional text
- **L10N-005:** User-visible text interfaces and persistent text fields MUST support Unicode.
- **L10N-006:** Mixed-direction content MUST preserve logical text order and safe visual isolation.
- **L10N-007:** Text truncation, cursor movement and selection SHOULD respect grapheme boundaries.
- **L10N-008:** Locale-sensitive operations MUST NOT be used for security identifiers or protocol tokens.
- **L10N-009:** Untrusted directional controls and confusable characters MUST be handled safely in trusted UI.

### Formatting and semantics
- **L10N-010:** Typed dates, times, numbers, currency values and physical quantities MUST remain separate from localized display strings.
- **L10N-011:** Time-zone and daylight-saving behavior MUST be tested, including ambiguous and nonexistent local times.
- **L10N-012:** Calendar and numbering preferences MUST NOT silently alter stored semantic values.
- **L10N-013:** Pluralization, collation and message interpolation MUST use locale-aware facilities.

### Translation and rendering
- **L10N-014:** First-party user-visible strings MUST be externalizable and translatable.
- **L10N-015:** Critical system/security/emergency strings MUST have reviewed translations and tested fallback.
- **L10N-016:** Translation resources MUST be versioned and authenticated as part of software updates.
- **L10N-017:** Committed scripts MUST have validated font fallback and shaping.
- **L10N-018:** Font redistribution MUST comply with license obligations.

### Input and regional policy
- **L10N-019:** Input methods MUST be independently selectable from UI language.
- **L10N-020:** IMEs MUST support composition and secure-field restrictions.
- **L10N-021:** Third-party IMEs, if supported, MUST require explicit owner authorization.
- **L10N-022:** Locale selection MUST NOT determine radio, emergency or legal market policy.
- **L10N-023:** Region-sensitive behavior MUST identify authoritative data source and fallback.
- **L10N-024:** Core system UI in committed locales MUST remain usable offline.

### Integration and validation
- **L10N-025:** Core first-party workflows MUST be tested for LTR, RTL and mixed-direction content.
- **L10N-026:** Locale changes MUST preserve accessibility semantics and focus behavior.
- **L10N-027:** Language resource updates MUST be authenticated, atomic and recoverable.
- **L10N-028:** The project MUST maintain a locale/script coverage matrix with explicit support levels.
- **L10N-029:** Services MUST preserve canonical data semantics independently of presentation locale.
- **L10N-030:** A locale or script MUST NOT be described as supported without end-to-end validation evidence.

## 15. Validation plan

Validation must include:
1. BCP 47 parsing, matching, preference ordering and fallback tests.
2. Persian/Arabic RTL, English LTR, and mixed-script/numeric/identifier test corpora.
3. Unicode normalization, grapheme segmentation, cursor movement and selection tests.
4. Bidi isolation and spoofing tests for URLs, publisher identities, phone numbers and trusted prompts.
5. Long translations, plural forms, missing strings and placeholder reordering.
6. Date/time-zone/DST, calendar, numbering, currency and unit formatting tests.
7. IME composition, candidate selection, secure fields, app switching and focus restoration.
8. Font fallback, shaping, combining marks, emoji and font license/SBOM review.
9. Locale changes across reboot, update, BFU/AFU, accessibility and offline operation.
10. Usability review by native/competent readers of each committed language and script.

Emulator tests can validate logic but cannot establish final glyph quality or input ergonomics on target hardware. No locale is considered fully supported based only on translation completion.

## 16. Open decisions

- Initial supported languages and scripts, and support tiers.
- Default UI language, locale, region, calendar, time zone and numbering system.
- Locale data provider and update cadence.
- Translation resource format, tooling, workflow and review process.
- Font families, fallback policy, licensing and packaging.
- IME framework, initial keyboard layouts, handwriting and third-party IME policy.
- Per-app language/content preference UX.
- Regional market commitments and authoritative data sources for region-dependent behavior.

## 17. Related specifications

- [11 — User Experience Architecture](11-user-experience-architecture.md)
- [08 — Data and Identity Architecture](08-data-and-identity-architecture.md)
- [09 — Application Architecture](09-application-architecture.md)
- [10 — System Services Architecture](10-system-services-architecture.md)
- [12 — Display and Input Architecture](12-display-and-input-architecture.md)
- [22 — Accessibility, Assistive Technology and Inclusive Interaction](22-accessibility-assistive-technology-and-inclusive-interaction.md)
- [15 — Connectivity, Radio and RF Architecture](15-connectivity-radio-and-rf-architecture.md)
- [ADR-0020 — Internationalization and Localization Baseline](decisions/ADR-0020-internationalization-localization.md)


## 18. First-run setup and recovery integration (Stage 24)

First-run setup, ownership transfer and trusted recovery MUST use the language, locale, Unicode, RTL, font, IME and accessibility boundaries defined in this document and Stage 22. Essential setup and recovery instructions require a usable offline fallback; a network download MUST NOT be required to complete local owner enrollment or understand a destructive reset.

UI language, locale, region, time zone and input method remain separate. Region/locale selection MUST NOT be interpreted as physical location, nationality, legal residence or regulatory market, and MUST NOT silently set radio or emergency policy.

Credential, reset, ownership-transfer and recovery prompts are security-critical strings. Their translations and fallback behavior require review and end-to-end testing. Secure credential entry MUST use the trusted input constraints already defined for IMEs and accessibility.

See [24 — Device Setup, Provisioning and Lifecycle](24-device-setup-provisioning-and-lifecycle.md), ADR-0021 (PROPOSED), and LIFE-013..LIFE-014.
