# v2.4.0 implementation evidence

2026-12-12. Review performed inline. The native implementation is in
native/src/scope/discovery.rs and its modules. The CLI dispatches through
native/src/cli_deconvolute.rs. The existing metrics and measurement receipt
remain unchanged. See [the release notes](../../../docs/releases/2.4.0.md).

| Requirement | Evidence | Limit |
|---|---|---|
| 1 | Inventory tests for relocation, links, reference and source changes, ambiguous modules and side effects | Explicit roots and references. No runtime import tracing. |
| 2 | Qualified nested declarations, ambiguous names, alias, import and alternative targets in native/tests/discovery.rs and [the replay](../../../docs/evidence/discovery/README.md) | Import evidence is separate from resolver status. |
| 3 | Click field display, Flask debug and indirect tests, Werkzeug wrapper alternatives | Field names cannot establish receiver identity. |
| 4 | Repeatable CLI JSON, 100 vs 101 files, syntax failure and stale snapshot checks | Bound to one direct hop and Python. |
| 5 | Required review and incomplete status, five packaged skills and separate test guidance | No automatic plan edits or rewriting. |

The five seed checks found 30 expected direct sites in four pinned source
trees. The saved projections include their qualified owners. Linux container
tests used Rust 1.98.1 with nextest 0.9.143. Nine focused discovery tests
passed. The repository budgets check listed 125 files with no violations
or missing entries after extracting shared path checks and splitting long
functions. No ceilings were raised. All eight installer tests passed on
the extracted skills archive with pytest-xdist. The seven client arguments
also ran together. The guide's packaged example produced the checkout
caller and one joint edge. Live client invocation was outside this check.

Release qualification is separate. The first two Dagger setup attempts
failed on curl error 35 downloading nextest. The installer now retries
connection failures and limits connection setup to 20 seconds. The version
and SHA-256 verification remain pinned. Use Native core correctness on the
exact commit and the release workflow for authoritative hosted evidence.
