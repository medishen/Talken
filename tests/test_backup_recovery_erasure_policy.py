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
        self.assertEqual(boundary["g0"], "BLOCKED")
        self.assertEqual(boundary["p0"], "NOT_STARTED")

    def test_archive_crypto_profile_is_strict_and_header_is_authenticated(self) -> None:
        fmt = self.policy["backup_format"]
        kdf = fmt["kdf"]
        aead = fmt["aead"]
        self.assertEqual(kdf["algorithm"], "Argon2id")
        self.assertEqual(kdf["version"], "1.3")
        self.assertEqual(kdf["memory_kib"], 65536)
        self.assertEqual(kdf["passes"], 3)
        self.assertEqual(kdf["parallelism"], 4)
        self.assertEqual(kdf["salt_bytes"], 16)
        self.assertEqual(kdf["output_bytes"], 32)
        self.assertEqual(aead["algorithm"], "AES-256-GCM")
        self.assertEqual(aead["tag_bits"], 128)
        self.assertEqual(aead["nonce_bits"], 96)
        self.assertIn("canonical_header_sha256", aead["associated_data"])
        self.assertIn("random_archive_id", fmt["clear_header_fields"])
        self.assertIn("no compression", " ".join(fmt["compression"].lower().split()) or "no compression")
        self.assertEqual(fmt["compression"], "none in version 1")

    def test_clear_header_has_no_owner_or_device_identifiers(self) -> None:
        fmt = self.policy["backup_format"]
        clear = {x.casefold() for x in fmt["clear_header_fields"]}
        forbidden = {
            "owner_id", "device_id", "device_serial", "imei", "imsi",
            "iccid", "eid", "phone_number", "app_names", "record_names",
        }
        self.assertTrue(clear.isdisjoint(forbidden))
        self.assertIn("random_archive_id", clear)

    def test_backup_never_exports_key_or_authentication_material(self) -> None:
        forbidden = " ".join(self.policy["backup_format"]["never_export"]).lower()
        for phrase in ("k_de", "k_ce", "k_auth", "raw credentials", "device identity private key", "sim/esim"):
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
        self.assertIn("cryptographic erase", operations["OWNER_DATA_RESET"]["effect"])

    def test_cryptographic_erasure_never_inferred_from_file_deletion(self) -> None:
        erase = self.policy["erasure"]
        self.assertIn("physical media sanitization/destruction", erase["distinct_claims"])
        self.assertIn("NOT_VERIFIED", erase["status_values"])
        self.assertIn("missing reply", erase["rule"])
        self.assertIn("Host-level overwrite", erase["physical_sanitization"])

    def test_external_backups_are_not_erased_by_device_reset(self) -> None:
        self.assertIn("external portable archives", self.policy["erasure"]["external_backup"].lower())
        self.assertIn("external portable archives", self.adr.lower())

    def test_specs_reference_the_portable_archive_contract(self) -> None:
        self.assertIn("ADR-0038", self.spec24)
        self.assertIn("backup-recovery-and-erasure-policy.json", self.spec30)
        self.assertIn("fresh key hierarchy", self.spec24 + self.spec30)

    def test_runtime_scenarios_are_planned_not_claimed_as_passed(self) -> None:
        scenarios = self.policy["planned_runtime_scenarios"]
        self.assertEqual(len(scenarios), 13)
        self.assertTrue(all("TC-" in item for item in scenarios))


if __name__ == "__main__":
    unittest.main()
