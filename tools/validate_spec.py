#!/usr/bin/env python3
"""Validate TALKEN's specification indexes, ADR registry, local links and requirement IDs.

This is a deterministic documentation-structure check. It deliberately does not claim
to validate architecture semantics, remote URLs, GitHub issue existence, test execution,
or product/hardware behavior.
"""
from __future__ import annotations

import argparse
import csv
import os
import re
import sys
import urllib.error
import urllib.request
from collections import defaultdict
from pathlib import Path
from urllib.parse import unquote, urlsplit

NAMESPACE_RE = re.compile(r"^\s*-\s+\x60([A-Z][A-Z0-9]{0,9})-xxx\x60:", re.MULTILINE)
BULLET_REQUIREMENT_RE = re.compile(
    r"^\s*[-*]\s+\*\*([A-Z][A-Z0-9]{0,9})-(\d{3}):\*\*"
)
TABLE_REQUIREMENT_RE = re.compile(r"^\s*\|\s*([A-Z][A-Z0-9]{0,9})-(\d{3})\s*\|")
MARKDOWN_LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
SPEC_INDEX_RE = re.compile(
    r"^\|\s*\[(\d{2})[^\]]*\]\((\d{2}-[^)]+\.md)\)", re.MULTILINE
)
ADR_INDEX_RE = re.compile(
    r"^\s*-\s*\[ADR-(\d{4})[^\]]*\]\(([^)]+)\)\s*[—–-]\s*"
    r"(ACCEPTED|PROPOSED|OPEN|DEFERRED|REJECTED)\s*$",
    re.MULTILINE,
)
ADR_STATUS_RE = re.compile(
    r"^\s*-\s*(?:\*\*)?Status:(?:\*\*)?\s*"
    r"(ACCEPTED|PROPOSED|OPEN|DEFERRED|REJECTED)\b",
    re.MULTILINE | re.IGNORECASE,
)
GITHUB_ISSUE_URL_RE = re.compile(
    r"https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)/issues/(\d+)(?=$|[\s/?#),.;])"
)
LOCAL_LABEL_PREFIXES = {"G0", "OPN"}
EXPECTED_SPEC_NUMBERS = tuple(range(35))

TRACEABILITY_FIELDS = (
    "test_case_id",
    "requirement_id",
    "verification_method",
    "test_level",
    "status",
    "owner",
    "evidence_reference",
    "notes",
)
TEST_CASE_ID_RE = re.compile(r"^TC-[A-Z0-9]+-\d{3}$")
VERIFICATION_METHODS = {
    "analysis", "inspection", "unit", "component", "contract", "integration",
    "qemu", "development-board", "integrated-handset", "hil", "qualification",
}
TEST_LEVELS = {
    "static", "unit", "component", "contract", "integration", "image-boot",
    "end-to-end", "qemu", "development-board", "integrated-handset", "hil",
    "qualification",
}
TRACEABILITY_STATUSES = {
    "planned", "implemented", "executed", "passed", "failed", "blocked",
    "inconclusive", "waived", "not-applicable",
}



def parse_requirement_definition(line: str) -> str | None:
    """Return a requirement ID only for supported canonical definition syntaxes."""
    match = BULLET_REQUIREMENT_RE.match(line)
    if match is None:
        match = TABLE_REQUIREMENT_RE.match(line)
    if match is None:
        return None
    return f"{match.group(1)}-{match.group(2)}"


def registered_namespaces(readme_text: str) -> set[str]:
    return set(NAMESPACE_RE.findall(readme_text))


def parse_spec_index_entries(index_text: str) -> list[tuple[int, str]]:
    return [
        (int(number), path.strip())
        for number, path in SPEC_INDEX_RE.findall(index_text)
    ]


def parse_adr_index_entries(index_text: str) -> list[tuple[int, str, str]]:
    return [
        (int(number), path.strip(), status.upper())
        for number, path, status in ADR_INDEX_RE.findall(index_text)
    ]


def parse_adr_status(adr_text: str) -> str | None:
    match = ADR_STATUS_RE.search(adr_text)
    return match.group(1).upper() if match else None


