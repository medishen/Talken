# ADR-0012 — Brokered Multi-Radio Architecture and Baseband Isolation

- Status: PROPOSED
- Date: 2026-12-30
- Decision owners: TALKEN maintainers

## Context

TALKEN requires a smartphone connectivity architecture that may include cellular, Wi-Fi, Bluetooth, GNSS, and NFC. These technologies have different hardware, power, security, privacy, certification, and software integration requirements.

The project has already selected NetworkManager for connection management and ModemManager behind the Telephony Service for cellular modem control. It also has separate Connectivity, Telephony, Location, and other service boundaries.

The remaining architecture question is how to keep these radio domains replaceable and secure without exposing vendor-specific controls or raw radio hardware to applications.

## Constraints

- Linux is the operating-system baseline.
- NetworkManager remains the selected connection-management backend.
- ModemManager remains the cellular modem abstraction, behind TALKEN Telephony Service.
- Connectivity and Telephony remain separate logical service owners.
- The modem/baseband may run vendor-controlled firmware and must be treated as a separate trust boundary.
- SIM/subscriber, device, owner, and application identities are separate.
- Radio power behavior must coordinate with Power Manager.
- Radio capability scope, bands, hardware, operators, antennas, and certifications remain OPEN.
- Applications must use authorized product APIs and must not directly access raw radio-control hardware.

## Options considered

### Option A — Applications control radio stacks and device nodes directly

Allow apps to invoke NetworkManager/ModemManager APIs, open raw HCI/NFC/serial/control devices, or issue vendor commands.

Advantages:
- Direct access to hardware-specific functionality.
- Fewer apparent system-service APIs during early experimentation.

Disadvantages:
- Breaks least-privilege and service ownership.
- Leaks modem, subscriber, device, and nearby-device identifiers.
- Couples applications to modem vendors, driver details, and firmware.
- Makes global radio policy, airplane mode, power, regulatory constraints, and emergency behavior difficult to enforce.
- Expands the attack surface and increases the risk of unsafe or non-compliant radio configuration.

### Option B — Brokered multi-radio architecture with isolated modem boundary (recommended)

Keep each radio behind its platform driver and trusted system integration. Use NetworkManager for network connection management, ModemManager behind Telephony, BlueZ as the Bluetooth stack candidate, Linux radio subsystems where supported, and product-level Location/NFC services. Applications request scoped product capabilities through portals and APIs.

Advantages:
- Consistent product-level behavior independent of modem and radio vendor.
- Preserves data ownership, power policy, privacy, and authorization boundaries.
- Allows hardware substitutions while minimizing app-facing changes.
- Makes regional regulatory constraints, operator profiles, firmware lifecycle, and coexistence visible architecture inputs.
- Aligns with existing System Services and Application Architecture decisions.

Disadvantages:
- Requires additional service/API and adapter integration.
- Some radio functions depend on vendor-specific daemons, firmware, or proprietary protocols.
- End-to-end behavior must be validated across multiple systems and actual operators.

### Option C — One unified custom radio daemon and proprietary control plane

Replace or bypass existing stacks and centralize all radio control in a new TALKEN radio subsystem.

Advantages:
- One product-specific control model.
- Direct control over service implementation and interfaces.

Disadvantages:
- Duplicates large portions of maintained Linux radio stacks.
- Creates a substantial protocol, certification, security, and maintenance burden.
- Risks losing hardware support and community/vendor fixes.
- Conflicts with the project's simplicity and maintainability goals without evidence of a concrete upstream gap.

## Decision

**PROPOSED: adopt Option B as the connectivity and radio architecture baseline.**

The project should keep each radio behind its maintained kernel/firmware interface and a trusted system-service adapter.

- Cellular control remains behind ModemManager and the TALKEN Telephony Service.
- Cellular data and Wi-Fi network connection state remain behind NetworkManager and the TALKEN Connectivity Service.
- Bluetooth uses BlueZ as the preferred Linux stack candidate, with PipeWire/WirePlumber integration for audio where supported.
- GNSS providers remain behind the Location Service.
- NFC, if selected, uses the Linux NFC subsystem where supported and a trusted service/broker for product-level access.
- SIM/eSIM lifecycle remains a Telephony/identity responsibility with trusted UI and eUICC security.
- Power Manager coordinates radio power and wake policy.
- The modem/baseband is treated as untrusted at the host interface, with restricted device access, parsing, network ingress, firmware lifecycle, and recovery.

This decision defines ownership and trust boundaries. It does not select radio hardware, frequency bands, modem vendors, SIM/eSIM topology, Wi-Fi/Bluetooth versions, GNSS/NFC inclusion, or antenna design.

## Consequences

Positive:
- Clear separation between radio control, user applications, and product policy.
- Sensitive subscriber and device identifiers remain within trusted service boundaries.
- Hardware- and vendor-specific details are contained behind adapters.
- Coexistence, energy, certification, and operator requirements become testable.
- Existing software decisions are preserved rather than replaced.

Negative:
- Each radio requires integration and validation on actual selected hardware.
- Vendor dependencies and proprietary components may still be necessary.
- Operator acceptance and regional certification can dominate modem selection timelines.
- A shared multi-radio chip may introduce concurrency and firmware coupling that cannot be assessed from individual feature datasheets.

Neutral:
- Final radio capabilities and hardware remain subject to product scope and evidence.

## Validation

1. Demonstrate cellular control through ModemManager and TALKEN Telephony Service on a candidate modem.
2. Verify NetworkManager/Connectivity Service behavior for Wi-Fi and cellular data, including handover and suspend.
3. Validate modem host-interface isolation, malformed input handling, firmware update, and reset/recovery.
4. Verify raw modem, HCI, NFC, location-provider, and radio-control interfaces are not exposed to ordinary applications.
5. Validate SIM/eSIM provisioning, profile operations, and identifier privacy if eSIM is selected.
6. Verify Wi-Fi security/regulatory behavior, Bluetooth profiles and audio, GNSS privacy/power, and NFC access for selected capabilities.
7. Test the required concurrent-radio coexistence matrix in the intended mechanical configuration.
8. Complete target-market operator, RED/CRA, RF exposure, EMC, and other certification evidence before product release.

## References

- [15 — Connectivity, Radio and RF Architecture](../15-connectivity-radio-and-rf-architecture.md)
- [10 — System Services Architecture](../10-system-services-architecture.md)
- [07 — Security Architecture](../07-security-architecture.md)
- [08 — Data and Identity Architecture](../08-data-and-identity-architecture.md)
- [06 — Power Architecture](../06-power-architecture.md)
- ModemManager: https://freedesktop.org/software/ModemManager/doc/latest/ModemManager/
- NetworkManager: https://www.networkmanager.dev/docs/api/latest/
- BlueZ: https://bluez.github.io/
- Linux cfg80211: https://docs.kernel.org/driver-api/80211/cfg80211.html
- Linux NFC: https://docs.kernel.org/networking/nfc.html
- GSMA eSIM specifications: https://www.gsma.com/solutions-and-impact/technologies/esim/esim-specification/
- Radio Equipment Directive: https://eur-lex.europa.eu/eli/dir/2014/53/oj/eng
- Delegated Regulation (EU) 2026/339: https://eur-lex.europa.eu/eli/reg_del/2026/339/oj
- Cyber Resilience Act: https://eur-lex.europa.eu/eli/reg/2024/2847/oj
