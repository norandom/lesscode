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

## Release candidate qualification · 2026-12-12

The initial [hosted run](https://github.com/norandom/lesscode/actions/runs/49003803907)
failed on Linux Dagger. The model and guide optimizer lockfiles still named
core 2.3.0. Updating those two path dependency entries preserved all third
party versions and the independent model version. The six jobs of the
[corrected run](https://github.com/norandom/lesscode/actions/runs/49004198803)
passed at 93645107bdba7b35f6ae883b4c4d22df8282d4e2.

Local Dagger evidence and check both passed on that SHA. The core ran
671 active tests and skipped the pre-existing run-page case requiring
an unavailable run record. All 124 model tests passed. Both optimizer
dry runs passed. Rust formatting, Clippy, doctest commands and budgets
were green. The CLI reproduced the five stored projections byte for byte.
The unsigned skills ZIP from the release tree passed eight installer cases.

The annotated [v2.4.0 tag](https://github.com/norandom/lesscode/tree/v2.4.0)
points to the tested commit. Track signing and publication separately
in [Release binaries](https://github.com/norandom/lesscode/actions/runs/49005174171).

## Release decision · GO · 9 of 9 tasks complete

The [published release](https://github.com/norandom/lesscode/releases/tag/v2.4.0)
passed verification of the signed checksum manifest, sidecars, archive signatures
and GitHub attestations on all 11 archives. The signed Linux x86-64 download
reproduced the five discovery projections and both packaged examples. The
downloaded skills passed all eight installer tests. Other platform binaries
were verified as artifacts only.
