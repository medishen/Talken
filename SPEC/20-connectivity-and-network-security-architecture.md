# 20 — Connectivity and Network Security Architecture

> **Status:** Draft  
> **Direction:** Default-deny host networking, brokered connectivity policy, explicit application network grants, privacy-aware DNS, and fail-closed VPN policy where requested  
> **Implementation maturity:** Architecture and requirements defined; firewall backend, resolver configuration, VPN implementation, per-app enforcement mechanism, and hardware capabilities remain subject to validation

## 1. Purpose and scope

This document defines TALKEN's product-level security and privacy architecture for IP networking: host firewall policy, application network access, DNS, VPN, Wi-Fi trust, hotspot/tethering, credential handling, network metadata, and failure behavior.

It complements [15 — Connectivity, Radio and RF Architecture](15-connectivity-radio-and-rf-architecture.md), ADR-0012, the application sandbox baseline, and the system-service architecture.

This document does not select modem, Wi-Fi or Bluetooth hardware; define cellular bands or operator profiles; replace NetworkManager, ModemManager, BlueZ, or the Linux networking stack; or promise anonymity. Radio control and RF coexistence remain in Stage 12 / document 15. This stage defines the host and product policy applied above those interfaces.

## 2. Security goals and principles

1. **Default deny inbound:** Unsolicited inbound traffic MUST be blocked unless an explicit product feature and owner-authorized policy requires it.
2. **Least privilege for applications:** Network access is a capability, not an implicit entitlement.
3. **One policy authority:** TALKEN Connectivity Service owns product-level connection policy and coordinates NetworkManager; firewall policy is applied by a privileged, narrowly scoped system component.
4. **No silent bypass:** VPN, DNS privacy, firewall and application restrictions MUST have explicit failure and fallback behavior.
5. **No false anonymity claims:** VPN, encrypted DNS, randomized MAC addresses and private browsing each address different threats and have limitations.
6. **Preserve network correctness:** IPv4, IPv6, DHCP, ICMP/ICMPv6, path MTU discovery, captive portals, emergency communication and local-network discovery require explicit, tested policy.
7. **Minimal metadata:** Network logs and diagnostics MUST avoid retaining payloads, browsing histories, stable identifiers and unnecessary destination details.
8. **Power-aware policy:** Scanning, keepalives, VPN tunnels, DNS transport and background network jobs MUST coordinate with Power Manager.
9. **No custom cryptography or TLS interception:** Use maintained protocol implementations and the system trust store.
10. **User control and clarity:** The owner must be able to inspect active connections, grants, VPN state, and hotspot sharing in understandable settings.

## 3. Threat model and trust boundaries

The design MUST account for hostile Wi-Fi access points, local-network attackers, malicious captive portals, DNS manipulation, rogue DHCP/RA services, unsolicited inbound packets, compromised or malicious applications, malicious hotspot clients, VPN endpoint compromise, resolver compromise, modem/baseband-originated traffic, and privilege escalation in networking services.

Trust boundaries:
- **Untrusted networks:** Wi-Fi, cellular networks, Ethernet/USB tethering and peer networks.
- **Radio/modem boundary:** Modem/baseband and radio firmware remain outside the Linux host's trusted computing base; host-facing parsers and control interfaces require isolation and validation.
- **Kernel networking boundary:** Kernel networking, netfilter, routing, conntrack, network namespaces and drivers are privileged attack surface.
- **Connectivity Service:** Product policy authority for connection selection, trust classification and user-facing network state.
- **NetworkManager and radio adapters:** Maintained connection/control mechanisms, not the ultimate owner of app permission policy.
- **Firewall policy component:** Privileged enforcement point for host and forwarding policy.
- **DNS resolver:** System resolver and per-link DNS policy boundary.
- **VPN provider:** A network path and trust relationship, not an automatic anonymity guarantee.
- **Applications:** Untrusted clients subject to Flatpak, SELinux, permission and network policy.
- **Owner:** Controls saved networks, application grants, VPN profiles, hotspot and privacy settings.

A compromised kernel or privileged firewall component can bypass host-level network controls. Application sandboxing and firewall policy are defense in depth, not a guarantee against kernel compromise.

## 4. Network architecture and policy ownership