def local_link_target(root: Path, source: Path, raw_destination: str) -> Path | None:
    """Resolve a Markdown destination; return None for non-local or anchor-only links.

    Raises ValueError if a local link escapes the repository root.
    """
    destination = raw_destination.strip()
    if destination.startswith("<") and ">" in destination:
        destination = destination[1:destination.index(">")]
    else:
        destination = destination.split(maxsplit=1)[0] if destination else ""

    parsed = urlsplit(destination)
    if parsed.scheme or parsed.netloc or not parsed.path:
        return None

    decoded_path = unquote(parsed.path)
    repo_root = root.resolve()
    candidate = (
        repo_root / decoded_path.lstrip("/")
        if decoded_path.startswith("/")
        else (repo_root / source.parent / decoded_path)
    ).resolve()

    try:
        candidate.relative_to(repo_root)
    except ValueError as exc:
        raise ValueError("relative link escapes repository root") from exc
    return candidate





def validate_traceability_registry(
    root: Path, known_requirements: set[str]
) -> tuple[list[str], int, int]:
    """Validate tests/traceability.csv and return errors, row count and mapped IDs."""
    path = root / "tests" / "traceability.csv"
    if not path.is_file():
        return ["missing tests/traceability.csv"], 0, 0

    errors: list[str] = []
    row_count = 0
    mapped_requirements: set[str] = set()
    seen_pairs: set[tuple[str, str]] = set()
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            if tuple(reader.fieldnames or ()) != TRACEABILITY_FIELDS:
                return [
                    "tests/traceability.csv has invalid header; expected "
                    + ",".join(TRACEABILITY_FIELDS)
                ], 0, 0

            for line_number, row in enumerate(reader, start=2):
                if not any((row.get(field) or "").strip() for field in TRACEABILITY_FIELDS):
                    continue
                row_count += 1
                case_id = (row.get("test_case_id") or "").strip()
                requirement_id = (row.get("requirement_id") or "").strip()
                method = (row.get("verification_method") or "").strip().lower()
                level = (row.get("test_level") or "").strip().lower()
                status = (row.get("status") or "").strip().lower()
                owner = (row.get("owner") or "").strip()
                evidence = (row.get("evidence_reference") or "").strip()

                def report(message: str) -> None:
                    errors.append(f"tests/traceability.csv:{line_number}: {message}")

                extra_columns = row.get(None)
                if extra_columns:
                    report(
                        f"unexpected extra CSV column(s): {len(extra_columns)}; "
                        "quote commas in notes"
                    )
                missing_fields = [
                    field for field in TRACEABILITY_FIELDS if row.get(field) is None
                ]
                if missing_fields:
                    report(f"missing CSV field(s): {', '.join(missing_fields)}")

                if not TEST_CASE_ID_RE.fullmatch(case_id):
                    report(f"invalid test_case_id {case_id!r}; expected TC-AREA-NNN")
                if requirement_id not in known_requirements:
                    report(f"unknown requirement_id {requirement_id!r}")
                if method not in VERIFICATION_METHODS:
                    report(f"unsupported verification_method {method!r}")
                if level not in TEST_LEVELS:
                    report(f"unsupported test_level {level!r}")
                if status not in TRACEABILITY_STATUSES:
                    report(f"unsupported status {status!r}")
                if not owner:
                    report("owner must not be empty")

                pair = (case_id, requirement_id)
                if pair in seen_pairs:
                    report(f"duplicate test_case_id/requirement_id mapping {pair!r}")
                seen_pairs.add(pair)

                if status in {"executed", "passed", "failed", "waived"} and not evidence:
                    report(f"status {status!r} requires evidence_reference")
                if requirement_id in known_requirements:
                    mapped_requirements.add(requirement_id)
    except (OSError, UnicodeError, csv.Error) as exc:
        return [f"cannot read tests/traceability.csv: {exc}"], row_count, len(mapped_requirements)

    return errors, row_count, len(mapped_requirements)

