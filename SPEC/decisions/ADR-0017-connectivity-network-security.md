# ADR-0017 — Brokered Connectivity Policy and Default-Deny Network Security

- **Status:** PROPOSED
- **Date:** 2026-12-30
- **Decision owners:** TALKEN project

## Context

TALKEN already uses NetworkManager for connection management and defines a brokered multi-radio architecture in ADR-0012. Its security baseline requires deny-by-default network exposure, while the application model denies network access by default unless specifically granted. The product needs a coherent policy layer for firewalling, app network access, DNS, VPN, Wi-Fi trust and tethering without replacing maintained Linux networking components.

## Constraints

- ADR-0002, ADR-0004, ADR-0006, ADR-0007 and ADR-0012 remain authoritative.
- ModemManager/Telephony own modem control and subscriber lifecycle; NetworkManager manages connections.
- TALKEN Connectivity Service owns product-level connectivity policy.
- Core local operation MUST NOT depend on cloud services.
- IPv4 and IPv6 receive equivalent protection.
- No custom cryptography or TLS interception.
- Security and privacy claims must match demonstrated enforcement.

## Options considered

### Option A — Delegate all policy to NetworkManager and application sandboxes

Advantages: fewer components and close alignment with existing stack.

Disadvantages: does not by itself define one product firewall policy, VPN kill switch, DNS trust behavior, or consistent hotspot isolation.

### Option B — Replace Linux networking with a custom TALKEN stack

Advantages: maximum control over APIs and policy.

Disadvantages: duplicates mature networking infrastructure, increases attack surface and maintenance, and conflicts with simplicity and upstream support goals.

### Option C — Keep maintained Linux networking components and add a brokered TALKEN policy/enforcement layer

Advantages: preserves NetworkManager and kernel mechanisms while centralizing product policy, app grants and fail-closed behavior.

Disadvantages: requires careful integration, clear rule ownership and end-to-end testing across interfaces and transitions.

## Proposed decision

Adopt Option C as the proposed architecture direction:

1. NetworkManager remains the connection manager; TALKEN Connectivity Service owns product policy.
2. Production host networking uses a stateful default-deny inbound firewall for IPv4 and IPv6.
3. nftables is the preferred firewall candidate, pending Yocto and target-kernel validation.
4. Application network access remains denied by default, consistent with ADR-0006. Flatpak network sharing is treated as a coarse capability; finer per-app/destination enforcement is not claimed until validated.
5. One authoritative resolver path is required. systemd-resolved is an evaluation candidate, not an unconditional selection.
6. Strict encrypted DNS must authenticate its resolver and fail visibly without silent plaintext downgrade. DNSSEC and encrypted DNS are separate properties.
7. VPN is optional; when an owner enables required/always-on VPN, a system-wide IPv4/IPv6/DNS kill switch is required, with narrow documented exceptions for required emergency communication.
8. WireGuard may be evaluated; no VPN protocol is selected.
9. Hotspot/tethering is owner-enabled, default-off, and isolates clients from host control planes by default.
10. Credentials and private keys are protected through trusted system services and Key Broker integration.
11. Network diagnostics minimize metadata and disable packet capture by default.

## Consequences

Positive:
- Clear policy ownership without replacing mature Linux components.
- IPv4/IPv6, DNS, VPN and hotspot behavior become testable.
- Application network access is treated as an explicit capability.
- No silent VPN/DNS downgrade is accepted.
- Hardware/vendor details remain behind adapters.

Risks:
- Firewall and route policy must be carefully coordinated with NetworkManager, VPN and modem transitions.
- Fine-grained per-app enforcement may require additional kernel or sandbox integration.
- Strict DNS and VPN policies can conflict with captive portals, enterprise networks and private DNS zones.
- IPv6 and emergency-path exceptions require thorough testing.
- Additional policy services add RAM, boot-time and maintenance costs.

## Explicitly OPEN

Firewall backend final selection, resolver implementation, DNSSEC policy, strict DNS UX, VPN protocols, always-on behavior, per-app VPN, fine-grained app network enforcement, hotspot IPv6/client isolation, enterprise EAP and diagnostic retention remain OPEN.

## Validation

Validate the proposed direction on a Yocto prototype: firewall continuity and default-deny behavior across IPv4/IPv6 and all network interfaces; app grant/revocation; strict DNS and DNSSEC semantics; VPN kill-switch leaks; captive portal and split DNS; hotspot isolation; credential protection; and power/performance overhead.

## References

- [20 — Connectivity and Network Security Architecture](../20-connectivity-and-network-security-architecture.md)
- [ADR-0004 — Defense-in-Depth Security Baseline](ADR-0004-security-baseline.md)
- [ADR-0006 — Flatpak Application Deployment and Sandbox Baseline](ADR-0006-flatpak-app-model.md)
- [ADR-0012 — Brokered Multi-Radio Architecture and Baseband Isolation](ADR-0012-brokered-radio-and-baseband-isolation.md)
- [Linux nftables](https://www.netfilter.org/projects/nftables/)
- [systemd-resolved](https://www.freedesktop.org/software/systemd/man/latest/resolved.conf.html)
- [WireGuard](https://www.wireguard.com/)