- NetworkManager remains the connection manager for Wi-Fi and cellular data, consistent with ADR-0012.
- ModemManager and Telephony remain authoritative for modem control, SIM/subscriber lifecycle and cellular call state.
- TALKEN Connectivity Service owns product-level policy: preferred network, connection trust, metering, auto-join, user consent, application network grants, VPN state coordination, hotspot policy and system network status.
- A dedicated logical Firewall Policy component applies the reviewed host firewall policy. It MAY be implemented inside Connectivity Service only if privilege separation, failure containment and testability remain adequate.
- Resolver configuration is coordinated by Connectivity Service; one documented system resolver path MUST be authoritative. The exact resolver implementation remains OPEN.
- Applications MUST NOT receive unrestricted access to NetworkManager, ModemManager, firewall administration, routing tables, resolver configuration or raw radio control APIs.
- Provider-specific APIs remain behind adapters; no custom replacement for maintained Linux network stacks is proposed.

## 5. Host firewall and traffic filtering

### 5.1 Baseline policy

Production devices MUST use a stateful host firewall with default-deny unsolicited inbound behavior for both IPv4 and IPv6.

The policy MUST:
- Permit loopback traffic.
- Permit established/related return traffic according to connection-tracking state.
- Explicitly allow only required system protocols and services.
- Restrict management/control listeners to intended local interfaces and authenticated callers.
- Prevent accidental exposure on Wi-Fi, cellular, USB, Bluetooth PAN and hotspot-facing interfaces.
- Apply equivalent security intent to IPv4 and IPv6; IPv6 MUST NOT become a bypass.
- Handle ICMP and ICMPv6 correctly, including required error and path-MTU behavior.
- Define DHCP, DHCPv6, router advertisement, neighbor discovery, DNS, VPN transport and captive-portal exceptions.
- Remove temporary exceptions when their owning connection/session ends.
- Be resilient to interface rename, hotplug, reconnect, suspend/resume and modem reset.
- Persist a known-safe ruleset and recover safely after interrupted policy updates.

### 5.2 Backend

Linux nftables is the preferred candidate for a maintainable stateful policy engine, subject to Yocto integration and target-kernel validation. This is a proposed implementation direction, not a final dependency selection.

The design MUST avoid maintaining competing firewall managers or independent rulesets that overwrite one another. Rule ownership, table/chain naming, atomic updates, diagnostics and extension points MUST be documented. Legacy iptables compatibility MUST NOT be assumed as the product policy interface.

### 5.3 Inbound exposure and local services

No development server, debug listener, remote shell, D-Bus service or diagnostic endpoint may become network-reachable in production by default. Local IPC remains local; system bus access MUST NOT be bridged to network interfaces. Remote administration, if ever supported, requires a separate threat model, authenticated enrollment, explicit owner enablement, visible status and time-bounded access.

## 6. Application network access

ADR-0006 and APP-009 already establish that network access is unavailable to applications by default unless specifically granted. TALKEN MUST preserve this policy.

- Network permission MUST be explicit, attributable to authenticated app identity and revocable.
- Permission UX MUST distinguish no network, local-network access, and broader internet access where the implementation can reliably enforce those distinctions.
- Background network activity MUST be separately governed by lifecycle, data, battery and user policy.
- Permission changes MUST take effect for existing processes/sockets according to a documented revocation model.
- App installation or update MUST NOT silently expand network capability.
- Apps MUST NOT control host routes, DNS, firewall, VPN configuration, modem interfaces or system proxy settings.
- A Flatpak network-sharing permission is a coarse capability. TALKEN MUST NOT claim per-destination or per-app packet enforcement unless the selected identity-to-network enforcement mechanism is implemented and tested.
- Per-app VPN, per-app firewall, network namespaces, cgroup/eBPF-based attribution or other finer-grained controls remain OPEN pending a measured design; none is assumed available merely because Flatpak is used.
- Core system services receive narrowly scoped network access through service identity and policy, not broad application grants.
- An app that needs a Wi-Fi connection MUST use a trusted system selection/connection portal; it does not receive the full scan list or stable BSSID by default.
- An app that needs a Bluetooth peer MUST use the trusted nearby-device selection flow; it receives only the selected peer/service handle and minimum necessary metadata.
- No app-facing API returns the production device identity or certificate. If a concrete first-party remote service later requires device authentication, it MUST use a trusted broker with a distinct pairwise relying-party-scoped credential; the same production device certificate MUST NOT be reused across unrelated relying parties. See [ADR-0039](decisions/ADR-0039-purpose-scoped-device-and-application-identifiers.md).
- Raw cell identifiers, hardware MAC/BSSID, IMSI/ICCID/EID and persistent nearby-device observations remain in Connectivity/Telephony/provider domains. No general network/device ID getter is exposed.
- Continuous/background scan access requires a distinct capability, explicit purpose, owner authorization, bounded rate/duration, and revocation. A generic network-connect capability does not grant continuous location/nearby discovery.
## 7. DNS and name-resolution privacy

