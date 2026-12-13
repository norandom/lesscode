# Consolidate plain Python import handling

Approved requirements against `86986dd`. The [protection result](../surface-import-protection/protection.json)
covers the starting code. It leaves four traversal faults unresolved.

## 1. Preserve the surface report

For the same source tree, scope, scan directories and recorders, the surface
command must produce the same report, including event order, importer paths,
module markers, names and access tags. Compare complete reports on both revisions.

- Include unused, dotted, aliased, nested and comma-separated imports. Include
  an out-of-scope name between two in-scope names.
- Preserve the last binding of a reused alias and its effect on attribute reads
  and patch targets.
- Preserve symbol imports, submodule imports, future imports, wildcard imports
  and re-exports. Keep the existing behavior for each scan root separately.
  The [relative-import discrepancy](../../../docs/research/2026-12-12/01-responsibility-discovery.md)
  remains a separate issue.
- For malformed imports, compare parser recovery, subsequent valid findings,
  exit status and diagnostics. Do not execute the Python fixtures.

## 2. Remove duplicate decoding

Eliminate the separate decoding of dotted names and aliases in the plain
import arm of [scan_imports](../../../native/src/surface.rs#L321).
Keep traversal, scope filtering, alias updates and report serialization intact.
Count all helpers and changed callers when comparing maintained production
lines, statements and decisions. Report test changes separately.

## 3. Check the change

Compare the Rust scope together across surface, main, lib, jsonval, receipt
and regenerator. Run the surface and regenerator nextest suites on both revisions.
Require no token growth, no loss of fault detection and successful step check
and guard results. Record timeouts separately. Reject a report difference even
if the fault checks pass. Leave adoption to the owner.
