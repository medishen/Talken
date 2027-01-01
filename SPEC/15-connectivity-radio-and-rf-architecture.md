# 15 — Connectivity, Radio and RF Architecture

> **Status:** Draft  
> **Architecture maturity:** Multi-radio responsibility boundaries and trust model proposed; supported capabilities, regional bands, module choices, antenna layout, RF front-end, and certifications remain OPEN  
> **Related decision:** [ADR-0012 — Brokered Multi-Radio Architecture and Baseband Isolation](decisions/ADR-0012-brokered-radio-and-baseband-isolation.md)

## 1. Purpose

This document defines the architecture for TALKEN's external and local wireless connectivity, cellular communications, SIM/eSIM identity, radio-frequency (RF) hardware, antennas, coexistence, network policy, privacy, and regulatory validation.

The architecture covers:

- Cellular radio and modem/baseband.
- Physical SIM and embedded UICC (eSIM).
- Wi-Fi.
- Bluetooth Classic and Bluetooth Low Energy.
- Global Navigation Satellite System (GNSS) and location providers.
- Near Field Communication (NFC).
- RF front-end, antennas, matching/tuning, diversity, and coexistence.
- Network routing, radio policy, power states, security, and diagnostics.
- Regional/operator requirements and radio-equipment regulatory evidence.

It extends, rather than replaces, the cellular and connectivity responsibilities already defined in [04 — Hardware Architecture](04-hardware-architecture.md), the Connectivity and Telephony services in [10 — System Services Architecture](10-system-services-architecture.md), and the power, privacy, security, and mechanical architectures.

## 2. Goals

The connectivity architecture MUST support:

1. Reliable communication in the target markets and on the target operators.
2. A clear boundary between cellular voice/telephony, packet-data connectivity, and other radio technologies.
3. Secure handling of subscriber identity, eSIM profiles, device identifiers, network credentials, and location.
4. Predictable connectivity behavior during screen-off, suspend, low-power, thermal-protection, BFU/AFU, and emergency states.
5. Regional radio compliance and protection against harmful interference.
6. Replaceable hardware and modem vendors behind stable product-level interfaces where technically practical.
7. Evidence-based decisions about supported bands, radio combinations, coverage, throughput, latency, energy, and RF exposure.
8. No dependency on an installable third-party application for essential telephony or emergency-call behavior.

The design MUST preserve TALKEN's priorities of simplicity, good industrial design, low energy use, and strong control over the system. Radios MUST NOT be included merely because a commercial phone commonly has them; each capability needs a use case, product priority, power budget, security boundary, and validation plan.

## 3. Scope and non-goals

In scope:

- Modem/baseband and application-processor boundary.
- RF transceiver/front-end/antenna integration.
- Regional and operator capability matrix.
- Voice, SMS, data, roaming, emergency services, and cellular lifecycle.
- SIM/eSIM profile ownership and identity privacy.
- Wi-Fi, Bluetooth, GNSS, and NFC provider interfaces.
- Coexistence and concurrent-radio workloads.
- Network selection, routing, airplane mode, radio power policy, and wake behavior.
- Regulatory, operator, RF, SAR/exposure, EMC, and interoperability evidence.

Not selected:

- Cellular generations, LTE/NR bands, bandwidth combinations, MIMO order, or carrier aggregation configuration.
- Modem vendor, modem module, baseband architecture, host transport, or firmware.
- Physical SIM tray, eSIM-only, removable eUICC, or dual-SIM topology.
- Wi-Fi generation, bands, channel widths, client/AP/concurrent modes, or hotspot support.
- Bluetooth Core version, profiles, codecs, and LE Audio feature set.
- GNSS constellations, augmentation systems, antenna, and receiver.
- NFC inclusion, use cases, secure element, payment support, or certification.
- Antenna count, location, type, tuner, PA/LNA/filter architecture, and RF front-end vendor.
- Market-specific certification path and exact test limits.

## 4. Inherited architecture and ownership boundaries

The following decisions already exist and are not re-selected here:

- Linux is the operating-system kernel baseline.
- NetworkManager is the connection-management backend behind the TALKEN Connectivity Service.
- ModemManager is the cellular modem abstraction behind the TALKEN Telephony Service; vendor-specific interfaces remain encapsulated.
- The Telephony Service owns modem lifecycle, SIM state, registration state, and active call sessions.
- The Messaging Service owns durable SMS/MMS records.
- The Connectivity Service owns normalized packet-data and network-connection state, not contacts, messages, or call records.
- The Location Service owns location-provider integration and permissions.
- Applications use permitted portals and narrow TALKEN APIs rather than privileged system-bus or raw hardware access.
- Device, owner, subscriber/SIM, system-service, and application identities are separate.
- Sensitive identifiers such as IMEI, IMSI, ICCID, EID, and device serials are not general application identifiers.
- Power Manager owns product-level radio power policy, coordinated with Linux runtime PM and suspend.
- The mechanical architecture owns physical packaging, RF keep-outs, antenna windows, grounding, and enclosure/hand interaction.

See [10 — System Services Architecture](10-system-services-architecture.md), [08 — Data and Identity Architecture](08-data-and-identity-architecture.md), [06 — Power Architecture](06-power-architecture.md), and [13 — Mechanical and Industrial Design Architecture](13-mechanical-and-industrial-design-architecture.md).

## 5. Logical multi-radio architecture

The project SHOULD treat the physical radios as separate capability domains even when they share one combo chip, antenna assembly, RF transceiver, or firmware.

