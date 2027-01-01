"""Static checks for the accepted portable backup, restore and erasure policy."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / "SPEC" / "backup-recovery-and-erasure-policy.json"
ADR = ROOT / "SPEC" / "decisions" / "ADR-0038-portable-backup-restore-and-erasure.md"
SPEC24 = ROOT / "SPEC" / "24-device-setup-provisioning-and-lifecycle.md"
SPEC30 = ROOT / "SPEC" / "30-storage-persistence-and-data-integrity-architecture.md"


class BackupRecoveryErasurePolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.policy = json.loads(POLICY.read_text(encoding="utf-8"))
        cls.adr = ADR.read_text(encoding="utf-8")
        cls.spec24 = SPEC24.read_text(encoding="utf-8")
        cls.spec30 = SPEC30.read_text(encoding="utf-8")

    def test_policy_is_accepted_and_runtime_boundary_is_honest(self) -> None:
        self.assertEqual(self.policy["schema_version"], "1.0.0")
        self.assertEqual(self.policy["decision_status"], "ACCEPTED")
        boundary = self.policy["evidence_boundary"]
        self.assertFalse(boundary["export_implementation"])
        self.assertFalse(boundary["restore_implementation"])
        self.assertFalse(boundary["provider_key_destruction"])
        self.assertFalse(boundary["target_media_sanitization"])
        self.assertFalse(boundary["interoperability_vectors"])
        self.assertFalse(boundary["openpgp_v6_implementations_qualified"])
        self.assertEqual(boundary["g0"], "BLOCKED")
        self.assertEqual(boundary["p0"], "NOT_STARTED")

    def test_openpgp_profile_uses_standard_packets_and_mti_aead(self) -> None:
        fmt = self.policy["backup_format"]
        profile = fmt["standards_profile"]
        self.assertEqual(profile["openpgp"], "RFC 9580")
        self.assertEqual(profile["message_sequence"], [
            "one v6 Symmetric-Key Encrypted Session Key (SKESK) packet",
            "one v2 Symmetrically Encrypted and Integrity Protected Data (SEIPD) packet",
        ])
        self.assertEqual(profile["symmetric_cipher"], "AES-128")
        self.assertEqual(profile["symmetric_cipher_id"], 7)
        self.assertEqual(profile["aead_mode"], "OCB")
        self.assertEqual(profile["aead_algorithm_id"], 2)
        self.assertIn("mandatory-to-implement", profile["compatibility"])
        self.assertIn("MUST NOT silently downgrade", profile["compatibility"])

    def test_argon2_s2k_parameters_match_the_accepted_profile(self) -> None:
        s2k = self.policy["backup_format"]["argon2_s2k"]
        self.assertEqual(s2k["s2k_type_id"], 4)
        self.assertEqual(s2k["variant"], "Argon2id")
        self.assertEqual(s2k["version"], "0x13")
        self.assertEqual(s2k["memory_kib"], 65536)
        self.assertEqual(s2k["memory_exponent"], 16)
        self.assertEqual(s2k["passes"], 3)
        self.assertEqual(s2k["parallelism"], 4)
        self.assertEqual(s2k["salt_bytes"], 16)
        self.assertEqual(s2k["output_bytes"], 16)
        self.assertIn("HKDF-SHA256", self.policy["backup_format"]["v6_skesks"]["key_derivation"])

    def test_seipd_chunking_and_nonce_follow_rfc9580(self) -> None:
        seipd = self.policy["backup_format"]["v2_seipd"]
        self.assertEqual(seipd["packet_version"], 2)
        self.assertEqual(seipd["salt_bytes"], 32)
        self.assertEqual(seipd["chunk_size_octet"], 16)
        self.assertEqual(seipd["chunk_plaintext_bytes"], 4 * 1024 * 1024)
        self.assertIn("64-bit big-endian chunk index", seipd["nonce_construction"])
        self.assertIn("detects truncation", seipd["final_authentication"])
        self.assertIn("No TALKEN-specific nonce construction or counter is defined", seipd["nonce_construction"])

    def test_pax_payload_hides_names_and_restricts_metadata(self) -> None:
        pax = self.policy["backup_format"]["inner_archive"]
        self.assertEqual(pax["format"], "POSIX pax interchange format (POSIX.1-2024 / IEEE Std 1003.1-2024 / Issue 8)")
        self.assertTrue(any("manifest.json" in item for item in pax["contents"]))
        self.assertIn("manifest.json is the first archive entry", pax["manifest"])
        self.assertEqual(pax["compression"], "No POSIX archive compression and no OpenPGP Compressed Data packet in v1.")
        self.assertIn("uid/gid", pax["metadata_policy"])
        self.assertEqual(
            self.policy["backup_format"]["standards_profile"]["literal_data_packet"]["filename"],
            "empty string",
        )
        self.assertEqual(
            self.policy["backup_format"]["standards_profile"]["literal_data_packet"]["timestamp"],
            0,
        )

    def test_no_owner_or_device_identifiers_are_outside_encryption(self) -> None:
        forbidden = set(self.policy["backup_format"]["outer_packet_metadata_must_not_contain"])
        self.assertTrue({
            "owner_id", "device_id", "IMEI", "IMSI", "ICCID", "EID",
            "phone_number", "record_names", "data_categories",
        }.issubset(forbidden))
        self.assertEqual(self.policy["backup_format"]["interoperability"]["no_downgrade"], True)
        self.assertIn("two independent RFC 9580-conforming implementations",
                      self.policy["backup_format"]["interoperability"]["release_gate"])

    def test_backup_never_exports_key_or_authentication_material(self) -> None:
        forbidden = " ".join(self.policy["backup_format"]["never_export"]).lower()
        for phrase in ("k_de", "k_ce", "k_auth", "raw credentials",
                       "device identity private key", "sim/esim"):
            self.assertIn(phrase, forbidden)

    def test_restore_is_untrusted_staged_and_uses_new_keys(self) -> None:
        restore = self.policy["restore"]
        self.assertTrue(restore["source_treated_as_untrusted"])
        validation = " ".join(restore["validation_before_mutation"]).lower()
        for term in ("path traversal", "symlinks", "hard links", "device nodes", "resource limits"):
            self.assertIn(term, validation)
        self.assertIn("protected CE staging area", restore["staging"])
        self.assertIn("new independent K_DE/K_CE keys", restore["key_and_identity_behavior"]["de_ce_keys"])
        self.assertIn("not restored", restore["key_and_identity_behavior"]["app_permissions"])

    def test_reset_operation_classes_are_distinct(self) -> None:
        operations = self.policy["operation_taxonomy"]
        for key in (
            "CREDENTIAL_CHANGE", "CREDENTIAL_RECOVERY", "OWNER_DATA_RESET",
            "FACTORY_RESET", "OWNERSHIP_TRANSFER", "OS_RECOVERY_REINSTALL",
            "BOOTLOADER_UNLOCK_DEVELOPER_TRANSITION", "RETIREMENT",
        ):
            self.assertIn(key, operations)
        self.assertIn("owner DE/CE keys", operations["OWNER_DATA_RESET"]["effect"])

    def test_cryptographic_erasure_never_inferred_from_file_deletion(self) -> None:
        erase = self.policy["erasure"]
        self.assertIn("physical media sanitization/destruction", erase["distinct_claims"])
        self.assertIn("NOT_VERIFIED", erase["status_values"])
        self.assertIn("missing reply", erase["rule"])
        self.assertIn("host file overwrite", erase["physical_sanitization"].lower())
        self.assertIn("wear-levelled", erase["physical_sanitization"].lower())
        self.assertIn("not proof", erase["physical_sanitization"].lower())

    def test_external_backups_are_not_erased_by_device_reset(self) -> None:
        self.assertIn("outside", self.policy["erasure"]["external_backup"].lower())
        self.assertIn("outside the device's erase authority", self.adr.lower())

    def test_specs_reference_the_portable_archive_contract(self) -> None:
        self.assertIn("ADR-0038", self.spec24)
        self.assertIn("backup-recovery-and-erasure-policy.json", self.spec30)
        self.assertIn("fresh DE/CE keys", self.spec24 + self.spec30)
        self.assertIn("RFC 9580", self.spec24 + self.spec30)
        self.assertIn("POSIX PAX", self.spec24 + self.spec30)

    def test_runtime_scenarios_are_planned_not_claimed_as_passed(self) -> None:
        scenarios = self.policy["planned_runtime_scenarios"]
        self.assertEqual(len(scenarios), 13)
        self.assertTrue(all("TC-" in item for item in scenarios))
        self.assertIn("AEAD chunk-order/index error", scenarios[2])


if __name__ == "__main__":
    unittest.main()