def collect_github_issue_references(root: Path, repository: str) -> dict[int, list[str]]:
    """Collect explicit issue/PR URLs for this repository from Markdown under SPEC.

    Bare numeric references and links to other repositories are intentionally skipped.
    """
    references: dict[int, list[str]] = defaultdict(list)
    spec_dir = root / "SPEC"
    for source in sorted(spec_dir.rglob("*.md")):
        try:
            content = source.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            continue
        for match in GITHUB_ISSUE_URL_RE.finditer(content):
            owner_repo = f"{match.group(1)}/{match.group(2)}"
            if owner_repo.casefold() != repository.casefold():
                continue
            number = int(match.group(3))
            references[number].append(
                f"{source.relative_to(root)} -> {match.group(0)}"
            )
    return dict(references)


def check_github_issue_references(
    root: Path, repository: str, token: str
) -> tuple[list[str], int]:
    """Check explicit same-repository issue/PR URLs using the GitHub REST API."""
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
        return ["invalid GitHub repository slug; expected owner/name"], 0
    if not token:
        return ["GitHub issue checking requested but GITHUB_TOKEN is unavailable"], 0

    references = collect_github_issue_references(root, repository)
    errors: list[str] = []
    for number, locations in sorted(references.items()):
        endpoint = f"https://api.github.com/repos/{repository}/issues/{number}"
        request = urllib.request.Request(
            endpoint,
            headers={
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {token}",
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": "talken-spec-validator",
            },
            method="GET",
        )
        try:
            with urllib.request.urlopen(request, timeout=10) as response:
                if response.status != 200:
                    errors.append(
                        f"GitHub API returned HTTP {response.status} for #{number}: "
                        + "; ".join(locations)
                    )
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                errors.append(
                    f"GitHub reference #{number} does not exist in {repository}: "
                    + "; ".join(locations)
                )
            else:
                errors.append(
                    f"GitHub API returned HTTP {exc.code} for #{number}; "
                    "reference could not be verified: "
                    + "; ".join(locations)
                )
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            errors.append(
                f"GitHub API request failed for #{number}: {exc}; "
                "reference could not be verified"
            )
    return errors, len(references)