The system MUST have one documented resolver path and clear ownership of per-link DNS settings, split DNS, VPN DNS and fallback.

Requirements:
- Apps use the system resolver by default; direct resolver configuration or raw DNS access requires explicit policy.
- Resolver selection and per-link DNS settings MUST be protected from untrusted DHCP, RA or application modification.
- DNSSEC validation and encrypted DNS are separate properties: DNSSEC validates signed DNS data where available; DoT/DoH encrypts transport to a resolver but does not itself prove that returned data is correct.
- Strict encrypted-DNS mode MUST authenticate the configured resolver and MUST fail visibly rather than silently fall back to plaintext.
- Opportunistic encryption MUST be labelled as opportunistic and MUST NOT be represented as downgrade-resistant.
- The owner MAY select a resolver or managed/private DNS profile; TALKEN MUST NOT hardcode a third-party public resolver as the only option.
- VPN DNS and split-DNS rules MUST be applied consistently with tunnel routing and removed when the profile ends.
- LLMNR, mDNS and other local discovery protocols MUST be disabled by default where not required, and enabled only on explicitly scoped trusted/local-network use cases.
- DNS cache, query logging and diagnostics MUST minimize retained query data and provide documented retention behavior.
- Captive portal detection and enterprise/private DNS zones require explicit exceptions and clear UI; exceptions MUST NOT silently weaken the global strict-DNS setting.

systemd-resolved is an evaluation candidate because the selected platform already uses systemd, but its DNSSEC, DNSOverTLS and per-link behavior must be validated on the chosen Yocto version. Strict and opportunistic modes have materially different downgrade/failure semantics.

## 8. VPN and secure tunnel policy

VPN is an optional system capability. It protects traffic between the device and a VPN endpoint under the selected protocol and trust model; it does not make the user anonymous, protect compromised endpoints, or remove trust from the VPN provider.

- VPN profiles MUST be owner-controlled, authenticated and stored through protected credential/key facilities.
- VPN protocol implementations MUST use maintained, reviewed software; no custom tunnel protocol or cryptography.
- WireGuard MAY be evaluated as a candidate; IPsec and other maintained protocols MAY be considered where interoperability or enterprise requirements justify them.
- VPN profile import MUST validate format, identity, keys and routing directives; untrusted profile files MUST NOT gain arbitrary system privileges.
- A system-wide kill switch MUST be available when the owner enables an always-on/required VPN policy.
- Kill-switch behavior MUST cover IPv4, IPv6, DNS, reconnect, boot, suspend/resume and interface changes; emergency communication and explicitly approved local services require carefully scoped exceptions.
- If the required tunnel fails, policy MUST either block protected traffic or clearly report an owner-authorized fallback. No silent bypass.
- Split tunneling and per-app VPN remain optional and require explicit route/app identity policy.
- VPN state, endpoint, connected duration and data use MUST be visible to the owner without exposing private keys.
- VPN credentials and private keys MUST be protected by the Key Broker or an equivalent protected credential facility; secret material MUST NOT be stored in world-readable profiles or logs.

## 9. Wi-Fi trust and saved network handling

Radio capability and Wi-Fi hardware selection remain in document 15. This section defines host security behavior.

- Open networks MUST be identified as unencrypted at the link layer; users MUST NOT be told that HTTPS or VPN makes the access point trusted.
- Saved network credentials MUST be protected at rest and accessible only to authorized system services.
- Auto-join policy MUST be owner-configurable; automatic joining of unknown/open networks SHOULD be disabled by default.
- Network identity MUST be validated using the configured security mode and available authentication data; SSID alone is not proof of network identity.
- Enterprise EAP credentials and certificates require protected storage, lifecycle and server validation policy.
- MAC randomization SHOULD be used where supported and compatible, with documented per-network/per-session behavior and limitations.
- Hardware MAC/BSSID and persistent scan history MUST NOT be exposed to ordinary apps by default. A trusted user-selection portal returns only the selected network or a narrow revocable connection handle.
- Randomized MAC behavior MUST be managed by the trusted Connectivity service; apps cannot read the factory MAC or request stable MAC reuse for tracking.
- Background scans and nearby-network observations require a distinct purpose-scoped permission and bounded collection policy.
- Wi-Fi scanning and auto-join MUST be bounded for privacy and power.
- A connection's trust classification MUST be visible and MUST NOT be inferred solely from its SSID or signal strength.
- Captive portal interactions MUST be isolated from privileged settings and must not silently install certificates or change DNS/VPN/firewall policy.

