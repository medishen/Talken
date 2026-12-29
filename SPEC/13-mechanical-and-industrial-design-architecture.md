# 13 — Mechanical and Industrial Design Architecture

> **Status:** Draft  
> **Architecture maturity:** Mechanical responsibilities, integration constraints, and serviceability principles proposed; dimensions, materials, construction, target-market compliance, and component selections remain OPEN  
> **Related decision:** [ADR-0010 — Serviceable Modular Mechanical Architecture](decisions/ADR-0010-serviceable-mechanical-architecture.md)

## 1. Purpose

This document defines the physical architecture of TALKEN: enclosure structure, internal packaging, component placement constraints, battery integration, antenna coexistence, thermal paths, acoustics, ingress protection, serviceability, materials, manufacturing, and mechanical verification.

It connects the display and input requirements in [12 — Display and Input Architecture](12-display-and-input-architecture.md) with the broader electrical and subsystem requirements in [04 — Hardware Architecture](04-hardware-architecture.md).

This is not a finished industrial design. It does not choose the final shape, dimensions, materials, color, surface finish, ingress rating, battery format, or manufacturing process. Those choices require a requirements-based envelope, component data, CAD trade studies, prototype evidence, and a defined target market.

## 2. Mechanical design goals

The physical architecture MUST support TALKEN's product priorities:

1. **Simplicity:** avoid unnecessary parts, mechanisms, connectors, and assembly steps.
2. **Good industrial design:** create a coherent, comfortable, durable physical product whose appearance follows its functional architecture.
3. **Low power and thermal stability:** preserve the thermal and electrical operating limits of the battery, processor, modem, display, and other components.
4. **Control and maintainability:** preserve clear mechanical, electrical, software, and service boundaries wherever practical.

The design MUST balance these goals rather than optimizing one in isolation. Examples include:

- A metal frame may improve stiffness and heat spreading while creating RF constraints and transferring more heat to user-contact surfaces.
- Strong enclosure sealing may improve dust and water resistance while increasing repair complexity.
- A larger battery may improve runtime while affecting thickness, mass, structural support, and antenna placement.
- A highly integrated assembly may reduce connectors but make repair expensive and increase replacement waste.

No trade-off is resolved merely by calling a design thinner, stronger, premium, or modular.

## 3. Scope and non-goals

In scope:

- External envelope, structural frame, covers, display stack, internal packaging, and mechanical datum strategy.
- Battery retention, protection, expansion clearance, and service path.
- Antenna placement, RF keep-outs, and the influence of the user's hand and enclosure materials.
- Thermal spreading, hot-surface behavior, and battery thermal isolation.
- Acoustic cavities, ports, seals, buttons, connectors, and mechanical wear.
- Ingress, impact, torsion, vibration, environmental durability, and repairability.
- Materials, fasteners, adhesives, tolerance, assembly, test access, and disassembly documentation.

Not selected:

- Overall dimensions, thickness, mass, aspect ratio, shape, corner radius, or exact grip profile.
- Metal, glass, polymer, ceramic, or composite material choices.
- Internal frame and board partition.
- Battery chemistry, cell shape, pack dimensions, or retention method.
- Antenna count, topology, geometry, tuning, and exact keep-out dimensions.
- Target IP rating, drop height/count beyond applicable market requirements, or environmental severity.
- Screw count, adhesive chemistry, gasket material, coating, finish, and color.
- Manufacturing volume, factory, tooling, and assembly line.

## 4. Physical architecture and packaging

### 4.1 Mechanical system boundary

The mechanical system includes all structural and protective parts required to locate, retain, isolate, protect, seal, cool, and provide access to the electrical and optical subsystems.

Mechanical design MUST be coordinated with:

- Display and touch module.
- Main board and any secondary boards.
- Battery and protection circuitry.
- Cellular, Wi-Fi, Bluetooth, GNSS, NFC, and other antenna systems that are actually required.
- Processor, modem, PMIC, storage, and thermal interfaces.
- Cameras and sensors, if selected.
- Speakers, receivers, microphones, acoustic chambers, and haptic actuator.
- External connectors, SIM/eSIM access strategy, keys, and switches.
- Internal flexes, coaxial RF cables, grounding contacts, shields, gaskets, fasteners, and adhesives.

