"""Static checks for the purpose-scoped device and application identifier policy."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / "SPEC" / "purpose-scoped-identifier-policy.json"
ADR = ROOT / "SPEC" / "decisions" / "ADR-0039-purpose-scoped-device-and-application-identifiers.md"
SPEC08 = ROOT / "SPEC" / "08-data-and-identity-architecture.md"
SPEC09 = ROOT / "SPEC" / "09-application-architecture.md"
SPEC15 = ROOT / "SPEC" / "15-connectivity-radio-and-rf-architecture.md"
SPEC20 = ROOT / "SPEC" / "20-connectivity-and-network-security-architecture.md"
SPEC21 = ROOT / "SPEC" / "21-privacy-controls-permissions-and-security-transparency.md"
SPEC27 = ROOT / "SPEC" / "27-observability-diagnostics-logging-and-crash-reporting.md"


class PurposeScopedIdentifierPolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.policy = json.loads(POLICY.read_text(encoding="utf-8"))
        cls.adr = ADR.read_text(encoding="utf-8")
        cls.spec08 = SPEC08.read_text(encoding="utf-8")
        cls.spec09 = SPEC09.read_text(encoding="utf-8")
        cls.spec15 = SPEC15.read_text(encoding="utf-8")
        cls.spec20 = SPEC20.read_text(encoding="utf-8")
        cls.spec21 = SPEC21.read_text(encoding="utf-8")
        cls.spec27 = SPEC27.read_text(encoding="utf-8")

    def test_policy_is_accepted_and_has_no_global_app_device_id(self) -> None:
        self.assertEqual(self.policy["decision_status"], "ACCEPTED")
        self.assertEqual(self.policy["governing_adr"], "ADR-0039")
        self.assertTrue(self.policy["principles"][0].lower().startswith("no stable global device identifier"))
        self.assertEqual(self.policy["evidence_boundary"]["runtime_app_sandbox_tests"], "not-run")
        self.assertEqual(self.policy["evidence_boundary"]["pairwise_credential_issuance"], "not-implemented")

    def test_hardware_and_subscriber_identifiers_are_forbidden_in_general_apis(self) -> None:
        forbidden = " ".join(self.policy["forbidden_general_app_identifiers"]).lower()
        for value in ("imei", "imsi", "iccid", "eid", "physical device serial",
                      "hardware wi-fi", "certificate subject", "owner profile id"):
            self.assertIn(value, forbidden)

    def test_app_install_id_is_random_scoped_and_rotates_only_at_reinstall(self) -> None:
        app = next(x for x in self.policy["identity_domains"] if x["id"] == "APP_INSTALL_INSTANCE")
        self.assertIn("at least 128 bits", app["scope"])
        self.assertIn("only", app["app_access"].lower())
        self.assertIn("stable across ordinary updates", app["scope"])
        self.assertIn("uninstall/reinstall", app["scope"])
        self.assertIn("not restored from retained app data", app["scope"])
        self.assertIn("app-enumeration endpoint", self.adr.lower())

    def test_pairwise_identity_is_distinct_and_not_a_root_device_credential(self) -> None:
        pairwise = self.policy["pairwise_policy"]
        self.assertTrue(any("distinct pairwise credential" in x and "relying-party" in x for x in pairwise["requires"]))
        forbidden = " ".join(pairwise["prohibited"]).lower()
        self.assertIn("raw device certificate", forbidden)
        self.assertIn("global device id", forbidden)
        self.assertIn("same production device certificate", self.adr.lower())

    def test_attestation_is_not_a_first_generation_app_capability(self) -> None:
        self.assertFalse(self.policy["attestation"]["first_generation_app_capability"])
        self.assertIn("separate ADR", self.policy["attestation"]["future_requirements"])

    def test_radio_scan_metadata_is_portal_mediated_and_bounded(self) -> None:
        scan = self.policy["permissions_and_retention"]["network_scan"]
        self.assertFalse(scan["raw_scan_results_to_ordinary_apps"])
        self.assertIn("trusted system portal", scan["wifi_selection"].lower())
        self.assertIn("background", scan["background_scan"])
        self.assertIn("MAC/BSSID", self.adr)

    def test_sim_swap_owner_reset_and_board_replacement_are_distinct(self) -> None:
        lifecycle = self.policy["permissions_and_retention"]["lifecycle"]
        self.assertIn("Does not change", lifecycle["sim_removal_or_swap"])
        self.assertIn("Does not change", lifecycle["esim_profile_change_or_removal"])
        self.assertIn("new production device identity", lifecycle["mainboard_or_soc_trust_assembly_replacement"])
        self.assertIn("does not silently regenerate", lifecycle["owner_or_factory_reset"])

    def test_exceptional_identifier_release_is_authoritative_and_purpose_scoped(self) -> None:
        release = self.policy["permissions_and_retention"]["identifier_release"]
        self.assertIn("actual trusted caller principal", " ".join(release["required_checks"]))
        self.assertIn("caller-supplied app ID", " ".join(release["non_authorization_inputs"]))
        self.assertIn("receiver-side method", self.adr)

    def test_local_privacy_history_is_separate_from_telemetry(self) -> None:
        self.assertIn("protected local Privacy Dashboard", self.adr)
        self.assertIn("not be copied into default operational logs", self.adr.lower())
        self.assertIn("local package/publisher reference", self.policy["permissions_and_retention"]["local_privacy_history"])
        self.assertIn("OBS-041", self.spec27)
        self.assertIn("OBS-042", self.spec27)
        self.assertIn("PRV-015", self.spec21)

    def test_specs_apply_the_same_policy(self) -> None:
        self.assertIn("ADR-0039", self.spec08)
        self.assertIn("ADR-0039", self.spec09)
        self.assertIn("ADR-0039", self.spec15)
        self.assertIn("ADR-0039", self.spec20)
        self.assertIn("ADR-0039", self.spec21)
        self.assertIn("ADR-0039", self.spec27)
        self.assertIn("hardware mac", self.spec09.lower())
        for req in ("APP-031", "APP-032", "APP-033", "APP-034", "APP-035"):
            self.assertIn(req, self.spec09)

    def test_identifier_data_flow_inventory_has_separate_trust_paths(self) -> None:
        flows = self.policy["data_flows"]
        self.assertEqual(len(flows), 8)
        flow_ids = {item["id"] for item in flows}
        self.assertIn("ID-FLOW-001", flow_ids)
        self.assertIn("ID-FLOW-002", flow_ids)
        self.assertIn("ID-FLOW-003", flow_ids)
        self.assertIn("ID-FLOW-004", flow_ids)
        self.assertIn("ID-FLOW-005", flow_ids)
        self.assertIn("ID-FLOW-006", flow_ids)
        self.assertIn("ID-FLOW-007", flow_ids)
        self.assertIn("ID-FLOW-008", flow_ids)
        for flow in flows:
            self.assertTrue(flow["from"], flow["id"])
            self.assertTrue(flow["to"], flow["id"])
            self.assertTrue(flow["data"], flow["id"])
            self.assertTrue(flow["rule"], flow["id"])
        radio_flow = next(item for item in flows if item["id"] == "ID-FLOW-003")
        self.assertIn("no general application API", radio_flow["rule"])
        portal_flow = next(item for item in flows if item["id"] == "ID-FLOW-004")
        self.assertIn("user-selected", portal_flow["data"].lower())

    def test_runtime_scenarios_are_planned_not_claimed_as_executed(self) -> None:
        scenarios = self.policy["planned_runtime_scenarios"]
        self.assertEqual(len(scenarios), 9)
        self.assertTrue(all(item.startswith(f"TC-ID-{i:03d}:") for i, item in enumerate(scenarios, 1)))
        self.assertEqual(self.policy["evidence_boundary"]["network_scan_portal"], "not-implemented")
        self.assertEqual(self.policy["evidence_boundary"]["log_inspection"], "not-run")


if __name__ == "__main__":
    unittest.main()