## 10. Hotspot, tethering and local network sharing

Hotspot and tethering are explicit owner-controlled sharing modes.

- Forwarding MUST be disabled when hotspot/tethering is off.
- Enabling sharing MUST require explicit owner action and clear indication of the upstream and downstream interfaces.
- Client isolation SHOULD be enabled by default where supported; local peer-to-peer access requires an explicit use case.
- Firewall/NAT rules MUST restrict hotspot clients from reaching host control planes, privileged services, unrelated local interfaces and other clients unless explicitly allowed.
- IPv4 and IPv6 forwarding, router advertisements, DHCP and DNS proxy behavior MUST be documented and tested.
- Hotspot credentials MUST be strong, generated or owner-configured securely, stored protected, and never logged.
- Disabling hotspot MUST tear down forwarding, leases and temporary rules.
- USB tethering, Bluetooth PAN and Wi-Fi hotspot MUST follow the same policy ownership and lifecycle principles.

## 11. Credentials, certificates and trust stores

- Wi-Fi, VPN, enterprise EAP and proxy credentials MUST be stored by authorized system components using protected storage and least-privilege access.
- Applications MUST NOT read system network credentials or private keys.
- TLS server authentication MUST use maintained system/application trust mechanisms; applications MUST NOT disable certificate validation to make connections succeed.
- System trust-store updates MUST be authenticated, reviewed and coordinated with the signed OS update lifecycle.
- User-installed CAs, if supported, MUST be explicitly owner-approved, visible, scoped and removable. They MUST NOT silently become trusted by all apps or privileged services.
- TALKEN MUST NOT perform TLS interception or install a system-wide interception CA as a network security feature.
- Certificate expiry, revocation checking limitations, time synchronization and captive portal interactions MUST have documented behavior.

## 12. Privacy, telemetry and diagnostics

- Network diagnostics MUST default to metadata-minimized collection.
- Packet payload capture MUST be off by default and require an explicit diagnostic action, clear warning, limited duration and secure export.
- Logs SHOULD record state transitions, error categories, interface class and coarse counters rather than full domains, URLs, packet contents or stable subscriber identifiers.
- Stable hardware/subscriber identifiers MUST NOT be exposed to apps or remote services without an explicit authorized purpose.
- Stable device, subscriber, app-install, package/publisher, certificate and pairwise relying-party identifiers MUST NOT enter default network logs, metrics, traces or diagnostic bundles. Use short-lived boot/session/operation correlation only.
- Raw scan results, BSSID/MAC, cell identifiers and nearby-device histories MUST NOT be logged or retained by default.
- Connectivity UI MUST disclose active VPN, hotspot sharing, metered state and sensitive connection permissions.
- Any optional diagnostic upload requires owner consent and data minimization.
- Saved network history and identifiers require retention, deletion and backup behavior.

## 13. Power, roaming and degraded operation

Network security policy MUST cooperate with the Power Manager and radio architecture:
- Background scans, keepalives, VPN rekey/heartbeat and DNS activity MUST be bounded.
- Suspend/resume MUST preserve firewall policy and required tunnel state or apply the configured fail-closed behavior.
- Cellular handover, Wi-Fi-to-cellular transitions, roaming and modem resets MUST NOT create transient unfiltered routes.
- Low battery and thermal policy MAY reduce nonessential background connectivity but MUST NOT silently weaken security controls.
- Emergency calls and legally required emergency communication MUST follow Telephony and radio safety policy; network firewall/VPN rules MUST NOT block the modem's required emergency path.
- When connectivity is unavailable, local device operation MUST remain functional wherever the feature does not inherently require a network.

## 14. Requirements

### NET — Host networking and policy