No subsystem should be placed in a final location before its electrical, thermal, RF, acoustic, mechanical, service, and assembly constraints are documented.

### 4.2 Logical device stack

A candidate slab-phone construction may contain the following layers, but the final stack remains OPEN:

1. Front cover and protective optical layer.
2. Display and touch module.
3. Display support, cushioning, and sealing interface.
4. Structural midframe or equivalent load-bearing structure.
5. Main and secondary PCB assemblies, shields, connectors, and flex routing.
6. Battery pack and controlled retention structure.
7. Antenna structures, RF windows, grounding, and isolation features.
8. Acoustic cavities, speaker/receiver/microphone interfaces, and membranes.
9. Rear enclosure and any secondary protective or cosmetic layers.

These are functional layers, not a requirement for a particular sandwich construction. Components may be integrated if their responsibilities, failure modes, and replacement paths remain understood.

### 4.3 Internal packaging and keep-outs

The project SHOULD maintain a controlled 3D packaging model with:

- Component envelopes and tolerance zones.
- Connector insertion and cable-bend clearances.
- Antenna keep-out and tuning regions.
- Battery expansion and service clearances.
- Thermal contact areas and isolation zones.
- Acoustic volumes and port paths.
- Fastener, tool, and disassembly access.
- Drop-impact and structural load paths.
- Display/touch stack and safe-area geometry.
- Assembly sequence and service-removal paths.

The packaging model MUST distinguish nominal component geometry from tolerance, flex, adhesive, gasket, and assembly allowances. Collision-free nominal CAD is not proof of manufacturability.

### 4.4 Datum and coordinate strategy

The mechanical design SHOULD define a stable device coordinate system and reference datums for:

- Display and cover alignment.
- PCB mounting and connector locations.
- Battery retention features.
- Antenna and RF tuning features.
- External keys, ports, trays, and acoustic openings.
- Assembly fixtures and inspection points.

The datum scheme MUST be consistent across mechanical drawings, PCB layout, flex design, antenna definition, and assembly documentation.

## 5. Structural architecture

### 5.1 Load paths

The enclosure and frame MUST provide deliberate load paths for:

- Normal grip and handling.
- Button and connector insertion/operation forces.
- Twisting, bending, and local pressure.
- Accidental drops and impact at edges, corners, front, and back.
- Battery and display retention.
- Repeated opening and closing during service.

The display glass, battery pouch, camera modules, connectors, and PCB assemblies MUST NOT be used as uncontrolled structural spacers or primary load-bearing elements.

### 5.2 Stiffness and impact management

Structural stiffness and impact protection SHOULD be designed as a system rather than by maximizing wall thickness.

The design SHOULD consider:

- Local reinforcement around ports, keys, fasteners, and corners.
- Controlled energy transfer and deformation during drops.
- Prevention of glass edge loading and display delamination.
- Prevention of battery puncture, crushing, bending, or sharp local contact.
- Protection of PCB solder joints, connectors, coaxial cables, and flex circuits.
- Avoiding enclosure resonance and unwanted acoustic noise.

Candidate structures MUST be tested with representative internal mass and mechanically realistic parts. A dummy block with a different stiffness or mounting pattern is not sufficient for final drop validation.

### 5.3 Wear and mechanical cycling

Buttons, switches, ports, trays, hinges if any, and service fasteners MUST be evaluated for repeated-use durability.

The number of cycles and load limits remain OPEN until product use cases, candidate parts, and applicable market rules are established. Replaceable wear components SHOULD be preferred when this does not introduce disproportionate complexity or reliability risk.

## 6. Battery mechanical integration and serviceability

### 6.1 Mechanical protection

The battery is a safety-critical component and MUST have a dedicated mechanical protection strategy.

The design MUST:

- Restrain the pack against movement under normal handling and expected shock.
- Avoid puncture, sharp-edge contact, uncontrolled bending, crushing, or excessive compression.
- Account for cell and pack tolerances, swelling/expansion over life, adhesives, and temperature.
- Preserve the manufacturer's specified mechanical, thermal, electrical, and clearance limits.
- Prevent fasteners, frame features, PCB edges, and enclosure deformation from loading the cell outside its permitted conditions.
- Provide controlled removal and replacement without prying against or piercing the cell.
- Avoid routing high-heat components or heat spreaders so that the battery exceeds its allowed operating limits.
- Preserve access to battery identification and safety information where required.

