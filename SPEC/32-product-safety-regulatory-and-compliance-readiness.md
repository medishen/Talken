# 32 — Product Safety, Regulatory and Compliance Readiness

- Status: Draft
- Architecture decision: [ADR-0029 — Product Safety and Regulatory Compliance Framework](decisions/ADR-0029-product-safety-and-regulatory-compliance-framework.md) (PROPOSED)
- Requirement namespace: `SAFE-xxx`
- Depends on: 02–07, 13–20, 24–31
- Supersedes: none

## 1. Purpose and limitation

This document establishes the safety-engineering and regulatory-readiness process for TALKEN. It identifies hazard classes, compliance domains, technical evidence and release gates that must be resolved before product design freeze and market placement.

A preliminary, documentation-only hazard review of the current hardware H1 safety-lane requirements is maintained in [Product Safety Hazard Review and Assurance Plan](product-safety-hazard-review-and-assurance-plan.md), with a requirement crosswalk in [tests/product-safety-hazard-register.csv](../tests/product-safety-hazard-register.csv) and a compact machine-readable catalogue in [product-safety-hazard-register.json](product-safety-hazard-register.json). It is tracked by [Issue #160](https://github.com/medishen/Talken/issues/160). This initial slice is not a complete hazard analysis, approved risk assessment or safety case.

A companion [Cross-System Hazard Review and Assurance Plan](cross-system-hazard-review-and-assurance-plan.md) identifies 12 interaction scenarios and links them to 11 parent subsystem hazard IDs in [cross-system-hazard-register.json](cross-system-hazard-register.json) and [tests/cross-system-hazard-interaction-register.csv](../tests/cross-system-hazard-interaction-register.csv). The cross-system review extends rather than duplicates parent hazard scoring. It remains documentation-only, with all severity, likelihood and residual-risk states unassessed; it does not authorize implementation, testing or compliance claims.

A further [Common-Cause Failure and Fault-Tree Analysis](common-cause-failure-and-fault-tree-analysis.md) records 9 unconfirmed shared-dependency hypotheses and 7 qualitative Boolean fault trees. It does not assign probabilities, common-cause factors, minimal cut sets or independence assumptions; those require selected designs, schematic evidence and qualified review. The register is [common-cause-and-fault-tree-register.json](common-cause-and-fault-tree-register.json), with generated node and CCF tables under `tests/`. It remains documentation-only and does not establish a safety case or verified protection.

The next [Safety Control Allocation and Verification Traceability](safety-control-allocation-and-verification-traceability.md) register links the 12 subsystem hazards, 12 cross-system hazards, 9 CCF hypotheses and 7 fault trees to candidate control objectives, role-based owners, evidence types and phase-gated verification routes. Its canonical machine-readable model is [safety-control-allocation-and-verification-traceability.json](safety-control-allocation-and-verification-traceability.json), with a generated view at [tests/safety-control-allocation-traceability.csv](../tests/safety-control-allocation-traceability.csv). The 254 direct requirement-reference pairs and 110 inherited CCF references are traceability counts only; CCF references are explicitly inherited from linked subsystem hazards, not direct allocations. All 40 records remain candidate, unimplemented, unverified and awaiting review. No acceptance limits, test cases, risk scores or safety credit are created. This register does not authorize pre-G0 execution or hardware testing.

The [Safety Requirement Adequacy and Verifiability Review](safety-requirement-adequacy-and-verifiability-review.md) screens the 105 unique requirement definitions referenced by the safety-allocation register. It distinguishes scope-dependent requirements, composite clauses, documentary/audit obligations and behavioral/integration test candidates; it also records source line, allocation provenance, ambiguity flags and suggested refinement actions in [safety-requirement-adequacy-review.json](safety-requirement-adequacy-review.json), with a generated view at [tests/safety-requirement-adequacy-review.csv](../tests/safety-requirement-adequacy-review.csv). This is a static triage only: 37 records are flagged for scope closure, 37 for decomposition, 5 for primarily inspection/audit evidence, and 26 as behavioral/integration test candidates. These classifications require qualified human review and are not pass/fail or safety coverage claims. No normative text, acceptance threshold or test case was added.

The [Safety Requirement Change Proposals](safety-requirement-change-proposals.md) package prepares 21 temporary child-requirement drafts for independent battery protection and charging, battery mechanical integrity/service, combined-load thermal protection and sensing, emergency-call audio, and emergency caller-location. Each proposal includes parent requirement text/source line/blob SHA, hazard/FTA/CCF links, candidate wording, source-bound acceptance basis, a verification route, evidence artifacts, open inputs and reviewer roles. The proposals are not normative and require subsystem, QA, Product Safety/Risk and applicable regulatory/operator review. Exact numeric limits remain unbaselined pending selected configuration and applicable source documents; no canonical requirement IDs or test-case IDs are created.

It is not a legal opinion, certification, conformity assessment or declaration that TALKEN complies with any law or standard. The target launch market, manufacturer/legal entity, sales model, product configuration, radio SKUs and supply chain have not been selected. Applicability must be assessed for each market and product configuration by qualified regulatory/safety specialists using the laws and harmonised standards in force at the relevant date.

## 2. Safety principles and governance

Safety must be designed into the complete product: cell, pack, charger, PMIC, board, enclosure, thermal path, RF system, software, accessories, manufacturing, repair and foreseeable misuse. A software setting cannot replace independent electrical protection. A user preference cannot override a protective shutdown. A component certificate does not automatically certify the final handset.

### 2.1 Hazard process

Maintain a controlled hazard log linked to system architecture and requirements. For each hazard record:
- hazard ID, hazardous situation and foreseeable initiating events;
- affected people/property/environment and use context;
- severity, probability/exposure and uncertainty using a defined risk method;
- existing prevention, detection, mitigation and independent safeguards;
- residual risk, rationale, owner and required evidence;
- validation method, result, configuration and approval authority.

Use FMEA/FMECA for component and process failure, fault-tree analysis for selected top events, misuse analysis for foreseeable use/repair/charging, and system-level hazard analysis for interactions. No single score replaces engineering judgement. Safety-critical residual risks require explicit review and approval; unresolved intolerable risk blocks progression.

### 2.2 Independent safeguards

Battery over/under-voltage, over-current, short-circuit and cell-temperature protection must be implemented by an appropriately designed independent hardware/protection path. Linux Power Manager may request operating changes or shutdown, but it is not the sole safeguard. The design must analyze failures of sensors, protection IC, MOSFETs, charger, PMIC, firmware, host kernel and control wiring.

## 3. Safety domains

### 3.1 Electrical and energy safety

Assess battery cell chemistry, pack topology, cell sourcing, protection IC, pack wiring, connectors, charger, USB-C/Power Delivery, wireless charging if selected, input overvoltage, reverse current, short circuit, ESD, insulation, creepage/clearance where applicable, connector heating, abnormal charge/discharge and simultaneous radio/CPU load.

Battery tests must account for normal use and reasonably foreseeable misuse, including overcharge, external short, crush/impact, puncture or other abuse tests as required by the applicable cell/pack standard and laboratory plan. Destructive tests require an approved battery-safety laboratory and controlled fixtures. No improvised cell abuse testing.

### 3.2 Thermal and fire safety

Analyze cell and board hotspots, processor/GPU, RF power amplifier, charging components, display, connectors, enclosure surface and thermal transfer during worst-case combinations. Include high ambient, charging while active, weak-signal radio transmit, sustained camera/video, blocked ventilation, aging battery, sensor failure and thermal-control software failure.

Define staged mitigation: throttle/defer non-critical work; inhibit charging or high-power loads where safe; notify the user; transition to protective shutdown; rely on independent cell/pack protection for cell-level hazards. Software must not conceal a protective event or automatically resume unsafe charging.

### 3.3 Mechanical, ingress and service safety

Assess drop, impact, vibration, torsion, enclosure deformation, display fracture, connector fatigue, ingress protection, dust/water exposure, battery swelling, fastener retention, repair tool use and post-repair integrity. IP ratings and drop-resistance claims require standard-defined test configuration and accredited or competent test evidence; one successful informal splash/drop is not an IP claim.

Repairability is a product and safety constraint. Battery access, adhesive/fastener choice, connector orientation, replacement instructions and post-repair sealing must be co-designed. A repair procedure must identify when a damaged battery/device must be quarantined and how the removed battery is handled.

### 3.4 RF exposure, radio and EMC

Radio safety covers SAR or other applicable exposure assessment, simultaneous transmission, body-worn/near-head conditions, antenna detuning, accessory conditions, power control, RF exposure software/configuration and changes to radio firmware or enclosure. EMC includes emissions, immunity, ESD, conducted/radiated coupling and coexistence with internal radios and external accessories.

A modem/module approval does not automatically qualify a final host product with its antenna, enclosure, power levels and simultaneous radio combinations. The final configuration and relevant representative worst cases require specialist RF assessment and testing.

### 3.5 Acoustic, optical and human factors

Assess maximum earpiece/loudspeaker levels, headset/accessory behavior, feedback, abrupt sound transitions, microphone privacy, haptics, display flicker/brightness, camera flash/LED thermal exposure and accessible warning behavior. User-interface design must communicate safety states in accessible language and must not rely only on color, sound or a single modality.

### 3.6 Chemical, material and environmental safety

Maintain declarations and material evidence for cells, adhesives, coatings, solder, plastics, flame retardants, cables, chargers, packaging and repair parts. Evaluate restricted substances, REACH substance-of-very-high-concern communication and notification where applicable, battery producer responsibilities, WEEE registration/take-back and packaging obligations in every target market. Supplier declarations must be traceable to part numbers and revisions.

## 4. Regulatory applicability workflow

For every intended market and SKU:
1. Define product category, intended use, radio interfaces, bundled accessories, charger configuration and manufacturer/importer/economic-operator roles.
2. Identify applicable legislation, current consolidated text, delegated/implementing acts, exemptions, transition dates and national implementation.
3. Identify harmonised standards and the exact editions/references published for presumption of conformity; distinguish candidate technical standards from legally harmonised ones.
4. Decide conformity-assessment route, internal production control vs third-party/notified-body involvement where required.
5. Produce test plan, technical documentation, risk assessment, supplier evidence and test reports.
6. Establish declaration, labeling, registration, consumer information, repair/support and market-surveillance obligations.
7. Define post-market incident, corrective-action, vulnerability reporting, recall and document-retention processes.
8. Reassess whenever design, firmware, radio bands, antenna, battery, material, supplier, market or law changes.

### 4.1 European Union / EEA reference register (status checked 30 December 2026)

This section is an initial applicability screen for the EU/EEA, not a conclusion that each provision applies to every possible TALKEN SKU.

| Instrument | Relevance to a smartphone | Date/status to track |
|---|---|---|
| Radio Equipment Directive 2014/53/EU (RED) | Radio safety, EMC, efficient spectrum use, interworking, conformity assessment and CE marking | Core framework; final host radio configuration must be assessed |
| RED common-charger changes, Directive (EU) 2022/2380 | USB-C, USB Power Delivery interoperability where applicable, charging information and unbundled-charger option for covered wired-charge devices | Handheld mobile phones covered since 28 December 2024 |
| RED Delegated Regulation (EU) 2022/30 | Cybersecurity-related RED requirements for covered radio equipment | Applied from 1 August 2025; repealed by Delegated Regulation (EU) 2026/339 with effect from 11 December 2027 |
| Cyber Resilience Act (EU) 2024/2847 | Product cybersecurity, vulnerability handling, support period, technical documentation and reporting | Article 14 reporting applies from 11 September 2026; Chapters IV (market surveillance) from 11 June 2026; main application from 11 December 2027 |
| Ecodesign Regulation (EU) 2023/1670 | Smartphone durability, battery endurance, repairability, spare parts and OS update availability | Applies from 20 June 2025; assess exact Annex II requirements and product category |
| Energy Labelling Delegated Regulation (EU) 2023/1669 | Smartphone energy label and supplementary product information | Applies from 20 June 2025; consolidated text and subsequent amendments must be checked |
| Batteries Regulation (EU) 2023/1542 | Battery sustainability, conformity, information, producer obligations, due diligence and removability/replaceability | Article 11 applies from 18 February 2027; assess its interaction with the smartphone-specific ecodesign rules and any valid derogation |
| RoHS Directive 2011/65/EU | Restricted hazardous substances in EEE | Supplier/material evidence and exemptions/review dates required |
| REACH Regulation (EC) 1907/2006 | Chemicals/substances in articles, SVHC communication and notification where conditions apply | Review current candidate list and article obligations during procurement |
| WEEE Directive 2012/19/EU | EEE producer registration, collection, treatment and end-of-life obligations | National registration and take-back requirements vary |
| EMC Directive 2014/30/EU | EMC requirements where applicable; radio equipment essential requirements are also addressed under RED | Scope and interface with RED determined by product configuration |
| Product liability, consumer, packaging and waste rules | Market-specific obligations beyond technical conformity | Country-level legal review required |

Important current timing nuance: the European Commission states that Delegated Regulation (EU) 2026/339 repeals RED Delegated Regulation (EU) 2022/30 effective 11 December 2027, aligning with the CRA's main application date. Therefore a device placed on the market before that date and one placed on the market from that date require date-specific legal assessment; the earlier RED cybersecurity obligations do not simply disappear retroactively.

The EU ecodesign smartphone requirements and energy label are already applicable as of 20 June 2025. The smartphone-specific ecodesign rules include battery endurance, repair parts/information, disassembly and operating-system update provisions. Article 11 of the Batteries Regulation has a separate application date of 18 February 2027. Do not treat these instruments as interchangeable or infer a battery construction decision without examining all applicable provisions and any lawful derogation.

The common-charger rules cover handheld mobile phones capable of wired charging from 28 December 2024. USB-C, applicable USB Power Delivery behavior, charging information and charger unbundling must be assessed for the final product and package.

### 4.2 Standards register

Standards below are candidate reference documents to assess, not a declaration of harmonised status or mandatory applicability:
- IEC 62368-1 (audio/video, information and communication technology equipment safety; current IEC publication identified as 2023 edition, corrected 2025);
- IEC 62133-2 (portable sealed lithium secondary cells and batteries; consolidated IEC publication includes 2017 with AMD1:2021);
- UN Manual of Tests and Criteria, subsection 38.3, for lithium battery transport testing and test-summary obligations under applicable transport rules;
- IEC 60529 for ingress protection classification where an IP claim is intended;
- applicable EN/ETSI radio, EMC, RF-exposure/SAR, USB Type-C/USB PD and cellular standards for the selected radio technology and market;
- applicable battery, charger, material, packaging and environmental standards in each jurisdiction.

The standards register shall record standard ID, edition/amendments, issuing body, scope, product/configuration applicability, harmonised citation status and date checked, transition/coexistence period, test lab and evidence. Standards are often copyrighted; use licensed current editions. Do not copy test limits from a secondary summary in place of the normative text.

## 5. Conformity and technical documentation

The manufacturer is responsible for identifying applicable requirements, carrying out conformity assessment, maintaining technical documentation, issuing the relevant declaration and affixing CE marking where applicable. A notified body is used only when the applicable conformity route requires or the manufacturer chooses it; do not assume that CE always means third-party certification.

The product technical file should include, as applicable:
- product description, intended use, variants/SKUs and hardware/software revision;
- bill of materials, schematics, PCB/layout, mechanical drawings and critical safety components;
- block diagrams, antenna/radio descriptions, power and battery architecture;
- risk/hazard analysis and residual-risk record;
- design calculations, safety analyses and component certificates/declarations;
- standards/applicability matrix and conformity-assessment rationale;
- RF, SAR/exposure, EMC, electrical, battery, thermal, mechanical, acoustic, ingress and environmental reports;
- firmware/software architecture, secure update/vulnerability handling/support policy and software bill of materials;
- manufacturing quality controls, calibration, production test, traceability and sampling;
- user instructions, labels, warnings, charging/battery information, repair documentation and disposal information;
- supplier declarations, change control, deviations, corrective actions and release identifiers;
- EU declaration of conformity and market-specific registration/label records, where applicable.

The exact file content, access, retention and language obligations are jurisdiction-specific. The technical file must remain synchronized with the released hardware/firmware and must be reviewable by authorized market-surveillance authorities.

## 6. Product lifecycle obligations

Safety and compliance do not end at launch. Define:
- supplier/part change notice and requalification triggers;
- radio/antenna/firmware changes requiring exposure, EMC or operator retesting;
- battery replacement and post-repair verification;
- repair, RMA, secure data handling and device identity changes;
- field incident intake, severity triage, corrective action, stop-ship/recall authority;
- vulnerability intake, coordinated disclosure, patch support and required reports;
- spare-parts availability and repair information;
- end-of-life, battery handling, WEEE and take-back;
- records retention and change traceability.

A software update can affect radio behavior, charging, thermal control, user warnings, energy labels or conformity. Every release change must be screened for safety/regulatory impact before signing and rollout.

## 7. Requirements

- **SAFE-001** Target markets and economic-operator roles shall be declared before product conformity planning is closed.
- **SAFE-002** Every SKU/configuration shall have a maintained legal applicability matrix.
- **SAFE-003** Legal applicability reviews shall use current consolidated acts and transition dates.
- **SAFE-004** Every safety hazard shall have an owner, risk rationale and verification evidence.
- **SAFE-005** Safety analysis shall cover normal use, reasonably foreseeable misuse, faults, repair and lifecycle.
- **SAFE-006** Residual unacceptable safety risk shall block progression or release.
- **SAFE-007** Independent cell/pack protection shall not depend solely on host software.
- **SAFE-008** Battery, charger, PMIC, board and enclosure shall be assessed as an integrated energy system.
- **SAFE-009** Battery abuse testing shall occur only in qualified facilities using approved procedures.
- **SAFE-010** Charging and radio/camera/CPU simultaneous loads shall be included in thermal analysis.
- **SAFE-011** Protective thermal actions shall have defined priority and failure behavior.
- **SAFE-012** Mechanical, ingress, impact, connector and battery swelling hazards shall be assessed.
- **SAFE-013** Repair procedures shall define damaged-battery quarantine and post-repair checks.
- **SAFE-014** RF exposure/SAR assessment shall use final antenna/enclosure/configuration conditions.
- **SAFE-015** EMC and radio coexistence shall be evaluated for the final integrated product.
- **SAFE-016** A module's approval shall not be assumed to qualify the final host product.
- **SAFE-017** Acoustic, optical, haptic and user-warning risks shall be assessed.
- **SAFE-018** Material declarations shall be traceable to supplied part and revision.
- **SAFE-019** RoHS, REACH, WEEE and battery obligations shall be assessed for each target market.
- **SAFE-020** The standards register shall record editions, amendments and harmonised citation status.
- **SAFE-021** Candidate standards shall not be represented as mandatory or harmonised without verification.
- **SAFE-022** EU RED applicability shall be assessed for each radio configuration and market date.
- **SAFE-023** RED Delegated Regulation 2022/30 and its repeal effective 11 December 2027 shall be handled as separate date-dependent states.
- **SAFE-024** CRA reporting and main application dates shall be reflected in the product vulnerability-response plan.
- **SAFE-025** EU smartphone ecodesign and energy-labelling requirements shall be screened for applicable SKUs.
- **SAFE-026** EU Batteries Regulation Article 11 applicability from 18 February 2027 shall be reviewed before design freeze.
- **SAFE-027** EU common-charger obligations shall be considered for wired-charging phone configurations.
- **SAFE-028** Conformity routes and notified-body involvement shall be documented where relevant.
- **SAFE-029** Technical documentation shall match the released hardware, firmware and accessories.
- **SAFE-030** Required declaration, labels, warnings and consumer information shall be version controlled.
- **SAFE-031** Manufacturing shall preserve product/part/firmware traceability and calibration records.
- **SAFE-032** Component, supplier, radio, firmware and enclosure changes shall trigger compliance impact review.
- **SAFE-033** Post-market incidents, vulnerability reports and corrective actions shall have owners and escalation paths.
- **SAFE-034** Spare-parts, repair-information, battery and end-of-life obligations shall be planned before launch.
- **SAFE-035** No legal compliance, certification, CE or safety claim shall be made without matching evidence and approval.

## 8. Open decisions

- Initial launch markets and legal manufacturer/economic operator.
- Final cellular technologies, bands, antennas, operator profiles and radio SKUs.
- Battery chemistry, pack architecture, replaceability strategy and service model.
- USB-C/PD power range and whether a charger is bundled.
- Final applicable standards and harmonised editions.
- Conformity-assessment route, notified-body/laboratory selection and test plan.
- Repairability, spare-parts, update-support and end-of-life commitments.
- Product risk-acceptance authority and post-market escalation roles.

## 9. Related work

- Issues: #60, #80, #83, #88, #159–#161.
- Related requirements: HW, RAD, PWR, SEC, BLD, LIFE, INTG and TST.
- References checked 2026-12-30:
  - [EU Radio Equipment Directive](https://single-market-economy.ec.europa.eu/sectors/electrical-and-electronic-engineering-industries-eei/radio-equipment-directive-red_en)
  - [Delegated Regulation (EU) 2026/339](https://eur-lex.europa.eu/eli/reg_del/2026/339)
  - [Cyber Resilience Act (EU) 2024/2847](https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng)
  - [Ecodesign Regulation (EU) 2023/1670](https://eur-lex.europa.eu/eli/reg/2023/1670/oj)
  - [Energy Labelling Regulation (EU) 2023/1669](https://eur-lex.europa.eu/eli/reg_del/2023/1669/oj)
  - [Batteries Regulation (EU) 2023/1542](https://eur-lex.europa.eu/eli/reg/2023/1542/oj)
  - [EU common charger requirements](https://single-market-economy.ec.europa.eu/sectors/electrical-and-electronic-engineering-industries-eei/radio-equipment-directive-red/one-common-charging-solution-all_en)
  - [RoHS Directive](https://environment.ec.europa.eu/topics/waste-and-recycling/rohs-directive_en)
  - [IEC 62368-1:2023](https://webstore.iec.ch/en/publication/69308)
  - [IEC 62133-2](https://webstore.iec.ch/en/publication/32662)
