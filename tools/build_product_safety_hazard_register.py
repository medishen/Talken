#!/usr/bin/env python3
"""Build a preliminary, unassessed product-safety hazard review from the H1 source register."""
from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "tests" / "hardware-h1-control-gap-review.csv"
CSV_OUTPUT = ROOT / "tests" / "product-safety-hazard-register.csv"
JSON_OUTPUT = ROOT / "SPEC" / "product-safety-hazard-register.json"

EXPECTED_REQUIREMENTS = {
    "AUD-023", "AUD-025", "CAM-018", "HW-060", "HW-061", "HW-062",
    "HW-090", "HW-091", "HW-093", "HW-096", "HW-097", "HW-098",
    "HW-099", "HW-100", "HW-105", "HW-107", "HW-092", "HW-123",
    "HW-125", "RAD-009", "RAD-017", "RAD-023", "LOC-014",
}

HAZARDS = {
    "H-BATTERY-MECH-001": {
        "domain": "BATTERY_AND_ELECTRICAL",
        "title": "Cell or pack mechanically damaged inside the handset",
        "situation": "A cell or pack is punctured, crushed, bent, compressed, shorted or operated outside supplier limits in normal use, foreseeable misuse, impact or enclosure deformation.",
        "initiators": "Insufficient retention or clearance; sharp internal features; tolerance stack-up; swelling over life; impact load path; damaged interconnect; incorrect replacement part; loss or failure of independent protection.",
        "misuse": "Pressure on a damaged enclosure, continued charging after deformation/swelling, use of an incompatible replacement pack, or attempted cell-level repair.",
        "harm": "Possible internal short, venting, fire, thermal event, hot surface, smoke or electrolyte exposure; actual outcome and risk remain unassessed.",
        "documented": "SPEC/32 calls for independent cell/pack protection, integrated energy-system assessment and qualified abuse testing (SAFE-007..009, SAFE-012). SPEC/14 and SPEC/13 describe protection and mechanical boundaries. These are architecture requirements, not implemented safeguards.",
        "candidate": "Select a supplier-qualified cell/pack and protection architecture; keep abnormal voltage/current/temperature protection effective without host software; derive retention, clearance and compression limits from supplier data; protect the cell from sharp contact and defined impact load paths; define damaged-pack quarantine.",
        "verification": "Review supplier cell/pack data, protection topology, schematics, mechanical stack-up and tolerance analysis; inspect assembled enclosure; plan required abnormal electrical and mechanical abuse tests with an approved battery-safety laboratory and controlled fixtures only; record exact part/revision and reports.",
        "safe_state": "On credible pack fault or damage indication, stop charging and isolate the affected power path where the selected hardware permits; enter protective shutdown/degraded state; warn the user; quarantine suspected damaged packs. Never rely on an app or host OS as the sole protection.",
        "standards": "Candidate review only: IEC 62133-2; IEC 62368-1; UN Manual of Tests and Criteria 38.3 for applicable transport obligations. Determine exact editions, scope and market applicability before use.",
        "owner": "Battery/power hardware owner with mechanical, safety and QA reviewers",
        "review": "Confirm chemistry, pack topology, supplier limits, independent protection circuit, failure modes, enclosure retention, abuse-test scope, laboratory competence and damaged-pack handling."
    },
    "H-BATTERY-SERVICE-001": {
        "domain": "BATTERY_SERVICE_AND_REPAIR",
        "title": "Battery service introduces damage, incompatibility or unsafe post-repair condition",
        "situation": "Battery removal, replacement or repair damages a cell, installs an unsuitable pack, leaves an electrical/mechanical fault, or restores the enclosure without required sealing and inspection.",
        "initiators": "Unclear service boundary; excessive adhesive or unsafe tool access; incorrect part; connector damage or polarity error; missing torque/fastener instruction; skipped post-repair diagnostics; untrained repair; absent damaged-pack quarantine process.",
        "misuse": "User or repairer pries a swollen/damaged pack, reuses a deformed seal, substitutes an unqualified cell, or continues use after visible battery damage.",
        "harm": "Possible short circuit, fire, thermal event, leakage, loss of enclosure protection or subsequent device malfunction; actual risk remains unassessed.",
        "documented": "SPEC/13 requires a defined service strategy and post-repair integrity; SPEC/14 separates qualified pack replacement from cell-level repair; SAFE-013 and SAFE-034 require damaged-battery quarantine and service/repair obligations to be planned. No service procedure is approved yet.",
        "candidate": "Choose a market-compatible service model; publish part/revision compatibility, tool and isolation instructions, damaged-battery decision criteria, quarantine/transport handling, connector checks, fastener/seal replacement and post-repair electrical, functional and ingress checks.",
        "verification": "Review controlled service instructions and training; perform representative repair/reassembly demonstrations on production-intent hardware; inspect for cell/connector damage; verify post-repair diagnostics and sealing; retain part, technician, enclosure and procedure revisions.",
        "safe_state": "Stop service and do not re-energize a device with suspected cell damage, uncertain polarity/connection, missing critical fasteners or unverified sealing; quarantine the device/pack and refer to an approved repair path.",
        "standards": "Market-specific repairability and battery rules; candidate EU screening includes Regulation (EU) 2023/1670 and Batteries Regulation (EU) 2023/1542 where in scope. Not a legal applicability conclusion.",
        "owner": "Hardware/serviceability owner with battery safety, regulatory and QA reviewers",
        "review": "Select end-user or professional service model; define safe access, parts, tools, training, quarantine, post-repair checks and market-specific obligations."
    },
    "H-THERMAL-001": {
        "domain": "THERMAL_AND_FIRE",
        "title": "Internal component or user-contact surface overheats under combined workload",
        "situation": "Charging, radio transmission, camera/video, processor/GPU and display loads produce an unsafe cell, component or enclosure temperature, or thermal controls fail to reduce the hazard.",
        "initiators": "High ambient temperature; weak-signal transmit; sustained camera/video; simultaneous charge and use; blocked heat path; aging battery; sensor drift/disconnection; power-stage fault; thermal-policy or driver failure.",
        "misuse": "Use while charging under bedding or in a hot environment, obstruction of intended heat dissipation, prolonged maximum workload, or ignoring a thermal warning.",
        "harm": "Possible skin-contact burn, component or battery damage, shortened cell life, smoke/fire or loss of function; thresholds and risk are unassessed.",
        "documented": "SAFE-008, SAFE-010 and SAFE-011 call for integrated energy and worst-case thermal analysis with protective priority/failure behavior. SPEC/32 describes staged mitigation. SPEC/13, SPEC/14, SPEC/16 and SPEC/17 define thermal constraints, not proven protections.",
        "candidate": "Build a hardware-backed thermal model; define sensor coverage and fault response; prioritize cell/component protection over camera quality and user preference; stage throttle/defer, charge/high-power inhibition, user warning and protective shutdown; prevent unsafe automatic resume; retain independent cell/pack protection.",
        "verification": "Instrument final-intent assembly across representative worst-case concurrent workloads, ambient conditions, charging states, weak-signal radio and sensor/control faults; measure component, cell and user-contact surfaces with calibrated equipment; correlate model, firmware limits and supplier operating envelopes.",
        "safe_state": "Stop/degrade noncritical camera and compute work, inhibit charging or high-power loads where safe, notify the user and perform protective shutdown at approved limits; hardware pack protection remains independent.",
        "standards": "Candidate review only: IEC 62368-1 and applicable battery/cell/charger standards for the selected market and configuration.",
        "owner": "Thermal/power hardware owner with camera, RF, battery safety and QA reviewers",
        "review": "Identify heat sources, worst-case combinations, contact surfaces, sensors, independent cutoffs, software failure modes, thresholds from selected supplier/standard sources and safe recovery rules."
    },
    "H-ACOUSTIC-001": {
        "domain": "ACOUSTIC_AND_HUMAN_FACTORS",
        "title": "Excessive or abrupt acoustic output, or unsafe amplifier operation",
        "situation": "Receiver, loudspeaker or supported accessory emits excessive or unexpected sound, or amplifier/cavity behavior exceeds the selected component's safe operating envelope.",
        "initiators": "Gain or mixer error; transient routing; feedback; clipping; amplifier fault; impedance/accessory mismatch; tolerance or sealing change; unexpected call/media transition; thermal overload.",
        "misuse": "Maximum-volume prolonged listening, incompatible accessory, placing an output port close to the ear, or using a damaged device/accessory.",
        "harm": "Possible hearing injury, discomfort, startling or amplifier overheating; exposure limits and risk remain unassessed.",
        "documented": "SAFE-017 requires acoustic and human-factor assessment. AUD-023 requires safe amplifier, thermal and output-level behavior; HW-107 covers acoustic paths and sealing. No transducer or amplifier has been selected.",
        "candidate": "Define output and transient limits for each transducer/accessory path; provide bounded gain, fault mute and controlled ramp behavior; validate thermal margin; ensure software policy cannot bypass hardware/component limits; define headset detection and accessory assumptions.",
        "verification": "Measure calibrated sound pressure/output and transient behavior at the relevant ear-position or standardized fixture across gain, content, supply, temperature and accessory cases; exercise clipping, route changes, feedback and amplifier faults; verify thermal response.",
        "safe_state": "Mute or limit the affected output on detected fault or out-of-envelope condition; retain a separately validated emergency-call audio fallback where available.",
        "standards": "Candidate review only: IEC 62368-1 and applicable regional/accessory acoustic requirements; confirm exact scope and test method.",
        "owner": "Audio/telephony hardware owner with safety and QA reviewers",
        "review": "Select transducers/amplifier/accessory scope; define exposure and thermal limits from authoritative applicable sources; review transient, fault and call-audio behavior."
    },
    "H-EMERGENCY-AUDIO-001": {
        "domain": "EMERGENCY_SERVICE_CONTINUITY",
        "title": "Emergency call audio is unavailable or unintelligible",
        "situation": "An emergency call connects but the user cannot hear or be heard, or the normal audio path and its fallback both fail.",
        "initiators": "Audio focus/routing defect; modem/audio interface incompatibility; amplifier or microphone failure; power-state transition; accessory state; blocked acoustic port; thermal/low-power action; unsupported modem firmware path.",
        "misuse": "Reliance on an unvalidated headset/accessory, obstructing acoustic ports, or assuming ordinary media audio behavior proves emergency-call behavior.",
        "harm": "Delayed or failed communication with emergency services, potentially delaying assistance; actual service availability and risk depend on market/operator/network.",
        "documented": "AUD-025 explicitly requires end-to-end emergency-call audio feasibility and fallback validation. SPEC/32 requires safety hazards, lifecycle and residual-risk review. The call path and modem/operator selection remain open.",
        "candidate": "Define a minimal emergency audio path with explicit ownership and fallback independent of ordinary application lifecycle; preserve required microphone/receiver/speaker routing through suspend, low-power and thermal transitions; document unsupported hardware/network cases and user feedback.",
        "verification": "Run controlled end-to-end tests on selected modem, audio codec, antenna and operator profiles using authorized test facilities and test numbers; verify two-way intelligibility, state transitions, fallback, accessory independence and fault behavior; never place unapproved live emergency calls.",
        "safe_state": "Prefer the validated primary path, then a validated fallback; clearly indicate failure and avoid silently presenting a call as usable when two-way audio is unavailable.",
        "standards": "Market/operator emergency-communications requirements and applicable radio/product safety requirements; exact obligations must be confirmed per launch market.",
        "owner": "Telephony and audio owners with safety, operator-integration and QA reviewers",
        "review": "Select modem/operator test route, emergency-call state machine, fallback path, authorized test environment and supported failure modes."
    },
    "H-EMERGENCY-LOCATION-001": {
        "domain": "EMERGENCY_SERVICE_CONTINUITY",
        "title": "Emergency caller location is unavailable, stale or materially inaccurate",
        "situation": "Emergency services receive no caller location, stale location, wrong location or unusable location metadata for a supported call/market.",
        "initiators": "GNSS unavailability or multipath; provider/modem failure; stale fix; bad coordinate conversion; unsupported network-assisted method; permission/lifecycle coupling; incorrect market/operator configuration.",
        "misuse": "Assuming ordinary app location permissions, a map display or a GNSS laboratory fix proves emergency caller-location interoperability.",
        "harm": "Emergency responders may be delayed or directed to an incorrect location; actual requirements and performance depend on market, network and emergency-service integration.",
        "documented": "LOC-014 and RAD-023 require market/operator validation. SPEC/18 defines a trusted emergency location path separate from ordinary app permissions. SAFE-001, SAFE-002, SAFE-004 and SAFE-005 require market-specific hazard ownership and evidence.",
        "candidate": "Keep emergency caller-location on an authenticated trusted Telephony/Location path independent of ordinary app permissions and lifecycle; define source priority, provenance, stale-data rejection, fallback, uncertainty and configuration ownership per market/operator.",
        "verification": "Validate with each target-market operator and emergency-service integration using approved test facilities; cover indoor/urban/multipath, unavailable GNSS, stale fix, modem/provider failure, cold start and fallback; retain reference-location method, uncertainty, network, modem and firmware identity.",
        "safe_state": "Never present stale coordinates as current; mark location unavailable/degraded, follow the validated operator fallback, and preserve call establishment independently of optional location providers.",
        "standards": "Market-specific emergency caller-location law and operator requirements; EU screening may include Commission Delegated Regulation (EU) 2019/320 where applicable. Confirm current law and national implementation.",
        "owner": "Location/GNSS and telephony owners with regulatory, operator and QA reviewers",
        "review": "Select markets/operators, emergency-service data path, accuracy/availability criteria, fallback and permitted test arrangements."
    },
    "H-MECHANICAL-001": {
        "domain": "MECHANICAL_INTEGRITY",
        "title": "Impact or structural deformation creates a physical or electrical hazard",
        "situation": "Drop, impact, torsion, bending, local pressure or connector/key load deforms the enclosure or internal stack and creates a hazardous condition.",
        "initiators": "Insufficient stiffness or load path; fastener failure; display/battery used as a structural spacer; connector fatigue; weak corner/edge protection; service-induced damage.",
        "misuse": "Carrying the device loose with hard objects, sitting on it, repeated drops, applying local pressure or using after visible deformation.",
        "harm": "Possible sharp fragments, exposed electrical parts, damaged battery, connector short, loss of critical function or secondary thermal event.",
        "documented": "SAFE-012 requires mechanical, impact, connector and battery-swelling assessment. SPEC/13 requires representative internal mass and realistic parts for drop validation; final geometry and materials remain open.",
        "candidate": "Define structural load paths and protected keep-outs around cell, display, connectors and PCB; ensure deforming enclosure features do not transfer sharp/local loads into the battery; define inspection and out-of-service criteria after impact.",
        "verification": "Perform analysis and physical impact, torsion, bending, local-pressure and connector-load tests on representative final-intent assembly with realistic internal components and mass; inspect cell, interconnect, display, edges and post-test function.",
        "safe_state": "After suspected battery deformation or exposed electrical parts, stop charging/use and quarantine for inspection; do not return to service based only on cosmetic appearance.",
        "standards": "Candidate review only: IEC 62368-1 and applicable market-specific durability/drop methods; do not make a drop-resistance claim without defined test evidence.",
        "owner": "Mechanical/platform owner with battery safety and QA reviewers",
        "review": "Select enclosure materials/geometry, impact profile, representative assembly, acceptance criteria and post-impact inspection/quarantine rules."
    },
    "H-INGRESS-001": {
        "domain": "INGRESS_AND_POST_SERVICE_INTEGRITY",
        "title": "Dust, moisture or contamination enters through enclosure or acoustic openings",
        "situation": "Ingress or contamination reaches electrical, battery, acoustic or other sensitive regions during normal use or after repair, causing degradation or failure.",
        "initiators": "Unselected or inadequate IP target; gasket compression/tolerance defect; damaged adhesive; incorrect assembly; worn seal; acoustic membrane failure; port blockage; service without seal replacement or inspection.",
        "misuse": "Exposure beyond declared rating, cleaning with incompatible fluids, use with damaged enclosure, or assuming a previously tested enclosure remains sealed after repair.",
        "harm": "Possible corrosion, short circuit, thermal event, loss of microphone/speaker/call capability or latent reliability failure.",
        "documented": "SAFE-012, SAFE-013, SAFE-016 and SAFE-035 require hazard assessment, post-repair checks and evidence-matched claims. SPEC/13 says IP target is open and claims require defined tests. HW-107 joins acoustic and sealing concerns.",
        "candidate": "Select an explicit ingress objective only after use/market review; design replaceable seals and acoustic membranes; define seal installation/replacement and inspection process; treat post-service enclosure integrity as a controlled configuration.",
        "verification": "Test the final enclosure to the selected classification using the applicable standard method and competent/qualified facilities; repeat after representative repair cycles and material/age conditioning; inspect acoustic performance and internal corrosion/ingress indicators.",
        "safe_state": "Do not claim or assume the target rating after damaged seals or unverified service; stop use/charging if ingress reaches safety-critical areas; quarantine for inspection.",
        "standards": "IEC 60529 only if an IP classification is selected; other environmental/acoustic methods are configuration- and market-dependent.",
        "owner": "Mechanical/serviceability owner with audio, safety and QA reviewers",
        "review": "Choose whether an IP claim is needed, target class, sealing stack, service process, acoustic membrane and post-repair requalification."
    },
    "H-MATERIALS-001": {
        "domain": "MATERIAL_AND_CHEMICAL_SAFETY",
        "title": "Material, coating, adhesive or supplier variation creates a safety or compliance issue",
        "situation": "A material or finish is chemically unsuitable, flammable, corrosive, mechanically/thermally incompatible, or not traceable to the supplied part and revision.",
        "initiators": "Uncontrolled supplier substitution; incomplete declarations; incompatible adhesive/coating; corrosion or galvanic interaction; ageing/degradation; unreviewed recycled or repair material.",
        "misuse": "Use of unapproved replacement parts, cleaners or adhesives during repair; mixing material revisions without requalification.",
        "harm": "Possible skin/chemical exposure, fire contribution, corrosion-related electrical failure, loss of sealing or failure to meet market substance obligations.",
        "documented": "SAFE-018 and SAFE-019 require traceable material declarations and market-specific substance/environmental assessment. SPEC/13 leaves materials and finishes open.",
        "candidate": "Maintain approved material/part list tied to manufacturer, part number and revision; obtain supplier declarations and safety data; define change notification, compatibility screening and requalification triggers.",
        "verification": "Review supplier declarations and certificates for exact part/revision; perform applicable mechanical, thermal, corrosion, chemical and ageing compatibility tests; audit substitutions and repair parts.",
        "safe_state": "Block an undocumented or unqualified material/part change from production release; quarantine affected lots until disposition and evidence are complete.",
        "standards": "Candidate market obligations include RoHS, REACH, WEEE and applicable battery/material legislation. Determine product scope, exemptions and local obligations; not a blanket applicability conclusion.",
        "owner": "Materials/procurement owner with regulatory, mechanical and QA reviewers",
        "review": "Identify all materials, coatings, adhesives and repair parts; obtain declarations; choose target markets; define controlled supplier and revision-change rules."
    },
    "H-RF-EXPOSURE-001": {
        "domain": "RF_EXPOSURE_AND_ANTENNA_INTEGRATION",
        "title": "Final radio/antenna configuration produces unacceptable RF exposure",
        "situation": "The integrated handset and supported accessories produce RF exposure that does not meet the applicable market-specific limits or assessment conditions.",
        "initiators": "Antenna detuning by enclosure/hand/head/accessory; changed antenna, ground, battery or material; simultaneous transmissions; power-control error; firmware or radio SKU change; incorrect test configuration.",
        "misuse": "Use in an unsupported accessory/body-worn configuration or modification that changes antenna conditions; exact foreseeable-use profile remains to be selected.",
        "harm": "Potential exposure above an applicable regulatory limit and consequent nonconformity; health-risk assessment must be performed by qualified specialists rather than inferred here.",
        "documented": "SAFE-014 and SAFE-016 require final antenna/enclosure/host assessment and prohibit assuming module approval qualifies the handset. SPEC/15 and SPEC/13 require antenna/material/mechanical co-design.",
        "candidate": "Freeze representative antenna, enclosure, radio bands/power, firmware and accessory matrix for each SKU; define simultaneous-transmission cases and change-control triggers; maintain approved power-control/configuration provenance.",
        "verification": "Obtain qualified RF exposure/SAR assessment using exact final-intent host configuration, antenna, firmware, bands, power and accessories; include relevant near-head/body-worn and simultaneous-transmit cases; repeat after material RF-affecting change.",
        "safe_state": "Block affected radio configuration or market release until exposure assessment and required mitigation are complete; do not substitute module-level reports for host evidence.",
        "standards": "Applicable EN/ETSI or other jurisdictional RF-exposure/SAR requirements and RED where applicable; exact editions, test setup and conformity route require specialist confirmation.",
        "owner": "RF/antenna owner with regulatory, hardware and QA reviewers",
        "review": "Select markets, bands, antenna/SKU, accessory scope, simultaneous transmit cases, qualified laboratory and change/retest criteria."
    },
    "H-EMC-COEXISTENCE-001": {
        "domain": "EMC_AND_RADIO_COEXISTENCE",
        "title": "Electromagnetic interference disrupts the handset or nearby equipment",
        "situation": "Emissions, susceptibility, ESD or internal radio coexistence causes malfunction, degraded communications or interference with other equipment.",
        "initiators": "PCB/enclosure/grounding change; antenna coupling; switching power supply noise; cable/accessory configuration; simultaneous radios; poor shielding/filtering; ESD path; firmware or RF power-mode changes.",
        "misuse": "Use with unassessed accessories, damaged cables or unsupported radio combinations; product modifications or enclosure changes.",
        "harm": "Loss or degradation of device functions, communication or coexistence; interference with nearby equipment or services; actual consequences depend on affected equipment and scenario.",
        "documented": "SAFE-015 and SAFE-016 require integrated-product EMC/coexistence evaluation and reject module-only qualification assumptions. RAD-017 explicitly includes EMC assessment.",
        "candidate": "Define radio and accessory concurrency matrix; control PCB, grounding, shielding, cable and enclosure changes; ensure safety-critical communication paths have characterized coexistence and recovery behavior.",
        "verification": "Conduct emissions, immunity, ESD and coexistence tests on final integrated configurations with the declared accessories and radio combinations; include functional monitoring and representative worst-case operating modes.",
        "safe_state": "Define degraded-mode and recovery behavior for affected functions; block release or the affected radio/accessory combination when required EMC evidence is missing or fails.",
        "standards": "Applicable RED essential requirements and relevant EN/ETSI EMC standards for selected radio technologies and market; verify exact harmonised citations and editions.",
        "owner": "EMC/RF integration owner with platform, regulatory and QA reviewers",
        "review": "Define target markets, radio combinations, accessories, test configurations, functional acceptance criteria and retest triggers."
    },
    "H-RADIO-REGULATORY-001": {
        "domain": "RADIO_SPECTRUM_AND_REGIONAL_CONFIGURATION",
        "title": "Radio uses an unsupported regional band, channel or transmit-power configuration",
        "situation": "A software, driver, firmware or SKU configuration permits a radio mode that is not allowed or not approved for the selected market.",
        "initiators": "Incorrect regulatory-domain selection; missing country-code source; firmware/driver mismatch; permissive fallback; user-modified configuration; SKU/market mismatch; stale regulatory database.",
        "misuse": "Importing or flashing a different-region image, changing country settings to unlock channels, or using unsupported hotspot/AP modes.",
        "harm": "Potential unlawful spectrum use, harmful interference, market nonconformity or interruption of supported radio operation.",
        "documented": "RAD-009 requires Linux regulatory-framework enforcement; HW-125 requires documented Wi-Fi bands, modes and power states where Wi-Fi is selected. SAFE-022 requires market/date-specific RED applicability review.",
        "candidate": "Bind allowed radio capabilities to SKU/market and authenticated regulatory data; fail closed when required region/capability provenance is absent; prevent user-space policy from overriding lower-level restrictions; version-control driver, firmware and regulatory database.",
        "verification": "Test every supported SKU/market and radio mode against current regional channel/power rules using RF equipment and approved configurations; verify boot, roaming, AP/client concurrency, missing/invalid country data and firmware update/downgrade behavior.",
        "safe_state": "Disable or constrain modes whose regulatory authorization cannot be established; preserve only validated fallback connectivity and surface capability restrictions accurately.",
        "standards": "Market-specific spectrum rules, RED where applicable, and applicable EN/ETSI radio standards; applicability and current editions must be verified per market/date.",
        "owner": "Connectivity/RF software owner with regulatory, platform and QA reviewers",
        "review": "Select countries, radio SKU, supported bands/modes, source of regulatory state, fail-closed behavior, firmware provenance and lab evidence."
    },
}

