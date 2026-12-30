"""Static contract tests for the canonical TALKEN D-Bus interfaces."""
from __future__ import annotations

import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INTERFACE_DIR = ROOT / "interfaces" / "dbus"
XML_PATH = INTERFACE_DIR / "org.talken.Identity1.ProfilePreferences.xml"
DOC_PATH = INTERFACE_DIR / "README.md"
AUTH_DOC_PATH = INTERFACE_DIR / "identity-profile-authorization.md"


class IdentityProfileDbusContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.root = ET.parse(XML_PATH).getroot()
        cls.documentation = DOC_PATH.read_text(encoding="utf-8")
        cls.authorization = AUTH_DOC_PATH.read_text(encoding="utf-8")
        cls.interface = cls.root.find("./interface")

    def test_xml_is_well_formed_and_uses_versioned_address(self) -> None:
        self.assertEqual(
            self.root.attrib.get("name"),
            "/org/talken/Identity1/ProfilePreferences",
        )
        self.assertIsNotNone(self.interface)
        assert self.interface is not None
        self.assertEqual(
            self.interface.attrib.get("name"),
            "org.talken.Identity1.ProfilePreferences",
        )

    def test_methods_have_exact_typed_signatures(self) -> None:
        assert self.interface is not None
        actual: dict[str, list[tuple[str, str, str]]] = {}
        for method in self.interface.findall("method"):
            actual[method.attrib["name"]] = [
                (arg.attrib["name"], arg.attrib["type"], arg.attrib["direction"])
                for arg in method.findall("arg")
            ]
        self.assertEqual(
            actual,
            {
                "GetPreference": [
                    ("key", "s", "in"),
                    ("value", "v", "out"),
                    ("revision", "t", "out"),
                ],
                "SetPreference": [
                    ("key", "s", "in"),
                    ("value", "v", "in"),
                    ("expected_revision", "t", "in"),
                    ("new_revision", "t", "out"),
                ],
                "ResetPreference": [
                    ("key", "s", "in"),
                    ("expected_revision", "t", "in"),
                    ("new_revision", "t", "out"),
                ],
            },
        )

    def test_no_caller_selected_profile_or_broadcast_api(self) -> None:
        assert self.interface is not None
        for method in self.interface.findall("method"):
            for arg in method.findall("arg"):
                self.assertNotIn(
                    arg.attrib["name"].lower(),
                    {"profile_id", "owner_id", "authenticated", "session_id"},
                )
        self.assertEqual(self.interface.findall("signal"), [])
        self.assertEqual(self.interface.findall("property"), [])

    def test_only_documented_p0_preference_is_allow_listed(self) -> None:
        self.assertIn("shell.appearance.theme", self.documentation)
        self.assertIn("system", self.documentation)
        self.assertIn("light", self.documentation)
        self.assertIn("dark", self.documentation)
        self.assertIn("Default", self.documentation)
        self.assertIn("exactly one key", self.documentation)

    def test_authorization_and_identity_key_separation_are_documented(self) -> None:
        required = (
            "unique D-Bus name",
            "peer credentials",
            "SELinux",
            "Session Manager",
            "Authentication Service",
            "Key Broker",
            "deny by default",
            "installable applications must not call this interface directly",
        )
        for phrase in required:
            self.assertIn(phrase.lower(), self.documentation.lower())

    def test_bfu_owner_data_and_test_fixture_boundaries_are_documented(self) -> None:
        required = (
            "unavailable in BFU",
            "unlocked owner session",
            "test-only service build/fixture",
            "absent from production artifacts",
            "does not validate production authentication",
        )
        for phrase in required:
            self.assertIn(phrase.lower(), self.documentation.lower())

    def test_revision_and_commit_semantics_are_documented(self) -> None:
        required = (
            "expected_revision",
            "RevisionConflict",
            "revision wraparound is forbidden",
            "local-commit boundary",
            "crash before commit",
            "crash after commit",
            "must not blindly retry",
        )
        for phrase in required:
            self.assertIn(phrase.lower(), self.documentation.lower())

    def test_error_contract_is_versioned_and_complete(self) -> None:
        errors = (
            "NotAuthorized",
            "OwnerUnavailable",
            "OwnerLocked",
            "ServiceNotReady",
            "UnknownPreference",
            "InvalidValue",
            "RevisionConflict",
            "StorageUnavailable",
            "CommitFailed",
            "RevisionExhausted",
        )
        for error in errors:
            self.assertIn(f"org.talken.Identity1.Error.{error}", self.documentation)

    def test_static_test_scope_does_not_claim_runtime_enforcement(self) -> None:
        self.assertIn("static contract checks", self.documentation.lower())
        self.assertIn("does not prove a running D-Bus service", self.documentation)
        self.assertIn("runtime D-Bus policy", self.documentation)
        self.assertIn("SELinux enforcement", self.documentation)


    def test_live_caller_binding_and_authority_separation_are_documented(self) -> None:
        required = (
            "unique D-Bus sender name",
            "bus-supplied connection credentials",
            "Session Manager",
            "Authentication Service",
            "D-Bus policy",
            "SELinux",
            "caller-selected owner_id",
            "fail closed",
            "Key Broker",
        )
        for phrase in required:
            self.assertIn(phrase.lower(), self.authorization.lower())

    def test_authentication_and_interactive_lock_states_are_separate(self) -> None:
        required = (
            "First-unlock state",
            "Interactive session",
            "Protected owner storage",
            "AFU + LOCKED",
            "UNLOCKED",
            "BFU denies",
        )
        for phrase in required:
            self.assertIn(phrase.lower(), self.authorization.lower())

    def test_lock_barrier_prevents_post_lock_commit_or_disclosure(self) -> None:
        required = (
            "lock barrier",
            "LOCKING",
            "before lock completion",
            "no preference mutation commits",
            "Forbidden outcome",
            "must be serialized",
        )
        for phrase in required:
            self.assertIn(phrase.lower(), self.authorization.lower())

    def test_required_authorization_runtime_scenarios_are_registered(self) -> None:
        for index in range(1, 13):
            self.assertIn(f"TC-AUTH-{index:03d}", self.authorization)

    def test_test_only_session_provider_is_not_a_production_bypass(self) -> None:
        required = (
            "test-only P0 session provider",
            "never expose a production method",
            "absent from production artifacts",
            "does not validate",
        )
        for phrase in required:
            self.assertIn(phrase.lower(), self.authorization.lower())


if __name__ == "__main__":
    unittest.main()
