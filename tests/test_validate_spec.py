"""Unit tests for tools/validate_spec.py."""
from __future__ import annotations

import sys
import tempfile
import unittest
from unittest.mock import patch
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import validate_spec as validator  # noqa: E402


class ValidatorTests(unittest.TestCase):
    def test_bullet_and_table_requirement_definitions(self) -> None:
        self.assertEqual(
            validator.parse_requirement_definition("- **PWR-018:** text"),
            "PWR-018",
        )
        self.assertEqual(
            validator.parse_requirement_definition("| HW-113 | Battery | test |"),
            "HW-113",
        )

    def test_cross_references_are_not_definitions(self) -> None:
        self.assertIsNone(
            validator.parse_requirement_definition("See PWR-018..PWR-025 in SPEC/06.")
        )
        self.assertIsNone(
            validator.parse_requirement_definition("| coverage | includes HW-001–004 |")
        )

    def test_namespace_registry(self) -> None:
        tick = chr(96)
        readme = (
            f"- {tick}HW-xxx{tick}: hardware.\n"
            f"- {tick}PWR-xxx{tick}: power.\n"
            f"- {tick}TRUST-xxx{tick}: trusted hardware.\n"
            f"- {tick}APPNET-xxx{tick}: application network policy.\n"
            f"- {tick}L10N-xxx{tick}: localization.\n"
        )
        self.assertEqual(
            validator.registered_namespaces(readme),
            {"HW", "PWR", "TRUST", "APPNET", "L10N"},
        )

    def test_spec_and_adr_index_parsers(self) -> None:
        self.assertEqual(
            validator.parse_spec_index_entries("| [00 — Test](00-test.md) |"),
            [(0, "00-test.md")],
        )
        self.assertEqual(
            validator.parse_adr_index_entries(
                "- [ADR-0001 — Test](ADR-0001-test.md) — ACCEPTED"
            ),
            [(1, "ADR-0001-test.md", "ACCEPTED")],
        )
        self.assertEqual(
            validator.parse_adr_status("- **Status:** PROPOSED"),
            "PROPOSED",
        )
        self.assertEqual(
            validator.parse_adr_status("- Status: ACCEPTED"),
            "ACCEPTED",
        )

    def test_local_link_resolution_and_external_skip(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "SPEC").mkdir()
            (root / "SPEC" / "target.md").write_text("ok", encoding="utf-8")
            source = Path("SPEC") / "source.md"
            self.assertEqual(
                validator.local_link_target(root, source, "target.md#section"),
                root / "SPEC" / "target.md",
            )
            self.assertIsNone(
                validator.local_link_target(root, source, "https://example.com/doc")
            )
            self.assertIsNone(
                validator.local_link_target(root, source, "#heading")
            )

    def test_local_link_cannot_escape_repository(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                validator.local_link_target(
                    Path(directory), Path("SPEC") / "source.md", "../../outside.md"
                )

    def make_repository_fixture(self, root: Path) -> None:
        spec_dir = root / "SPEC"
        decisions_dir = spec_dir / "decisions"
        decisions_dir.mkdir(parents=True)

        spec_rows = ["# Spec index", "", "## Documents"]
        for number in range(35):
            name = f"{number:02d}-test.md"
            content = f"# Spec {number:02d}\n"
            if number == 0:
                content += "- **HW-001:** memory derives from workload.\n"
            if number == 1:
                content += "| HW-002 | storage integrity | test |\n"
            (spec_dir / name).write_text(content, encoding="utf-8")
            spec_rows.append(f"| [{number:02d} — Test]({name}) | test | Draft |")

        tick = chr(96)
        spec_rows.extend(
            ["", "## Requirement identifiers", f"- {tick}HW-xxx{tick}: hardware."]
        )
        (spec_dir / "README.md").write_text("\n".join(spec_rows), encoding="utf-8")

        tests_dir = root / "tests"
        tests_dir.mkdir()
        (tests_dir / "traceability.csv").write_text(
            ",".join(validator.TRACEABILITY_FIELDS) + "\n",
            encoding="utf-8",
        )

        adr_rows = ["# ADR index", "", "## Recorded decisions"]
        for number in range(1, 41):
            filename = f"ADR-{number:04d}-test.md"
            status = "ACCEPTED" if number == 1 else "PROPOSED"
            (decisions_dir / filename).write_text(
                f"# ADR-{number:04d}\n- **Status:** {status}\n",
                encoding="utf-8",
            )
            adr_rows.append(
                f"- [ADR-{number:04d} — Test]({filename}) — {status}"
            )
        (decisions_dir / "README.md").write_text(
            "\n".join(adr_rows), encoding="utf-8"
        )

    def test_complete_repository_fixture_passes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_repository_fixture(root)
            errors, stats = validator.validate_repository(root)
            self.assertEqual(errors, [])
            self.assertEqual(stats["adr_entries"], 40)
            self.assertEqual(stats["requirement_definitions"], 2)
            self.assertEqual(stats["traceability_rows"], 0)
            self.assertEqual(stats["traceability_mapped_requirements"], 0)
            self.assertEqual(stats["traceability_unmapped_requirements"], 2)

    def test_adr_inventory_must_remain_sequential(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_repository_fixture(root)
            decisions_dir = root / "SPEC" / "decisions"
            missing_path = decisions_dir / "ADR-0020-test.md"
            missing_path.unlink()
            index_path = decisions_dir / "README.md"
            index_text = index_path.read_text(encoding="utf-8")
            index_text = "\n".join(
                line for line in index_text.splitlines()
                if "ADR-0020" not in line
            )
            index_path.write_text(index_text + "\n", encoding="utf-8")

            errors, _ = validator.validate_repository(root)
            self.assertTrue(
                any("missing sequential identifiers: [20]" in error for error in errors)
            )

    def test_spec_index_must_point_to_canonical_document(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_repository_fixture(root)
            spec_dir = root / "SPEC"
            (spec_dir / "00-renamed.md").write_text("# wrong target\n", encoding="utf-8")
            readme = (spec_dir / "README.md").read_text(encoding="utf-8")
            readme = readme.replace("(00-test.md)", "(00-renamed.md)", 1)
            (spec_dir / "README.md").write_text(readme, encoding="utf-8")
            errors, _ = validator.validate_repository(root)
            self.assertTrue(
                any("canonical document" in error for error in errors)
            )

    def test_duplicate_requirement_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_repository_fixture(root)
            (root / "SPEC" / "02-test.md").write_text(
                "- **HW-001:** duplicate.\n", encoding="utf-8"
            )
            errors, _ = validator.validate_repository(root)
            self.assertTrue(
                any("duplicate requirement HW-001" in error for error in errors)
            )

    def test_broken_local_link_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_repository_fixture(root)
            (root / "SPEC" / "03-test.md").write_text(
                "[broken](missing.md)\n", encoding="utf-8"
            )
            errors, _ = validator.validate_repository(root)
            self.assertTrue(any("broken local link" in error for error in errors))


    def test_collect_same_repository_issue_urls_and_deduplicate(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec_dir = root / "SPEC"
            spec_dir.mkdir()
            (spec_dir / "one.md").write_text(
                "[issue](https://github.com/medishen/Talken/issues/163) and "
                "https://github.com/medishen/Talken/issues/163#issuecomment-1\n",
                encoding="utf-8",
            )
            (spec_dir / "two.md").write_text(
                "https://github.com/other/project/issues/9\n"
                "https://github.com/medishen/Talken/issues/164\n",
                encoding="utf-8",
            )
            refs = validator.collect_github_issue_references(root, "medishen/Talken")
            self.assertEqual(set(refs), {163, 164})
            self.assertEqual(len(refs[163]), 2)

    def test_github_issue_check_accepts_existing_reference(self) -> None:
        class FakeResponse:
            status = 200

            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec_dir = root / "SPEC"
            spec_dir.mkdir()
            (spec_dir / "doc.md").write_text(
                "https://github.com/medishen/Talken/issues/163\n",
                encoding="utf-8",
            )
            with patch.object(validator.urllib.request, "urlopen", return_value=FakeResponse()) as mocked:
                errors, count = validator.check_github_issue_references(
                    root, "medishen/Talken", "test-token"
                )
            self.assertEqual(errors, [])
            self.assertEqual(count, 1)
            request = mocked.call_args.args[0]
            self.assertEqual(
                request.full_url,
                "https://api.github.com/repos/medishen/Talken/issues/163",
            )
            self.assertEqual(request.get_header("Authorization"), "Bearer test-token")

    def test_github_issue_check_reports_missing_reference(self) -> None:
        missing = urllib.error.HTTPError(
            "https://api.github.com/repos/medishen/Talken/issues/999",
            404,
            "Not Found",
            hdrs=None,
            fp=None,
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec_dir = root / "SPEC"
            spec_dir.mkdir()
            (spec_dir / "doc.md").write_text(
                "https://github.com/medishen/Talken/issues/999\n",
                encoding="utf-8",
            )
            with patch.object(validator.urllib.request, "urlopen", side_effect=missing):
                errors, count = validator.check_github_issue_references(
                    root, "medishen/Talken", "test-token"
                )
            self.assertEqual(count, 1)
            self.assertTrue(any("does not exist" in error for error in errors))

    def test_github_issue_check_does_not_hide_api_failures(self) -> None:
        denied = urllib.error.HTTPError(
            "https://api.github.com/repos/medishen/Talken/issues/163",
            403,
            "Forbidden",
            hdrs=None,
            fp=None,
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec_dir = root / "SPEC"
            spec_dir.mkdir()
            (spec_dir / "doc.md").write_text(
                "https://github.com/medishen/Talken/issues/163\n",
                encoding="utf-8",
            )
            with patch.object(validator.urllib.request, "urlopen", side_effect=denied):
                errors, _ = validator.check_github_issue_references(
                    root, "medishen/Talken", "test-token"
                )
            self.assertTrue(any("could not be verified" in error for error in errors))

    def test_github_issue_check_requires_token(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "SPEC").mkdir()
            errors, count = validator.check_github_issue_references(
                root, "medishen/Talken", ""
            )
            self.assertEqual(count, 0)
            self.assertTrue(any("GITHUB_TOKEN is unavailable" in error for error in errors))


    def test_traceability_registry_accepts_planned_mapping(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tests_dir = root / "tests"
            tests_dir.mkdir()
            rows = [
                ",".join(validator.TRACEABILITY_FIELDS),
                "TC-DOCVAL-001,HW-001,inspection,static,planned,QA,,Checks requirement ID parsing",
            ]
            (tests_dir / "traceability.csv").write_text("\n".join(rows) + "\n", encoding="utf-8")
            errors, row_count, mapped = validator.validate_traceability_registry(
                root, {"HW-001", "HW-002"}
            )
            self.assertEqual(errors, [])
            self.assertEqual(row_count, 1)
            self.assertEqual(mapped, 1)

    def test_traceability_registry_accepts_quoted_comma_in_notes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tests_dir = root / "tests"
            tests_dir.mkdir()
            rows = [
                ",".join(validator.TRACEABILITY_FIELDS),
                'TC-DOCVAL-001,HW-001,inspection,static,planned,QA,,"Checks parsing, including quoted commas"',
            ]
            (tests_dir / "traceability.csv").write_text(
                "\\n".join(rows) + "\\n", encoding="utf-8"
            )
            errors, row_count, mapped = validator.validate_traceability_registry(
                root, {"HW-001"}
            )
            self.assertEqual(errors, [])
            self.assertEqual(row_count, 1)
            self.assertEqual(mapped, 1)

    def test_traceability_registry_rejects_unquoted_extra_columns(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tests_dir = root / "tests"
            tests_dir.mkdir()
            rows = [
                ",".join(validator.TRACEABILITY_FIELDS),
                "TC-DOCVAL-001,HW-001,inspection,static,planned,QA,,Note with, unquoted comma",
            ]
            (tests_dir / "traceability.csv").write_text(
                "\\n".join(rows) + "\\n", encoding="utf-8"
            )
            errors, row_count, mapped = validator.validate_traceability_registry(
                root, {"HW-001"}
            )
            self.assertEqual(row_count, 1)
            self.assertEqual(mapped, 1)
            self.assertTrue(any("unexpected extra CSV column" in error for error in errors))

    def test_traceability_registry_rejects_unknown_requirement(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tests_dir = root / "tests"
            tests_dir.mkdir()
            rows = [
                ",".join(validator.TRACEABILITY_FIELDS),
                "TC-DOCVAL-001,UNKNOWN-999,inspection,static,planned,QA,,Unknown ID",
            ]
            (tests_dir / "traceability.csv").write_text("\n".join(rows) + "\n", encoding="utf-8")
            errors, _, _ = validator.validate_traceability_registry(root, {"HW-001"})
            self.assertTrue(any("unknown requirement_id" in error for error in errors))

    def test_traceability_registry_requires_evidence_for_passed_result(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tests_dir = root / "tests"
            tests_dir.mkdir()
            rows = [
                ",".join(validator.TRACEABILITY_FIELDS),
                "TC-DOCVAL-001,HW-001,inspection,static,passed,QA,,Evidence missing",
            ]
            (tests_dir / "traceability.csv").write_text("\n".join(rows) + "\n", encoding="utf-8")
            errors, _, _ = validator.validate_traceability_registry(root, {"HW-001"})
            self.assertTrue(any("requires evidence_reference" in error for error in errors))

    def test_traceability_registry_rejects_duplicate_mapping_pairs(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tests_dir = root / "tests"
            tests_dir.mkdir()
            row = "TC-DOCVAL-001,HW-001,inspection,static,planned,QA,,Duplicate pair"
            rows = [",".join(validator.TRACEABILITY_FIELDS), row, row]
            (tests_dir / "traceability.csv").write_text("\n".join(rows) + "\n", encoding="utf-8")
            errors, row_count, mapped = validator.validate_traceability_registry(
                root, {"HW-001"}
            )
            self.assertEqual(row_count, 2)
            self.assertEqual(mapped, 1)
            self.assertTrue(any("duplicate test_case_id/requirement_id" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