Battery expansion allowances and retention forces MUST be derived from the selected cell/pack supplier's documentation and validated in the assembled enclosure. They MUST NOT be guessed from a nominal CAD envelope.

### 6.2 Battery replacement strategies

Battery replacement strategy remains OPEN until target markets, cell choice, ingress objectives, and product lifecycle requirements are known.

Candidate approaches:

- **End-user replaceable:** a layperson can replace the complete pack using a safe and clearly documented procedure.
- **Professional replaceable:** the enclosure supports repeatable service by a qualified repairer using documented tools, fasteners, seals, diagnostics, and tests.
- **Hybrid service model:** the user can access the battery state and request service, while physical replacement is performed by a repairer.

A permanently bonded or destructive-to-remove battery MUST NOT be selected without a documented regulatory, safety, and lifecycle analysis. A removable back cover MUST NOT be assumed to be the only way to achieve repairability.

### 6.3 Conditional EU smartphone requirements

The intended sales markets are not yet selected. If TALKEN is placed on the EU market as a smartphone within the scope of Commission Regulation (EU) 2023/1670, the mechanical and battery architecture MUST be checked against its smartphone-specific requirements.

As of 30 December 2026, the regulation's smartphone provisions have applied since 20 June 2025. Annex II, section B contains requirements relevant to mechanical architecture, including spare-part availability and disassembly/repair information, reliability, ingress protection, and battery endurance. For the battery replacement process, the regulation provides two alternative routes:

1. A replacement process feasible by a layperson in a use environment with no tool, supplied tools, or basic tools, using reusable or resupplied fasteners; or
2. An alternative workshop replacement process that meets the repair criteria referenced by Annex II B 1.1(5)(c)(ii): removable, resupplied, or reusable fasteners; either no tool, tools supplied with the product or spare part, basic tools, or commercially available tools; and work by a generalist in a workshop environment. This alternative also requires at least 83% remaining capacity after 500 full cycles, at least 80% after 1,000 full cycles, and IP67 protection. It is not simply a professional-only battery replacement route.

Separately, all in-scope smartphones have a battery-endurance requirement of at least 800 full cycles at 80% remaining capacity under the specified test conditions. The regulation also establishes smartphone durability requirements including its defined accidental-drop test, screen scratch-resistance test, and basic dust/water protection. The precise test procedures, exclusions, product classification, and market applicability MUST be checked against the current legal text before design freeze.

Regulation (EU) 2023/1542 Article 11 contains general portable-battery removability rules applicable from 18 February 2027. The European Commission's 22 October 2026 guidance explains that the smartphone-specific battery replaceability provisions in Regulation (EU) 2023/1670 prevail for products within that regulation's scope. TALKEN MUST NOT apply a generic battery-removal rule to the smartphone without this scope analysis.

The regulation also requires an optional user-selectable 80% charging limit, a default full-charge hold behavior that does not supply further charging power until charge falls below 95%, and end-user-accessible battery manufacture date, first-use date, full-cycle count, and measured state-of-health information. These energy-management requirements are specified in [14 — Battery, Charging and Energy Storage Architecture](14-battery-charging-and-energy-storage-architecture.md).

This section is an engineering design input, not legal advice or a compliance determination. The market-specific legal matrix remains an OPEN work item.

## 7. Antenna and RF/mechanical co-design

Antenna design MUST be treated as part of the complete mechanical and electrical assembly.

The enclosure can change antenna performance through conductive materials, dielectric materials, coatings, adhesives, grounding, screws, battery placement, display stack, hand position, and nearby cables.

The mechanical design MUST:

