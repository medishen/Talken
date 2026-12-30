# TALKEN system data-flow and attack-surface map

- **Status:** PROPOSED architecture mapping; not an implementation or approval.
- **Scope:** System-wide data/control paths, untrusted ingress, trust-boundary crossings, authorization, persistence, logging and failure behavior.
- **Evidence:** Existing specifications and static contracts only. No traffic capture, hardware probing, fuzzing or independent review is claimed.
- **Gate:** G0 BLOCKED; ADR-0031 PROPOSED; P0 NOT STARTED.

## 1. Purpose and relationship to the threat model

The [system-wide security threat model](system-security-threat-model.md) describes what can go wrong and which assets are affected. This companion maps where data and control cross architectural boundaries, where attacker-controlled input enters, which component authorizes each operation, and where sensitive data may persist or escape.

The machine-readable register in [system-data-flow-and-attack-surface-map.json](system-data-flow-and-attack-surface-map.json) contains 30 logical flows and 30 attack-surface entries. [SPEC/10](10-system-services-architecture.md) and the domain specifications remain normative for service responsibilities and data ownership.

These are logical architecture paths derived from the specifications. They are not observed packet captures, source-code call graphs, final process boundaries or selected board interfaces. Optional capabilities are conditional.

## 2. Data sensitivity classes

The mapping introduces four proposed labels to discuss flow handling. They supplement existing data-owner and CE/DE policies; they do not replace them or create a universal storage service.

| Class | Meaning | Examples | Default handling |
|---|---|---|---|
| D0 | Public/distributable | Public documentation, non-secret release metadata | Provenance and integrity still matter. |
| D1 | Internal operational | Coarse health and non-sensitive service state | Restricted service access and bounded retention. |
| D2 | Owner personal/sensitive | Profile content, contacts, messages, files, media, location, sensors, clipboard | Owner authorization, BFU/AFU and lock policy, encryption, minimization. |
| D3 | Secret credentials/keys | Credentials, owner-data keys, device private keys, SIM secrets, Wi-Fi/VPN credentials, release-signing keys | Protected key/credential boundary; never ordinary app data or default logs. |

A flow can carry multiple classes. Field-level policy applies; the strongest relevant handling does not get weakened because the transport also carries less-sensitive metadata.

## 3. End-to-end architecture overview

```mermaid
flowchart LR
  subgraph EXT["Untrusted external world"]
    NET["Internet / Wi-Fi / cellular peers"]
    MODEM["Vendor modem / baseband"]
    USB["USB / removable devices / accessories"]
    FACTORY["Factory and service tooling"]
    REPO["Source / package repositories"]
  end
  subgraph HW["Hardware and boot trust"]
    ROOT["SoC root of trust"]
    BOOT["Bootloader and verified artifacts"]
    KERNEL["Kernel / drivers / device nodes"]
    SENSORS["Camera / audio / sensors / input / PMIC"]
  end
  subgraph SYS["Privileged system authorities"]
    DBUS["D-Bus system bus + SELinux"]
    AUTH["Session / Authentication / Key Broker"]
    PERM["Permission & Portal Broker"]
    DOM["Domain services and data owners"]
    UPDATE["Update & Recovery"]
    DIAG["Restricted diagnostics and event stores"]
  end
  subgraph APP["Owner and application surfaces"]
    SHELL["Trusted system shell / Settings"]
    PORTAL["Session portals"]
    APPS["Sandboxed applications"]
    STORE["Owner data and app-private storage"]
  end
  ROOT --> BOOT --> KERNEL
  SENSORS --> KERNEL
  KERNEL --> DBUS
  DBUS --> AUTH
  DBUS --> DOM
  APPS --> PORTAL --> PERM --> DOM
  SHELL --> DBUS
  DOM --> STORE
  MODEM --> KERNEL
  NET --> KERNEL
  USB --> KERNEL
  REPO --> UPDATE --> BOOT
  FACTORY --> ROOT
  DOM --> DIAG
  KERNEL --> DIAG
```

The diagram is logical. It does not assert that every service is a separate process or that all depicted hardware features ship in the first product.

## 4. Core trust-boundary rules

1. **Untrusted ingress:** Network peers, modem indications, Bluetooth/NFC accessories, GNSS/provider records, USB devices, imported files, app requests and package metadata are untrusted at the receiving parser.
2. **Validate at the receiver:** The component consuming data owns size, type, state, rate, timeout and semantic validation. UI-side checking is not sufficient.
3. **Authorize at the enforcing owner:** Portal Frontend is not the final permission authority. The relevant domain service rechecks caller, grant, lock and device state.
4. **Separate authority:** Authentication verifies credentials and lock state; Key Broker authorizes key operations; Identity & Profile owns profile records; the shell owns none of those policies.
5. **Single data owner:** Each sensitive dataset has one authoritative schema/commit owner. Shared filesystems or UI screens do not merge ownership.
6. **No implicit transport trust:** D-Bus connectivity, a local socket, package signature, SSID, process existence or app-supplied identity does not alone authorize protected access.
7. **No silent failure:** Stale location is not a fresh fix; uncertain mute is not confirmed mute; unknown lock state is locked; unverified update is not installable.
8. **No secret-bearing diagnostics:** Exclude secrets and personal payloads at source before general logs, traces, crash records or exports.

