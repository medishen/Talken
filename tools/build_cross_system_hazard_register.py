#!/usr/bin/env python3
"""Build a preliminary cross-system hazard interaction register for TALKEN."""
from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARENT_JSON = ROOT / "SPEC" / "product-safety-hazard-register.json"
CSV_OUTPUT = ROOT / "tests" / "cross-system-hazard-interaction-register.csv"
JSON_OUTPUT = ROOT / "SPEC" / "cross-system-hazard-register.json"

SCENARIOS: list[dict[str, object]] = [
    {
        "hazard_id": "XS-H-001",
        "title": "Concurrent workload thermal overload with a failed or stale thermal-control input",
        "interaction_domains": ["Battery/charger/PMIC", "SoC and modem/RF", "Camera/ISP", "Enclosure thermal path", "Thermal sensors", "Power Manager"],
        "chain": "Charging is active while cellular transmission, sustained camera/video and CPU/GPU work overlap; heat is coupled through the enclosure. A sensor, driver, control service or telemetry path is failed, stale, miscalibrated or unavailable, so software derating is late or absent.",
        "situation": "The integrated handset continues a high-power operating combination without a trustworthy view of component, cell or user-contact temperatures, potentially exceeding a selected component or product safety envelope.",
        "harm": "Potential battery damage, hot user-contact surfaces, fire/venting or loss of critical function. No severity or likelihood is assigned.",
        "parents": ["H-THERMAL-001", "H-BATTERY-MECH-001"],
        "requirements": ["SAFE-008", "SAFE-010", "SAFE-011", "PWR-010", "PWR-013", "PWR-021", "PWR-025", "CAM-018", "HW-061", "HW-093", "HW-096", "HW-097", "INTG-023", "INTG-025", "REL-031"],
        "architecture": "Thermal protection overrides performance/power preferences; charging derates or stops under worsening constraints; cell/pack protection remains independent of Linux; camera policy yields to thermal protection; sensor/control fault behavior must be defined.",
        "candidate": "Define a cross-subsystem thermal authority and dependency graph; validate sensor freshness, open/short/implausible readings and sensor-loss response; define hardware-backed limits and staged load shedding; ensure stale telemetry cannot authorize a high-power mode; define re-entry hysteresis and safe recovery from thermal faults.",
        "safe_state": "Constrain or stop charging and noncritical high-power loads according to the selected hardware design; notify the user; enter protective shutdown if required. Independent cell/pack protection remains effective. UI or app policy cannot override it.",
        "verification": "Instrument final-intent assembly under concurrent charge, weak-signal transmit, camera/video, CPU/GPU and display workloads; inject supported sensor/driver/service faults using approved fixtures; measure cell, component and contact surfaces; verify charger derating, camera degradation, shutdown and recovery behavior.",
        "owners": ["Power/thermal", "Battery/PMIC", "Hardware/mechanical", "RF/modem", "Camera", "QA/Product Safety"],
        "phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "scope": "OPEN_BY_SELECTED_COMPONENTS_AND_MARKET",
    },
    {
        "hazard_id": "XS-H-002",
        "title": "Charging remains unsafe when the host operating system is unavailable",
        "interaction_domains": ["USB-C/PD input", "Charger and PMIC", "Battery pack protection", "Boot/recovery", "Linux and Power Manager"],
        "chain": "The device is powered off, suspended, resetting, in recovery, boot-looping or suffering a userspace/kernel failure while external power remains connected or is reattached; a charge-control or telemetry dependency may be missing.",
        "situation": "The charger or power path relies on host software, stale configuration or unavailable telemetry to maintain a safe charge profile or terminate charging.",
        "harm": "Potential overcharge, overheating, cell damage or failure to maintain a safe power state. Independent hardware behavior is not yet demonstrated on selected hardware.",
        "parents": ["H-BATTERY-MECH-001", "H-THERMAL-001"],
        "requirements": ["SAFE-007", "SAFE-008", "PWR-012", "PWR-018", "PWR-025", "INTG-023", "INTG-024", "REL-024", "REL-031"],
        "architecture": "Battery protection and safe charge behavior must persist when the application processor is off, suspended, resetting, in recovery or unable to run userspace; charger/pack protection is not delegated to Power Manager.",
        "candidate": "Select charger/PMIC/pack architecture with autonomous safe charging, independent cell limits, fault response and watchdog/equivalent where supported; document which charging functions are valid in every power state; prevent recovery or boot policy from bypassing the hardware boundary.",
        "safe_state": "The charger must stop or constrain charging safely on invalid sensor, pack, input or control state using hardware-supported behavior; OS failure must not disable cell protection. Unknown pack data must not fall through to an unsafe default profile.",
        "verification": "On selected hardware, test powered-off charging, suspend, recovery, boot-loop, kernel/userspace loss, sensor disconnection, charger-control stall and input removal/reinsertion with approved test procedures; correlate hardware measurements with supplier limits.",
        "owners": ["Battery/charger/PMIC", "Power/thermal", "Boot/recovery", "Platform integration", "QA/Product Safety"],
        "phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "scope": "OPEN_BY_SELECTED_PACK_AND_CHARGER",
    },
    {
        "hazard_id": "XS-H-003",
        "title": "External power negotiation, system load and cell charging limits are inconsistently combined",
        "interaction_domains": ["USB-C connector/cable/accessory", "USB Power Delivery", "Charger", "PMIC/power path", "System rails", "Battery pack", "Thermal control"],
        "chain": "A source or cable changes capability, becomes unsupported or collapses while the device is charging and running system/radio loads; input negotiation, charger profile, power-path allocation and cell limits may use different or stale assumptions.",
        "situation": "The system allocates more input or charge current than the most restrictive source, cable, connector, charger, battery, thermal or system constraint permits, or assumes the negotiated USB-PD voltage is a cell charging voltage.",
        "harm": "Potential connector/charger heating, electrical stress, battery damage, brownout or data loss. No numeric power or temperature threshold is inferred.",
        "parents": ["H-BATTERY-MECH-001", "H-THERMAL-001"],
        "requirements": ["SAFE-008", "SAFE-010", "SAFE-011", "SAFE-027", "PWR-019", "PWR-020", "PWR-021", "PWR-025", "INTG-023", "REL-024", "REL-031"],
        "architecture": "USB-PD negotiation and battery charging are separate functions; power-path allocation accounts for system loads; input/charge current obeys the most restrictive applicable constraint; unsupported sources/cables must not exceed negotiated capability.",
        "candidate": "Define one authoritative constraint-combination contract across PD controller, charger, PMIC and Power Manager; specify behavior for renegotiation, cable/source loss, invalid accessory data and simultaneous peak loads; prevent policy values from exceeding hardware-enforced limits.",
        "safe_state": "Fall back to a safe supported input/charge mode or reject charging; reduce/stop charging when input or thermal capability falls; transition to battery power without data corruption under supported conditions.",
        "verification": "Test supported and unsupported source/cable profiles, attach/detach, renegotiation, source collapse and simultaneous system loads on selected hardware; measure input, connector, charger, battery and system-rail behavior using approved fixtures.",
        "owners": ["USB/power-path", "Battery/charger", "Power/thermal", "Mechanical/connector", "QA/Product Safety"],
        "phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "scope": "OPEN_BY_CHARGER_AND_MARKET",
    },
    {
        "hazard_id": "XS-H-004",
        "title": "Low-energy shutdown and power loss conflict with emergency communication and durable state",
        "interaction_domains": ["Battery/gauge/protection", "Power Manager", "Telephony/modem", "Audio path", "Storage and persistent services", "UX"],
        "chain": "Battery reserve is low or input power collapses during an emergency call, call setup, caller-location transfer or another critical state-changing operation; policy must choose between noncritical load shedding, call continuity and orderly shutdown while hardware protection may independently cut power.",
        "situation": "The software has no validated reserve/degradation policy for supported emergency communication and persistent operations, or it promises call continuity beyond the electrical capability of the selected hardware.",
        "harm": "Potential call termination, loss of emergency communication, corrupted persistent state or misleading user expectations. Network coverage and emergency service remain external dependencies.",
        "parents": ["H-EMERGENCY-AUDIO-001", "H-EMERGENCY-LOCATION-001", "H-BATTERY-MECH-001"],
        "requirements": ["PWR-009", "PWR-014", "PWR-018", "PWR-025", "AUD-025", "LOC-014", "RAD-023", "INTG-017", "REL-024", "REL-031"],
        "architecture": "Low-battery handling is staged; critical communication is prioritized where physically possible; noncritical work can be shed; the device must shut down before forced protection cutoff under supported operating conditions; no software fallback can overcome absent power or radio service.",
        "candidate": "Define state-aware reserve policy based on measured cell/load behavior; identify what work may be deferred or shed during call setup/active call; protect durable commit boundaries; communicate uncertainty and inability to complete a call honestly; never defer hardware protection for call continuity.",
        "safe_state": "Hardware protection wins. Before cutoff, shed noncritical loads and perform a controlled shutdown when safe; preserve only validated critical functionality within the remaining power envelope. Never claim emergency availability when battery or radio capability is unavailable.",
        "verification": "On approved test equipment, exercise low-reserve transitions during call setup/active call, audio routing, location transfer, persistent writes and input loss; verify no policy bypasses hardware cutoff and that user status, data integrity and terminal outcome are accurate.",
        "owners": ["Power/thermal", "Battery hardware", "Telephony/modem", "Storage/reliability", "UX", "QA/Product Safety"],
        "phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "scope": "OPEN_BY_BATTERY_AND_OPERATOR_PROFILE",
    },
    {
        "hazard_id": "XS-H-005",
        "title": "Emergency call audio is lost across modem, host audio, accessory and power-state transitions",
        "interaction_domains": ["Telephony/modem call state", "Audio Policy Service", "PipeWire/WirePlumber", "Codec/amplifier/microphone", "Bluetooth/wired accessories", "Power/thermal and suspend"],
        "chain": "An emergency call starts or remains active while PipeWire/WirePlumber restarts, the modem audio path changes, a headset disconnects, suspend/resume occurs, or thermal/low-battery policy reduces media activity; independent owners may disagree about call state or selected route.",
        "situation": "The call control plane remains connected but two-way audio is unavailable, muted, routed to an unusable endpoint or silently degraded, with no validated fallback.",
        "harm": "Delayed or failed communication with emergency services. The effect depends on modem, operator, accessory and physical audio hardware.",
        "parents": ["H-EMERGENCY-AUDIO-001", "H-ACOUSTIC-001"],
        "requirements": ["AUD-025", "SRV-007", "SRV-013", "SRV-018", "SRV-029", "SRV-030", "SRV-031", "SRV-038", "INTG-017", "INTG-020", "PWR-013", "REL-018", "REL-019"],
        "architecture": "Telephony Service owns modem call state; Audio Policy owns host routing; call continuity outranks ordinary media power saving; Bluetooth disconnect should fall back to a validated local route; optional app/media failures must not cascade into critical services.",
        "candidate": "Specify a cross-service emergency-call state/route contract, including generation IDs, stale-event rejection, restart reconciliation, route confirmation, validated built-in fallback, microphone/speaker fault reporting and user-visible failure state. Keep emergency audio independent of optional app services.",
        "safe_state": "Attempt only validated primary/fallback routes; make unavailable or degraded two-way audio explicit; do not silently claim usable call audio. Hardware thermal/overcurrent protection remains authoritative even during calls.",
        "verification": "Use approved operator/lab call arrangements; exercise accessory disconnect, audio service restart, modem audio loss, suspend/resume, route changes, low-energy and thermal transitions; verify two-way intelligibility and honest UX. Never place casual live emergency calls.",
        "owners": ["Telephony/modem", "Audio", "Bluetooth/accessories", "Power/thermal", "UX", "QA/operator integration"],
        "phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "scope": "OPEN_BY_MODEM_OPERATOR_AND_AUDIO_SKU",
    },
    {
        "hazard_id": "XS-H-006",
        "title": "Emergency caller-location is blocked by ordinary privacy, lifecycle or power policy, or stale data is reused",
        "interaction_domains": ["Telephony/modem", "Location Service/GNSS", "Permission Broker and BFU/AFU", "Power Manager/suspend", "Operator/emergency-service integration"],
        "chain": "An emergency call requests caller location while the owner is locked/BFU, ordinary app permission is denied, GNSS is suspended or unavailable, a provider restarts, or an old fix remains cached; the trusted emergency path and app location path may be incorrectly coupled.",
        "situation": "Emergency location is omitted, delayed, incorrect or stale, or the call is incorrectly blocked by ordinary application permission/lifecycle state.",
        "harm": "Emergency responders may be delayed or directed to an incorrect location; exact obligations and performance depend on the market, modem, network and emergency-service integration.",
        "parents": ["H-EMERGENCY-LOCATION-001"],
        "requirements": ["SAFE-001", "SAFE-002", "SAFE-004", "SAFE-005", "LOC-013", "LOC-014", "LOC-015", "SEC-024", "SRV-024", "SRV-040", "SRV-042", "SRV-044", "PWR-007", "PWR-014", "PWR-017", "INTG-017", "INTG-022"],
        "architecture": "Emergency caller-location is a trusted Telephony/Location capability independent of ordinary app permission, app lifecycle and owner-unlocked data; source, age, validity, accuracy and fallback must be explicit; stale data must not be presented as current.",
        "candidate": "Define a separate emergency request/API and trust boundary; preserve call establishment separately from optional location; define provider wake policy, freshness/uncertainty criteria and market/operator fallback; reject stale coordinates and expose provenance to trusted telephony integration only.",
        "safe_state": "Do not fabricate or silently reuse stale location. Mark location unavailable/degraded and use only a validated operator fallback; do not let an ordinary app permission block emergency call establishment.",
        "verification": "With authorized operator/test facilities, validate BFU/AFU, locked owner, ordinary app denial, GNSS unavailable, stale fix, provider restart, suspend/resume, cold start and fallback; record reference location, uncertainty, source and exact modem/operator configuration.",
        "owners": ["Telephony/modem", "Location/GNSS", "Security/identity", "Power/thermal", "Regulatory/operator integration", "QA"],
        "phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "scope": "OPEN_BY_LAUNCH_MARKET_AND_OPERATOR",
    },
    {
        "hazard_id": "XS-H-007",
        "title": "Radio, RF-exposure or regional restrictions drift across modem firmware, host software and SKU configuration",
        "interaction_domains": ["Modem/baseband firmware", "Wi-Fi/BT radio firmware and drivers", "Regulatory database/policy", "SKU and market identity", "Antenna/enclosure/accessories", "Signed update and rollback"],
        "chain": "A host image, modem/radio firmware, regulatory configuration, SKU identity or enclosure/antenna revision is independently updated, rolled back or provisioned; their compatibility and approved RF assumptions no longer match.",
        "situation": "The device enables an unsupported band/channel/power or simultaneous-radio combination, or operates using an RF exposure/EMC assessment that no longer represents the actual host configuration.",
        "harm": "Potential RF exposure nonconformity, harmful interference, market nonconformity or radio service loss; no RF safety conclusion is made here.",
        "parents": ["H-RF-EXPOSURE-001", "H-EMC-COEXISTENCE-001", "H-RADIO-REGULATORY-001"],
        "requirements": ["SAFE-014", "SAFE-015", "SAFE-016", "SAFE-022", "SAFE-029", "SAFE-032", "RAD-009", "RAD-017", "SRV-027", "INTG-003", "INTG-012", "INTG-018", "INTG-027", "SEC-005", "REL-027"],
        "architecture": "Radio and firmware configuration require an authenticated update process; regional restrictions are enforced below ordinary UI; RF/SAR/EMC evidence must match the final integrated host, antenna, firmware, market and simultaneous-transmit configuration; rollback must respect compatibility and anti-rollback.",
        "candidate": "Maintain a signed compatibility manifest binding hardware/SKU, antenna/enclosure revision, modem and radio firmware, regulatory profile, allowed bands/power, simultaneous radio modes and evidence IDs; reject unsupported combinations and trigger requalification on relevant changes.",
        "safe_state": "Fail closed for radio modes whose market/firmware/SKU authorization cannot be established; use only validated configurations and block affected market release until matched evidence is restored.",
        "verification": "Test supported update/rollback combinations, missing/invalid regulatory data, variant mismatch, radio firmware downgrade, enclosure/antenna changes and simultaneous-transmit profiles against exact market requirements; use qualified RF/EMC facilities for physical claims.",
        "owners": ["RF/regulatory", "Modem/radio firmware", "Platform release", "Hardware/SKU configuration", "Security", "QA"],
        "phase": "P3_PRODUCTION_QUALIFICATION",
        "scope": "OPEN_BY_RADIO_SKU_AND_MARKET",
    },
    {
        "hazard_id": "XS-H-008",
        "title": "Interrupted system update or recovery produces an inconsistent safety-critical platform state",
        "interaction_domains": ["Bootloader and A/B OS slots", "RAUC/update coordinator", "Modem/radio firmware", "Power and charging", "Persistent configuration/data", "Recovery and anti-rollback"],
        "chain": "Power is interrupted or a component update fails during image installation, slot activation, modem firmware update, configuration migration or rollback; OS slots may roll back while mutable data or independently updated firmware does not.",
        "situation": "The device boots or resumes with a host image, modem firmware, thermal/power policy, regulatory profile or persistent schema combination that is individually authentic but not mutually compatible.",
        "harm": "Potential loss of safe charging/thermal/radio behavior, unavailable critical communication, data corruption or trust-policy failure.",
        "parents": ["H-THERMAL-001", "H-RADIO-REGULATORY-001", "H-EMERGENCY-AUDIO-001"],
        "requirements": ["SAFE-029", "SAFE-032", "SAFE-035", "SRV-027", "INTG-012", "INTG-027", "SEC-005", "REL-024", "REL-025", "REL-026", "REL-027", "REL-031"],
        "architecture": "Updates are authenticated; RAUC A/B mark-good follows a critical-health gate; rollback must account for firmware, mutable data, schema compatibility and anti-rollback; power interruption is included at declared transaction boundaries; independent battery protection is not an OS feature.",
        "candidate": "Define a release compatibility contract for OS, modem/radio firmware, power/thermal configuration and regulatory data; sequence updates with explicit commit/rollback boundaries; reject incompatible slot/firmware pairs; retain a known-good recovery path and report uncertain component state.",
        "safe_state": "Do not mark an unverified candidate slot good or activate an incompatible radio/power configuration; enter authenticated recovery or revert to a known-compatible state; hardware protection remains independent throughout.",
        "verification": "On approved development hardware after gates, inject controlled power loss at each update/slot/firmware transaction boundary; exercise rollback, anti-rollback, component version mismatch and post-boot health checks; retain exact artifact/firmware/config manifests.",
        "owners": ["Boot/update", "Platform release", "Modem/radio vendor integration", "Power/thermal", "Storage/reliability", "Security", "QA"],
        "phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "scope": "OPEN_BY_BOOT_AND_FIRMWARE_ARCHITECTURE",
    },
    {
        "hazard_id": "XS-H-009",
        "title": "A repair or component replacement invalidates several coupled safety assumptions",
        "interaction_domains": ["Battery/pack and connector", "Enclosure/seals/adhesives", "Thermal interfaces/sensors", "Antenna/RF path", "Audio ports", "Calibration and service software"],
        "chain": "Battery, enclosure, display, antenna, acoustic membrane, connector or thermal interface is removed/replaced; uncontrolled heat, force, solvent, adhesive, torque or seal reuse changes adjacent components, clearances, antenna tuning, thermal resistance or sensor calibration.",
        "situation": "A repair is treated as a local part swap even though it changes multiple safety-relevant interfaces, and the device returns to service without required compatibility checks or requalification.",
        "harm": "Potential battery damage, thermal issue, RF nonconformity, ingress, loss of emergency audio or latent electrical/mechanical failure.",
        "parents": ["H-BATTERY-SERVICE-001", "H-BATTERY-MECH-001", "H-THERMAL-001", "H-INGRESS-001", "H-RF-EXPOSURE-001", "H-ACOUSTIC-001"],
        "requirements": ["SAFE-012", "SAFE-013", "SAFE-018", "SAFE-032", "SAFE-034", "HW-091", "HW-092", "HW-100", "HW-102", "HW-105", "INTG-003", "INTG-018", "INTG-020", "INTG-024", "INTG-025"],
        "architecture": "Service instructions must protect cell, flex/antenna cables, seals, thermal interfaces and calibration; battery service model is market-dependent; post-repair integrity and traceability are required; cell-level repair is not assumed to be a user operation.",
        "candidate": "Define a service dependency map and approved part/revision matrix; specify isolation, tool, heat/adhesive, seal and torque rules; require targeted post-repair checks for battery ID/protection, thermal sensing, antenna/RF, acoustic path, ingress and calibration according to the changed assembly.",
        "safe_state": "Keep the device out of service or restrict affected functions when part identity, protection, sealing, calibration or critical assembly status is uncertain; quarantine suspected damaged packs; return to service only after required checks.",
        "verification": "Run representative service/reassembly cycles on target assemblies; inspect adjacent components; validate post-repair battery, thermal, RF, acoustic, ingress and functional evidence; bind results to exact replaced parts and enclosure revisions.",
        "owners": ["Serviceability/mechanical", "Battery/power", "Thermal", "RF/antenna", "Audio", "Manufacturing/QA"],
        "phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "scope": "OPEN_BY_REPAIR_MODEL_AND_MARKET",
    },
    {
        "hazard_id": "XS-H-010",
        "title": "Manufacturing or provisioning binds the wrong component, firmware, calibration or market profile to a device",
        "interaction_domains": ["BOM and supplier traceability", "Factory provisioning", "Board/pack/antenna identity", "Firmware and calibration", "SKU/market configuration", "Release evidence and labels"],
        "chain": "A production unit receives a substitute or wrong-revision battery, board, antenna, modem firmware, calibration file, regulatory profile or accessory bundle; station data or release manifest does not detect the mismatch.",
        "situation": "The shipped device differs from the configuration used for battery, thermal, RF, EMC, acoustic or regulatory verification, while software identity or labels imply that evidence applies.",
        "harm": "Potential unsafe charging/thermal behavior, RF/EMC nonconformity, degraded emergency capability or unsupported user safety claims.",
        "parents": ["H-BATTERY-MECH-001", "H-THERMAL-001", "H-RF-EXPOSURE-001", "H-EMC-COEXISTENCE-001", "H-RADIO-REGULATORY-001", "H-MATERIALS-001"],
        "requirements": ["SAFE-002", "SAFE-018", "SAFE-019", "SAFE-029", "SAFE-030", "SAFE-031", "SAFE-032", "SAFE-035", "INTG-003", "INTG-012", "INTG-023", "INTG-027", "PROT-017", "PROT-024"],
        "architecture": "Technical documentation and evidence must match released hardware, firmware and accessories; manufacturing records trace product/part/firmware/calibration; component/supplier changes trigger impact review; candidate selection needs exact-revision evidence.",
        "candidate": "Create a serialized configuration identity linking SKU/market, board/PMIC/charger/pack, antenna/enclosure, modem/radio firmware, calibration set, OS release, approved accessories and evidence set; validate at provisioning and final test; block shipment for unresolved mismatch.",
        "safe_state": "Quarantine units whose identity or critical part/firmware/calibration provenance cannot be established; do not apply a generic profile or reuse another variant's approval evidence.",
        "verification": "Challenge factory station and provisioning with wrong-part/revision, missing calibration, stale manifest and wrong-market profile scenarios; audit serialized records, label/config consistency and final-test artifacts; sample production traceability.",
        "owners": ["Manufacturing/provisioning", "Supply chain", "Platform release", "RF/regulatory", "Battery/thermal", "Quality"],
        "phase": "P3_PRODUCTION_QUALIFICATION",
        "scope": "OPEN_BY_MANUFACTURING_MODEL_AND_MARKET",
    },
    {
        "hazard_id": "XS-H-011",
        "title": "Retry storms, wake locks or orphaned device activity create sustained drain and thermal load",
        "interaction_domains": ["systemd/service supervision", "D-Bus clients and providers", "Power Manager", "Modem/Wi-Fi/Bluetooth/GNSS", "Camera/audio peripherals", "Diagnostics"],
        "chain": "A provider or service fails; clients retry, scan, reconnect or retain wake/power references without bounded backoff or cleanup; diagnostic logging may also amplify work. Optional workloads keep radios or peripherals active and prevent expected suspend.",
        "situation": "A recoverable subsystem fault becomes a device-wide energy drain or persistent high-power state, potentially consuming shutdown reserve or producing sustained thermal stress and degrading critical services.",
        "harm": "Potential hot surface, depleted battery, unexpected shutdown, loss of critical communication or reduced device reliability.",
        "parents": ["H-THERMAL-001", "H-EMERGENCY-AUDIO-001", "H-EMERGENCY-LOCATION-001"],
        "requirements": ["PWR-007", "PWR-008", "PWR-009", "PWR-013", "PWR-014", "SRV-007", "SRV-018", "REL-008", "REL-009", "REL-010", "REL-018", "REL-019", "REL-030", "REL-031"],
        "architecture": "Retries and wake sources are bounded; optional provider failures are isolated; a circuit breaker must not silently block emergency or safety paths; diagnostic failure cannot block essential service operation; no radio remains active solely because an app process exists.",
        "candidate": "Require end-to-end budgets for retry rate, active power references, wake duration and recovery attempts; make resource leases revocable/expiring; reconcile ownership after restart; isolate optional retry domains from telephony/safety paths; expose degraded states without repeated full-power probing.",
        "safe_state": "Stop or back off optional scanning/capture/retry activity, release orphaned power references and surface degraded state; preserve validated emergency/safety paths; transition to the defined low-energy behavior when reserve is exhausted.",
        "verification": "Inject provider loss, service crash, D-Bus owner change, malformed state, accessory disconnect and exporter failure; measure wake count, radio activity, current and temperature; prove bounded retries, lease cleanup and critical-service isolation.",
        "owners": ["Reliability/platform services", "Power Manager", "Connectivity/telephony", "Camera/audio/location", "Observability", "QA"],
        "phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "scope": "OPEN_BY_SELECTED_SERVICE_AND_HARDWARE_SET",
    },
    {
        "hazard_id": "XS-H-012",
        "title": "Safety state or warning becomes stale, invisible or misleading across service, UI and diagnostics boundaries",
        "interaction_domains": ["Power/thermal/battery services", "Telephony and radio state", "Camera/audio active-use state", "System shell and accessibility", "BFU/AFU privacy", "Diagnostics and event storage"],
        "chain": "A safety-relevant service changes state or restarts while the shell is locked, localized or inaccessible; an indicator is driven from cached UI state, an event is lost, or privacy redaction removes all useful fault context; exporter/storage failure occurs.",
        "situation": "The owner or service operator receives no warning, a stale 'safe/normal' indication, or an inaccessible/misleading message while the authoritative subsystem is degraded or protecting the device.",
        "harm": "The user may continue an unsafe action, misunderstand an emergency-call/audio/location limitation, or fail to seek service; privacy exposure is also possible if diagnostics retain excessive personal data.",
        "parents": ["H-THERMAL-001", "H-EMERGENCY-AUDIO-001", "H-EMERGENCY-LOCATION-001", "H-BATTERY-SERVICE-001"],
        "requirements": ["SAFE-004", "SAFE-005", "SAFE-017", "SAFE-030", "SEC-020", "SRV-007", "SRV-019", "SRV-028", "REL-005", "REL-020", "REL-030"],
        "architecture": "Domain services remain authoritative for actual resource and fault state; UI must not act as enforcement authority; indicators must not silently clear when source state disappears; warnings should be accessible/multimodal; diagnostics are minimized and their failure must not block service operations.",
        "candidate": "Use typed authoritative safety/degraded states with freshness and source identity; reconcile after restart rather than treating missing events as safe; define accessible/localizable warning paths for BFU/AFU and active-use conditions; store minimized non-payload event codes separately from personal diagnostics; do not make protective action depend on the shell or exporter.",
        "safe_state": "Protective subsystem action proceeds regardless of UI/log availability; show 'unknown/degraded' rather than normal when authoritative state is unavailable; never expose owner content or precise location merely to improve diagnostics.",
        "verification": "Inject service restart, missed/late signals, stale cache, localization/RTL, screen-reader use, lock/BFU states, full/read-only diagnostics storage and exporter failure; verify protective action is unchanged, user messaging is accurate and no prohibited payload is logged.",
        "owners": ["Power/thermal and subsystem owners", "System shell/accessibility", "Security/privacy", "Observability", "Reliability", "QA/Product Safety"],
        "phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "scope": "OPEN_BY_UI_LANGUAGE_AND_PRODUCT_CONFIGURATION",
    },
]