- **NET-001:** Production devices MUST apply default-deny unsolicited inbound filtering for IPv4 and IPv6.
- **NET-002:** Firewall policy MUST explicitly allow required loopback, established/related, DHCP, ICMP/ICMPv6, neighbor discovery, DNS and VPN traffic.
- **NET-003:** No privileged service or debug listener MUST be exposed to untrusted interfaces by default.
- **NET-004:** Firewall policy MUST survive reconnect, interface changes, suspend/resume and modem reset without an unfiltered transition.
- **NET-005:** Firewall rules MUST have a single documented owner and atomic update/recovery behavior.
- **NET-006:** Hotspot/tethering forwarding MUST be disabled by default and removed when sharing stops.
- **NET-007:** Hotspot clients MUST be isolated from host control planes and unrelated interfaces by default.
- **NET-008:** IPv6 MUST receive equivalent security policy and MUST NOT bypass IPv4 restrictions.

### APPNET — Application network access

- **APPNET-001:** Application network access MUST be denied by default, consistent with APP-009.
- **APPNET-002:** Network grants MUST be attributable to app identity, explicit, revocable and visible to the owner.
- **APPNET-003:** App installation/update MUST NOT silently expand network permissions.
- **APPNET-004:** Applications MUST NOT administer firewall, routes, DNS, VPN, modem or host network configuration.
- **APPNET-005:** Per-app or per-destination enforcement MUST NOT be claimed unless identity attribution and enforcement are validated on target hardware/software.
- **APPNET-006:** Background network activity MUST be governed by lifecycle, owner policy and power constraints.
- **APPNET-007:** Generic network permission MUST NOT imply access to full Wi-Fi/Bluetooth scans, raw radio identifiers, cell IDs or location. These require separate named capabilities and portal-mediated outputs.

### DNS — Name resolution

- **DNS-001:** TALKEN MUST define one authoritative system resolver path and documented per-link DNS ownership.
- **DNS-002:** Untrusted network configuration MUST NOT silently override owner-pinned resolver or VPN DNS policy.
- **DNS-003:** Strict encrypted DNS MUST authenticate its resolver and MUST NOT silently downgrade to plaintext.
- **DNS-004:** Opportunistic DNS encryption MUST be identified as downgradeable and MUST NOT be described as strict.
- **DNS-005:** DNSSEC validation and encrypted DNS transport MUST be represented as separate security properties.
- **DNS-006:** LLMNR, mDNS and local discovery MUST be disabled by default unless an explicit scoped feature requires them.
- **DNS-007:** DNS logs and caches MUST follow documented minimization and retention policy.

### VPN — Tunnels

- **VPN-001:** VPN profiles and credentials MUST be owner-controlled and protected at rest.
- **VPN-002:** Required/always-on VPN policy MUST provide a system-wide kill switch covering IPv4, IPv6 and DNS.
- **VPN-003:** Tunnel failure MUST follow explicit fail-closed or owner-authorized fallback policy.
- **VPN-004:** VPN route exceptions MUST be narrow, documented and visible; emergency communication must remain functional.
- **VPN-005:** VPN implementation MUST use maintained protocol software and MUST NOT introduce custom cryptography.
- **VPN-006:** Per-app VPN and split tunneling MUST remain OPEN until app identity and route enforcement are validated.

### WIFI — Network trust and privacy

- **WIFI-001:** Saved Wi-Fi credentials MUST be protected and accessible only to authorized services.
- **WIFI-002:** Unknown/open network auto-join SHOULD be disabled by default.
- **WIFI-003:** Network trust MUST NOT be inferred from SSID or signal strength alone.
- **WIFI-004:** MAC randomization SHOULD be used where supported, with limitations documented.
- **WIFI-005:** Captive portal handling MUST NOT silently change trust stores, DNS, VPN or firewall policy.
- **WIFI-006:** Ordinary apps MUST NOT receive raw Wi-Fi scan lists, persistent BSSID history or hardware MAC; user selection MUST be mediated by a trusted portal.
- **WIFI-007:** Bluetooth nearby-device selection MUST return only the user-selected peer/service handle and minimum necessary fields; raw discovery lists are denied by default.

### PRIVNET — Privacy and operations

