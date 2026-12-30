# TALKEN specification validation tools

The specification validator uses only the Python standard library.

## Run locally

From the repository root:

    python3 tools/validate_spec.py

To also verify explicit links to Issues or Pull Requests in this repository (requires a read-only GitHub token):

    GITHUB_TOKEN=... python3 tools/validate_spec.py --check-github-issues --repository owner/name
    python3 -m unittest discover -s tests -v

The validation suite checks:
- numbered specification inventory and SPEC index entries (00–34);
- local relative Markdown targets across SPEC documents, ADRs and indexes;
- the registered requirement namespaces;
- duplicate canonical requirement definitions in supported bullet and table forms;
- ADR inventory, index targets and status agreement;
- optional GitHub API existence checks for explicit same-repository Issue/PR URLs;
- CSV traceability-map schema, known requirement IDs, test-case IDs, verification methods, result states and evidence requirements;
- canonical D-Bus XML well-formedness, object/interface identity, exact method signatures and written authorization/data/persistence boundaries through `tests/test_dbus_contracts.py`.

A successful run is a structural documentation check only. It does not validate remote non-issue URLs, anchor fragments, bare numeric issue references, architectural meaning, requirement-to-test execution, security, hardware behavior, regulatory conformity, or product readiness. GitHub Issue/PR existence is checked only when `--check-github-issues` is enabled. Human review and retained test evidence remain necessary.

The validator and static D-Bus contract tests run locally and in the lightweight GitHub Actions workflow at `.github/workflows/spec-validation.yml`. The traceability registry contains a small, explicitly static set of API-contract inspection mappings; most requirements remain unmapped. Populate it only with real test/analysis cases and retained evidence. Issue #163 remains open for broader product traceability.