| Capability | Product-level owner | Linux/backend candidate | Main responsibility |
|---|---|---|---|
| Cellular modem and SIM | Telephony Service | ModemManager plus vendor adapter | Registration, SIM, calls, SMS transport, modem lifecycle |
| Cellular packet data | Connectivity Service | NetworkManager and modem backend | Data connection, routing, selection, handover |
| Wi-Fi | Connectivity Service | NetworkManager over cfg80211/nl80211; supplicant backend OPEN | WLAN scan, association, authentication, client/AP policy |
| Bluetooth | Bluetooth system integration/service | BlueZ; PipeWire/WirePlumber for audio integration | Pairing, device trust, profiles, accessory connections |
| GNSS | Location Service | Modem-integrated or dedicated GNSS provider; Linux GNSS interface where supported | Position fixes, provider metadata, power and privacy |
| NFC | NFC Service / trusted broker | Linux NFC subsystem where supported | Discovery, tag/proximity, controlled secure-element flows |
| Radio power policy | Power Manager and Connectivity policy | Linux rfkill/runtime PM and device-specific controls | Radio states, sleep, wake, low-power behavior |
| RF/antenna hardware | Hardware platform | Kernel drivers, modem firmware, RF controls | Transmit/receive, filters, switches, antenna tuning, coexistence |

This table defines logical ownership, not a promise that every capability is included in v1. The product-scope decisions in Issue #22 remain authoritative until explicitly resolved.

### 5.1 Control plane and data plane

The control plane manages radio state, credentials, device registration, network selection, connection state, and policy. It is exposed to trusted services through versioned APIs.

The data plane carries IP packets, voice/media streams, GNSS measurements, NFC exchanges, and other protocol payloads.

- Applications MUST NOT access privileged radio-control APIs.
- Applications MUST NOT access modem AT/QMI/MBIM/vendor control ports, raw HCI, raw NFC device nodes, or RF tuning interfaces.
- Application network traffic is governed by the application platform and firewall policy; access to NetworkManager's privileged control plane remains restricted.
- A system service MUST NOT treat payloads received from a modem, access point, Bluetooth accessory, GNSS provider, or NFC target as trusted merely because they arrive through a supported driver.

### 5.2 Radio state coordination

The platform MUST maintain one product-level view of radio availability, airplane mode, hardware-disabled state, software-disabled state, and degraded conditions.

Airplane mode MUST coordinate the radios that the product defines as radios subject to airplane-mode policy. The exact user controls, exceptions, and whether Wi-Fi or Bluetooth may be re-enabled independently remain OPEN, subject to aviation, regulatory, and product requirements.

The state model MUST distinguish:
- Hardware kill / rfkill state.
- User-requested radio state.
- Policy-imposed radio restriction.
- Regulatory or firmware-imposed restriction.
- Modem registration and network availability.
- Data connectivity state.
- Radio fault or unavailable state.

A control that says "off" MUST NOT be displayed when the relevant hardware remains active for a documented function. The UI MUST report confirmed state and distinguish request-pending, failed, and unavailable transitions.

## 6. Cellular subsystem

### 6.1 Modem and baseband boundary

The modem/baseband MUST be treated as a separately managed trust and failure domain even if physically integrated with the application processor.

The modem may execute vendor-controlled firmware and may expose host interfaces such as USB, PCIe, UART, shared memory, SDIO, or other platform-specific transports. The actual interface remains OPEN until a candidate SoC/modem is selected.

The host platform MUST:
- Restrict modem control and data channels to dedicated privileged components.
- Keep vendor-specific command protocols behind ModemManager and the TALKEN Telephony/Connectivity adapters.
- Parse all modem-provided data as untrusted input.
- Bound message sizes, timeouts, retries, and state transitions.
- Define reset, power-cycle, crash, watchdog, and recovery behavior.
- Prevent the modem from accessing arbitrary application memory or privileged Linux services beyond explicitly designed interfaces.
- Document DMA/IOMMU isolation where the selected platform and transport support it.
- Treat modem-created network interfaces as external network ingress and apply network/firewall policy.
- Document proprietary firmware, libraries, daemons, licenses, update path, support lifetime, and unresolved vendor dependencies.

The project MUST NOT claim complete baseband isolation before the selected hardware's actual memory, DMA, transport, and firmware architecture has been reviewed.

### 6.2 Cellular capability model

Cellular capability selection MUST begin with a target-market and operator matrix, not a marketing generation label.

For every intended country/operator, record as applicable:
- LTE and NR bands, duplex mode, bandwidth, and supported band combinations.
- Supported RAT modes and whether 5G NSA, 5G SA, or LTE-only is required.
- Carrier aggregation, MIMO, modulation, and other capabilities needed for coverage/performance targets.
- VoLTE, VoNR where relevant, IMS registration, supplementary services, SMS over supported paths, and emergency call behavior.
- Roaming agreements, roaming band combinations, and network-selection rules.
- Operator profile/APN requirements, carrier configuration, and certification/acceptance obligations.
- Network sunset plans for legacy RATs and the expected support lifetime.
- GNSS/emergency-location and regulatory requirements relevant to the market.

No LTE/NR band, 5G mode, carrier aggregation combination, or fallback technology is selected by this specification.

The modem candidate MUST be evaluated against the current applicable 3GPP UE radio specifications and the relevant national/operator spectrum requirements. A modem's nominal support for "5G" is not sufficient evidence that it supports the required market bands, voice service, roaming, emergency calling, or Linux host integration.

### 6.3 Voice, messaging, and emergency communication

Cellular voice and messaging are product-level capabilities, not generic IP data sessions.

- The Telephony Service MUST own registration and active call state.
- The Messaging Service MUST own durable message records and message lifecycle.
- Call audio MUST be coordinated through TALKEN Audio Policy and the selected modem/audio interface.
- Voice services MUST be tested with actual operator profiles; a successful data connection does not prove VoLTE or emergency-call compatibility.
- The product MUST define the required call services, SMS capability, and roaming behavior for each target release market.
- Emergency-call access MUST not depend on third-party application installation, owner data being unlocked, or a working general-purpose data connection.
- Emergency-call behavior with no SIM, an invalid/locked SIM, roaming, no registered home network, low battery, or degraded location source MUST be explicitly validated where supported and lawful.
- Emergency location data MUST follow the applicable regional requirements and privacy/safety rules. The device MUST NOT fabricate a location fix or report stale coordinates as current.
- The emergency call flow MUST be coordinated with the UX, Telephony, Location, Identity, and Security architectures.

Voice-over-LTE, voice-over-NR, circuit-switched fallback, IMS features, and emergency-call mechanisms remain operator- and platform-dependent.

### 6.4 Modem firmware lifecycle