def validate_repository(
    root: Path,
    *,
    check_issue_refs: bool = False,
    repository: str | None = None,
    token: str | None = None,
) -> tuple[list[str], dict[str, int]]:
    root = root.resolve()
    spec_dir = root / "SPEC"
    spec_index = spec_dir / "README.md"
    adr_index = spec_dir / "decisions" / "README.md"
    errors: list[str] = []
    stats = {
        "markdown_files": 0,
        "relative_links": 0,
        "requirement_definitions": 0,
        "registered_namespaces": 0,
        "adr_entries": 0,
        "github_issue_references": 0,
        "traceability_rows": 0,
        "traceability_mapped_requirements": 0,
        "traceability_unmapped_requirements": 0,
    }

    if not spec_dir.is_dir():
        return [f"missing directory: {spec_dir}"], stats
    if not spec_index.is_file():
        errors.append("missing SPEC/README.md")
    if not adr_index.is_file():
        errors.append("missing SPEC/decisions/README.md")

    docs = sorted(p for p in spec_dir.glob("[0-9][0-9]-*.md") if p.is_file())
    present_numbers = {
        int(path.name[:2]) for path in docs if path.name[:2].isdigit()
    }
    missing_numbers = sorted(set(EXPECTED_SPEC_NUMBERS) - present_numbers)
    extra_numbers = sorted(present_numbers - set(EXPECTED_SPEC_NUMBERS))
    if missing_numbers:
        errors.append(f"missing numbered specifications: {missing_numbers}")
    if extra_numbers:
        errors.append(f"unexpected numbered specifications: {extra_numbers}")

    spec_index_text = spec_index.read_text(encoding="utf-8") if spec_index.is_file() else ""
    spec_entries = parse_spec_index_entries(spec_index_text)
    indexed_spec_numbers = [number for number, _ in spec_entries]
    if len(indexed_spec_numbers) != len(set(indexed_spec_numbers)):
        errors.append("SPEC index contains duplicate numbered entries")
    if set(indexed_spec_numbers) != set(EXPECTED_SPEC_NUMBERS):
        missing = sorted(set(EXPECTED_SPEC_NUMBERS) - set(indexed_spec_numbers))
        extra = sorted(set(indexed_spec_numbers) - set(EXPECTED_SPEC_NUMBERS))
        errors.append(f"SPEC index inventory mismatch: missing={missing}, extra={extra}")
    expected_spec_names = {
        int(path.name[:2]): path.name
        for path in docs
        if path.name[:2].isdigit()
    }
    for number, relative_path in spec_entries:
        indexed_path = spec_dir / relative_path
        if not indexed_path.is_file():
            errors.append(f"SPEC index entry {number:02d} points to missing file: {relative_path}")
        elif relative_path != expected_spec_names.get(number):
            errors.append(
                f"SPEC index entry {number:02d} does not point to its canonical document: {relative_path}"
            )

    markdown_files = sorted(p for p in spec_dir.rglob("*.md") if p.is_file())
    stats["markdown_files"] = len(markdown_files)

    # Validate local Markdown paths in every specification, ADR and index.
    for source in markdown_files:
        try:
            lines = source.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeError) as exc:
            errors.append(f"{source.relative_to(root)}: cannot read UTF-8: {exc}")
            continue
        relative_source = source.relative_to(root)
        for line_number, line in enumerate(lines, start=1):
            for match in MARKDOWN_LINK_RE.finditer(line):
                try:
                    target = local_link_target(root, relative_source, match.group(1))
                except ValueError as exc:
                    errors.append(
                        f"{relative_source}:{line_number}: {match.group(1)!r}: {exc}"
                    )
                    continue
                if target is None:
                    continue
                stats["relative_links"] += 1
                if not target.exists():
                    errors.append(
                        f"{relative_source}:{line_number}: broken local link "
                        f"{match.group(1)!r}"
                    )

    # Parse the declared requirement namespaces and find duplicate/unregistered IDs.
    namespaces = registered_namespaces(spec_index_text)
    stats["registered_namespaces"] = len(namespaces)
    definitions: dict[str, list[str]] = defaultdict(list)

    for document in docs:
        relative_document = document.relative_to(root)
        try:
            lines = document.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeError):
            continue
        for line_number, line in enumerate(lines, start=1):
            requirement_id = parse_requirement_definition(line)
            if requirement_id is None:
                continue
            prefix = requirement_id.rsplit("-", 1)[0]
            if prefix in LOCAL_LABEL_PREFIXES:
                continue
            if prefix not in namespaces:
                errors.append(
                    f"{relative_document}:{line_number}: unregistered requirement "
                    f"namespace {prefix!r} ({requirement_id})"
                )
                continue
            definitions[requirement_id].append(
                f"{relative_document}:{line_number}"
            )

    stats["requirement_definitions"] = sum(
        len(locations) for locations in definitions.values()
    )
    for requirement_id, locations in sorted(definitions.items()):
        if len(locations) > 1:
            errors.append(
                f"duplicate requirement {requirement_id}: " + ", ".join(locations)
            )

    trace_errors, trace_rows, trace_mapped = validate_traceability_registry(
        root, set(definitions)
    )
    stats["traceability_rows"] = trace_rows
    stats["traceability_mapped_requirements"] = trace_mapped
    stats["traceability_unmapped_requirements"] = max(
        len(definitions) - trace_mapped, 0
    )
    errors.extend(trace_errors)

    # Validate the ADR index against the repository's actual ADR inventory.
    # The inventory is authoritative for its current upper bound; enforce sequential
    # numbering without freezing the registry at an old hard-coded count.
    index_text = adr_index.read_text(encoding="utf-8") if adr_index.is_file() else ""
    entries = parse_adr_index_entries(index_text)
    stats["adr_entries"] = len(entries)
    indexed_numbers = [number for number, _, _ in entries]
    indexed_number_set = set(indexed_numbers)
    if len(indexed_numbers) != len(indexed_number_set):
        errors.append("ADR index contains duplicate ADR numbers")

    actual_adr_paths = {
        p.resolve()
        for p in (spec_dir / "decisions").glob("ADR-*.md")
        if p.is_file() and p.name != "README.md"
    }
    actual_adr_numbers: set[int] = set()
    for adr_path in sorted(actual_adr_paths):
        filename_match = re.match(r"ADR-(\d{4})-", adr_path.name)
        if filename_match is None:
            errors.append(
                f"{adr_path.relative_to(root)}: ADR filename must use ADR-NNNN-title.md"
            )
            continue
        number = int(filename_match.group(1))
        if number < 1:
            errors.append(
                f"{adr_path.relative_to(root)}: ADR identifiers must start at ADR-0001"
            )
            continue
        actual_adr_numbers.add(number)

    if actual_adr_numbers:
        expected_sequence = set(range(1, max(actual_adr_numbers) + 1))
        missing_identifiers = sorted(expected_sequence - actual_adr_numbers)
        if missing_identifiers:
            errors.append(
                f"ADR file inventory has missing sequential identifiers: {missing_identifiers}"
            )

    missing_adrs = sorted(actual_adr_numbers - indexed_number_set)
    extra_adrs = sorted(indexed_number_set - actual_adr_numbers)
    if missing_adrs:
        errors.append(f"ADR index is missing entries for existing files: {missing_adrs}")
    if extra_adrs:
        errors.append(f"ADR index entries have no matching ADR files: {extra_adrs}")

    indexed_adr_paths: set[Path] = set()
    for number, relative_path, indexed_status in entries:
        target = (adr_index.parent / relative_path).resolve()
        indexed_adr_paths.add(target)
        if not target.is_file():
            errors.append(
                f"ADR-{number:04d} index target does not exist: {relative_path}"
            )
            continue
        filename_match = re.match(r"ADR-(\d{4})-", target.name)
        if filename_match is None or int(filename_match.group(1)) != number:
            errors.append(
                f"ADR-{number:04d} index target filename has inconsistent number: {relative_path}"
            )
        actual_status = parse_adr_status(target.read_text(encoding="utf-8"))
        if actual_status is None:
            errors.append(
                f"{target.relative_to(root)}: missing or unrecognized ADR status"
            )
        elif actual_status != indexed_status:
            errors.append(
                f"ADR-{number:04d} status mismatch: index={indexed_status}, "
                f"file={actual_status}"
            )

    for unindexed in sorted(actual_adr_paths - indexed_adr_paths):
        errors.append(f"ADR file is not indexed: {unindexed.relative_to(root)}")

    if check_issue_refs:
        if repository is None:
            errors.append(
                "GitHub issue checking requested but repository slug is unavailable; "
                "pass --repository owner/name or set GITHUB_REPOSITORY"
            )
        else:
            issue_errors, issue_count = check_github_issue_references(
                root, repository, token or ""
            )
            stats["github_issue_references"] = issue_count
            errors.extend(issue_errors)

    return errors, stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="repository root (defaults to the parent of tools/)",
    )
    parser.add_argument(
        "--check-github-issues",
        action="store_true",
        help="verify explicit same-repository GitHub issue/PR URLs via the GitHub API",
    )
    parser.add_argument(
        "--repository",
        default=os.environ.get("GITHUB_REPOSITORY"),
        help="GitHub owner/name slug (defaults to GITHUB_REPOSITORY)",
    )
    args = parser.parse_args(argv)
    errors, stats = validate_repository(
        args.root,
        check_issue_refs=args.check_github_issues,
        repository=args.repository,
        token=os.environ.get("GITHUB_TOKEN"),
    )

    print("TALKEN specification validation")
    for key, value in stats.items():
        print(f"  {key.replace('_', ' ')}: {value}")
    if errors:
        print(f"\nFAILED: {len(errors)} issue(s)")
        for error in errors:
            print(f"  - {error}")
        return 1

    print("\nPASS: no structural specification errors found.")
    if stats["traceability_unmapped_requirements"]:
        print(
            "WARNING: requirement-to-test registry is incomplete: "
            f"{stats['traceability_mapped_requirements']} of "
            f"{stats['requirement_definitions']} requirement definitions are mapped."
        )
    print("NOTE: semantic correctness, test execution, and hardware behavior")
    print("      are not verified by structural checks alone.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
