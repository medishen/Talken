"""Static contract tests for the canonical TALKEN D-Bus interfaces."""
from __future__ import annotations

import json
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INTERFACE_DIR = ROOT / "interfaces" / "dbus"
XML_PATH = INTERFACE_DIR / "org.talken.Identity1.ProfilePreferences.xml"
DOC_PATH = INTERFACE_DIR / "README.md"
AUTH_DOC_PATH = INTERFACE_DIR / "identity-profile-authorization.md"
AUTH_MATRIX_PATH = INTERFACE_DIR / "profile-preference-authorization-matrix.json"
EXCHANGE_DOC_PATH = INTERFACE_DIR / "identity-session-auth-exchange.md"
EXCHANGE_CONTRACT_PATH = INTERFACE_DIR / "identity-session-auth-exchange.json"
WIRE_DOC_PATH = INTERFACE_DIR / "internal-session-auth-wire-contract.md"
WIRE_CONTRACT_PATH = INTERFACE_DIR / "internal-session-auth-wire-contract.json"
WIRE_XML_PATHS = {
    "session_binding": INTERFACE_DIR / "org.talken.Session1.InternalBinding.xml",
    "authentication_state": INTERFACE_DIR / "org.talken.Authentication1.InternalOwnerSession.xml",
    "identity_session_control": INTERFACE_DIR / "org.talken.Identity1.InternalSessionControl.xml",
}
POWER_XML_PATH = INTERFACE_DIR / "org.talken.Power1.Manager.xml"
POWER_DOC_PATH = INTERFACE_DIR / "power-manager-contract.md"
POWER_SPEC_PATH = ROOT / "SPEC" / "06-power-architecture.md"


class IdentityProfileDbusContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.root = ET.parse(XML_PATH).getroot()
        cls.documentation = DOC_PATH.read_text(encoding="utf-8")
        cls.authorization = AUTH_DOC_PATH.read_text(encoding="utf-8")
        cls.authorization_matrix = json.loads(AUTH_MATRIX_PATH.read_text(encoding="utf-8"))
        cls.exchange_document = EXCHANGE_DOC_PATH.read_text(encoding="utf-8")
        cls.exchange = json.loads(EXCHANGE_CONTRACT_PATH.read_text(encoding="utf-8"))
        cls.wire_document = WIRE_DOC_PATH.read_text(encoding="utf-8")
        cls.wire = json.loads(WIRE_CONTRACT_PATH.read_text(encoding="utf-8"))
        cls.wire_xml_roots = {name: ET.parse(path).getroot() for name, path in WIRE_XML_PATHS.items()}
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


    def test_machine_readable_authorization_matrix_covers_exact_xml_methods(self) -> None:
        matrix = self.authorization_matrix
        assert self.interface is not None
        xml_methods = {method.attrib["name"] for method in self.interface.findall("method")}
        self.assertEqual(
            matrix["contract"]["interface"],
            self.interface.attrib["name"],
        )
        self.assertEqual(
            matrix["contract"]["object_path"],
            self.root.attrib["name"],
        )
        self.assertEqual(set(matrix["methods"]), xml_methods)
        self.assertEqual(matrix["decision_status"], "PROPOSED")
        for method in matrix["methods"].values():
            self.assertEqual(
                method["authorization_gate"],
                matrix["authorization_gate"]["id"],
            )

    def test_every_method_uses_the_same_fail_closed_interactive_owner_gate(self) -> None:
        gate = self.authorization_matrix["authorization_gate"]
        self.assertEqual(gate["allowed_caller_class"], "trusted-system-shell")
        self.assertIn("unique-dbus-sender", gate["invocation_identity"])
        self.assertEqual(
            set(gate["required_static_controls"]),
            {"D-Bus policy", "SELinux"},
        )
        self.assertEqual(gate["first_unlock_state"], "AFU")
        self.assertEqual(gate["interactive_session_state"], "UNLOCKED")
        self.assertEqual(gate["identity_profile_service_state"], "READY")
        self.assertEqual(gate["protected_owner_storage_state"], "READY")
        self.assertTrue(gate["deny_by_default"])
        self.assertFalse(gate["caller_supplied_identity_is_authoritative"])
        self.assertEqual(gate["application_access"], "portal-mediated-only")
        self.assertTrue(self.authorization_matrix["evidence_boundary"]["runtime_enforcement_claimed"] is False)

    def test_authorization_precedes_all_schema_and_profile_disclosure(self) -> None:
        gate = self.authorization_matrix["authorization_gate"]
        self.assertEqual(
            set(gate["authorization_precedes"]),
            {
                "preference-key-validation",
                "value-signature-and-domain-validation",
                "profile-dependent-state-disclosure",
            },
        )
        for method in self.authorization_matrix["methods"].values():
            self.assertEqual(method["key_validation"], "after-authorization")

    def test_method_matrix_preserves_read_write_and_compare_and_set_semantics(self) -> None:
        methods = self.authorization_matrix["methods"]
        self.assertEqual(methods["GetPreference"]["operation"], "read")
        self.assertEqual(
            methods["GetPreference"]["revision_behavior"],
            "return-current-per-key-revision",
        )
        for name in ("SetPreference", "ResetPreference"):
            self.assertIn("compare-and-set", methods[name]["operation"])
            self.assertIn("expected_revision", methods[name]["revision_behavior"])
            self.assertIn("reply-only-after-local-commit", methods[name]["success_condition"])

    def test_matrix_lock_barrier_and_invalidation_match_the_documented_protocol(self) -> None:
        gate = self.authorization_matrix["authorization_gate"]
        barrier = gate["lock_barrier"]
        self.assertTrue(barrier["required"])
        self.assertIn("stop-admitting", barrier["on_lock_start"])
        self.assertIn("drain-to-settled-outcome", barrier["before_locked_acknowledgement"])
        self.assertIn("no-interactive-preference-commit-or-result-disclosure", barrier["after_locked_acknowledgement"])
        required_invalidations = {
            "lock-start",
            "session-end",
            "D-Bus-disconnect",
            "sender-disappearance",
            "Session-Manager-restart",
            "Authentication-Service-restart",
            "Identity-and-Profile-Service-restart",
            "protected-storage-readiness-loss",
        }
        self.assertEqual(set(gate["invalidate_cached_authorization_on"]), required_invalidations)

    def test_matrix_errors_are_declared_by_the_companion_contract(self) -> None:
        expected = {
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
        }
        matrix = self.authorization_matrix
        discovered = set()
        for value in matrix["authorization_gate"]["error_mapping"].values():
            for candidate in expected:
                if candidate in value:
                    discovered.add(candidate)
        for method in matrix["methods"].values():
            for error in method["method_errors"].values():
                discovered.add(error)
        self.assertTrue(expected.issubset(discovered))
        for error in expected:
            self.assertIn(f"org.talken.Identity1.Error.{error}", self.documentation)

    def test_matrix_labels_runtime_scenarios_as_planned_not_executed(self) -> None:
        boundary = self.authorization_matrix["evidence_boundary"]
        self.assertEqual(boundary["level"], "design-and-static-contract-only")
        self.assertEqual(boundary["runtime_scenarios"], "TC-AUTH-001..TC-AUTH-012")
        self.assertEqual(boundary["runtime_scenarios_status"], "planned-not-executed")
        self.assertIn("test plans, not reported executions", self.authorization.lower())


    def test_internal_exchange_is_proposed_semantics_not_a_wire_api(self) -> None:
        exchange = self.exchange
        self.assertEqual(exchange["contract_status"], "PROPOSED")
        self.assertEqual(exchange["wire_contract_status"], "PROPOSED_FOR_REVIEW")
        self.assertFalse(exchange["evidence_boundary"]["runtime_implementation_claimed"])
        self.assertEqual(
            exchange["evidence_boundary"]["production_dbus_names_methods_signatures"],
            "not-selected",
        )
        self.assertIn("concrete private D-Bus method/signature proposal", self.exchange_document)
        self.assertIn("not implemented", self.exchange_document.lower())

    def test_session_manager_authentication_and_identity_authorities_are_separate(self) -> None:
        authorities = self.exchange["authorities"]
        self.assertIn(
            "binding a live D-Bus connection to the active trusted system-shell session",
            authorities["session_manager"]["owns"],
        )
        self.assertIn(
            "BFU/AFU state",
            authorities["authentication_service"]["owns"],
        )
        self.assertIn(
            "authorization enforcement for its own profile APIs",
            authorities["identity_profile_service"]["owns"],
        )
        self.assertTrue(any("credential verification" in item for item in authorities["session_manager"]["does_not_own"]))
        self.assertTrue(any("D-Bus connection identity" in item for item in authorities["authentication_service"]["does_not_own"]))
        self.assertTrue(any("credential verification" in item for item in authorities["identity_profile_service"]["does_not_own"]))

    def test_session_binding_uses_the_live_invocation_and_fails_closed(self) -> None:
        binding = self.exchange["session_binding_exchange"]
        self.assertIn(
            "unique D-Bus sender name",
            binding["request_semantics"]["connection_reference"],
        )
        self.assertTrue(binding["request_semantics"]["caller_claims_accepted"] is False)
        self.assertEqual(
            set(binding["response"]["binding_result"]),
            {"BOUND", "NOT_BOUND", "UNAVAILABLE", "CONTRADICTORY"},
        )
        self.assertTrue(any("TRUSTED_SYSTEM_SHELL" in item for item in binding["allow_candidate_conditions"]))
        self.assertTrue(any("exact live invocation connection" in item for item in binding["allow_candidate_conditions"]))
        self.assertIn("all other results fail closed", self.exchange_document.lower())

    def test_internal_session_reference_is_not_a_bearer_or_profile_identifier(self) -> None:
        reference = self.exchange["session_binding_exchange"]["response"]["internal_session_reference"]
        for phrase in ("correlation", "non-transferable", "non-authorizing"):
            self.assertIn(phrase, reference)
        self.assertTrue(
            self.exchange["privacy_and_observability"]["session_reference_handling"].startswith("Do not log")
        )
        self.assertIn("not a bearer grant", self.exchange_document)

    def test_authentication_snapshot_is_bound_to_the_same_session_generation(self) -> None:
        auth = self.exchange["authentication_state_exchange"]
        self.assertTrue(auth["request_semantics"]["no_credential_material"])
        self.assertTrue(auth["request_semantics"]["no_key_material"])
        self.assertTrue(any("first_unlock_state is AFU" in item for item in auth["allow_candidate_conditions"]))
        self.assertTrue(any("interactive_authorization_state is UNLOCKED" in item for item in auth["allow_candidate_conditions"]))
        self.assertIn(
            "session_binding_generation_observed equals the current binding generation",
            auth["allow_candidate_conditions"],
        )
        self.assertIn("binding-generation mismatch", auth["deny_conditions"])

    def test_combined_authorization_requires_every_independent_prerequisite(self) -> None:
        combined = self.exchange["combined_decision"]
        required = set(combined["conditions_all_required"])
        self.assertTrue(combined["no_single_source_is_sufficient"])
        self.assertIn("D-Bus policy allows the live invocation", required)
        self.assertIn("SELinux allows the live caller/security domain", required)
        self.assertTrue(any("Session Manager" in value for value in required))
        self.assertTrue(any("Authentication Service" in value for value in required))
        self.assertTrue(any("protected owner store is READY" in value for value in required))
        self.assertIn("the lock barrier admits the operation", required)

    def test_generations_and_notifications_prevent_stale_authorization(self) -> None:
        freshness = self.exchange["freshness_and_resynchronization"]
        self.assertIn("Every interactive profile method", freshness["authoritative_exchange_per_operation"])
        self.assertIn("generation", freshness["generations"])
        self.assertIn("invalidation hints only", freshness["events"])
        self.assertIn("fresh authoritative snapshot", freshness["missed_events"])
        self.assertIn("invalidates", freshness["service_restart"])
        self.assertIn("invented time-to-live", freshness["no_arbitrary_ttl"])

    def test_cross_service_lock_protocol_closes_admission_before_completion(self) -> None:
        lock = self.exchange["lock_transition_protocol"]
        self.assertEqual(lock["status"], "REQUIRED_SEMANTICS_COORDINATOR_OPEN")
        self.assertIn("LOCKING", lock["initiator"])
        self.assertIn("LOCKING", lock["authentication_action"])
        self.assertTrue(any("stop admitting" in item.lower() for item in lock["identity_profile_action"]))
        self.assertTrue(any("No admitted operation can still commit" in item for item in lock["completion_conditions"]))
        self.assertIn("LOCKED", lock["completion_order"])
        self.assertGreaterEqual(len(lock["implementation_open_items"]), 4)

    def test_unlock_protocol_keeps_credential_verification_with_authentication_service(self) -> None:
        unlock = self.exchange["unlock_transition_protocol"]
        self.assertEqual(unlock["credential_verification_authority"], "Authentication Service")
        self.assertEqual(unlock["session_activation_authority"], "Session Manager")
        self.assertIn(
            "Authentication Service alone verifies the credential",
            self.exchange_document,
        )
        self.assertIn("Identity & Profile Service obtains fresh binding", unlock["required_order"][-1])

    def test_contradictions_and_dependency_failures_deny_at_profile_api_boundary(self) -> None:
        cases = self.exchange["state_combination_matrix"]
        for key in (
            "session_active_auth_locked",
            "session_locking_auth_unlocked",
            "session_ending_auth_unlocked",
            "binding_generation_mismatch",
            "authority_service_unavailable",
            "protected_store_not_ready",
        ):
            self.assertIn("DENY", cases[key])
        self.assertIn("ServiceNotReady", cases["authority_service_unavailable"])
        self.assertIn("StorageUnavailable", cases["protected_store_not_ready"])

    def test_internal_exchange_excludes_secrets_and_owner_profile_data(self) -> None:
        privacy = self.exchange["privacy_and_observability"]
        forbidden = set(privacy["forbidden_cross_service_payloads"])
        self.assertIn("raw credentials", forbidden)
        self.assertIn("raw owner encryption keys", forbidden)
        self.assertIn("preference values", forbidden)
        self.assertIn("owner profile contents", forbidden)
        self.assertIn("caller-supplied owner/profile identifiers", forbidden)

    def test_internal_exchange_registers_twelve_unimplemented_runtime_scenarios(self) -> None:
        scenarios = self.exchange["required_runtime_scenarios"]
        self.assertEqual(len(scenarios), 12)
        for index in range(1, 13):
            self.assertTrue(
                any(item.startswith(f"TC-XAUTH-{index:03d}:") for item in scenarios)
            )
        self.assertEqual(self.exchange["evidence_boundary"]["runtime_tests"], "not-implemented")


    def test_session_manager_verifies_the_original_connection_with_the_bus_daemon(self) -> None:
        binding = self.exchange["session_binding_exchange"]
        verification = binding["verification_by_session_manager"]
        self.assertIn("org.freedesktop.DBus.GetConnectionCredentials", verification["bus_daemon_credentials"])
        self.assertIn("directly", verification["bus_daemon_credentials"])
        self.assertIn("MUST NOT trust", verification["bus_daemon_credentials"])
        self.assertIn("ProcessFD", verification["required_evidence"])
        self.assertIn("ProcessID alone is insufficient", verification["required_evidence"])
        self.assertIn("LinuxSecurityLabel", verification["required_evidence"])
        self.assertIn("org.freedesktop.DBus.GetId", verification["bus_instance_identity"])
        self.assertIn("not reused", verification["unique_name_semantics"])
        self.assertIn("file descriptor", verification["connection_exclusivity"].lower())
        self.assertFalse(binding["request_semantics"]["forwarded_credentials_are_authoritative"])
        self.assertIn("GetConnectionCredentials", self.exchange_document)
        self.assertIn("GetId", self.exchange_document)

    def test_bus_daemon_and_service_instance_restarts_invalidate_binding_references(self) -> None:
        binding = self.exchange["session_binding_exchange"]
        self.assertIn("originating bus daemon", binding["response"]["bus_instance_id"])
        self.assertIn(
            "Changes on service restart",
            binding["response"]["session_manager_instance_generation"],
        )
        self.assertIn(
            "D-Bus daemon instance ID changes on restart",
            self.exchange["freshness_and_resynchronization"]["bus_restart"],
        )
        self.assertTrue(any("credential dictionary keys" in item.lower() for item in self.exchange["explicitly_open"]))


    def test_internal_exchange_calls_are_authenticated_as_trusted_services(self) -> None:
        exchange = self.exchange["service_to_service_authentication"]
        self.assertEqual(exchange["allowed_requester"], "Identity & Profile Service only, for the narrowly scoped profile authorization decision.")
        self.assertTrue(any("actual D-Bus sender" in item for item in exchange["channel_controls"]))
        self.assertTrue(any("D-Bus policy and SELinux" in item for item in exchange["channel_controls"]))
        self.assertTrue(any("application or UI" in item for item in exchange["channel_controls"]))
        self.assertIn("current Session Manager instance", exchange["session_reference_validation"])
        self.assertIn("never authorization", exchange["session_reference_validation"])
        self.assertIn("not broadcast", exchange["response_routing"])
        self.assertIn("fail-closed denial", exchange["failure"])


    def test_active_but_locked_session_is_valid_and_still_denies_interactive_access(self) -> None:
        binding = self.exchange["session_binding_exchange"]["response"]
        self.assertIn("does not mean the interactive UI is unlocked", binding["session_lifecycle_meaning"])
        state = self.exchange["state_combination_matrix"]["session_active_auth_locked"]
        self.assertIn("DENY interactive profile methods", state)
        self.assertIn("valid active-but-locked session state", state)
        self.assertIn("not an authority contradiction", state.lower())
        self.assertIn("valid active-but-locked state", self.exchange_document)


    def test_wire_contract_is_proposed_private_and_not_runtime_implemented(self) -> None:
        self.assertEqual(self.wire["contract_status"], "PROPOSED")
        self.assertEqual(self.wire["wire_contract_status"], "PROPOSED_FOR_REVIEW")
        self.assertTrue(self.wire["transport"]["private_only"])
        self.assertIn("forbidden", self.wire["transport"]["application_access"])
        self.assertFalse(self.wire["evidence_boundary"]["runtime_implementation_claimed"])
        self.assertEqual(self.wire["evidence_boundary"]["runtime_tests_status"], "not-implemented")
        self.assertEqual(len(self.wire["runtime_scenarios"]), 12)
        self.assertIn("do not pass g0", self.wire_document.lower())

    def test_all_proposed_private_xml_interfaces_match_json_names_and_paths(self) -> None:
        for name, contract in self.wire["interfaces"].items():
            root = self.wire_xml_roots[name]
            self.assertEqual(root.attrib.get("name"), contract["object_path"])
            interface = root.find("./interface")
            self.assertIsNotNone(interface)
            assert interface is not None
            self.assertEqual(interface.attrib.get("name"), contract["interface"])
            self.assertEqual(contract["status"], "PROPOSED")
            self.assertEqual(interface.findall("signal"), [])
            self.assertEqual(interface.findall("property"), [])

    def test_private_wire_xml_method_signatures_match_machine_contract_exactly(self) -> None:
        for name, contract in self.wire["interfaces"].items():
            root = self.wire_xml_roots[name]
            interface = root.find("./interface")
            assert interface is not None
            actual = {}
            for method in interface.findall("method"):
                actual[method.attrib["name"]] = [
                    (arg.attrib["name"], arg.attrib["type"], arg.attrib["direction"])
                    for arg in method.findall("arg")
                ]
            expected = {}
            for method_name, method in contract["methods"].items():
                expected[method_name] = (
                    [(item[0], item[1], "in") for item in method["in"]]
                    + [(item[0], item[1], "out") for item in method["out"]]
                )
            self.assertEqual(actual, expected, msg=f"Wire signature drift in {name}")

    def test_private_wire_method_allowlists_are_minimal_and_explicit(self) -> None:
        expected = {
            ("session_binding", "ResolveInvocation"): ["Identity & Profile Service"],
            ("session_binding", "ValidateBinding"): ["Authentication Service"],
            ("authentication_state", "EvaluateInteractiveState"): ["Identity & Profile Service"],
            ("authentication_state", "BeginInteractiveLock"): ["Session Manager"],
            ("authentication_state", "CompleteInteractiveLock"): ["Session Manager"],
            ("identity_session_control", "DrainInteractiveProfileOperations"): ["Session Manager"],
        }
        for (interface_name, method_name), callers in expected.items():
            method = self.wire["interfaces"][interface_name]["methods"][method_name]
            self.assertEqual(method["callers"], callers)

    def test_session_binding_wire_methods_verify_original_bus_and_current_generations(self) -> None:
        methods = self.wire["interfaces"]["session_binding"]["methods"]
        resolve = methods["ResolveInvocation"]
        validate = methods["ValidateBinding"]
        self.assertTrue(any(x[0] == "sender_unique_name" and x[1] == "s" for x in resolve["in"]))
        self.assertTrue(any(x[0] == "bus_instance_id" and x[1] == "s" for x in resolve["in"]))
        self.assertIn("GetConnectionCredentials", " ".join(resolve["semantics"]))
        self.assertIn("ProcessFD", " ".join(resolve["semantics"]))
        self.assertIn("processid alone is insufficient", " ".join(resolve["semantics"]).lower())
        self.assertEqual(validate["callers"], ["Authentication Service"])
        self.assertTrue(any(x[0] == "expected_binding_generation" and x[1] == "t" for x in validate["in"]))
        self.assertIn("exact equality", " ".join(validate["semantics"]))

    def test_authentication_evaluation_requires_valid_binding_afu_and_unlocked(self) -> None:
        method = self.wire["interfaces"]["authentication_state"]["methods"]["EvaluateInteractiveState"]
        self.assertEqual(method["callers"], ["Identity & Profile Service"])
        required = " ".join(method["semantics"])
        self.assertIn("ValidateBinding", required)
        self.assertIn("AFU", required)
        self.assertIn("UNLOCKED", required)
        self.assertIn("not a bearer", required)
        out_names = {arg[0] for arg in method["out"]}
        self.assertTrue({
            "evaluation_result",
            "binding_validation_result",
            "first_unlock_state",
            "interactive_authorization_state",
            "observed_binding_generation",
            "authentication_state_generation",
            "authentication_service_instance_id",
        }.issubset(out_names))

    def test_lock_transition_wire_order_is_begin_drain_complete(self) -> None:
        flow = self.wire["lock_flow"]
        self.assertEqual(len(flow), 7)
        self.assertIn("BeginInteractiveLock", flow[1])
        self.assertIn("DrainInteractiveProfileOperations", flow[2])
        self.assertIn("GetNameOwner", flow[4])
        self.assertIn("CompleteInteractiveLock", flow[5])
        self.assertIn("only after locked", flow[6].lower())
        auth_methods = self.wire["interfaces"]["authentication_state"]["methods"]
        self.assertEqual(auth_methods["BeginInteractiveLock"]["callers"], ["Session Manager"])
        self.assertEqual(auth_methods["CompleteInteractiveLock"]["callers"], ["Session Manager"])

    def test_identity_drain_closes_gate_and_pending_cannot_complete_lock(self) -> None:
        method = self.wire["interfaces"]["identity_session_control"]["methods"]["DrainInteractiveProfileOperations"]
        semantics = " ".join(method["semantics"])
        self.assertIn("local interactive-operation admission gate atomically", semantics)
        self.assertIn("register as in-flight", semantics)
        self.assertIn("DRAINED", semantics)
        self.assertIn("PENDING", semantics)
        self.assertIn("gate closed", semantics)
        self.assertTrue(any("PENDING" in step and "must not call CompleteInteractiveLock" in step for step in self.wire["lock_flow"]))

    def test_transition_methods_are_idempotent_and_conflicts_are_typed(self) -> None:
        auth = self.wire["interfaces"]["authentication_state"]["methods"]
        begin = " ".join(auth["BeginInteractiveLock"]["semantics"])
        complete = " ".join(auth["CompleteInteractiveLock"]["semantics"])
        self.assertIn("idempotent", begin)
        self.assertIn("same transition_id retry after completion returns already_locked", complete.lower())
        for method_name in ("BeginInteractiveLock", "CompleteInteractiveLock"):
            method = auth[method_name]
            self.assertIn("transition_id", " ".join(item[0] for item in method["in"]))
            self.assertIn("TransitionConflict", " ".join(method["errors"]))

    def test_deadlines_and_generations_are_typed_on_every_method(self) -> None:
        for interface in self.wire["interfaces"].values():
            for method_name, method in interface["methods"].items():
                deadline_args = [arg for arg in method["in"] if arg[0] == "deadline_monotonic_usec"]
                self.assertEqual(deadline_args, [["deadline_monotonic_usec", "t", "Absolute CLOCK_MONOTONIC deadline."]])
        generation = self.wire["transport"]["generation"]
        self.assertEqual(generation["dbus_signature"], "t")
        self.assertEqual(generation["zero"], "reserved as invalid/uninitialized")
        self.assertEqual(generation["wraparound"], "forbidden")

    def test_wire_errors_are_scoped_to_the_receiving_service(self) -> None:
        for interface_name, interface in self.wire["interfaces"].items():
            service = interface["bus_name"].split(".")[-1]
            prefix = f"org.talken.{service}.Error."
            for method_name, method in interface["methods"].items():
                self.assertTrue(method["errors"], msg=f"No errors documented for {interface_name}.{method_name}")
                self.assertTrue(all(error.startswith(prefix) for error in method["errors"]))

    def test_wire_contract_keeps_sensitive_material_out_of_messages_and_outputs(self) -> None:
        state = self.wire["state_privacy"]
        self.assertTrue(state["no_public_signals"])
        self.assertTrue(state["no_profile_or_owner_data_in_exchange"])
        self.assertTrue(state["no_raw_credentials_or_keys"])
        for interface in self.wire["interfaces"].values():
            for method in interface["methods"].values():
                out_names = {item[0].lower() for item in method["out"]}
                forbidden = {"uid", "pid", "linuxsecuritylabel", "credential", "key", "preference_value", "owner_id", "profile_id"}
                self.assertFalse(out_names & forbidden)

    def test_deadline_and_restart_rules_are_fail_closed(self) -> None:
        deadline = self.wire["transport"]["deadline"]
        self.assertEqual(deadline["clock"], "CLOCK_MONOTONIC in microseconds since the current boot")
        self.assertIn("fail-closed", deadline["client_behavior"])
        self.assertIn("new decision", deadline["retry"])
        self.assertIn("invalid", deadline["reboot"])
        self.assertTrue(any("restart" in item.lower() for item in self.wire["open_items"]))

    def test_wire_runtime_scenarios_remain_planned_not_executed(self) -> None:
        self.assertTrue(all(item.startswith(f"TC-WIRE-{index:03d}:") for index, item in enumerate(self.wire["runtime_scenarios"], 1)))
        self.assertIn("not implemented", self.wire_document.lower())
        self.assertEqual(self.wire["evidence_boundary"]["g0"], "BLOCKED")
        self.assertEqual(self.wire["evidence_boundary"]["adr_0031"], "PROPOSED")
        self.assertEqual(self.wire["evidence_boundary"]["p0"], "NOT_STARTED")


    def test_lock_completion_is_bound_to_current_identity_and_auth_instances(self) -> None:
        identity = self.wire["interfaces"]["identity_session_control"]["methods"]["DrainInteractiveProfileOperations"]
        auth = self.wire["interfaces"]["authentication_state"]["methods"]["CompleteInteractiveLock"]
        validation = self.wire["drain_acknowledgement_validation"]
        self.assertIn("responding Identity & Profile Service process incarnation", " ".join(identity["semantics"]))
        self.assertTrue(any(x[0] == "expected_authentication_service_instance_id" and x[1] == "s" for x in auth["in"]))
        self.assertIn("this process incarnation's ID", " ".join(auth["semantics"]))
        self.assertIn("GetNameOwner", validation["pre_complete_check"])
        self.assertIn("exact sender that returned DRAINED", validation["pre_complete_check"])
        self.assertIn("all work actors capable of commit/disclosure are terminated", validation["worker_lifetime"])
        self.assertIn("invalidate previous acknowledgements", validation["restart_recovery"])


    def test_least_privilege_policy_matrix_matches_all_canonical_methods(self) -> None:
        matrix = json.loads(
            (INTERFACE_DIR / "dbus-selinux-authorization-matrix.json").read_text(encoding="utf-8")
        )
        self.assertEqual(matrix["decision_status"], "PROPOSED")
        self.assertFalse(matrix["evidence_boundary"]["runtime_enforcement_claimed"])
        self.assertEqual(matrix["evidence_boundary"]["g0"], "BLOCKED")
        self.assertEqual(matrix["evidence_boundary"]["adr_0031"], "PROPOSED")
        self.assertEqual(matrix["evidence_boundary"]["p0"], "NOT_STARTED")
        expected = {
            "profile_preferences": {method.attrib["name"] for method in self.interface.findall("method")},
            "session_binding": set(self.wire["interfaces"]["session_binding"]["methods"]),
            "authentication_state": set(self.wire["interfaces"]["authentication_state"]["methods"]),
            "identity_session_control": set(self.wire["interfaces"]["identity_session_control"]["methods"]),
        }
        for interface_id, methods in expected.items():
            self.assertEqual(set(matrix["interfaces"][interface_id]["methods"]), methods)

    def test_least_privilege_matrix_has_exact_method_caller_allowlists(self) -> None:
        matrix = json.loads(
            (INTERFACE_DIR / "dbus-selinux-authorization-matrix.json").read_text(encoding="utf-8")
        )
        expected = {
            ("profile_preferences", "GetPreference"): ["trusted-shell"],
            ("profile_preferences", "SetPreference"): ["trusted-shell"],
            ("profile_preferences", "ResetPreference"): ["trusted-shell"],
            ("session_binding", "ResolveInvocation"): ["identity-profile"],
            ("session_binding", "ValidateBinding"): ["authentication"],
            ("authentication_state", "EvaluateInteractiveState"): ["identity-profile"],
            ("authentication_state", "BeginInteractiveLock"): ["session-manager"],
            ("authentication_state", "CompleteInteractiveLock"): ["session-manager"],
            ("identity_session_control", "DrainInteractiveProfileOperations"): ["session-manager"],
        }
        for (interface_id, method_name), callers in expected.items():
            method = matrix["interfaces"][interface_id]["methods"][method_name]
            self.assertEqual(method["allowed_callers"], callers)
            self.assertTrue(method["dbus_rule"])
            self.assertTrue(method["selinux_rule"])
            self.assertTrue(method["service_check"])

    def test_policy_design_keeps_platform_identities_open_and_runtime_unclaimed(self) -> None:
        matrix = json.loads(
            (INTERFACE_DIR / "dbus-selinux-authorization-matrix.json").read_text(encoding="utf-8")
        )
        for principal in matrix["principals"]:
            self.assertEqual(principal["selinux_domain"], "OPEN")
            self.assertEqual(principal["unix_identity"], "OPEN")
        design = (INTERFACE_DIR / "dbus-selinux-policy-design.md").read_text(encoding="utf-8")
        for phrase in (
            "not an accepted ADR or installable policy",
            "not a replacement for SELinux",
            "NON-INSTALLABLE TEMPLATE",
            "No concrete",
            "Static XML/JSON tests only verify written consistency",
        ):
            self.assertIn(phrase.lower(), design.lower())


    def test_service_process_model_separates_security_authorities(self) -> None:
        model = json.loads(
            (INTERFACE_DIR / "service-process-isolation-model.json").read_text(encoding="utf-8")
        )
        self.assertEqual(model["decision_status"], "PROPOSED")
        self.assertFalse(model["evidence_boundary"]["implementation_present"])
        self.assertFalse(model["evidence_boundary"]["systemd_units_present"])
        self.assertFalse(model["evidence_boundary"]["selinux_policy_present"])
        self.assertEqual(model["evidence_boundary"]["g0"], "BLOCKED")
        self.assertEqual(model["evidence_boundary"]["adr_0031"], "PROPOSED")
        self.assertEqual(model["evidence_boundary"]["p0"], "NOT_STARTED")
        processes = {item["id"]: item for item in model["processes"]}
        self.assertEqual(set(processes), {"identity-profile", "session-manager", "authentication", "trusted-shell"})
        for principal in ("identity-profile", "session-manager", "authentication"):
            self.assertEqual(processes[principal]["process_boundary"], "DEDICATED_PROCESS_REQUIRED")
            self.assertEqual(processes[principal]["unix_user"], "OPEN")
            self.assertEqual(processes[principal]["selinux_domain"], "OPEN")
        self.assertEqual(processes["trusted-shell"]["process_boundary"], "SEPARATE_FROM_PRIVILEGED_SERVICES")

    def test_service_process_ownership_preserves_authority_separation(self) -> None:
        model = json.loads(
            (INTERFACE_DIR / "service-process-isolation-model.json").read_text(encoding="utf-8")
        )
        processes = {item["id"]: item for item in model["processes"]}
        self.assertIn("profile-scoped preference records", processes["identity-profile"]["owns"])
        self.assertIn("interactive session lifecycle", processes["session-manager"]["owns"])
        self.assertIn("credential verification outcomes", processes["authentication"]["owns"])
        self.assertIn("access owner-profile storage directly", processes["trusted-shell"]["must_not"])
        self.assertIn("verify credentials", processes["identity-profile"]["must_not"])
        self.assertIn("read or mutate profile preference storage", processes["session-manager"]["must_not"])
        self.assertIn("own profile preferences", processes["authentication"]["must_not"])

    def test_service_process_model_fails_closed_on_restart_and_unready_peers(self) -> None:
        model = json.loads(
            (INTERFACE_DIR / "service-process-isolation-model.json").read_text(encoding="utf-8")
        )
        self.assertIn("fails closed", model["startup_and_dependencies"]["peer_dependencies"])
        self.assertIn("not readiness", model["startup_and_dependencies"]["readiness"])
        events = {item["event"]: item["required_behavior"] for item in model["restart_and_failure"]}
        for event in ("Identity & Profile Service restart", "Session Manager restart", "Authentication Service restart", "System bus restart"):
            self.assertTrue(events[event])
            self.assertTrue(any(term in events[event].lower() for term in ("invalidate", "deny", "fail")))
        self.assertEqual(len(model["runtime_scenarios"]), 10)
        self.assertTrue(all(item.startswith(f"TC-PROC-{index:03d}:") for index, item in enumerate(model["runtime_scenarios"], 1)))

    def test_service_process_design_documents_review_only_hardening(self) -> None:
        design = (INTERFACE_DIR / "service-process-isolation.md").read_text(encoding="utf-8")
        self.assertIn("not an accepted ADR or implementation instruction", design)
        self.assertIn("not ready-to-install unit content", design)
        self.assertIn("planned, not implemented or executed", design)
        self.assertIn("Per-service CPU, memory, startup and idle-wakeup budgets remain OPEN", design)


    def test_service_lifecycle_contract_keeps_accepted_design_and_evidence_boundary(self) -> None:
        model = json.loads(
            (INTERFACE_DIR / "service-lifecycle-readiness-contract.json").read_text(encoding="utf-8")
        )
        self.assertEqual(model["decision_status"], "ACCEPTED")
        self.assertFalse(model["evidence_boundary"]["implementation_present"])
        self.assertFalse(model["evidence_boundary"]["systemd_units_present"])
        self.assertEqual(model["evidence_boundary"]["g0"], "BLOCKED")
        self.assertEqual(model["evidence_boundary"]["adr_0031"], "PROPOSED")
        self.assertEqual(model["evidence_boundary"]["p0"], "NOT_STARTED")
        self.assertEqual(set(model["scope"]), {"identity-profile", "session-manager", "authentication", "trusted-shell"})
        self.assertEqual(model["service_readiness_matrix"]["logical_service_count"], 24)
        self.assertEqual(model["health_interface"]["interface"], "org.talken.Health1.Service")

    def test_lifecycle_states_and_transitions_are_explicit_and_valid(self) -> None:
        model = json.loads(
            (INTERFACE_DIR / "service-lifecycle-readiness-contract.json").read_text(encoding="utf-8")
        )
        states = set(model["states"])
        self.assertEqual(states, set(model["state_semantics"]))
        for source, target in model["allowed_transitions"]:
            self.assertIn(source, states)
            self.assertIn(target, states)
        self.assertIn(["READY", "QUIESCING"], model["allowed_transitions"])
        self.assertIn(["QUIESCING", "STOPPING"], model["allowed_transitions"])
        self.assertIn(["STOPPING", "STOPPED"], model["allowed_transitions"])
        self.assertIn("not proof", " ".join(model["normative_principles"]).lower())

    def test_each_critical_service_has_mandatory_readiness_and_fail_closed_admission(self) -> None:
        model = json.loads(
            (INTERFACE_DIR / "service-lifecycle-readiness-contract.json").read_text(encoding="utf-8")
        )
        profiles = {item["id"]: item for item in model["service_profiles"]}
        self.assertEqual(set(profiles), set(model["scope"]))
        for service, profile in profiles.items():
            self.assertTrue(profile["mandatory_dependencies"], msg=service)
            self.assertTrue(profile["ready_conditions"], msg=service)
            self.assertTrue(profile["admission"], msg=service)
        self.assertIn("fresh AFU/interactive-state authority", profiles["identity-profile"]["mandatory_dependencies"][2])
        self.assertIn("conservative locked/unavailable state", " ".join(profiles["authentication"]["ready_conditions"]).lower())

    def test_lifecycle_deadlines_and_shutdown_preserve_lock_barrier(self) -> None:
        model = json.loads(
            (INTERFACE_DIR / "service-lifecycle-readiness-contract.json").read_text(encoding="utf-8")
        )
        timeout = model["timeout_policy"]
        self.assertEqual(timeout["numeric_budgets"], "OPEN pending SPEC/29 target profile and measurement; no arbitrary universal timeout is specified.")
        self.assertIn("never implies success", timeout["expiry"])
        shutdown = " ".join(model["shutdown_protocol"])
        for token in ("Begin", "Drain", "current-owner validation", "Complete"):
            self.assertIn(token, shutdown)
        self.assertIn("never synthesize", shutdown)

    def test_lifecycle_restart_watchdog_health_and_runtime_scenarios_are_bounded(self) -> None:
        model = json.loads(
            (INTERFACE_DIR / "service-lifecycle-readiness-contract.json").read_text(encoding="utf-8")
        )
        self.assertIn("new service_instance_id", model["restart_policy"]["incarnation"])
        self.assertIn("meaningful progress", model["watchdog_policy"]["principle"])
        self.assertIn("not an authorization grant", model["health_contract"]["authority"])
        self.assertEqual(len(model["runtime_scenarios"]), 14)
        self.assertTrue(all(item.startswith(f"TC-LIFE-{index:03d}:") for index, item in enumerate(model["runtime_scenarios"], 1)))
        doc = (INTERFACE_DIR / "service-lifecycle-readiness-contract.md").read_text(encoding="utf-8")
        self.assertIn("planned, not implemented or executed", doc)
        self.assertIn("G0 BLOCKED", doc)


    def test_cross_service_recovery_contract_preserves_proposal_boundary(self) -> None:
        model = json.loads(
            (INTERFACE_DIR / "cross-service-recovery-contract.json").read_text(encoding="utf-8")
        )
        self.assertEqual(model["decision_status"], "PROPOSED")
        self.assertFalse(model["evidence_boundary"]["implementation_present"])
        self.assertFalse(model["evidence_boundary"]["distributed_transaction_manager_implemented"])
        self.assertEqual(model["evidence_boundary"]["g0"], "BLOCKED")
        self.assertEqual(model["evidence_boundary"]["adr_0031"], "PROPOSED")
        self.assertEqual(model["evidence_boundary"]["p0"], "NOT_STARTED")

    def test_cross_service_transaction_classes_do_not_claim_global_atomicity(self) -> None:
        model = json.loads(
            (INTERFACE_DIR / "cross-service-recovery-contract.json").read_text(encoding="utf-8")
        )
        classes = model["transaction_classes"]
        self.assertIn("not global atomicity", classes["coordinated_workflow"]["guarantee"])
        self.assertIn("sole authority", " ".join(model["principles"]))
        self.assertIn("global database", " ".join(model["principles"]).lower())

    def test_participant_deduplication_is_durable_and_fingerprint_bound(self) -> None:
        model = json.loads(
            (INTERFACE_DIR / "cross-service-recovery-contract.json").read_text(encoding="utf-8")
        )
        participant = model["participant_contract"]
        self.assertIn("same local transaction", participant["durable_dedup"])
        self.assertIn("different fingerprint", participant["conflict"])
        self.assertIn("independently authorized", participant["authorization"])
        self.assertIn("intent before dispatch", model["coordinator_journal"]["write_rule"])

    def test_recovery_state_machine_never_infers_success_from_timeout_or_restart(self) -> None:
        model = json.loads(
            (INTERFACE_DIR / "cross-service-recovery-contract.json").read_text(encoding="utf-8")
        )
        states = set(model["state_machines"]["coordinator_states"])
        for required in ("RECONCILING", "PARTIAL_NEEDS_RECOVERY", "SUCCEEDED", "CANCELLED"):
            self.assertIn(required, states)
        rules = " ".join(model["state_machines"]["rules"]).lower()
        self.assertIn("lost reply transitions", rules)
        self.assertIn("durably committed", rules)
        self.assertIn("never erases", rules)

    def test_outbox_compensation_and_security_contracts_are_explicit(self) -> None:
        model = json.loads(
            (INTERFACE_DIR / "cross-service-recovery-contract.json").read_text(encoding="utf-8")
        )
        self.assertIn("at-least-once", model["outbox_inbox"]["delivery"].lower())
        self.assertIn("not claimed", model["outbox_inbox"]["delivery"])
        self.assertIn("timeout", " ".join(model["compensation"]["forbidden"]).lower())
        security = " ".join(model["security_privacy"]).lower()
        self.assertIn("interactive lock", security)
        self.assertIn("not a reusable authentication/session capability", security)

    def test_cross_service_recovery_runtime_scenarios_remain_planned(self) -> None:
        model = json.loads(
            (INTERFACE_DIR / "cross-service-recovery-contract.json").read_text(encoding="utf-8")
        )
        self.assertEqual(len(model["planned_runtime_scenarios"]), 18)
        self.assertTrue(all(item.startswith(f"TC-XREC-{index:03d}:") for index, item in enumerate(model["planned_runtime_scenarios"], 1)))
        doc = (INTERFACE_DIR / "cross-service-recovery-contract.md").read_text(encoding="utf-8")
        self.assertIn("planned, not implemented or executed", doc)
        self.assertIn("G0 BLOCKED", doc)

 
class PowerManagerDbusContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.root = ET.parse(POWER_XML_PATH).getroot()
        cls.interface = cls.root.find("./interface")
        cls.documentation = POWER_DOC_PATH.read_text(encoding="utf-8")
        cls.specification = POWER_SPEC_PATH.read_text(encoding="utf-8")

    def test_xml_is_well_formed_and_uses_versioned_system_interface(self) -> None:
        self.assertEqual(self.root.attrib.get("name"), "/org/talken/Power1/Manager")
        self.assertIsNotNone(self.interface)
        assert self.interface is not None
        self.assertEqual(self.interface.attrib.get("name"), "org.talken.Power1.Manager")

    def test_methods_and_signal_have_exact_typed_signatures(self) -> None:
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
                "GetState": [
                    ("state", "s", "out"),
                    ("profile", "s", "out"),
                    ("overlays", "as", "out"),
                    ("generation", "t", "out"),
                ],
                "SetUserPowerProfile": [
                    ("profile", "s", "in"),
                    ("effective_profile", "s", "out"),
                    ("generation", "t", "out"),
                ],
                "AcquireSuspendInhibitor": [
                    ("reason_code", "s", "in"),
                    ("requested_duration_ms", "u", "in"),
                    ("token", "s", "out"),
                    ("granted_duration_ms", "u", "out"),
                ],
                "ReleaseSuspendInhibitor": [("token", "s", "in")],
                "RequestSuspend": [
                    ("reason_code", "s", "in"),
                    ("generation", "t", "out"),
                ],
            },
        )
        signal = self.interface.find("./signal")
        self.assertIsNotNone(signal)
        assert signal is not None
        self.assertEqual(signal.attrib.get("name"), "StateChanged")
        self.assertEqual(
            [(arg.attrib["name"], arg.attrib["type"]) for arg in signal.findall("arg")],
            [("state", "s"), ("profile", "s"), ("overlays", "as"), ("generation", "t")],
        )

    def test_state_taxonomy_and_transition_model_match_spec(self) -> None:
        states = (
            "BOOT_RECOVERY",
            "ACTIVE",
            "INTERACTIVE_IDLE",
            "SCREEN_OFF_CONNECTED_IDLE",
            "SYSTEM_SUSPEND",
            "CRITICAL_SHUTDOWN",
        )
        for state in states:
            self.assertIn(state, self.documentation)
            self.assertIn(state, self.specification)
        for overlay in ("CHARGING", "LOW_BATTERY", "THERMAL_LIMITED"):
            self.assertIn(overlay, self.documentation)
            self.assertIn(overlay, self.specification)
        self.assertIn("SCREEN_OFF_CONNECTED_IDLE --> SYSTEM_SUSPEND", self.specification)
        self.assertIn("all suspend guards pass", self.specification)

    def test_user_profile_cannot_override_thermal_protection(self) -> None:
        policy = self.documentation.lower()
        self.assertIn("normal", policy)
        self.assertIn("low_power", policy)
        self.assertIn("thermal_protection", policy)
        self.assertIn("cannot be selected by the user", policy)
        self.assertIn("overrides", policy)

    def test_suspend_requires_authoritative_guards_and_no_live_inhibitor(self) -> None:
        required = (
            "critical participant",
            "authenticated update",
            "owner-data reset",
            "no valid inhibitor remains",
            "wake source",
            "supported by the selected board/driver",
        )
        for phrase in required:
            self.assertIn(phrase.lower(), self.documentation.lower())

    def test_inhibitors_are_sender_bound_bounded_and_expiring(self) -> None:
        policy = self.documentation.lower()
        for phrase in (
            "bounded suspend-inhibitor lease",
            "unique d-bus sender",
            "peer credentials",
            "monotonic expiry",
            "indefinite leases",
            "expiry or explicit release",
            "installable applications",
        ):
            self.assertIn(phrase, policy)

    def test_failure_and_restart_paths_fail_closed(self) -> None:
        policy = self.documentation.lower()
        for phrase in (
            "prepare/suspend rejection",
            "a failed resume",
            "power manager restart begins not-ready",
            "denies new suspend requests",
        ):
            self.assertIn(phrase, policy)
        self.assertIn("independent electrical/thermal protection always wins", policy)
        self.assertIn("bounded backoff", policy)


    def test_low_battery_sequence_is_staged_and_thresholds_are_not_invented(self) -> None:
        required = (
            "**Warning:**",
            "**Conservation:**",
            "**Critical reserve:**",
            "**Safe shutdown:**",
            "Fixed percentages MUST NOT be invented",
        )
        for phrase in required:
            self.assertIn(phrase, self.specification)

    def test_interface_never_grants_applications_raw_power_control(self) -> None:
        policy = self.documentation.lower().replace("**", "").replace("`", "")
        self.assertIn("installable applications", policy)
        self.assertIn("must not call this interface", policy)
        self.assertIn("does not expose pmic registers", policy)
        self.assertIn("runtime d-bus", policy)
        self.assertIn("do not validate a running power manager", policy)


if __name__ == "__main__":
    unittest.main()