Modem firmware is part of the trusted product supply chain even when the source and build process are vendor-controlled.

Before modem selection, require:
- Supported firmware branches and maintenance period.
- Security-update and vulnerability-disclosure process.
- Signed/authenticated firmware update mechanism where available.
- Version compatibility between modem firmware, host drivers, and vendor libraries.
- Recovery or rollback behavior after an interrupted update.
- Release notes and known-issue visibility.
- Whether firmware updates are coupled to SoC/OS releases or independently deployable.
- A documented response when the vendor ends support.

Modem firmware MUST NOT be silently replaced or downgraded through ordinary user application mechanisms. Updates MUST be coordinated with the product's signed release and recovery model.

## 7. SIM and eSIM architecture

### 7.1 Identity and secrets

A physical UICC/SIM or an eUICC is a subscriber-identity component, not the owner identity of the device.

- SIM replacement MUST NOT change the local TALKEN owner profile.
- IMSI, ICCID, EID, authentication secrets, and related subscriber identifiers MUST remain restricted to services with a documented need.
- Ordinary applications MUST NOT receive raw SIM/eUICC identifiers or authentication material.
- SIM PIN/PUK and profile-management flows MUST use trusted system UI and authorized modem/eUICC interfaces.
- Sensitive SIM state MUST NOT be exposed through logs, notifications, telemetry, or broad D-Bus signals.

### 7.2 Physical SIM

Physical SIM support is a product and mechanical decision. If included, the system must define supported form factor, electrical interface, hot-plug behavior, PIN/PUK handling, card-detect behavior, and safe removal.

The presence of a physical SIM slot MUST NOT be assumed from the word smartphone. Tray, card size, dual-SIM, and service strategy remain OPEN.

### 7.3 eSIM / eUICC

If eSIM is selected, TALKEN SHOULD use the GSMA consumer eSIM architecture and the applicable active consumer specifications, including the SGP.21 architecture and SGP.22 technical specification, with the corresponding conformance/test requirements.

The design MUST identify:
- eUICC hardware and its protection/security certification.
- Local Profile Assistant (LPA) placement and trust boundary.
- Profile download, activation, enable/disable, switch, deletion, and recovery workflows.
- SM-DP+ connectivity and operator provisioning requirements.
- QR-code and activation-code handling where used.
- Profile metadata and user-visible labeling.
- Profile backup/recovery limits and what happens after factory reset or mainboard replacement.
- Device identity (EID), subscriber identity, and owner identity separation.
- User confirmation before destructive or connectivity-disrupting profile operations.
- Emergency-service consequences of removing or disabling the only usable profile.

The phone MUST NOT depend on IoT eSIM specifications in place of consumer-device specifications unless the product use case and GSMA applicability explicitly justify it. SGP.32 is an IoT eSIM specification, not the default consumer smartphone architecture.

Physical SIM + eSIM, dual active SIM, dual standby, multiple eSIM profiles, and the number of concurrently active subscriptions remain OPEN.

## 8. Wi-Fi architecture

### 8.1 Driver and management boundary

For Wi-Fi hardware supported by Linux, the preferred kernel integration is the cfg80211/nl80211 path, with mac80211 for SoftMAC devices where applicable. A FullMAC device may use a vendor driver that integrates with cfg80211.

NetworkManager remains the selected connection-management backend. The choice of supplicant/backend (for example wpa_supplicant or iwd) remains OPEN and must be based on driver support, security maintenance, roaming behavior, and embedded integration.

Applications MUST NOT directly control the Wi-Fi device, regulatory domain, channel/power parameters, or NetworkManager's privileged D-Bus APIs.

### 8.2 Wi-Fi roles and features

The following capabilities require separate product decisions:
- Client/station mode.
- Personal hotspot / access point mode.
- Concurrent station + access point operation.
- Wi-Fi Direct or peer-to-peer use.
- Wi-Fi calling, where an operator and platform support it.
- Enterprise authentication.
- Fast transition/roaming behavior.
- 2.4 GHz, 5 GHz, and 6 GHz band support.

Do not infer simultaneous AP/client support or any particular channel/band capability from the existence of a Wi-Fi chipset. Validate actual driver and regulatory support.

### 8.3 Network security

The platform MUST support modern authentication and encryption for supported networks.

- WPA3-Personal SHOULD be supported where the selected hardware and ecosystem support it.
- WPA2-Personal MAY be retained for interoperability with a documented secure configuration.
- Enterprise EAP support is a product-scope decision and must specify the required methods, certificate lifecycle, and server identity validation.
- WEP and TKIP MUST NOT be offered as secure network choices.
- Open networks MUST be clearly identified and MUST NOT be treated as trusted merely because association succeeded.
- Credentials MUST be stored in an appropriate protected owner/system store and not exposed to applications or diagnostic logs.
- The platform MUST validate certificate/server identity for enterprise authentication according to the selected EAP method.
- Access-point isolation and hotspot client policy MUST be considered for hotspot mode.

The radio driver and regulatory database MUST enforce country/channel/power constraints. The user or an application MUST NOT be able to override regulatory restrictions by selecting a different region in an ordinary UI.

## 9. Bluetooth architecture

### 9.1 Stack and boundaries

BlueZ is the preferred Linux Bluetooth stack candidate. It supports the Linux Bluetooth kernel subsystem, BR/EDR and LE, a system daemon with D-Bus integration, and can integrate with PipeWire for audio profiles.

The exact controller transport, chipset, supported Bluetooth Core version, profiles, codecs, and LE Audio features remain OPEN and must be checked against the selected controller and driver.

Applications MUST interact through authorized, user-visible Bluetooth APIs or portals. They MUST NOT receive unrestricted raw HCI access, device-management privileges, or access to unrelated paired devices.

### 9.2 Profile and use-case matrix

Candidate profiles and use cases include:
- HFP/HSP for hands-free call audio.
- A2DP/AVRCP for media audio and remote control.
- HID for keyboards and human-interface accessories.
- GATT services for BLE peripherals and sensors.
- LE Audio/BAP/CCP and related profiles if hardware, software, codecs, and interoperability are validated.
- PAN or other data profiles only where a product requirement exists.

