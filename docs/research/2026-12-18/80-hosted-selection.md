# R411 · Installed repairs pass and two downstream locks block qualification

- Written 2026-12-18 at 20:42 CET. Actions ran 19:20:39–19:37:18 UTC.
- Status is revise for [Groups A and D](../../../.kiro/specs/unified-language-support/prototype-gate.md#production-group-gates), especially 9.4 and 9.5.
- Preregistered [H-ULS-339](uls-hosted-selection/protocol.md) follows [R407](76-selection-budgets.md). The lock diagnosis below is exploratory.

## Decision

[Native core correctness](https://github.com/norandom/lesscode/actions/runs/50370288636)
failed on the isolated selection candidate. Five jobs passed. The Linux
Dagger run completed the installed SG56 checks that exceeded the local
budget. Cargo stopped seven other checks because the two consumers of
the changed native crate still used their original lockfiles. Keep
platform qualification open. No grammar was adopted or release made.

## Hypothesis and falsification

R407 should preserve native behavior and downstream builds across the
existing runner matrix. Require all six jobs, unchanged checks and a
complete installed export. A single failure rejects qualification.
Use one dispatch, 15 minutes for Step guard and 30 per native job,
with a 2 GiB download cap. No rerun or extension of the two closed local
trials. No new solver, model, query or random settings.

## Frozen inputs and method

[Candidate b7a897bc](https://github.com/norandom/lesscode/commit/b7a897bc75fb4ff0823e0fdce41fc4fb8d24cb3d)
is one commit on 177b3003 on verify/uls-r407-20261218. Use the MIT
repository and [R407 replay inputs](uls-scope-limits/README.md).
A separate index excluded uncommitted changes. Verified the native tree
against 85261a25 plus the nine-file R407 delta. Including the filtered
CI inputs, the difference from hosted main spans 34 files with 774
added and 125 removed lines. These counts include baseline differences.
The [replay instructions](uls-hosted-selection/README.md) identify
the tree and the inputs outside native. Workflows were unchanged.

## Evidence and results

The [job record](uls-hosted-selection/run.json) covers all six jobs.
[Archive verification](uls-hosted-selection/audit.json) matched five
run IDs and revisions against the same dispatch, all five SHA-256
digests and 5,645,275 downloaded bytes in total. The
[auditor](uls-hosted-selection/audit.py) reports every archive before
returning failure for nonzero exits. [Checksums](uls-hosted-selection/SHA256SUMS)
pin the evidence files.

| Job | Native passed | Skipped | Conclusion |
| --- | ---: | ---: | --- |
| Step guard | — | — | Success |
| Linux via Dagger | 740 | 31 | Failure |
| ubuntu-24.04-arm | 720 | 4 | Success |
| macos-15 | 690 | 1 | Success |
| macos-15-intel | 690 | 1 | Success |
| windows-2025 | 689 | 1 | Success |

All five suites passed the seven named grammar, fixture, discovery,
budget and branch controls. Linux SG56 passed installation, suites,
first fault, literal and two repairs, cost, publication and four
compatibility checks. The two repairs had distinct committed guards
and attempt IDs. All 39 file hashes matched. Record refused 12 cases
and guard refused eight. This evidence covers the existing installed
contract only.

[Linux Dagger](https://github.com/norandom/lesscode/actions/runs/50370288636/job/155395100576)
failed at Enforce Dagger check result. The [exported errors](uls-hosted-selection/locked-errors.txt)
show model-clippy and model-doctest exited 101, model-test and
separation-model-source exited 102, and optimizer-clippy,
optimizer-dry-run-gepa and optimizer-dry-run-mipro exited 101.
Cargo 1.98.1 refused to rewrite either lock under `--locked`.
No failing test case was reported by those seven checks.

## Lock diagnosis and limits

Both consumers depend on lesscode-core by path. R407 added the
ast-grep-language feature and pinned tree-sitter-javascript 0.25.0 in
native alone. In a disposable copy I applied the same edge and package
entry to each consumer, adding 11 lock lines per file without upgrades.
The first offline resolution at 20:39:44 CET lacked the grammar in
the local registry. At 20:40:13–20:40:20 CET a locked native metadata
request fetched that pin into an isolated cache. Both consumer metadata
commands then passed offline with Cargo 1.98.1 and read-only sources.
The [two-lock patch](uls-hosted-selection/consumer-locks.diff.xz)
reconstructs those exact inputs on a clean export. This diagnosis
included no build, test rerun or change to the hosted revision.

## Next gate and COBESY check

Use a distinct isolated revision carrying both consumer locks for a
fresh full qualification if authorized. Keep all seven checks and
the dependency decision intact. The failed run disproves the original
candidate's readiness. The metadata result cannot show whether the
downstream checks will pass. The [combined matrix](../../../.kiro/specs/unified-language-support/prototype-gate.md#evidence-after-plan-approval)
retains the independent original-worker, publication and crossing gaps.
No production task or final release gate closes here.