ASSIGNMENTS = {
    "AUD-023": ["H-ACOUSTIC-001", "H-THERMAL-001"],
    "AUD-025": ["H-EMERGENCY-AUDIO-001"],
    "CAM-018": ["H-THERMAL-001"],
    "HW-060": ["H-RF-EXPOSURE-001"],
    "HW-061": ["H-THERMAL-001"],
    "HW-062": ["H-BATTERY-MECH-001"],
    "HW-090": ["H-BATTERY-MECH-001"],
    "HW-091": ["H-BATTERY-MECH-001"],
    "HW-093": ["H-BATTERY-MECH-001", "H-THERMAL-001"],
    "HW-096": ["H-THERMAL-001"],
    "HW-097": ["H-THERMAL-001"],
    "HW-098": ["H-MECHANICAL-001"],
    "HW-099": ["H-INGRESS-001"],
    "HW-100": ["H-INGRESS-001", "H-BATTERY-SERVICE-001"],
    "HW-105": ["H-MATERIALS-001"],
    "HW-107": ["H-ACOUSTIC-001", "H-INGRESS-001"],
    "HW-092": ["H-BATTERY-SERVICE-001"],
    "HW-123": ["H-RF-EXPOSURE-001", "H-EMC-COEXISTENCE-001"],
    "HW-125": ["H-RADIO-REGULATORY-001"],
    "RAD-009": ["H-RADIO-REGULATORY-001"],
    "RAD-017": ["H-RF-EXPOSURE-001", "H-EMC-COEXISTENCE-001"],
    "RAD-023": ["H-EMERGENCY-LOCATION-001"],
    "LOC-014": ["H-EMERGENCY-LOCATION-001"],
}