This list is a candidate matrix, not a commitment to every profile or codec.

### 9.3 Pairing and device trust

- Pairing MUST require an explicit user-visible action or a clearly justified system workflow.
- Bonding keys and trusted-device records MUST be protected from ordinary applications.
- Secure Connections and the strongest supported pairing mode SHOULD be used where compatible.
- The UX MUST distinguish pairing, connection, authorization, and trust.
- Unknown accessories MUST NOT receive access to contacts, calls, messages, or location merely because a Bluetooth link is established.
- Pairing must be revocable; revocation MUST remove the corresponding trust relationship.
- Device names, MAC addresses, and nearby device observations MUST be treated as privacy-sensitive where they can reveal identity or behavior.
- Bluetooth scanning MUST be bounded by user intent, service need, and power policy.

### 9.4 Bluetooth audio

Bluetooth call and media audio MUST integrate with PipeWire/WirePlumber and TALKEN Audio Policy. Call routing and media routing are different policy contexts.

The project MUST validate microphone uplink, speaker downlink, codec negotiation, call transitions, suspend/resume, reconnection, and fallback to built-in audio. LE Audio support is not assumed merely because a controller advertises Bluetooth LE.

## 10. GNSS and location provider architecture

This section defines the radio/provider boundary. Product-level sensor inventory, normalized location/sensor APIs, sampling arbitration, privacy, fusion, and calibration are specified in [18 — Location and Sensor Architecture](18-location-and-sensor-architecture.md).

### 10.1 Provider boundary

GNSS may be integrated into the cellular modem, combined Wi-Fi/Bluetooth/GNSS chip, or a dedicated receiver. The provider and transport remain OPEN.

The Location Service owns the normalized product-level location interface. It MUST separate:
- GNSS-derived position.
- Network-derived positioning.
- Wi-Fi/cellular-assisted positioning.
- Sensor-fused or dead-reckoned estimates.
- External or accessory location sources, if supported.

A location result SHOULD expose source, timestamp/age, estimated accuracy, validity, and degraded/unknown state. The API MUST NOT present a stale or low-confidence estimate as a fresh precise fix.

Raw NMEA, vendor protocol, assistance data, and receiver registers MUST remain behind the provider adapter.

### 10.2 Privacy and permission

- Applications MUST request location through the permission and location broker model.
- The user MUST be able to distinguish approximate, precise, foreground, and background location grants where those modes are supported.
- Location access MUST be denied until authorized under the product permission policy.
- Location updates MUST stop or reduce when no authorized consumer requires them, subject to explicit safety/telephony requirements.
- Location history MUST NOT be retained by default solely because a GNSS fix was generated.
- Diagnostics MUST redact coordinates and location traces unless an explicit controlled diagnostic capture is authorized.
- Emergency location and regulatory caller-location functions MUST be separated from ordinary app location permissions and handled through a trusted system path.

### 10.3 Assistance and power

A-GNSS or network assistance MAY be used to reduce time-to-first-fix, but its source, data path, privacy, availability, and offline behavior must be documented. Assistance MUST NOT create an unconditional cloud-account dependency.

GNSS acquisition and tracking have different power costs. The Location Service and Power Manager SHOULD support on-demand fixes, duty-cycled tracking where acceptable, bounded update intervals, and explicit foreground/background policy.

### 10.4 Emergency caller location

For markets where emergency caller-location requirements apply, the product MUST identify the applicable regulatory and operator mechanisms and validate them with the selected modem, GNSS/location provider, and emergency call route.

For EU deployment, Commission Delegated Regulation (EU) 2019/320 is a relevant RED act concerning caller location in emergency communications from mobile devices. The exact technical implementation, network support, accuracy/availability requirements, and national emergency-service integration MUST be validated for each launch market.

## 11. NFC architecture

### 11.1 Capability and scope

NFC remains OPEN pending product use cases. Potential capabilities include tag reading/writing, pairing, access tokens, transit, payment, and other proximity interactions. Each use case has different security, certification, power, and trusted-element requirements.

The Linux NFC subsystem provides a standard kernel-side architecture for supported NFC controllers, but the selected controller, driver, protocol support, and userspace integration must be validated.

### 11.2 Secure element and payment boundary

Payment, identity credentials, transit tickets, access credentials, or other high-assurance use cases MUST NOT be assumed to work merely because an NFC controller is present.

Before committing to such use cases, determine:
- Whether a secure element is required and whether it is an eSE, UICC-based secure element, or another certified arrangement.
- Secure-element ownership, applet provisioning, key lifecycle, and trusted execution path.
- Trusted service manager / issuer / payment-network requirements.
- Required EMVCo, scheme, operator, wallet, and regulatory certifications.
- User authentication, device unlock, transaction authorization, and lost-device behavior.
- Whether third-party applications may request tokenized secure-element operations and under what policy.

Ordinary applications MUST NOT receive raw secure-element keys or unrestricted APDU access. NFC tag reading does not imply payment or credential-storage support.

## 12. RF front-end, antennas, and mechanical integration

### 12.1 RF chain

Depending on the selected radio design, the RF chain may include:
- RF transceiver.
- Power amplifier (PA).
- Low-noise amplifier (LNA).
- Filters, duplexers, diplexers, and switches.
- Antenna tuners/matching networks.
- RF shield structures and controlled grounding.
- Main, diversity, and MIMO antenna paths.
- Coaxial connectors, flexes, and board-to-board RF interfaces.

The selected modem/chipset may integrate some of these functions. This document does not prescribe a discrete or integrated front-end architecture.

### 12.2 Antenna architecture

The antenna design MUST be co-developed with the mechanical enclosure, display stack, battery, PCB, audio system, and expected user grip.

- Each antenna path MUST have defined bands, polarization, efficiency, matching/tuning approach, feed losses, and test access.
- Antenna keep-outs and RF-transparent regions MUST appear in controlled mechanical and PCB data.
- Metal frames, shields, screws, coatings, battery foils, display layers, flexes, speakers, and cables MUST be assessed for detuning, absorption, coupling, and blockage.
- User hand/head loading and typical protective cases/accessories MUST be evaluated.
- The design MUST account for antenna diversity and MIMO only where required by the selected radio capabilities and performance goals.
- Antenna tuning MUST be validated in the final enclosure and with representative production tolerances.
- Changes to enclosure material, coating, battery, display, PCB, or nearby component placement MUST trigger an RF impact review.