- Reserve RF keep-out and tuning regions provided by the antenna/RF design.
- Avoid unreviewed metal, conductive coating, fastener, shield, cable, or battery overlap in those regions.
- Provide repeatable grounding and chassis-contact features where required.
- Define RF-transparent windows or material regions where the antenna design requires them.
- Preserve antenna access and tuning provisions through enclosure and assembly tolerances.
- Consider hand, head, case, and accessory loading.
- Permit conducted and radiated testing in the intended mechanical configuration.
- Revalidate RF behavior after any material, coating, enclosure, board, battery, or antenna-location change.

RF performance in a bare board or open-frame prototype MUST NOT be treated as proof of performance in the finished enclosure.

## 8. Thermal and mechanical co-design

The mechanical structure may be part of the thermal system, but spreading heat into a frame is not automatically beneficial.

The architecture MUST define:

- Heat sources and their operating limits.
- Intended thermal paths from SoC, modem, PMIC, charging circuitry, display, and other heat-generating components.
- Thermal interfaces, spreaders, shields, frame contacts, and insulating features.
- The relationship between device performance, charging, ambient temperature, and user-contact surface temperature.
- Battery thermal isolation and the allowed temperature envelope of the selected cell.
- Sensor placement and the relationship between measured component temperature and enclosure surface temperature.

Requirements:

- Sustained thermal performance MUST be evaluated, not only short benchmark bursts.
- The device MUST NOT use the battery as an uncontrolled heat spreader or structural spacer.
- Thermal interfaces MUST account for assembly tolerances, aging, compression set, and service reassembly.
- The design MUST avoid creating local hot spots at common hand-contact areas where practical.
- Thermal throttling, charging derating, and shutdown policies remain owned by the Power and Thermal architecture.
- Surface temperature limits and test conditions MUST be derived from applicable product safety requirements and validated use cases; no arbitrary universal limit is adopted here.

## 9. Acoustic and sensor integration

Mechanical design MUST preserve the intended acoustic performance of microphones, receivers, speakers, and any pressure/ambient sensors selected for the product.

The enclosure SHOULD define controlled acoustic paths and cavities rather than relying on uncontrolled voids.

The design MUST account for:

- Port placement and orientation.
- Meshes, membranes, gaskets, and contamination protection.
- Acoustic sealing between microphone and speaker paths.
- Hand position, grip, and enclosure resonance.
- Wind and handling noise where relevant.
- Water ingress protection and drainage strategy.
- Service access without damage to membranes or seals.

Any camera or sensor aperture MUST preserve its optical or sensing field of view and not introduce unacceptable reflections, light leakage, mechanical occlusion, or alignment drift.

## 10. Enclosure sealing and environmental protection

The product's required dust, water, sweat, humidity, corrosion, and contamination resistance remain OPEN until product use cases and target markets are known.

The sealing architecture MUST consider every ingress path, including:

- Display perimeter and front cover.
- Rear cover and enclosure seams.
- Buttons and switches.
- USB or other external connectors.
- SIM and memory-card trays, if present.
- Microphone, speaker, and receiver openings.
- Camera and sensor apertures.
- Fasteners, vents, seams, and service access points.

If a target IP rating is selected, the test method and classification MUST be based on the applicable edition of IEC 60529 and the actual final product configuration. An IP rating MUST NOT be inferred from component-level ratings or an untested enclosure.

Serviceable seals and gaskets SHOULD be replaceable or have a documented reuse rule. Any repair that opens a sealed enclosure MUST define whether a new gasket, adhesive, fastener, calibration, or post-repair ingress test is required.

Water resistance and battery replacement are coupled design decisions. Increasing adhesive strength or sealing complexity without a service procedure is not a complete design.

## 11. Serviceability, repairability, and modular boundaries

### 11.1 Replaceable assemblies

The project SHOULD evaluate the following as distinct serviceable modules where the selected design supports them:

- Battery pack.
- Display/touch assembly.
- Charging connector or charging daughterboard.
- Mechanical buttons and related flex assemblies.
- Speaker, receiver, and microphone assemblies.
- Camera modules, if selected.
- SIM or card tray and associated seals, if present.
- Main and secondary PCB assemblies.
- Rear cover, gaskets, and structural frame components.

This is a candidate service taxonomy, not a requirement that every item be field-replaceable or independently removable. Module boundaries MUST balance repair value, connector count, reliability, sealing, cost, and assembly complexity.

