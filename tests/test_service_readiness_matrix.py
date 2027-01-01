"""Static checks for the canonical logical service readiness matrix."""
from __future__ import annotations

import json
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INTERFACES = ROOT / "interfaces" / "dbus"
MATRIX = INTERFACES / "service-readiness-matrix.json"
XML = INTERFACES / "org.talken.Health1.Service.xml"
CONTRACT = INTERFACES / "service-health-contract.md"
SPEC10 = ROOT / "SPEC" / "10-system-services-architecture.md"


class ServiceReadinessMatrixTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.matrix = json.loads(MATRIX.read_text(encoding="utf-8"))
        cls.root = ET.parse(XML).getroot()
        cls.contract = CONTRACT.read_text(encoding="utf-8")
        cls.spec10 = SPEC10.read_text(encoding="utf-8")

    def test_matrix_has_unique_service_profiles_for_all_logical_services(self) -> None:
        self.assertEqual(self.matrix["schema_version"], "1.0.0")
        self.assertEqual(self.matrix["decision_status"], "ACCEPTED")
        services = self.matrix["services"]
        ids = [item["id"] for item in services]
        names = [item["name"] for item in services]
        self.assertEqual(len(services), 25)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(names), len(set(names)))
        for item in services:
            self.assertTrue(item["base"], item["id"])
            self.assertTrue(item["capabilities"], item["id"])
            self.assertTrue(item["isolation"], item["id"])
            capability_ids = [cap["id"] for cap in item["capabilities"]]
            self.assertEqual(len(capability_ids), len(set(capability_ids)))
            for capability in item["capabilities"]:
                self.assertTrue(capability["requires"], f"{item['id']}:{capability['id']}")
                self.assertTrue(capability["missing"], f"{item['id']}:{capability['id']}")

    def test_alarm_service_has_minimal_preunlock_capability(self) -> None:
        alarm = next(item for item in self.matrix["services"] if item["id"] == "alarm-service")
        capabilities = {item["id"]: item for item in alarm["capabilities"]}
        self.assertIn("preunlock-alarm-trigger", capabilities)
        self.assertIn("allowlisted minimal DE alarm record", " ".join(capabilities["preunlock-alarm-trigger"]["requires"]))
        self.assertIn("must not stop Telephony", alarm["isolation"])

    def test_settings_is_facade_not_an_authoritative_service(self) -> None:
        facades = {item["id"]: item for item in self.matrix["non_service_facades"]}
        self.assertEqual(
            facades["settings-ui-api"]["classification"],
            "client-facade-not-authoritative-service",
        )
        self.assertIn("no independent policy/data owner", facades["settings-ui-api"]["rule"].lower())

    def test_provider_failure_is_capability_scoped_not_global(self) -> None:
        telephony = next(item for item in self.matrix["services"] if item["id"] == "telephony")
        camera = next(item for item in self.matrix["services"] if item["id"] == "camera")
        audio = next(item for item in self.matrix["services"] if item["id"] == "audio-policy")
        self.assertIn("must not disable local services", telephony["isolation"])
        self.assertIn("must not affect Telephony", camera["isolation"])
        self.assertIn("must not terminate Telephony call control", audio["isolation"].lower())
        key_broker = next(item for item in self.matrix["services"] if item["id"] == "key-broker")
        self.assertIn("must not cause Authentication to claim unlocked", key_broker["isolation"])

    def test_lifecycle_and_capability_vocabularies_are_consistent(self) -> None:
        taxonomy = self.matrix["taxonomy"]
        self.assertIn("READY", taxonomy["service_states"])
        self.assertIn("DEGRADED", taxonomy["service_states"])
        self.assertIn("UNKNOWN", taxonomy["service_states"])
        self.assertIn("NOT_CONFIGURED", taxonomy["capability_states"])
        self.assertIn(["FAILED", "STARTING"], taxonomy["allowed_transitions"])
        self.assertIn("AUTHORITY_STATE_STALE", {item["code"] for item in self.matrix["reason_code_registry"]})
        self.assertIn("STALE", taxonomy["dependency_states"])
        rules = " ".join(taxonomy["rules"]).lower()
        self.assertIn("health is never authorization", rules)
        self.assertIn("unrelated services", rules)

    def test_health_xml_uses_versioned_read_only_interface_shape(self) -> None:
        self.assertEqual(self.root.attrib.get("name"), "/org/talken/Health1/Service")
        interface = self.root.find("./interface")
        self.assertIsNotNone(interface)
        assert interface is not None
        self.assertEqual(interface.attrib.get("name"), "org.talken.Health1.Service")
        methods = {method.attrib["name"] for method in interface.findall("method")}
        signals = {signal.attrib["name"] for signal in interface.findall("signal")}
        self.assertEqual(methods, {"GetStatus"})
        self.assertEqual(signals, {"StatusChanged"})
        args = [
            (arg.attrib["name"], arg.attrib["type"], arg.attrib["direction"])
            for arg in interface.find("./method").findall("arg")
        ]
        self.assertEqual(
            args,
            [
                ("lifecycle_state", "s", "out"),
                ("service_instance_id", "s", "out"),
                ("generation", "t", "out"),
                ("observed_monotonic_usec", "t", "out"),
                ("capability_states", "a(ss)", "out"),
                ("dependency_states", "a(ss)", "out"),
                ("reason_code", "s", "out"),
            ],
        )

    def test_health_api_is_observational_privacy_bounded_and_never_authorizes(self) -> None:
        lower = self.contract.lower()
        for phrase in (
            "read-only and observational",
            "installable applications must not query",
            "never an authorization token",
            "clock_monotonic",
            "owner ids",
            "profile values",
            "key material",
            "unknown/stopped",
        ):
            self.assertIn(phrase, lower)

    def test_runtime_scenarios_are_planned_not_claimed_as_executed(self) -> None:
        scenarios = self.matrix["planned_runtime_scenarios"]
        self.assertEqual(len(scenarios), 15)
        self.assertTrue(all(item.startswith(f"TC-SVC-{i:03d}:") for i, item in enumerate(scenarios, 1)))
        boundary = self.matrix["evidence_boundary"]
        self.assertFalse(boundary["implementations_present"])
        self.assertEqual(boundary["fault_injection"], "planned-not-executed")
        self.assertEqual(boundary["g0"], "BLOCKED")
        self.assertEqual(boundary["p0"], "NOT_STARTED")

    def test_spec10_references_canonical_matrix(self) -> None:
        self.assertIn("service-readiness-matrix.json", self.spec10)


if __name__ == "__main__":
    unittest.main()