Antenna counts, shapes, locations, and exact keep-out dimensions remain OPEN.

### 12.3 RF exposure and mechanical safety

The product MUST be assessed against applicable RF-exposure requirements for each intended market and operating mode.

The evaluation MUST consider supported frequency bands, transmit power, duty cycle, antenna configuration, user separation, simultaneous transmission, and intended use positions. The relevant assessment methods and limits depend on the target market and applicable harmonized standards.

The project MUST NOT claim SAR or RF-exposure compliance from a chipset datasheet, a single-band test, or a bare-board prototype. The final product configuration and representative radio combinations must be tested or assessed by the appropriate competent laboratory.

## 13. Multi-radio coexistence

### 13.1 Concurrent-radio matrix

The design MUST build a coexistence matrix for the radio combinations the product expects to support concurrently.

At minimum, evaluate combinations such as:
- Cellular transmit + Wi-Fi 2.4 GHz receive/transmit.
- Cellular transmit + Bluetooth audio/control.
- Wi-Fi + Bluetooth coexistence on shared/overlapping bands.
- Cellular + GNSS reception.
- Wi-Fi scanning/association + GNSS acquisition.
- Bluetooth scanning + Wi-Fi traffic.
- NFC field activity + cellular/Wi-Fi/Bluetooth operation.
- Multi-band cellular combinations and simultaneous uplink where supported.

The matrix MUST document hardware capabilities, antenna isolation, shared RF resources, coexistence signaling, firmware arbitration, expected performance, and fallback behavior.

### 13.2 Interference and desense

Validation MUST evaluate:
- Receiver desense and blocking.
- Harmonics, spurious emissions, intermodulation, and unwanted emissions.
- Antenna-to-antenna isolation.
- Shared PA/LNA, switch, filter, and tuner constraints.
- Wi-Fi/Bluetooth 2.4 GHz coexistence and airtime arbitration.
- GNSS sensitivity during cellular uplink and other active transmitters.
- Performance across the intended enclosure, hand positions, and accessories.
- Simultaneous radio transmission constraints required for RF exposure assessment.

Coexistence MUST be validated using the final or representative production-intent RF and mechanical configuration. Separate successful radio bring-up tests do not prove simultaneous operation.

## 14. Network security, identity, and privacy

The identifier ownership and application-disclosure baseline is [ADR-0039 — Purpose-Scoped Device and Application Identifiers](decisions/ADR-0039-purpose-scoped-device-and-application-identifiers.md).

- The modem and all radio peers MUST be treated as untrusted input sources.
- Subscriber identifiers, device identifiers, Wi-Fi credentials, Bluetooth bonding keys, eSIM profile data, and location MUST be access-controlled by the relevant identity and system services.
- Ordinary applications MUST NOT receive raw IMEI/IMEISV, IMSI, ICCID, EID, MSISDN, cell IDs, hardware MAC/BSSID, persistent BSSID history, raw nearby-device observations or other stable radio identifiers. There is no general hardware/subscriber ID capability.
- Radio scan results and nearby-device observations MUST be treated as identifying metadata. Wi-Fi/Bluetooth selection is presented by a trusted system portal; an app receives only the user-selected network/device result or a narrow revocable handle with minimum necessary fields.
- Continuous/background scans require a separately named capability, explicit purpose and owner authorization, bounded rate/duration and revocation semantics. They are not granted by an ordinary connect-to-Wi-Fi/Bluetooth capability.
- The modem/eUICC/provider and authoritative Telephony/Connectivity services retain raw subscriber and radio identifiers. Location Service returns only approved location results under the location permission, not raw provider identifiers as a side channel.
- Applications MUST NOT control cellular registration, SIM profile state, radio power, transmit power, regulatory country, band lock, channel, or modem firmware directly.
- Network connections MUST be subject to the product firewall, application-network permission model, and secure update policy.
- The platform MUST support revocation and cleanup of network credentials, Bluetooth bonds, SIM profiles, and other radio-associated trust records.
- Location, subscriber identity, network metadata and stable app/device/certificate identifiers MUST NOT be included in ordinary logs or crash dumps.
- Modem, Wi-Fi, Bluetooth, NFC, and GNSS firmware and configuration MUST have a documented authenticity and update process.

The modem/baseband is a particularly important boundary because parts of its firmware may be vendor-controlled and not fully inspectable. The threat model and residual vendor risk MUST be recorded before modem approval.

## 15. Radio power and connectivity policy

### 15.1 Power ownership

Power Manager owns product-level power policy; Connectivity, Telephony, Bluetooth, Location, and NFC services translate that policy into supported radio operations and report the resulting state.

A radio MUST NOT remain active solely because an application process is alive. Every background scan, periodic registration request, keepalive, location update, or accessory connection requires a justified purpose and bounded energy cost.

### 15.2 Per-radio states

Each selected radio MUST document:
- Off / hardware-disabled.
- Idle / registered / associated but not actively transferring.
- Active transmit/receive.
- Scan / discovery / acquisition.
- Low-power or retention mode.
- Wake-capable suspend mode, if supported.
- Fault / unavailable / recovery.

The platform MUST account for wake sources, periodic scans, beacon/connection maintenance, paging, modem registration, BLE advertising/scanning, GNSS tracking, and NFC polling according to actual hardware capability.

### 15.3 Screen-off and suspend

- Cellular standby requirements MUST be derived from voice, SMS, emergency, data, and roaming use cases.
- Wi-Fi disconnection or power-save policy MUST account for expected background delivery and calls without continuous host polling.
- Bluetooth connection maintenance MUST use controller low-power modes where supported.
- GNSS MUST stop or reduce acquisition when no authorized, required consumer remains.
- NFC MUST NOT poll continuously without an accepted requirement.
- A radio MUST NOT prevent deep suspend through an undocumented wake lock, periodic timer, or busy loop.
- The allowed wake-source set MUST be documented and measured.