### 11.2 Fasteners, adhesives, and disassembly

The design SHOULD prefer fasteners and joining methods that provide predictable, repeatable service while meeting stiffness, sealing, and durability needs.

- Reusable fasteners SHOULD be preferred where technically appropriate.
- Single-use adhesive interfaces MUST have a defined removal and replacement procedure.
- Adhesive removal MUST NOT require uncontrolled heat, force, solvents, or prying near the battery or other fragile components.
- Pull tabs, release features, and access paths SHOULD be designed where they materially improve safe replacement.
- Fastener types, lengths, torque, thread engagement, and tightening sequence MUST be documented.
- Service disassembly MUST not create hidden damage to flex cables, antenna cables, seals, or battery protection.
- Reassembly MUST include required inspection, functional tests, and sealing checks.

### 11.3 Repair information and spare parts

For any intended market with repairability obligations, the design and product lifecycle MUST support the associated spare-part availability, repair documentation, tools, procedures, and delivery requirements.

The project SHOULD maintain:
- Exploded views and disassembly maps.
- Part identifiers and revision traceability.
- Fastener and adhesive specifications.
- Flex, connector, antenna, and board interconnect diagrams.
- Repair, inspection, and reassembly procedures.
- Post-repair diagnostics and calibration procedures.
- Seal replacement and post-repair ingress verification requirements.
- Part compatibility and firmware/software steps for replacement assemblies.

Where serialised parts or software-authorised replacements exist, repair must not be blocked by undocumented or inaccessible procedures. The software/security architecture must be consulted before introducing part pairing or replacement authorization.

## 12. Materials, finishes, and corrosion

Material selection MUST evaluate more than appearance and nominal strength.

Criteria include:

- Mechanical strength, stiffness, impact behavior, fatigue, and creep.
- Thermal conductivity and expansion.
- RF transparency, dielectric properties, shielding, and grounding.
- Corrosion, galvanic compatibility, sweat, humidity, skin oils, cleaners, and UV exposure.
- Scratch, abrasion, fingerprint, stain, and coating durability.
- Mass, recyclability, recycled content, and end-of-life separation.
- Supply availability, cost, process capability, repairability, and lifecycle.
- Compatibility with adhesives, inks, gaskets, coatings, and the selected battery chemistry.

Material pairs and finishes MUST be checked for galvanic corrosion where dissimilar conductive materials contact one another, particularly around moisture paths and fasteners.

No enclosure material or finish is selected by this document.

## 13. Ergonomics and industrial design

Industrial design MUST be evaluated on the complete physical device, not a render alone.

Evaluation SHOULD include:

- Grip security and comfort for representative hand sizes.
- One-handed reach to essential controls.
- Center of mass and balance during normal use and calls.
- Edge geometry and pressure points.
- Pocketability and handling.
- Screen access and reachability.
- Surface temperature and tactile feel.
- Button identification without looking.
- Use with common protective cases, where in scope.
- Accessibility for users with limited grip strength, dexterity, or vision.

The dimensions, mass, center of gravity, control locations, surface texture, color, and overall form remain OPEN. The design system and UX architecture define interaction needs; the mechanical design must make those interactions physically workable.

## 14. Manufacturing, assembly, and test

### 14.1 Design for manufacture and assembly

The design SHOULD minimize unnecessary part count, unique fasteners, fragile operations, difficult alignments, and inaccessible assembly steps.

It MUST account for:

- Process capability and realistic part tolerances.
- Tool access and assembly sequence.
- Flex and coaxial cable routing, bend radius, and retention.
- Adhesive application, cure, and inspection.
- Gasket placement and compression.
- Torque control and fastener retention.
- Display/battery handling and ESD-sensitive components.
- Rework, repair, and non-destructive inspection.
- Supplier capability and part lifecycle.

Tolerance stack-up MUST be reviewed for display alignment, port fit, key travel, battery clearance, seals, antenna geometry, and connector engagement.

### 14.2 Design for test

Prototype and production-intent structures SHOULD provide appropriate access for:

- Battery voltage/current and power-rail measurement.
- Thermal sensors and temperature measurement.
- RF tuning and test access.
- Display and touch diagnostics.
- Buttons, ports, speaker, microphone, and haptic tests.
- Main-board debug and recovery interfaces.
- Final assembly inspection and functional test.

