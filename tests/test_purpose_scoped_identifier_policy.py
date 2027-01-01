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
SPEC20 = ROOT / "SPEC" / "20-connectivity-and-network-security-architecture.md"


class PurposeScopedIdentifierPolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.policy = json.loads(POLICY.read_text(encoding="utf-8"))
        cls.adr = ADR.read_text(encoding="utf-8")
        cls.spec08 = SPEC08.read_text(encoding="utf-8")
        cls.spec09 = SPEC09.read_text(encoding="utf-8")
        cls.spec20 = SPEC20.read_text(encoding="utf-8")

    def test_policy_is_accepted_and_has_no_global_app_device_id(self) -> None:
        self.assertEqual(self.policy["decision_status"], "ACCEPTED")
        self.assertTrue(self.policy["principles"][0].lower().startswith("no stable global device identifier"))
        self.assertFalse(self.policy["evidence_boundary"]["runtime_app_sandbox_tests"] == "passed")

    def test_hardware_and_subscriber_identifiers_are_forbidden_in_general_apis(self) -> None:
        forbidden = " ".join(self.policy["forbidden_general_app_identifiers"]).lower()
        for value in ("imei", "imsi", "iccid", "eid", "physical device serial", "hardware wi-fi", "certificate subject"):
            self.assertIn(value, forbidden)

    def test_app_install_id_is_random_and_scoped_to_one_install(self) -> None:
        app = next(x for x in self.policy["identity_domains"] if x["id"] == "APP_INSTALL_INSTANCE")
        self.assertIn("at least 128 bits", app["purpose"] + " " + app["scope"])
        self.assertIn("only", app["app_access"].lower())
        self.assertIn("random per installation", app["scope"])

    def test_pairwise_identity_is_separate_for_each_relying_party(self) -> None:
        pairwise = self.policy["pairwise_policy"]
        self.assertIn("separate for each relying party", pairwise["requires"][-2])
        forbidden = " ".join(pairwise["prohibited"]).lower()
        self.assertIn("raw device certificate", forbidden)
        self.assertIn("global device id", forbidden)

    def test_attestation_is_not_a_first_generation_app_capability(self) -> None:
        self.assertFalse(self.policy["attestation"]["first_generation_app_capability"])
        self.assertIn("separate ADR", self.policy["attestation"]["future_requirements"])

    def test_specs_do_not_expose_device_or_subscriber_identity(self) -> None:
        self.assertIn("GetDeviceId()", self.spec08)
        self.assertIn("IMEI", self.spec08)
        self.assertIn("hardware MAC", self.spec09)
        self.assertIn("pairwise", self.spec20.lower())

    def test_owner_reset_and_diagnostics_limits_are_documented(self) -> None:
        self.assertIn("owner reset", self.policy["permissions_and_retention"]["owner_reset"])
        self.assertIn("no stable device", self.policy["permissions_and_retention"]["diagnostics"].lower())
        self.assertIn("routine logs/traces", self.adr.lower())


if __name__ == "__main__":
    unittest.main()