## 5. Flow register

| Flow | Data/control path | Main authority |
|---|---|---|
| DF-BOOT-001 | SoC root → bootloader → kernel and verified root | Boot chain |
| DF-SUPPLY-001 | Pinned source/layers → build → SBOM/provenance → release signer | Release authority |
| DF-FACTORY-001 | Authenticated station → unique device provisioning | Provisioning authority |
| DF-SETUP-001 | First boot → offline owner setup → profile/key initialization | Lifecycle coordinator + data owners |
| DF-AUTH-001 | Credential input → Authentication → Key Broker → CE data | Authentication + Key Broker |
| DF-SESSION-001 | D-Bus sender → Session Manager → Authentication snapshot | Session Manager + receiver |
| DF-PREF-001 | Settings → profile preference API → durable commit | Identity & Profile |
| DF-APPDIST-001 | Repository/package → signature/manifest checks → install | Application Catalog/Manager |
| DF-APPEXEC-001 | App process → sandbox/kernel/compositor/session bus | Kernel + app runtime |
| DF-PORTAL-001 | App → portal → Permission Broker → domain service | Permission Broker + domain owner |
| DF-CONTENT-001 | Contacts/files → selected resource → scoped handle | Contacts / Storage Broker |
| DF-MSG-001 | Modem/network → Telephony → Messaging → redacted notification | Telephony + Messaging + Notification |
| DF-CALL-001 | Call control/audio between network, modem, audio policy and UI | Telephony + Audio Policy |
| DF-MODEM-001 | Modem control/indications → privileged adapter | Telephony/Connectivity adapter |
| DF-CELLNET-001 | Cellular packets → kernel firewall/resolver/VPN → app socket | Connectivity + network enforcement |
| DF-WIFI-001 | AP frames/config → supplicant/NetworkManager → Connectivity | Connectivity Service |
| DF-BT-001 | Accessory discovery/pairing/profile → approved client | Bluetooth integration + owner grant |
| DF-NFC-001 | NFC tag/peer → parser → authorized action/SE broker | NFC service / trusted broker |
| DF-LOCATION-001 | GNSS/network/sensor provider → normalized location | Location Service |
| DF-SENSOR-001 | Sensor → kernel IIO/input → Sensor Service → client | Sensor Service |
| DF-CAMERA-001 | Sensor/ISP → media pipeline → Camera Service → app/store | Camera Service |
| DF-AUDIO-001 | Microphone → ALSA/PipeWire → Audio Policy → authorized stream | Audio Policy |
| DF-NOTIFY-001 | App/system event → Notification Service → redacted shell | Notification Service |
| DF-CLIP-001 | Source app → clipboard owner → destination app | Compositor/Clipboard Broker if implemented |
| DF-INPUT-001 | Touch/keys → kernel input → compositor → surface | Compositor + kernel |
| DF-USB-001 | USB-C power/data/accessory role paths | Hardware protection + OS policy |
| DF-POWER-001 | PMIC/gauge/thermal → kernel → Power Manager → UI/services | Hardware protection + Power Manager |
| DF-STORE-001 | Caller → data owner → durable local commit | Domain data owner |
| DF-UPDATE-001 | Update source → signature/freshness → inactive slot → boot | Update Manager + boot chain |
| DF-RECOVERY-001 | Authenticated recovery → scoped repair action | Recovery + lifecycle authorization |
| DF-RESET-001 | Owner reset/transfer → data/key owners → reconciliation | Lifecycle coordinator; owners commit |
| DF-LOG-001 | Kernel/services → journald/Diagnostics | Diagnostics policy |
| DF-SEC-EVENT-001 | Permission/domain events → restricted event stores → dashboard | Broker/domain authority |
| DF-DIAG-001 | Owner selection → minimized diagnostic bundle → explicit export | Diagnostics Coordinator + owner |
| DF-HOTSPOT-001 | Sharing client → firewall/NAT → authorized upstream | Connectivity + firewall |
| DF-DNSVPN-001 | App DNS/traffic → resolver/VPN/firewall policy | Connectivity + Key Broker |
| DF-USB-IMPORT-001 | Removable media → selected import → owner storage | Document & Storage Broker |