### 15.4 Network selection and handover

Connectivity policy MUST define:
- Wi-Fi versus cellular data preference and fallback.
- Roaming and metered-network behavior.
- Network-unavailable and captive-portal behavior.
- Connectivity loss during calls and emergency flows.
- Retry/backoff and scan limits.
- Airplane-mode coordination.
- Hotspot/tethering policy if that capability is included.
- User-visible status and error handling.

The system SHOULD use event-driven connection state updates and bounded retries. It MUST NOT repeatedly scan or reconnect at high frequency when the network or provider is unavailable.

## 16. Regulatory, regional, and operator compliance

The target launch countries and operator list remain unresolved. Regulatory requirements MUST be tracked per market and product release, not inferred from a single global radio-module datasheet.

### 16.1 European Union

For EU market placement, the Radio Equipment Directive 2014/53/EU (RED) is a central framework for radio-equipment market access. It covers health/safety, electromagnetic compatibility, efficient spectrum use, and further requirements including privacy, interoperability, access to emergency services, and software/radio compliance.

Relevant obligations and transitions include:

- Applicable RED essential requirements and harmonized standards for each radio technology and product configuration.
- RF exposure and SAR assessment where applicable.
- EMC and radio spectrum compliance.
- Commission Delegated Regulation (EU) 2019/320 concerning caller location in emergency communications from mobile devices.
- Commission Delegated Regulation (EU) 2022/30 cybersecurity requirements for covered radio equipment placed on the market from 1 August 2025 through 10 December 2027.
- Commission Delegated Regulation (EU) 2026/339 repeals Regulation (EU) 2022/30 with effect from 11 December 2027, when the main obligations of the Cyber Resilience Act (Regulation (EU) 2024/2847) begin to apply.
- The launch date, transitional provisions, product classification, substantial modifications, and applicable CRA obligations MUST be assessed for the actual TALKEN product release.

This means an EU release before 11 December 2027 and an EU release on/after that date have different cybersecurity compliance paths. The project MUST maintain a date-aware compliance matrix; it MUST NOT simply remove cybersecurity engineering because one delegated regulation is repealed. The CRA's Article 14 reporting obligations apply from 11 September 2026, while its main product obligations apply from 11 December 2027. The compliance matrix MUST account for both dates and for the applicable transitional rules. CRA product-security and vulnerability-handling obligations are relevant to TALKEN's design, maintenance, and support lifecycle.

### 16.2 Operator and industry approval

A technically functional modem does not automatically qualify for use on every network. The project MUST identify the applicable operator acceptance, interoperability, and certification evidence (for example GCF/PTCRB where appropriate, plus individual carrier requirements).

Operator requirements may include modem firmware, IMS/VoLTE profiles, emergency services, RF band combinations, roaming, SIM/eSIM provisioning, and device identifiers. These requirements MUST be collected before hardware selection.

### 16.3 Regional spectrum database

The system MUST enforce the permitted country/region radio configuration through trusted platform, driver, firmware, and regulatory mechanisms.

Users and applications MUST NOT be able to unlock unsupported bands, increase transmit power, disable DFS, or override regional spectrum restrictions through ordinary settings. The regulatory country source and the behavior when country information is unavailable MUST be documented and validated.

## 17. Verification strategy

### 17.1 Modem and cellular verification

- Modem enumeration, reset, firmware version, registration, SIM state, data, SMS, voice, roaming, and recovery.
- Band and RAT support against the target-region/operator matrix.
- VoLTE/VoNR/IMS profile and operator interoperability where required.
- Emergency-call feasibility, no-SIM/locked-SIM cases where applicable, and caller-location behavior.
- Modem firmware update authenticity, rollback/recovery, and support lifecycle.
- Host transport robustness and fuzz/fault testing of parsers and protocols.
- Isolation and network-firewall behavior.

### 17.2 Wi-Fi and Bluetooth verification

- Wi-Fi regulatory country, channel/power limits, authentication, roaming, network credential storage, suspend/resume, and hotspot mode if selected.
- WPA2/WPA3 and selected enterprise EAP behavior.
- Bluetooth pairing, bonding, revocation, privacy addresses, profile interoperability, reconnect, call/media audio, BLE scanning, and suspend/resume.
- Audio transitions between built-in audio, Bluetooth, call, and media paths.

### 17.3 GNSS and NFC verification

- GNSS fix acquisition, accuracy, age, availability, cold/warm start, assisted mode, power, and RF interference.
- Location permission, background throttling, and BFU/AFU privacy.
- Emergency location where applicable.
- NFC tag/protocol behavior and secure-element flows only for accepted use cases.
- NFC polling power and coexistence with other transmitters.

### 17.4 RF and coexistence verification

- Conducted and radiated transmitter/receiver performance for required bands.
- Antenna efficiency and matching, TRP/TIS or applicable OTA measures.
- Receiver sensitivity and desense under concurrent radio operation.
- Spurious emissions, harmonics, intermodulation, EMC, and unwanted emissions.
- RF exposure/SAR assessment for applicable simultaneous transmit modes.
- Hand/head loading, final enclosure, accessories, and production-tolerance variation.
- Antenna tuning and re-test after mechanical, material, battery, display, or PCB changes.

### 17.5 Evidence and change control

Every selected band, radio mode, profile, antenna path, operator feature, and regulatory claim MUST be traceable to a requirement and evidence record.

A development-board demonstration MUST be labelled with its board, antenna, firmware, region, operator, and limitations. It MUST NOT be presented as production RF certification or proof of final handset performance.

## 18. Requirements

### 18.1 Radio architecture requirements