Development test access MUST be secured or removed according to the security architecture before production release.

### 14.3 Assembly records

A reproducible build MUST record:
- Mechanical part revisions and approved suppliers.
- Material and finish revisions.
- Adhesive, gasket, and fastener specifications.
- Assembly sequence, torque, cure, and inspection settings.
- Battery and other safety-critical component lot/serial traceability as required.
- Calibration and final test results.

## 15. Environmental and durability verification

Environmental testing MUST be tailored to the intended product, transport conditions, user environment, and target markets. The IEC 60068 series provides environmental test methods and guidance; it does not prescribe one universal smartphone test profile.

The validation plan SHOULD consider, where justified:

- Temperature and temperature change.
- Humidity and condensation.
- Vibration and mechanical shock.
- Free fall / accidental drop.
- Repeated torsion, bending, and local pressure.
- Port and button cycling.
- Dust, splash, and immersion where specified.
- Sweat, skin oils, cleaning agents, and corrosion.
- Long-term adhesive, gasket, and coating aging.
- Service/reassembly followed by repeat durability and ingress tests.

Battery cells and packs MUST be evaluated against the applicable portable-battery safety requirements, including the relevant edition of IEC 62133-2 where applicable. Cell/pack compliance does not establish that the complete device is mechanically safe.

For EU smartphone placement, the applicable Regulation (EU) 2023/1670 test procedures and thresholds MUST be integrated into the product verification matrix. The project MUST NOT claim regulatory compliance based only on an informal drop, splash, or battery-cycle test.

## 16. Requirements

| ID | Requirement | Verification direction |
|---|---|---|
| HW-087 | The mechanical envelope MUST have controlled datums, coordinate references, and dimensional/tolerance ownership. | Drawing and CAD review |
| HW-088 | Internal packaging MUST document component envelopes, keep-outs, service access, cable paths, and tolerance allowances. | 3D packaging and interference review |
| HW-089 | Mechanical layout MUST be co-designed with electrical, RF, thermal, acoustic, display, and service interfaces. | Cross-discipline design review |
| HW-090 | Battery retention MUST protect the cell/pack from puncture, crushing, bending, sharp contact, and unintended compression. | Mechanical inspection and abuse/safety test plan |
| HW-091 | Battery expansion, tolerance, adhesive, and retention clearances MUST follow selected supplier limits and be validated over life. | Supplier data and tolerance/lifecycle validation |
| HW-092 | Battery removal and replacement MUST have a documented, safe service path aligned with the selected target-market requirements. | Service procedure and regulatory review |
| HW-093 | Battery mechanical and thermal design MUST preserve the selected cell/pack operating limits. | Thermal and mechanical validation |
| HW-094 | Antenna keep-outs, grounding, and RF-transparent regions MUST be represented in the mechanical packaging model. | RF/mechanical CAD review |
| HW-095 | RF performance MUST be validated in the final enclosure with representative hand and accessory conditions. | Conducted and radiated RF testing |
| HW-096 | Mechanical thermal paths MUST be documented for major heat sources and user-contact surfaces. | Thermal model and instrumented prototype |
| HW-097 | The enclosure MUST avoid uncontrolled heat transfer into the battery and remain within component temperature limits. | Thermal measurement under worst-case workloads |
| HW-098 | Structural design MUST address drop, impact, torsion, bending, local pressure, and connector/key loads. | Structural analysis and physical testing |
| HW-099 | Ingress requirements and any target IP classification MUST be explicitly selected and tested on the final enclosure. | IEC 60529 or applicable market test |
| HW-100 | Seals and gaskets MUST have defined installation, replacement, and post-service inspection rules. | Service and ingress test |
| HW-101 | Major wear/failure assemblies SHOULD have explicit replacement boundaries and documented service procedures. | Repairability and lifecycle review |
| HW-102 | Adhesives and fasteners MUST have documented removal, replacement, and reassembly procedures. | Serviceability demonstration |
| HW-103 | Repair information MUST include disassembly, interconnect, tools, inspection, and post-repair test details appropriate to the target market. | Documentation and repair process audit |
| HW-104 | The project MUST define a spare-part and component-lifecycle strategy before production design freeze. | Supply/lifecycle review |
| HW-105 | Materials and finishes MUST be evaluated for mechanical, thermal, RF, corrosion, chemical, and end-of-life compatibility. | Material qualification and compatibility tests |
| HW-106 | Buttons, ports, trays, and other repeated-use mechanisms MUST have explicit durability targets and verification methods. | Cycle and load testing |
| HW-107 | Acoustic ports and cavities MUST preserve required microphone, receiver, and speaker performance while meeting contamination/sealing needs. | Acoustic and ingress testing |
| HW-108 | Critical dimensions and tolerance stacks MUST be manufacturable and verifiable using the intended production processes. | DFM/DFA and tolerance-stack review |
| HW-109 | Assembly and production test access MUST support repeatable inspection, diagnostics, and traceability. | Assembly trial and production test |
| HW-110 | Environmental and durability test profiles MUST be tailored to the target product and markets rather than guessed. | Approved verification plan |
| HW-111 | Disassembly and end-of-life requirements MUST be considered in material and assembly choices. | Disassembly and recyclability review |
| HW-112 | Mass, center of gravity, grip geometry, and control reach MUST be evaluated on physical prototypes with representative users. | Ergonomic study and handling tests |