The JSON holds the per-flow source/sink, detailed steps, sensitivity classes, trust boundaries, threat links, authorization, ingress validation, persistence, logging/export, failure behavior and applicability.

## 6. Attack-surface inventory

Thirty surfaces are indexed in the machine-readable model. They cover:

- **Boot/update:** immutable boot handoff, kernel/DTB/initramfs/root-hash metadata, update manifest/archive parser, recovery image and service-entry path.
- **Apps and IPC:** repository/package parser, app launch environment/descriptors, portal parameters, public/private D-Bus methods, sender credentials/generations, owner profile/auth/key APIs.
- **Hardware and external input:** modem command/indication and packet interfaces, Wi-Fi, Bluetooth, GNSS, NFC, camera/DMA buffers, microphone/ALSA/PipeWire, IIO/input, touch, USB-C/PD, PMIC/charger telemetry.
- **Persistence and operations:** filesystem/import parsers, domain stores and recovery journals, DNS/VPN configuration, diagnostics/crash/export, factory programming/debug.

Each entry records ingress, receiver, trust level, data types, boundary IDs, related threats, required controls, future negative tests and unresolved implementation detail. It is an index for interface review, parser fuzzing and HIL planning.

## 7. Verification sequence

TC-FLOW-RT-001..024 are planned future scenarios. They cover boot tampering/downgrade, malformed updates/recovery, sandbox/portal abuse, D-Bus spoofing, lock/revocation races, lateral movement, offline data extraction, modem/radio/provider fuzzing, IPv4/IPv6 and VPN leaks, supply-chain isolation, provisioning uniqueness, physical debug, privacy indicator accuracy, interrupted storage commits, file/clipboard/notification abuse, DMA buffer lifetime and owner reset.

They are **not implemented or executed**. Suggested order:

1. **Before P0:** close API ownership, ingress contracts and authority gaps; identify test fixtures.
2. **During P0:** implement only minimal vertical slices with receiver-side caller identity and data-owner authorization.
3. **Before enabling app/hardware features:** run negative tests against selected portal, radio, media, sensor, USB and storage providers.
4. **Before production:** complete target-board boot/update/key/debug, network, privacy, recovery, supply-chain and independent review evidence.

## 8. Open decisions and limitations

Still OPEN: SoC and boot chain; DMA/IOMMU topology; modem transport/protocol; radio/camera/audio/sensor/USB controllers; service process/UID/SELinux mapping; final portal/D-Bus APIs; filesystem/database/CE layout; resolver/firewall/VPN enforcement; clipboard lifecycle; diagnostic retention/export; reset and secure-erasure evidence.

Feature-specific flows must be marked selected or not applicable only after the product decision is recorded. Unselected hardware is not considered tested or secure.

## 9. Normative sources

- [03 — System Architecture](03-system-architecture.md)
- [04 — Hardware Architecture](04-hardware-architecture.md)
- [07 — Security Architecture](07-security-architecture.md)
- [08 — Data and Identity Architecture](08-data-and-identity-architecture.md)
- [09 — Application Architecture](09-application-architecture.md)
- [10 — System Services Architecture](10-system-services-architecture.md)
- [12 — Display and Input](12-display-and-input-architecture.md)
- [14 — Battery and Charging](14-battery-charging-and-energy-storage-architecture.md)
- [15 — Connectivity and Radio](15-connectivity-radio-and-rf-architecture.md)
- [16 — Audio and Acoustics](16-audio-and-acoustic-architecture.md)
- [17 — Camera and Imaging](17-camera-and-imaging-architecture.md)
- [18 — Location and Sensors](18-location-and-sensor-architecture.md)
- [20 — Connectivity and Network Security](20-connectivity-and-network-security-architecture.md)
- [21 — Privacy Controls](21-privacy-controls-permissions-and-security-transparency.md)
- [24 — Device Lifecycle](24-device-setup-provisioning-and-lifecycle.md)
- [25 — Build and Release](25-build-system-ci-cd-reproducible-builds-and-release-engineering.md)
- [27 — Observability and Diagnostics](27-observability-diagnostics-logging-and-crash-reporting.md)
- [28 — Reliability and Recovery](28-system-reliability-fault-tolerance-and-recovery-engineering.md)
- [30 — Storage and Data Integrity](30-storage-persistence-and-data-integrity-architecture.md)
- [System-wide Security Threat Model](system-security-threat-model.md)
- [D-Bus caller authorization](../interfaces/dbus/identity-profile-authorization.md)
- [D-Bus session/auth wire contract](../interfaces/dbus/internal-session-auth-wire-contract.md)
- [Cross-service recovery contract](../interfaces/dbus/cross-service-recovery-contract.md)

The complete structured register is in `system-data-flow-and-attack-surface-map.json`.
