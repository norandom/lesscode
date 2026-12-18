# R412 · Both consumer locks restore the hosted checks

- Written 2026-12-18 at 21:12 CET. Actions ran 19:56:46–20:11:12 UTC.
- The [selection candidate](../../../.kiro/specs/unified-language-support/prototype-gate.md#production-group-gates) passes hosted qualification. Production and release remain open.
- Preregistered [H-ULS-340](uls-hosted-locks/protocol.md) follows [R411](80-hosted-selection.md). This supplies partial migration and cost evidence for 9.4 and 9.5.

## Decision

[All six jobs passed](https://github.com/norandom/lesscode/actions/runs/50376662504)
on the corrected selector. All seven previously blocked checks executed
successfully. Use this evidence for the [grammar decision](../../../.kiro/specs/unified-language-support/remaining-work.md#javascript-dependency-decision).
Keep R411's failure attached to its original revision. The check did
not change production or qualify a release.

## Hypothesis and falsification

Adding the same pinned JavaScript grammar to the model and optimizer
locks should remove the Cargo failures without changing native outcomes.
Require the complete workflow, all prior admission and budget controls,
two committed SG56 guards, 12 record and eight guard refusals, verified
exports and no failed checks. One dispatch with the existing 15 minute
guard and 30 minute native job timeouts, 2 GiB maximum download.
Any failure or missing result withholds qualification. No retry.

## Frozen inputs and method

[fee0dd31](https://github.com/norandom/lesscode/commit/fee0dd31fffb0dffd85de1075942096223571aad)
on `verify/uls-r407-locks-20261218` has only parent b7a897bc.
A separate Git index applied [the two-lock delta](uls-hosted-selection/consumer-locks.diff.xz).
Each consumer gained exactly the ast-grep-language feature dependency
and the native package record for tree-sitter-javascript 0.25.0.
Comparing parsed package maps after removing those entries gave exact
agreement. The reconstructed Git tree is 91b2f156221f9f5b5ff8bece136f232c8e405b88.
The native tree remains 312db5a711a686820a03801be4fda28b7fce3623.
All R411 sources, MIT license, filtered inputs, pinned tools,
workflows, budgets and other settings are unchanged. Working edits
and local main history were excluded.

Use the [replay](uls-hosted-locks/README.md), [job record](uls-hosted-locks/run.json)
and [archive audit](uls-hosted-locks/audit.json). The [checker](uls-hosted-locks/audit.py)
uses R411's pinned checks with the new run ID and SHA. It rejected
old run metadata and a simulated failing job in separate reviewer
controls. [Checksums](uls-hosted-locks/SHA256SUMS) cover these files.

## Evidence

| Job | Native passed | Skipped | Conclusion |
| --- | ---: | ---: | --- |
| Step guard | — | — | Success |
| Linux via Dagger | 740 | 31 | Success |
| ubuntu-24.04-arm | 720 | 4 | Success |
| macos-15 | 690 | 1 | Success |
| macos-15-intel | 690 | 1 | Success |
| windows-2025 | 689 | 1 | Success |

The five native pass and skip counts match R411. All 82 exported
exit codes were zero. All five ZIP digests and source revisions matched.
The Windows installation without Python passed. Each native suite
passed the seven named grammar, fixture, discovery and budget controls.

[Linux Dagger](https://github.com/norandom/lesscode/actions/runs/50376662504/job/155417329120)
exported the following changes. The audit retains the seven log hashes.

| Check | R411 exit | R412 exit | Observed outcome |
| --- | ---: | ---: | --- |
| model-clippy | 101 | 0 | All targets with warnings denied |
| model-test | 102 | 0 | 124 passed, none skipped |
| model-doctest | 101 | 0 | Two examples passed |
| separation-model-source | 102 | 0 | Named source check passed, nine filtered |
| optimizer-clippy | 101 | 0 | All targets with warnings denied |
| optimizer-dry-run-gepa | 101 | 0 | Final judgment passed on four languages |
| optimizer-dry-run-mipro | 101 | 0 | Final judgment passed on four languages |

SG56 matched all 39 file hashes, two distinct committed repairs and
attempts, and all 20 expected refusals. Installation, suites, first
fault, two repairs, cost, publication and compatibility passed.

## Cost, limits and COBESY check

The correction adds 22 lock lines, zero source lines and no additional
package beyond the candidate's existing pin. Against the 85261a25 native,
model and optimizer baseline the full candidate changes 11 files by
+524 and −3 lines including helpers, tests and registration. The
36-file difference from hosted main includes earlier filtered baseline
changes. The run took 14 minutes 26 seconds. The five ZIPs total
5,681,478 bytes. This is the selector cost, not a whole-product estimate.

The optimizer dry runs cover four languages. The SG56 publication
checks exercise the existing contract. The candidate still uses a
trial root and snapshot, with a pack derived from TypeScript. Keep
the [R410 diagnostic disagreement](79-reviewed-crossing.md), production
scope selection, original-worker observations, partial and complete
publication, five installed paths and final revision checks in the
[combined gate](../../../.kiro/specs/unified-language-support/release-closure.md).
No change to the approved plan follows from a green workflow.