CSV_FIELDS = [
    "requirement_id", "source_spec", "requirement_definition", "candidate_phase",
    "source_candidate_owner_role", "hazard_ids", "hazard_titles", "hazard_domains",
    "hazardous_situations", "initiating_conditions", "foreseeable_misuse",
    "potential_harm", "documented_architecture_safeguards",
    "candidate_additional_safeguards", "verification_evidence_plan",
    "safe_state_or_abort", "candidate_standards_and_regulatory_references",
    "market_applicability", "risk_severity", "risk_likelihood",
    "residual_risk_status", "evidence_status", "review_state",
    "safety_review_owner_role", "required_human_review",
]


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def build_outputs() -> tuple[list[dict[str, str]], dict[str, object]]:
    source_rows = [
        row for row in read_csv(SOURCE)
        if row.get("review_lane") == "SAFETY_REGULATORY_PHYSICAL_REVIEW"
    ]
    actual_ids = {row["requirement_id"] for row in source_rows}
    if len(source_rows) != 23 or actual_ids != EXPECTED_REQUIREMENTS:
        raise ValueError("safety-lane source inventory mismatch")
    if set(ASSIGNMENTS) != EXPECTED_REQUIREMENTS:
        raise ValueError("hazard assignment inventory mismatch")

    output_rows: list[dict[str, str]] = []
    for source in source_rows:
        requirement_id = source["requirement_id"]
        hazard_ids = ASSIGNMENTS[requirement_id]
        selected = [HAZARDS[hazard_id] for hazard_id in hazard_ids]
        output_rows.append({
            "requirement_id": requirement_id,
            "source_spec": source["source_spec"],
            "requirement_definition": source["requirement_definition"],
            "candidate_phase": source["earliest_candidate_phase"],
            "source_candidate_owner_role": source["candidate_owner_role"],
            "hazard_ids": ";".join(hazard_ids),
            "hazard_titles": " || ".join(item["title"] for item in selected),
            "hazard_domains": ";".join(item["domain"] for item in selected),
            "hazardous_situations": " || ".join(item["situation"] for item in selected),
            "initiating_conditions": " || ".join(item["initiators"] for item in selected),
            "foreseeable_misuse": " || ".join(item["misuse"] for item in selected),
            "potential_harm": " || ".join(item["harm"] for item in selected),
            "documented_architecture_safeguards": " || ".join(item["documented"] for item in selected),
            "candidate_additional_safeguards": " || ".join(item["candidate"] for item in selected),
            "verification_evidence_plan": " || ".join(item["verification"] for item in selected),
            "safe_state_or_abort": " || ".join(item["safe_state"] for item in selected),
            "candidate_standards_and_regulatory_references": " || ".join(item["standards"] for item in selected),
            "market_applicability": "OPEN_BY_SKU_AND_LAUNCH_MARKET",
            "risk_severity": "UNASSESSED",
            "risk_likelihood": "UNASSESSED",
            "residual_risk_status": "UNASSESSED_NOT_ACCEPTED",
            "evidence_status": "DOCUMENTATION_ONLY_NO_VERIFICATION",
            "review_state": "UNREVIEWED_HAZARD_IDENTIFICATION",
            "safety_review_owner_role": " || ".join(dict.fromkeys(item["owner"] for item in selected)),
            "required_human_review": " || ".join(item["review"] for item in selected),
        })

    linked_hazards = []
    for hazard_id, hazard in HAZARDS.items():
        linked_ids = [req_id for req_id, hazard_ids in ASSIGNMENTS.items() if hazard_id in hazard_ids]
        if not linked_ids:
            raise ValueError(f"unreferenced hazard: {hazard_id}")
        linked_hazards.append({
            "hazard_id": hazard_id,
            **hazard,
            "requirement_ids": sorted(linked_ids),
            "severity": "UNASSESSED",
            "likelihood": "UNASSESSED",
            "residual_risk": "UNASSESSED_NOT_ACCEPTED",
            "status": "UNREVIEWED_HAZARD_IDENTIFICATION",
        })

    phase_counts = dict(sorted(Counter(row["candidate_phase"] for row in output_rows).items()))
    summary: dict[str, object] = {
        "schema_version": 1,
        "status": "PROPOSED_INITIAL_HAZARD_IDENTIFICATION_NOT_ASSESSED_OR_APPROVED",
        "prepared_on": "2026-12-31",
        "source_register": "tests/hardware-h1-control-gap-review.csv",
        "source_lane": "SAFETY_REGULATORY_PHYSICAL_REVIEW",
        "counts": {
            "source_requirements": len(output_rows),
            "hazard_scenarios": len(linked_hazards),
            "p1_candidate_board_or_later_requirements": phase_counts.get("P1_CANDIDATE_BOARD_OR_LATER", 0),
            "p3_production_qualification_requirements": phase_counts.get("P3_PRODUCTION_QUALIFICATION", 0),
            "requirements_with_unassessed_severity": sum(row["risk_severity"] == "UNASSESSED" for row in output_rows),
            "requirements_with_unassessed_likelihood": sum(row["risk_likelihood"] == "UNASSESSED" for row in output_rows),
        },
        "phase_counts": phase_counts,
        "hazards": linked_hazards,
        "requirement_routes": [
            {
                "requirement_id": row["requirement_id"],
                "source_spec": row["source_spec"],
                "hazard_ids": row["hazard_ids"].split(";"),
                "candidate_phase": row["candidate_phase"],
                "risk_severity": row["risk_severity"],
                "risk_likelihood": row["risk_likelihood"],
                "review_state": row["review_state"],
            }
            for row in output_rows
        ],
        "method": {
            "approach": "Preliminary hazard identification and assurance routing from explicit H1 safety-lane source requirements.",
            "risk_scoring": "No severity, likelihood, detectability, RPN or residual-risk score is assigned. Qualified reviewers must select and apply a documented risk method.",
            "coverage_limit": "This is not a complete system hazard analysis, FMEA/FMECA, fault tree, misuse analysis, legal applicability assessment or safety case.",
            "market_scope": "OPEN. Each SKU and launch market requires a date-specific legal/standards applicability review.",
        },
        "evidence_boundary": {
            "g0": "BLOCKED",
            "adr_0031": "PROPOSED",
            "p0": "NOT_STARTED",
            "implementation_or_test_evidence_claimed": False,
            "candidate_safeguards_are_implemented": False,
            "runtime_or_hardware_verification_performed": False,
            "battery_abuse_testing_authorized": False,
            "ip_rf_sar_emc_acoustic_or_safety_compliance_claim_authorized": False,
            "no_numeric_thresholds_invented": True,
            "all_risk_assessments_require_named_qualified_review": True,
        },
        "required_decisions": [
            "Name accountable Product Safety/Risk Authority and subsystem hazard owners, or record an approved unstaffed-risk disposition.",
            "Select target hardware, battery, radio SKU, accessories and launch markets before final applicability and limits are determined.",
            "Approve the risk method, severity/likelihood criteria, risk acceptance authority and escalation process.",
            "Convert approved hazards into controlled verification cases with exact configuration, acceptance criteria, facilities, calibration and evidence retention.",
            "Keep any unacceptable residual risk as a progression/release blocker.",
        ],
    }
    return output_rows, summary


def write_outputs() -> None:
    rows, summary = build_outputs()
    with CSV_OUTPUT.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=CSV_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    JSON_OUTPUT.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    write_outputs()
