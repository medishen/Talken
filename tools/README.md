# TALKEN specification validation tools

The specification validator uses only the Python standard library.

## Run locally

From the repository root:

    python3 tools/validate_spec.py
    python3 -m unittest discover -s tests -v

The validator checks:
- numbered specification inventory and SPEC index entries (00–34);
- local relative Markdown targets across SPEC documents, ADRs and indexes;
- the registered requirement namespaces;
- duplicate canonical requirement definitions in supported bullet and table forms;
- ADR inventory, index targets and status agreement.

A successful run is a structural documentation check only. It does not validate remote URLs, anchor fragments, GitHub issue existence, architectural meaning, requirement-to-test execution, security, hardware behavior, regulatory conformity, or product readiness. Human review and retained test evidence remain necessary.

The initial validator is local-only. CI integration and additional requirement-to-test / issue-reference traceability checks remain tracked in Issue #163.
