"""Static checks for TALKEN application identity, sandbox and permission policy."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / "SPEC" / "application-identity-sandbox-permission-policy.json"
ADR = ROOT / "SPEC" / "decisions" / "ADR-0041-application-identity-sandbox-and-permission-grants.md"
SPEC07 = ROOT / "SPEC" / "07-security-architecture.md"
SPEC09 = ROOT / "SPEC" / "09-application-architecture.md"
SPEC10 = ROOT / "SPEC" / "10-system-services-architecture.md"
SPEC21 = ROOT / "SPEC" / "21-privacy-controls-permissions-and-security-transparency.md"


class ApplicationIdentitySandboxPolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.policy = json.loads(POLICY.read_text(encoding="utf-8"))
        cls.adr = ADR.read_text(encoding="utf-8")
        cls.spec07 = SPEC07.read_text(encoding="utf-8")
        cls.spec09 = SPEC09.read_text(encoding="utf-8")
        cls.spec10 = SPEC10.read_text(encoding="utf-8")
        cls.spec21 = SPEC21.read_text(encoding="utf-8")

    def test_policy_is_accepted_and_runtime_evidence_is_not_claimed(self) -> None:
        self.assertEqual(self.policy["decision_status"], "ACCEPTED")
        self.assertEqual(self.policy["governing_adr"], "ADR-0041")
        evidence = self.policy["evidence_boundary"]
        self.assertEqual(evidence["flatpak_target_integration"], "not-qualified")
        self.assertEqual(evidence["selinux_enforcing_mcs"], "not-demonstrated")
        self.assertEqual(evidence["portal_caller_binding"], "not-implemented")
        self.assertEqual(evidence["permission_grant_runtime"], "not-implemented")
        self.assertEqual(evidence["g0"], "BLOCKED")
        self.assertEqual(evidence["p0"], "NOT_STARTED")

    def test_identity_domains_are_separate_and_host_uid_is_not_app_identity(self) -> None:
        identities = self.policy["identities"]
        for key in ("package_identity", "installation_identity", "runtime_instance", "host_uid"):
            self.assertIn(key, identities)
        self.assertIn("not a unique app identifier", identities["host_uid"]["rule"])
        install = identities["installation_identity"]
        self.assertIn("at least 128 bits", install["generation"])
        self.assertIn("ordinary updates", install["stable_across"])
        self.assertIn("uninstall/reinstall", install["changes_on"])

    def test_package_trust_is_based_on_verified_remote_commit(self) -> None:
        trust = self.policy["package_trust"]
        joined = " ".join(trust["verification"]).lower()
        for phrase in ("remote trust key", "signed repository commit", "commit checksum"):
            self.assertIn(phrase, joined)
        self.assertIn("not proof of publisher identity", trust["publisher_semantics"])
        self.assertIn("blocks activation", trust["trust_rotation"])

    def test_mcs_requires_constrained_process_and_data_types(self) -> None:
        isolation = self.policy["isolation"]
        mcs = isolation["mcs"]
        self.assertIn("unique unordered category pair", mcs["model"])
        self.assertIn("both application process and app-data types", mcs["required_policy"])
        self.assertIn("denies", isolation["mandatory_mac"])
        self.assertIn("deny new installation", mcs["exhaustion"])
        self.assertIn("never", mcs["exhaustion"])
        self.assertIn("No fallback", self.adr)
        self.assertIn("Enforcing", self.adr)

    def test_flatpak_sandbox_is_default_deny_and_system_bus_is_denied(self) -> None:
        isolation = self.policy["isolation"]
        self.assertIn("read-only", isolation["filesystem"])
        self.assertIn("system bus", isolation["dbus"])
        self.assertIn("no direct system-bus access", isolation["dbus"])
        self.assertIn("denied by default", isolation["network"])
        self.assertIn("no-new-privileges", isolation["privileges"])
        self.assertEqual(isolation["mandatory_mac"], "SELinux Enforcing and per-install MCS label are mandatory in production")

    def test_permission_grants_are_install_and_resource_scoped(self) -> None:
        grants = self.policy["grants"]
        required = " ".join(grants["required_binding"])
        for phrase in ("verified signer", "per-install ID", "capability", "purpose", "resource scope", "duration"):
            self.assertIn(phrase, required)
        self.assertEqual(
            set(grants["states"]),
            {"DENIED", "PROMPT_REQUIRED", "GRANTED", "REVOKED", "EXPIRED", "BLOCKED_BY_POLICY"},
        )
        self.assertIn("never a bearer credential", grants["grant_id"])
        self.assertIn("newly declared capabilities remain PROMPT_REQUIRED", " ".join(grants["update_policy"]))

    def test_reinstall_never_restores_old_install_identity_or_grants(self) -> None:
        lifecycle = self.policy["lifecycle"]
        self.assertIn("new OS install ID", lifecycle["reinstall"])
        self.assertIn("new MCS pair", lifecycle["reinstall"])
        self.assertIn("quarantined", lifecycle["retain_data"])
        self.assertIn("Grants are not restored", lifecycle["retain_data"])

    def test_revocation_discloses_raw_file_descriptor_limitation(self) -> None:
        revocation = self.policy["revocation"]
        self.assertIn("cannot universally be revoked", revocation["raw_fd_limit"])
        self.assertIn("terminate the app process", revocation["raw_fd_limit"])
        self.assertIn("MUST NOT claim universal instant revocation", revocation["raw_fd_limit"])

    def test_runtime_scenarios_are_planned_and_complete(self) -> None:
        scenarios = self.policy["planned_runtime_scenarios"]
        self.assertEqual(len(scenarios), 12)
        self.assertTrue(all(item.startswith(f"TC-APPID-{i:03d}:") for i, item in enumerate(scenarios, 1)))
        self.assertIn("TC-APPID-005", " ".join(scenarios))
        self.assertIn("TC-APPID-010", " ".join(scenarios))

    def test_specs_link_the_accepted_app_identity_decision(self) -> None:
        for spec in (self.spec07, self.spec09, self.spec10, self.spec21):
            self.assertIn("ADR-0041", spec)
        for req in ("APP-041", "APP-051"):
            self.assertIn(req, self.spec09)
        for req in ("SEC-045", "SEC-050"):
            self.assertIn(req, self.spec07)
        for req in ("SRV-056", "SRV-061"):
            self.assertIn(req, self.spec10)
        for req in ("PRV-018", "PRV-022"):
            self.assertIn(req, self.spec21)

    def test_new_requirement_ids_are_unique_within_each_spec(self) -> None:
        for spec, prefix in (
            (self.spec07, "SEC"),
            (self.spec09, "APP"),
            (self.spec10, "SRV"),
            (self.spec21, "PRV"),
        ):
            import re
            ids = re.findall(r"\*\*(" + prefix + r"-\d{3}):\*\*", spec)
            duplicates = {item for item in ids if ids.count(item) > 1}
            self.assertFalse(duplicates, f"{prefix} requirement IDs duplicated: {duplicates}")


if __name__ == "__main__":
    unittest.main()