| ID | Requirement | Verification direction |
|---|---|---|
| RAD-001 | Each radio capability MUST have a product use case, priority, power policy, privacy model, and support decision before component selection. | Product and architecture review |
| RAD-002 | Cellular band/RAT selection MUST be derived from a target-country and operator matrix. | Regional/operator matrix and modem review |
| RAD-003 | Modem/baseband MUST remain behind the Telephony and Connectivity service boundaries. | API, process, and device-access review |
| RAD-004 | Modem-originated data and vendor protocols MUST be treated as untrusted and bounded at the host interface. | Parser review, fuzzing, and fault injection |
| RAD-005 | Modem firmware provenance, update, recovery, support lifetime, and vendor dependencies MUST be documented before selection. | Supplier/security lifecycle review |
| RAD-006 | Voice, SMS, data, roaming, and emergency-call requirements MUST be separately verified for each intended launch market. | Operator and service interoperability tests |
| RAD-007 | SIM/eSIM identifiers and subscriber secrets MUST NOT be exposed to ordinary applications. | Permission and identifier-access tests |
| RAD-008 | If eSIM is selected, the consumer-device eUICC/LPA/profile lifecycle MUST follow the applicable GSMA consumer specifications and certification path. | eSIM interoperability and certification tests |
| RAD-009 | Wi-Fi drivers MUST respect the Linux regulatory framework and applicable regional channel/power restrictions. | Driver/regulatory-domain tests |
| RAD-010 | Wi-Fi credentials and enterprise authentication data MUST be stored and exposed only through approved protected interfaces. | Credential storage and EAP tests |
| RAD-011 | Bluetooth pairing, bonding, profiles, and device data MUST be mediated by trusted system integration and explicit trust policy. | Pairing, permission, and revocation tests |
| RAD-012 | GNSS/location results MUST expose source, timestamp/age, validity, and accuracy metadata where supported. | Provider API and receiver tests |
| RAD-013 | Location access MUST be permission-mediated and background power behavior MUST be bounded. | Permission and energy tests |
| RAD-014 | If NFC is selected, raw controller and secure-element access MUST be brokered; payment/credential capability requires its own certification and trust architecture. | Access-control and certification review |
| RAD-015 | RF front-end and antenna architecture MUST be evaluated in the final mechanical configuration and for intended bands. | RF/OTA and mechanical validation |
| RAD-016 | Concurrent-radio behavior MUST be validated for the required coexistence matrix. | Coexistence and desense testing |
| RAD-017 | RF exposure, SAR, EMC, spectrum, and operator certification MUST be assessed for the target markets and supported radio combinations. | Accredited lab and operator evidence |
| RAD-018 | Airplane mode and global radio state MUST be coordinated and must report confirmed hardware/software state. | Radio-state transition tests |
| RAD-019 | Radio scanning, registration maintenance, GNSS, Bluetooth discovery, and NFC polling MUST obey documented power policy. | Current measurement and wake-source analysis |
| RAD-020 | Radio configuration MUST NOT allow ordinary users/apps to bypass regional spectrum restrictions or certified transmit limits. | Security and regulatory test |
| RAD-021 | Network connectivity MUST be separated from cellular telephony/call state and use documented service ownership. | Architecture/API review |
| RAD-022 | Stable hardware/subscriber/network identifiers MUST be redacted from ordinary logs, telemetry, and crash reports. | Diagnostic privacy audit |
| RAD-023 | Emergency caller-location behavior MUST be validated against each applicable launch market and operator requirement. | Emergency-service interoperability evidence |
| RAD-024 | Radio and modem firmware updates MUST be authenticated and coordinated with the platform's signed update/recovery lifecycle. | Update integrity and recovery tests |
| RAD-025 | Ordinary apps MUST NOT receive raw hardware, subscriber, cell, BSSID/MAC or device-certificate identifiers; each identifier remains with its authoritative provider/service. | App API and provider access review |
| RAD-026 | Wi-Fi/Bluetooth selection MUST use a trusted system portal that returns only the selected resource/result or narrow revocable handle; full raw scan lists are not exposed by default. | Portal and app sandbox tests |
| RAD-027 | Background/continuous radio scans MUST require an explicit capability, purpose, owner authorization, bounded rate/duration and revocation. | Permission and scan-rate tests |
| RAD-028 | SIM/eSIM changes MUST NOT alter owner/device identity; trust-bearing mainboard replacement MUST create a new device identity under ADR-0034. | Lifecycle and provisioning tests |

### 18.2 Hardware requirements

| ID | Requirement | Verification direction |
|---|---|---|
| HW-122 | Candidate cellular modem hardware MUST document regional bands, RAT modes, band combinations, voice, data, SMS, roaming, and emergency-call capabilities. | Supplier capability matrix and operator testing |
| HW-123 | RF front-end components MUST support required band, power, isolation, linearity, and thermal conditions. | RF design and conducted testing |
| HW-124 | Antenna paths MUST include defined tuning, grounding, keep-outs, and test provisions for the intended enclosure. | Antenna CAD and OTA test |
| HW-125 | If Wi-Fi is selected, hardware and driver support MUST document supported bands, channel widths, client/AP concurrency, regulatory modes, and power states. | Driver and RF testing |
| HW-126 | If Bluetooth is selected, hardware and driver support MUST document BR/EDR/LE capabilities, coexistence, controller interface, and selected profiles. | Controller/profile interoperability |
| HW-127 | If GNSS is selected, the receiver/provider MUST document supported constellations, bands, sensitivity, update modes, and power behavior. | GNSS receiver characterization |
| HW-128 | If NFC is selected, the controller, antenna, supported protocols, secure-element interface, and power behavior MUST be documented. | NFC protocol/security and RF tests |
| HW-129 | If physical SIM or eSIM is selected, the UICC/eUICC interface, security, provisioning, replacement, and operator certification requirements MUST be documented. | Supplier and GSMA/operator certification |
| HW-130 | The RF platform MUST provide sufficient test access and controllable configurations for conducted, radiated, coexistence, and production verification. | RF test architecture review |
| HW-131 | The physical radio configuration MUST preserve antenna and RF performance across required hand positions, enclosure tolerances, and intended accessories. | OTA and user-loading tests |

## 19. Open decisions

The following remain OPEN:

