"""Static checks for the canonical Identity & Profile owner lifecycle contract."""
from __future__ import annotations

import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INTERFACES = ROOT / "interfaces" / "dbus"
XML_PATH = INTERFACES / "org.talken.Identity1.OwnerLifecycle.xml"
CONTRACT_PATH = INTERFACES / "owner-lifecycle-contract.md"
SPEC08 = ROOT / "SPEC" / "08-data-and-identity-architecture.md"
SPEC10 = ROOT / "SPEC" / "10-system-services-architecture.md"
SPEC24 = ROOT / "SPEC" / "24-device-setup-provisioning-and-lifecycle.md"


class OwnerLifecycleContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.root = ET.parse(XML_PATH).getroot()
        cls.interface = cls.root.find("./interface")
        cls.contract = CONTRACT_PATH.read_text(encoding="utf-8")
        cls.spec08 = SPEC08.read_text(encoding="utf-8")
        cls.spec10 = SPEC10.read_text(encoding="utf-8")
        cls.spec24 = SPEC24.read_text(encoding="utf-8")

    def test_xml_uses_versioned_internal_owner_lifecycle_interface(self) -> None:
        self.assertEqual(self.root.attrib.get("name"), "/org/talken/Identity1/OwnerLifecycle")
        self.assertIsNotNone(self.interface)
        assert self.interface is not None
        self.assertEqual(self.interface.attrib.get("name"), "org.talken.Identity1.OwnerLifecycle")

    def test_methods_and_signal_have_exact_signatures(self) -> None:
        assert self.interface is not None
        actual = {
            method.attrib["name"]: [
                (arg.attrib["name"], arg.attrib["type"], arg.attrib["direction"])
                for arg in method.findall("arg")
            ]
            for method in self.interface.findall("method")
        }
        self.assertEqual(
            actual,
            {
                "GetOwnerState": [
                    ("lifecycle_state", "s", "out"),
                    ("revision", "t", "out"),
                    ("active_operation_id", "s", "out"),
                ],
                "BeginOwnerEnrollment": [
                    ("operation_id", "s", "in"),
                    ("new_state", "s", "out"),
                    ("revision", "t", "out"),
                ],
                "CommitOwnerEnrollment": [
                    ("operation_id", "s", "in"),
                    ("expected_revision", "t", "in"),
                    ("new_state", "s", "out"),
                    ("new_revision", "t", "out"),
                ],
                "AbortOwnerEnrollment": [
                    ("operation_id", "s", "in"),
                    ("expected_revision", "t", "in"),
                    ("new_state", "s", "out"),
                    ("new_revision", "t", "out"),
                ],
                "BeginOwnerRemoval": [
                    ("operation_id", "s", "in"),
                    ("removal_mode", "s", "in"),
                    ("new_state", "s", "out"),
                    ("revision", "t", "out"),
                ],
                "CommitOwnerRemoval": [
                    ("operation_id", "s", "in"),
                    ("expected_revision", "t", "in"),
                    ("new_state", "s", "out"),
                    ("new_revision", "t", "out"),
                ],
            },
        )
        signal = self.interface.find("./signal")
        self.assertIsNotNone(signal)
        assert signal is not None
        self.assertEqual(signal.attrib.get("name"), "OwnerStateChanged")
        self.assertEqual(
            [(arg.attrib["name"], arg.attrib["type"]) for arg in signal.findall("arg")],
            [("lifecycle_state", "s"), ("revision", "t"), ("reason_code", "s")],
        )

    def test_no_caller_supplied_profile_credential_or_key_material(self) -> None:
        assert self.interface is not None
        forbidden = {
            "profile_id", "owner_id", "credential", "pin", "passphrase",
            "key", "key_handle", "session_id", "authenticated",
        }
        for method in self.interface.findall("method"):
            for arg in method.findall("arg"):
                self.assertNotIn(arg.attrib["name"].lower(), forbidden)

    def test_lifecycle_is_distinct_from_bfu_afu_and_has_no_removal_rollback(self) -> None:
        contract = self.contract.lower().replace("**", "").replace("`", "")
        for state in ("absent", "enrollment_pending", "active", "removal_pending"):
            self.assertIn(state, contract)
        self.assertIn("there is no transition from removal_pending back to active", contract)
        self.assertIn("operation id", contract)
        self.assertIn("expected revision", contract)
        self.assertIn("revisionconflict", contract)
        self.assertIn("bf u", contract.replace("bfu", "bf u"))

    def test_authority_boundaries_are_explicit_in_specs(self) -> None:
        self.assertIn("Identity & Profile Service", self.spec08)
        self.assertIn("Authentication Service owns credential verification", self.spec08)
        self.assertIn("Key Broker", self.spec10)
        self.assertIn("Device Setup & Lifecycle is a logical orchestration responsibility", self.spec10)
        self.assertIn("durable cross-service operation journal", self.spec10)
        self.assertIn("REMOVAL_PENDING", self.spec24)
        self.assertIn("org.talken.Identity1.OwnerLifecycle.xml", self.spec10 + self.spec24)

    def test_contract_denies_apps_and_keeps_identity_internal(self) -> None:
        lower = self.contract.lower().replace("**", "").replace("`", "")
        for phrase in (
            "installable apps must not call",
            "system-bus policy",
            "selinux",
            "identity & profile service generates the owner profile identifier",
            "the id is not returned by this interface",
            "no transition from removal_pending back to active",
        ):
            self.assertIn(phrase, lower)

    def test_runtime_enforcement_is_not_claimed(self) -> None:
        lower = self.contract.lower()
        self.assertIn("static xml tests prove only interface shape", lower)
        self.assertIn("runtime d-bus/selinux authorization", lower)
        self.assertIn("physical flash sanitization", lower)


if __name__ == "__main__":
    unittest.main()