- **PRIVNET-001:** Network diagnostics MUST minimize domains, URLs, payloads and stable identifiers.
- **PRIVNET-002:** Packet capture MUST be off by default and require explicit, time-bounded owner action.
- **PRIVNET-003:** Network credentials and private keys MUST NOT appear in logs, telemetry or diagnostic exports.
- **PRIVNET-004:** Network policy MUST coordinate with Power Manager and MUST NOT silently weaken security to save energy.
- **PRIVNET-005:** Connectivity transitions MUST NOT create an unfiltered route or bypass an enabled VPN kill switch.
- **PRIVNET-006:** Network logs and diagnostics MUST exclude stable device/subscriber/app-install/certificate identifiers and raw scan/nearby-device metadata by default.

## 15. Open decisions

1. Firewall backend, ruleset ownership and Yocto packaging/integration.
2. Exact resolver implementation and systemd-resolved suitability for selected Yocto release.
3. DNSSEC validation policy and supported private/split-DNS cases.
4. Strict encrypted DNS UX, resolver selection and captive portal exceptions.
5. Application network grant granularity and enforcement mechanism beyond Flatpak's coarse network capability.
6. System VPN protocol set, WireGuard/IPsec evaluation and credential provider.
7. Always-on VPN, kill-switch exceptions and emergency-path integration.
8. Per-app VPN and split-tunnel requirements.
9. Wi-Fi enterprise EAP, certificate and MAC randomization behavior.
10. Hotspot IPv6, client isolation and local discovery requirements.
11. Network diagnostics retention, packet capture and consent UX.
12. Network namespace/cgroup/eBPF suitability, complexity and measured overhead.

## 16. Exit criteria

This architecture is ready for implementation selection when:
- A candidate firewall backend is integrated in Yocto and verified for IPv4/IPv6.
- Default-deny inbound policy is tested across Wi-Fi, cellular, USB and hotspot interfaces.
- Firewall continuity is demonstrated across reconnect, suspend/resume, handover and modem reset.
- App network grants and revocation are proven with real sandboxed apps; claims match enforcement granularity.
- Resolver behavior is tested for strict encrypted DNS, DNSSEC, captive portal, VPN and private split DNS.
- VPN kill switch is tested against IPv4/IPv6/DNS leaks, boot, tunnel failure, reconnect and suspend.
- Hotspot client isolation and forwarding teardown are validated.
- Network credentials and diagnostics pass storage/logging/privacy review.
- Power, latency, boot-time and memory overhead are measured on candidate hardware.

## 17. References

- [15 — Connectivity, Radio and RF Architecture](15-connectivity-radio-and-rf-architecture.md)
- [ADR-0012 — Brokered Multi-Radio Architecture and Baseband Isolation](decisions/ADR-0012-brokered-radio-and-baseband-isolation.md)
- [07 — Security Architecture](07-security-architecture.md)
- [09 — Application Architecture](09-application-architecture.md)
- [10 — System Services Architecture](10-system-services-architecture.md)
- [06 — Power Architecture](06-power-architecture.md)
- [Linux nftables documentation](https://www.netfilter.org/projects/nftables/)
- [Linux Netfilter documentation](https://www.kernel.org/doc/html/latest/networking/netfilter.html)
- [systemd-resolved configuration reference](https://www.freedesktop.org/software/systemd/man/latest/resolved.conf.html)
- [NetworkManager API and settings reference](https://networkmanager.dev/docs/api/latest/)
- [WireGuard overview](https://www.wireguard.com/)
- [WireGuard quick start](https://www.wireguard.com/quickstart/)
- [Flatpak sandbox permissions](https://docs.flatpak.org/en/latest/sandbox-permissions.html)

These references describe upstream capabilities. They do not prove that the selected Yocto release, kernel, resolver, VPN provider or future hardware supports every feature or meets TALKEN's security requirements.


## 18. Privacy Dashboard and network-access transparency

Connectivity Service remains authoritative for app network grants and network policy; the firewall/resolver/VPN components enforce their respective mechanisms. The Privacy Dashboard may summarize an app's network authorization and relevant active connectivity/VPN state, but it MUST NOT imply destination-level visibility or per-app enforcement unless the selected implementation can reliably attribute and enforce it.

Network access history MUST avoid payloads, full URLs, credentials and unnecessary stable identifiers. Packet capture remains a separate explicit diagnostic action under Stage 20 policy, not a background privacy-history feature.

See [21 — Privacy Controls, Permissions and Security Transparency](21-privacy-controls-permissions-and-security-transparency.md). Network state presentation must preserve the limitations already documented for Flatpak's coarse network grant.
