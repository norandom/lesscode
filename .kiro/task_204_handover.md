# Task 204 · SG56 group 6 · Publication

2026-12-15 · Local main from `d600ae1`. The owner requested the whole group.
Work and review were in the foreground. Kiro skills were absent. Used the
[approved task plan](specs/solver-guided-reduction/tasks.md),
[routing](specs/solver-guided-reduction/agent-routing.md), steering, the
local Kiro CLI and fresh native checks. Review was inline. The starting
branch already had 85 local commits ahead of origin. No push or hosted run.

## What changed

- **6.1** · `6beb4d6` retains one immutable set at
  `<outputs.evidence>.d/<run>/`. The manifest names the three consecutive
  partitions for each of the eight reviewed files. They share the original,
  repeat and candidate builds and captures, both controls, the derived
  predictions and the single finite solver exchange. Keep the submitted
  plan, fault runs, obligation, baseline and any protection proof. The
  solver, calibration, control and fault writers supply their digests.
  Check compares the written set with the required names and bytes before
  it seals the manifest and verdict digests. The verdict and ledger remain
  separate. A failed or interrupted write cannot select an accepted run.
- **6.2** · `7aafb98` reads each reviewed output once and derives the
  accepted entry from the validated verdict. Recheck the selection, candidate
  and exact predecessor. Install one chained extension by rename. Even
  an identical repeat has to pass full validation. New reviewed attempts
  retain the UTC check date across retries. A reasoned override records
  only the exception and its content binding. Legacy ledgers remain readable.
- **6.3** · This commit reads the candidate and evidence commit from Git.
  Require the candidate as sole parent and exactly one matching append.
  Check all changed paths, types, modes and bytes. The parent policy still
  applies if the evidence commit removes the policy and declaration. Guard
  cannot use a local verdict to certify a reviewed candidate.
- In a second checkout, supply the current trusted
  `lesscode/attempts/<declaration-key>/expected.json` in Git's common
  directory separately. Use the same relative path under each common
  directory. The key is SHA-256 of the repository-relative declaration
  path with forward slashes. Preserve the base ref. Never restore an old
  selection after a retry. If the selection is lost, check again. This
  assumes one trusted workflow writer.

## Replay and review

Evidence is in `~/.cache/lesscode/sg56-group6-evidence`. Run
`sha256sum -c SHA256SUMS` there. Source lists point into the checkout
at their respective task revisions. Preserve the
[R289 archive](../docs/research/2026-12-15/14-threshold-transfer.md).
The offline trial used Linux x64, Rust 1.98.1, cargo-nextest 0.9.143
and the pinned Z3 4.8.12. See `tools.log`, `run` and `review.md`.

- The combined CLI test passed in 497 seconds. The literal fault passed
  ordinary checks and failed comparison. The protected repair passed
  nine checks with zero differences on 4,109 cases and bounded UNSAT.
  During the trial, receipt verification was refined between the fault
  and repair. The final repaired check process matched the audited 6.1
  executable. See `61-real.log`, `61e-process.log` and `61e-verified.log`.
  Independent inspection confirmed all 24 partition rows, 18 files, lengths,
  hashes and the exact Group 5 repair query and answer.
- The 6.1 capture predates the optional check date. For this capture a
  repeated record uses the first entry's date. `62a-probes.log` has 36
  refusals, one append and one identical repeat. The first script's
  summary undercounted by two. The rerun also used a dated but different
  predecessor. Neither a missing file nor a substituted query changed
  the ledger. `62a-publication.log` includes changed versions, paths,
  partition rows and selection on the same candidate.
- The Git-only probes passed with 35 refusals. Candidate `899c6ce` has
  evidence child `f725e5f` with 21 registered paths. A second clone with
  no checked-out files and only Git on PATH refused the missing selection,
  then accepted with the separate selection. See `63b-probes.log`,
  `63b-edge.log`, `63b-outputs.log` and `63b-ledger.jsonl`.
  An additional well-chained line failed. A retry stopped after invalidating
  the selection. Both record and guard refused the old result without
  changing the ledger. See `63b-retry.log`.
- The first missing-object test assumed a loose query. The frozen archive
  already packed those bytes. The revised test removed the newly committed
  command receipt object, observed Git's missing blob error, restored it
  and tested merges, later commits and a stale selection. Both publication
  tests passed. See `63a-publication.log` and `63b-publication.log`.
  `sealed-checkout.tar.gz` and `committed-checkout.tar.gz` preserve the
  isolated fixtures for replay. Use only disposable copies. For the Rust
  publication tests set `SG56_CAPTURE` to the extracted `capture` directory.
  The original long trial uses that variable as a fresh destination.
- Focused nextest passed 38, 42 and 43 checks respectively. Formatting,
  all-target Clippy and local Kiro checks passed. Initial complexity and
  size checks caught oversized routines, including guard. See `review.md`.
  Final task receipts use prefixes `61e`, `62a` and `63b`. Kiro measured
  21 changed files across the group. One pre-existing error remains in
  `check_runs.rs::compare` with six parameters.
- The final native inventory covers 149 paths, seven existing dispositions,
  no overages, omissions or unlisted files. All 39 SG56 files meet the
  caps. Maxima were 390 lines, 152 units, 61 lines per function, 2,634
  production tokens and 558 tokens per function. In the touched production
  scope 14 files became 17, 23,793 tokens became 32,123, 2,884 production
  lines became 3,810 and 1,268 logical units became 1,703. Unit test lines
  grew from 359 to 429. Integration tests added 346 lines and removed three.
  No dependency change. See `costs.log` and `group6-*-cost.json`.

## Linux checks and storage

All 24 Dagger exit codes were zero, including the overall result. The
Linux export shows 740 native passes, 23 skips, one installation pass,
124 model passes and both optimizer dry runs passing. The opt-in repair
and publication checks ran separately. See `ci/`, `ci-summary.log`,
`ci-sources.sha256`, `check.log` and `ci-profile.diff`. The isolated
pipeline copy disabled incremental builds and dev/test debug symbols
and mounted the model target as temporary storage. That avoided a new
retained model snapshot. Repository CI settings are unchanged.

The 253 MiB disposable trial and CI copy under
`~/.cache/lesscode/sg56-group6` were removed after ownership, mount
and open-file checks. The host could not inspect some unrelated Docker
namespaces with lsof. Container mount inspection found no user of the
trial path. The local `native/target` at 1.23 GiB and Dagger native
cache at 1.28 GiB remain for reuse. Existing model snapshots in the
shared engine account for 35.88 GiB. Total identified targets went
from 38.3795 to 38.3849 GiB. Home and root had 246 and 204 GiB free.
Evidence grew separately by about 4.1 MiB. All 42 unrelated paths retained
their starting hashes. See `cleanup.log` and `final-storage.log`.

## Next step

Clear context before group 7. Start at **7.1** on local main. Recheck
storage before building. Qualify the installed Linux x64 CLI on the
reviewed history, including both faults and two separate accepted attempts
on the same repair. Record and guard each attempt before the next check
revokes it. The Group 6 probes do not count as the installed twenty-case
matrix in 7.2. Finish compatibility, the full 20-source cost audit and
installed CI in the remaining approved tasks. Hosted Windows and macOS
verification and release approval remain separate.