1. Target launch countries, operators, roaming regions, and applicable regulatory profiles.
2. LTE/NR generations, supported bands, band combinations, and network sunset compatibility.
3. Modem vendor/module, host transport, firmware, baseband architecture, and support lifecycle.
4. VoLTE, VoNR, IMS, SMS transport, emergency-call and supplementary-service profile matrix.
5. Physical SIM, eSIM, dual-SIM, and active-profile requirements.
6. eUICC vendor, LPA location, profile lifecycle, and certification.
7. Wi-Fi standard/generation, client/AP/concurrent modes, supported bands, and supplicant backend.
8. Bluetooth Core version, controller, audio profiles/codecs, and LE Audio scope.
9. GNSS inclusion, constellation/band support, assistance, receiver, and emergency location path.
10. NFC inclusion, use cases, secure element, and payment/access certification.
11. Antenna count, layout, technology, tuning, and RF front-end partition.
12. MIMO/diversity, carrier aggregation, simultaneous-transmit, and coexistence combinations.
13. Wi-Fi calling, hotspot/tethering, Wi-Fi Direct, enterprise EAP, and other optional network capabilities.
14. Radio power-state and airplane-mode details.
15. Operator, GCF/PTCRB, RED/CRA, EMC, RF exposure/SAR, and other market-specific certification paths.

## 20. Exit criteria

Connectivity and RF architecture is ready to enter component trade studies when:

- A target-region/operator matrix exists and is prioritized.
- Required cellular voice, data, SMS, emergency, roaming, Wi-Fi, Bluetooth, GNSS, and NFC use cases are classified as required, optional, or excluded.
- Candidate modem/platform support is documented, including Linux integration, vendor firmware, operator acceptance, and update lifecycle.
- SIM/eSIM and sensitive identifier handling are defined.
- Radio concurrency requirements and a representative coexistence matrix exist.
- Antenna and RF keep-outs are integrated into mechanical and PCB packaging.
- The expected radio-state/power model and measurement plan are documented.
- Applicable market certification obligations and release-date transitions are assigned.
- No radio, modem, band, antenna, or secure-element component is treated as selected without supporting evidence and a recorded decision.

## 21. References

- [04 — Hardware Architecture](04-hardware-architecture.md)
- [06 — Power Architecture](06-power-architecture.md)
- [07 — Security Architecture](07-security-architecture.md)
- [08 — Data and Identity Architecture](08-data-and-identity-architecture.md)
- [10 — System Services Architecture](10-system-services-architecture.md)
- [13 — Mechanical and Industrial Design Architecture](13-mechanical-and-industrial-design-architecture.md)
- [14 — Battery, Charging and Energy Storage Architecture](14-battery-charging-and-energy-storage-architecture.md)
- ModemManager reference manual: https://freedesktop.org/software/ModemManager/doc/latest/ModemManager/
- NetworkManager reference manual: https://www.networkmanager.dev/docs/api/latest/
- Linux cfg80211 documentation: https://docs.kernel.org/driver-api/80211/cfg80211.html
- BlueZ: https://bluez.github.io/
- Linux NFC subsystem: https://docs.kernel.org/networking/nfc.html
- GSMA eSIM Consumer Specifications (SGP.21 / SGP.22): https://www.gsma.com/solutions-and-impact/technologies/esim/esim-specification/
- 3GPP specifications portal: https://www.3gpp.org/dynareport/
- Radio Equipment Directive 2014/53/EU: https://eur-lex.europa.eu/eli/dir/2014/53/oj/eng
- Commission Delegated Regulation (EU) 2019/320 — caller location for emergency communications: https://eur-lex.europa.eu/eli/reg/2019/320/oj/eng
- Commission Delegated Regulation (EU) 2026/339 — repeal of RED cybersecurity Delegated Regulation from 11 December 2027: https://eur-lex.europa.eu/eli/reg_del/2026/339/oj
- Cyber Resilience Act (EU) 2024/2847: https://eur-lex.europa.eu/eli/reg/2024/2847/oj
- European Commission — CRA summary and applicability dates: https://digital-strategy.ec.europa.eu/en/policies/cra-summary

These references describe upstream interfaces, industry specifications, and regulatory frameworks. They do not prove that a future TALKEN hardware configuration is supported, certified, interoperable, or compliant.


## 22. Host network security integration

Radio hardware, modem selection, RF and operator capability remain governed by this document. Host-side firewall, application network grants, DNS, VPN, Wi-Fi trust, hotspot and privacy policy are defined separately in [20 — Connectivity and Network Security Architecture](20-connectivity-and-network-security-architecture.md).

- Radio adapters MUST report link/interface lifecycle to Connectivity Service so host firewall and route policy can be applied before traffic is permitted.
- Cellular modem and baseband interfaces MUST NOT bypass host firewall policy or expose raw modem control to applications.
- Wi-Fi and cellular handover MUST preserve the active VPN, DNS and firewall policy or follow an explicit fail-closed state.
- Airplane mode and radio-off policy remain owned by the connectivity/radio architecture; firewall rules MUST not be used as a substitute for actually disabling radios.
- Hotspot and tethering forwarding MUST be separately authorized and MUST NOT be enabled by default.


## Stage 32 — Regulatory timeline correction (reviewed 2026-12-30)

The earlier regulatory timeline in this document must be read with the following update from [SPEC/32 — Product Safety, Regulatory and Compliance Readiness](32-product-safety-regulatory-and-compliance-readiness.md):

- RED Delegated Regulation (EU) 2022/30 applied from 1 August 2025, but Commission Delegated Regulation (EU) 2026/339 repeals it with effect from **11 December 2027**.
- CRA (EU) 2024/2847 Article 14 vulnerability-reporting obligations apply from **11 September 2026**; the main CRA application date is **11 December 2027**. The EU legal transition is date-dependent; do not describe the RED cybersecurity delegated act as permanently in force or as already repealed in 2026.
- RED 2014/53/EU remains the core radio-equipment framework. Common-charger provisions for covered wired-charge handheld mobile phones have applied since **28 December 2024**.
- Final applicability, exemptions, harmonised standards and conformity route must be verified for the exact TALKEN market, SKU and placing-on-market date.

This correction is regulatory context only. It does not assert TALKEN conformity, select radio hardware or establish a target launch market. See SAFE-001..SAFE-003, SAFE-022..SAFE-028 and ADR-0029 (PROPOSED).
