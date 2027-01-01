"""Static checks for the common TALKEN D-Bus sender authorization baseline."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / "interfaces" / "dbus" / "authorization-baseline.json"
CONTRACT = ROOT / "interfaces" / "dbus" / "authorization-baseline.md"
ADR = ROOT / "SPEC" / "decisions" / "ADR-0040-dbus-sender-authorization-and-service-access-control.md"
SPEC07 = ROOT / "SPEC" / "07-security-architecture.md"
SPEC10 = ROOT / "SPEC" / "10-system-services-architecture.md"


class DbusAuthorizationBaselineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.policy = json.loads(POLICY.read_text(encoding="utf-8"))
        cls.contract = CONTRACT.read_text(encoding="utf-8")
        cls.adr = ADR.read_text(encoding="utf-8")
        cls.spec07 = SPEC07.read_text(encoding="utf-8")
        cls.spec10 = SPEC10.read_text(encoding="utf-8")

    def test_adr_and_policy_share_the_accepted_decision(self) -> None:
        self.assertIn("**Status:** ACCEPTED", self.adr)
        self.assertEqual(self.policy["governing_adr"], "ADR-0040")
        self.assertIn("ADR-0039", self.policy["normative_sources"])

    def test_baseline_is_accepted_and_separates_three_layers(self) -> None:
        self.assertEqual(self.policy["decision_status"], "ACCEPTED")
        layers = {item["id"] for item in self.policy["enforcement_layers"]}
        self.assertEqual(
            layers,
            {"DBUS_ROUTING_POLICY", "SELINUX_MAC", "RECEIVER_AUTHORIZATION"},
        )

    def test_sender_identity_comes_from_bus_not_caller_arguments(self) -> None:
        identity = self.policy["caller_identity"]
        self.assertIn("unique", identity["message_sender"].lower())
        self.assertIn("GetConnectionCredentials", identity["credential_api"])
        self.assertIn("UnixUserID", identity["required_linux_credentials"])
        self.assertIn("LinuxSecurityLabel", identity["required_linux_credentials"])
        forbidden = set(identity["forbidden_caller_arguments"])
        self.assertIn("uid", forbidden)
        self.assertIn("pid", forbidden)
        self.assertIn("authenticated_boolean", forbidden)

    def test_pid_is_supplementary_and_unknown_credentials_fail_closed(self) -> None:
        identity = self.policy["caller_identity"]
        self.assertIn("ProcessID", identity["supplementary_credentials"])
        self.assertIn("never used as a persistent identity", identity["identity_binding"])
        self.assertIn("deny the method", identity["fallback"].lower())

    def test_authorization_cache_is_bound_to_unique_sender_lifetime(self) -> None:
        cache = self.policy["cache_policy"]
        self.assertIn("unique_sender", cache["key"])
        self.assertIn("Disconnected", cache["invalidate_on"])
        self.assertIn("NameOwnerChanged", cache["invalidate_on"])
        self.assertIn("new unique sender", cache["reconnect"])

    def test_polkit_is_not_the_only_service_authorization_control(self) -> None:
        polkit = self.policy["polkit_policy"]
        self.assertTrue(polkit["permitted"].startswith("interactive local user"))
        self.assertIn("non-interactive service-to-service calls", polkit["prohibited_as_sole_control"])
        self.assertIn("Key Broker key release", " ".join(polkit["prohibited_as_sole_control"]))
        self.assertIn("not a reusable bearer capability", polkit["rule"])

    def test_app_identity_is_derived_from_trusted_package_and_live_sandbox_context(self) -> None:
        binding = self.policy["application_identity_binding"]
        self.assertIn("Package Manager", binding["authority"])
        self.assertIn("actual live D-Bus connection", binding["resolution"])
        self.assertIn("Unix UID", " ".join(binding["required_checks"]))
        self.assertIn("Linux security label", " ".join(binding["required_checks"]))
        self.assertIn("publisher", " ".join(binding["required_checks"]))
        forbidden = " ".join(binding["forbidden_claims"]).lower()
        self.assertIn("caller-supplied app_id", forbidden)
        self.assertIn("pid as the only", forbidden)
        self.assertIn("deny the portal request", binding["failure"].lower())

    def test_each_privileged_method_needs_an_explicit_policy_matrix_row(self) -> None:
        registry = self.policy["method_policy_registry"]
        self.assertEqual(registry["canonical_existing_matrix"],
                         "interfaces/dbus/dbus-selinux-authorization-matrix.json")
        self.assertIn("Missing entry means deny", registry["future_interface_rule"])
        self.assertIn("initial Identity & Profile", registry["current_coverage"])

    def test_signals_properties_and_objectmanager_are_protected_data_paths(self) -> None:
        policy = self.policy["signal_property_authorization"]
        self.assertIn("PropertiesChanged", policy["rule"])
        self.assertIn("authorized subscriber", " ".join(policy["defaults"]))
        self.assertIn("unicast", " ".join(policy["defaults"]).lower())
        self.assertIn("subscription", policy)
        self.assertIn("no sensitive", policy["defaults"][0].lower())

    def test_portal_grants_are_scoped_and_not_backend_credentials(self) -> None:
        portal = self.policy["portal_policy"]
        self.assertEqual(portal["application_bus"], "session/portal")
        self.assertEqual(portal["privileged_backend_bus"], "system")
        self.assertIn("actual live caller", portal["identity_rule"])
        self.assertIn("only the named capability", portal["grants"])
        self.assertIn("deny", portal["no_fallback"].lower())

    def test_apps_use_portals_and_do_not_call_privileged_system_bus(self) -> None:
        app = next(item for item in self.policy["caller_classes"] if item["class"] == "installable-application")
        self.assertIn("portal", app["bus"])
        self.assertIn("no direct privileged system-bus method", app["auth"])

    def test_specs_and_contract_share_the_authorization_baseline(self) -> None:
        self.assertIn("ADR-0040", self.spec07)
        self.assertIn("authorization-baseline.md", self.spec10)
        self.assertIn("well-known name", self.contract.lower())
        self.assertIn("receiver service", self.contract.lower())
        self.assertIn("signals and readable properties", self.adr.lower())

    def test_runtime_and_selinux_evidence_is_not_claimed(self) -> None:
        boundary = self.policy["evidence_boundary"]
        self.assertEqual(boundary["runtime_dbus_policy"], "not-implemented-or-verified")
        self.assertEqual(boundary["selinux_enforcing"], "not-demonstrated")
        self.assertEqual(len(self.policy["planned_runtime_scenarios"]), 12)


if __name__ == "__main__":
    unittest.main()