CSV_FIELDS = [
    "hazard_id", "title", "interaction_domains", "linked_hazard_ids",
    "requirement_refs", "candidate_phase", "scope",
    "initiating_failure_chain", "hazardous_situation", "potential_harm",
    "documented_architecture_controls", "candidate_cross_system_controls",
    "expected_safe_state", "verification_evidence_plan", "owner_roles",
    "severity", "likelihood", "residual_risk", "evidence_status", "review_state",
]


def build_outputs() -> tuple[list[dict[str, str]], dict[str, object]]:
    parent = json.loads(PARENT_JSON.read_text(encoding="utf-8"))
    parent_ids = {item["hazard_id"] for item in parent["hazards"]}
    rows: list[dict[str, str]] = []
    hazards: list[dict[str, object]] = []
    seen: set[str] = set()
    for item in SCENARIOS:
        hazard_id = str(item["hazard_id"])
        if hazard_id in seen:
            raise ValueError(f"duplicate cross-system hazard: {hazard_id}")
        seen.add(hazard_id)
        linked = list(item["parents"])
        if not linked or not set(linked).issubset(parent_ids):
            raise ValueError(f"unknown parent hazard link for {hazard_id}")
        phase = str(item["phase"])
        if phase not in {"P1_CANDIDATE_BOARD_OR_LATER", "P3_PRODUCTION_QUALIFICATION"}:
            raise ValueError(f"invalid candidate phase for {hazard_id}")
        row = {
            "hazard_id": hazard_id,
            "title": str(item["title"]),
            "interaction_domains": ";".join(item["interaction_domains"]),
            "linked_hazard_ids": ";".join(linked),
            "requirement_refs": ";".join(item["requirements"]),
            "candidate_phase": phase,
            "scope": str(item["scope"]),
            "initiating_failure_chain": str(item["chain"]),
            "hazardous_situation": str(item["situation"]),
            "potential_harm": str(item["harm"]),
            "documented_architecture_controls": str(item["architecture"]),
            "candidate_cross_system_controls": str(item["candidate"]),
            "expected_safe_state": str(item["safe_state"]),
            "verification_evidence_plan": str(item["verification"]),
            "owner_roles": ";".join(item["owners"]),
            "severity": "UNASSESSED",
            "likelihood": "UNASSESSED",
            "residual_risk": "UNASSESSED_NOT_ACCEPTED",
            "evidence_status": "DOCUMENTATION_ONLY_NO_VERIFICATION",
            "review_state": "UNREVIEWED_CROSS_SYSTEM_INTERACTION",
        }
        rows.append(row)
        hazards.append({
            "hazard_id": hazard_id,
            "title": str(item["title"]),
            "interaction_domains": list(item["interaction_domains"]),
            "linked_hazard_ids": linked,
            "requirement_refs": list(item["requirements"]),
            "candidate_phase": phase,
            "scope": str(item["scope"]),
            "severity": "UNASSESSED",
            "likelihood": "UNASSESSED",
            "residual_risk": "UNASSESSED_NOT_ACCEPTED",
            "review_state": "UNREVIEWED_CROSS_SYSTEM_INTERACTION",
        })

    phase_counts = dict(sorted(Counter(row["candidate_phase"] for row in rows).items()))
    summary: dict[str, object] = {
        "schema_version": 1,
        "status": "PROPOSED_CROSS_SYSTEM_HAZARD_IDENTIFICATION_NOT_ASSESSED_OR_APPROVED",
        "prepared_on": "2026-12-31",
        "parent_register": "SPEC/product-safety-hazard-register.json",
        "counts": {
            "cross_system_scenarios": len(rows),
            "linked_parent_hazard_ids": len({p for h in SCENARIOS for p in h["parents"]}),
            "requirements_with_unassessed_severity": len(rows),
            "requirements_with_unassessed_likelihood": len(rows),
        },
        "phase_counts": phase_counts,
        "hazards": hazards,
        "method": {
            "approach": "System-interaction hazard identification across power/thermal, charging, telephony, audio, location, radio, updates, service, manufacturing, reliability, UX and diagnostics.",
            "non_duplication": "Each cross-system scenario links to one or more subsystem-level parent hazard IDs; it is an interaction extension, not a second severity count or a replacement for the parent register.",
            "risk_scoring": "No severity, likelihood, detectability, RPN or residual-risk score is assigned. A qualified Product Safety/Risk Authority must approve a risk method before assessment.",
            "scope_limit": "This is a preliminary interaction review, not a complete system hazard analysis, fault tree, FMEA/FMECA, safety case, market assessment or conformity determination.",
            "market_scope": "OPEN by SKU, launch market, operator, accessories and manufacturing model.",
        },
        "evidence_boundary": {
            "g0": "BLOCKED",
            "adr_0031": "PROPOSED",
            "p0": "NOT_STARTED",
            "implementation_or_test_evidence_claimed": False,
            "candidate_controls_are_implemented": False,
            "runtime_or_hardware_verification_performed": False,
            "safety_or_compliance_claim_authorized": False,
            "numeric_thresholds_invented": False,
            "battery_abuse_testing_authorized": False,
        },
        "required_decisions": [
            "Review the 12 interaction scenarios with the accountable Product Safety/Risk Authority and named subsystem owners.",
            "Validate common-mode dependencies, single points of failure, shared sensors, power rails, buses, firmware and service-process assumptions against the selected architecture and hardware.",
            "Approve cross-system priority rules for thermal protection, charger behavior, emergency call/audio/location, low-battery shutdown and safe recovery.",
            "Create signed release/SKU/part/firmware/calibration compatibility and requalification rules.",
            "Turn approved interactions into controlled verification cases and evidence packages after the relevant project gate.",
        ],
    }
    return rows, summary


def write_outputs() -> None:
    rows, summary = build_outputs()
    with CSV_OUTPUT.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=CSV_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    JSON_OUTPUT.write_text(
        json.dumps(summary, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    write_outputs()