## 17. Open decisions

The following decisions remain OPEN:

1. Target markets, product category, and applicable regulatory profile.
2. Overall size, thickness, mass, form, proportions, and center-of-gravity targets.
3. Structural frame and enclosure partitioning.
4. Front/rear cover materials, finishes, coatings, and color.
5. Display/touch stack geometry and service boundary.
6. Battery pack size, shape, chemistry, retention, and replacement pathway.
7. Antenna layout, RF-transparent regions, and mechanical keep-outs.
8. Thermal spreader, frame coupling, and surface-temperature targets.
9. Acoustic chambers, port positions, and membrane construction.
10. Target ingress protection and environmental durability.
11. Fastener inventory, adhesives, gaskets, and service tools.
12. Replaceable module inventory and repair strategy.
13. Manufacturing process, tolerances, suppliers, and production volume.
14. Repair documentation, spare parts, and end-of-life strategy.

## 18. Exit criteria

The mechanical architecture is ready to enter detailed industrial design and mechanical prototyping when:

- A product and market requirements matrix exists.
- A first-order 3D package contains every major subsystem and its keep-outs.
- Battery protection, service access, antenna, acoustic, thermal, and display constraints are represented.
- Preliminary dimensions, mass, and center-of-gravity targets are based on product needs rather than arbitrary styling.
- Candidate materials and joining methods have been compared against repairability, durability, RF, thermal, and manufacturing needs.
- Applicable regulatory and standards requirements have been assigned to a compliance/verification owner.
- Prototype test plans exist for structural, ingress, thermal, RF, acoustic, battery, and service validation.
- No physical component or material is treated as selected without supporting evidence and a recorded decision.

## 19. References

- [04 — Hardware Architecture](04-hardware-architecture.md)
- [06 — Power Architecture](06-power-architecture.md)
- [12 — Display and Input Architecture](12-display-and-input-architecture.md)
- IEC 60529 — Degrees of protection provided by enclosures (IP Code): https://webstore.iec.ch/en/publication/2452
- IEC 60068-1 — Environmental testing, general and guidance: https://webstore.iec.ch/en/publication/501
- IEC 62133-2 — Safety requirements for portable sealed secondary lithium cells and batteries: https://webstore.iec.ch/en/publication/70017
- Commission Regulation (EU) 2023/1670 — Smartphone ecodesign requirements: https://eur-lex.europa.eu/eli/reg/2023/1670/oj/eng
- Commission Notice C/2026/5531 — Guidance on battery removability and replaceability under Regulation (EU) 2023/1542: https://eur-lex.europa.eu/eli/C/2026/5531/oj

Standards and legal references are design inputs, not evidence that TALKEN has been assessed, tested, certified, or found compliant. Editions, amendments, scopes, national implementation, and market applicability MUST be rechecked before formal compliance work.
