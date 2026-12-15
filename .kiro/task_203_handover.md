# Task 203 · SG56 group 5 · Check the edit and guide the repair

2026-12-15 · Local main from `f89a066`. The owner requested the whole
group in the foreground. Review was inline. The Kiro skills were
unavailable in this checkout, so the [approved tasks](specs/solver-guided-reduction/tasks.md),
[routing](specs/solver-guided-reduction/agent-routing.md), steering, local
Kiro CLI and fresh native checks governed the work. No push or hosted
platform run.

## Changes

- **5.1** · `4d3ec7f` builds the finite query over the full calibrated
  record identities. Verify every ID and the differing indices before
  calling pinned Z3. Save the query, command, answers and calibration.
  Replay the first divergence and the SAT assignment in fresh processes
  from verified images. Bounded UNSAT covers only the reviewed domain.
- **5.2** · `26d72a9` joins the comparison to ordinary step check. Keep
  the plan work directory. Its submission identifies the output and fault
  receipt even when the plan lives elsewhere. Check reconstructs the
  planned Git inputs and checks the working copies before and after the
  comparison. Each run has its own `attempts/<run>`. Concrete differences,
  coverage gaps and ordinary checks remain visible when solving is blocked.
  A confirmed difference refuses the edit. Publication remains pending.
- **5.3** · This commit adds `comparison.handoff` to the ordinary verdict
  and preserves refusal history under Git's private directory. The handoff
  carries the revisions, replay arguments, recorded witnesses, scope costs,
  pending checks and decision. The agent can use `--retain-reason` to
  explain a stop without changing the check result.
- Restore the original code, commit just the regression tests, then run
  `step plan` in a fresh work directory with `--protect-refusal <run>`.
  Optional `--minimized-input` takes a JSON array. The reviewed case must
  be smaller in input order and keep the case family, initial script state,
  scheduled count and first divergence on each side. Planning replays
  the original witness, runs the protected suite on the refused commit,
  then runs the ordinary plan on the original code with the new tests.
  Preserve `pin.json`. Check the repair with the refreshed plan. The
  base half still uses the original tests.

## Verification and review

Evidence lives under `~/.cache/lesscode/` in `sg56-group5-evidence`
for 5.1 and `sg56-group5-rest-evidence` for 5.2 and 5.3. Verify each
directory with `sha256sum -c SHA256SUMS`. Source lists use paths from
the checkout at the corresponding commit. Keep the
[R289 archive](../docs/research/2026-12-15/14-threshold-transfer.md)
unchanged. Tests used Linux x64, Rust 1.98.1, cargo-nextest 0.9.143
and the pinned Z3 4.8.12.

- 5.1 passed 14 focused tests. Real literal, repair and assignment queries
  matched the archived queries. The changed loop guard diverged at event
  2. A stale repeat source stopped solving and a diagnostic-only edit
  retained the concrete difference. See `unit.log`, `real.log`,
  `review-real.log` and `review.md` in the first directory.
- 5.2 passed 30 focused tests. The literal edit passed all seven ordinary
  checks and the solver refused it. See `52-review.log`, `52-real.log`
  and `52c-*`. Splitting entry comparison out of input reconstruction
  brought the routine under the Kiro complexity limit.
- 5.3 first failed on the missing CLI option. An architecture test caught
  the direct project command in the planning module. The command now
  runs in the existing check runner. Split report and stream comparisons
  after Kiro flagged complexity. A negative fixture needed a fresh work
  directory. See `53-red2.log`, `53-focus.log` and `53b-*`.
- The first combined trial reached the repaired check when nextest stopped
  it at 300 seconds. Only the opt-in two-plan, two-check integration test
  now has a 720-second harness timeout. Per-arm, solver and project command
  limits are unchanged. See `53-real.log`.
- The extended run reached bounded UNSAT. An assertion compared mutation
  receipt file lists from different operations. Planning targets
  `src/measure.rs` while the check also exercises `src/main.rs`. The
  corrected test compares all eight source hashes and modes between
  plans and validates every mutation receipt source against that baseline.
  Only the opt-in test changed. The previous run is in `53final-real.log`,
  `first-replay/` and `first-ci/`. Both captured sets use the same
  production code.
- Final focused nextest passed 34 checks. Formatting and all-target Clippy
  passed. Kiro checked 32 criteria with zero errors or warnings. The
  group code check passed with two pre-existing errors in
  `step/check_runs.rs::compare` (six parameters) and `step/mod.rs::run`
  (cyclomatic complexity 11). See `53d-*`.
- Native budgets cover 146 paths with seven prior dispositions, no
  overages and no missing or unlisted paths. All 35 registered SG56 paths
  meet the caps. Maxima were 330 lines, 152 units, 61 lines per function,
  2,611 production tokens and 553 tokens per function. Across the touched
  production modules, 18 existing files became 23. Group costs rose from
  25,882 to 37,153 tokens, 3,426 to 4,623 lines and 1,340 to 1,877 units.
  Unit test lines rose from 316 to 421. Integration tests added 405 lines
  and removed six. No dependency change. See `group5-*-cost.json`,
  `53d-budgets.json` and `53d-scope.tsv`.

## Real CLI replay

- The final ordinary check passed seven existing checks on the R289
  literal fault. Both sides killed 18 mutations, missed two and had
  three invalid mutations. The comparison found ten differences. The
  first was index 0. Z3 chose index 5, input `[1,0,0,1,1]`, where the
  exit changed from 0 to 3. See `unprotected/exchange/` and the saved
  handoff in `53d-real.log`.
- Restored the original and applied the tests from `70873e5` in a separate
  commit. Both added fixture tests failed on the refused edit, with
  nextest exit 100. The protected plan passed its unmutated baselines
  on the original code. Plan source hashes and domains matched. The test
  file digests changed from `078e385b` to `11f11b14`. These runner digests
  are separate from the Git tree digests carried by the handoff. See
  `protected/pin.json` and both `plan-run.json` files.
- Five further CLI probes in disposable copies stopped before submission.
  A changed count, a script in place of a counts case, a repeated input
  and a mixed code/test commit were rejected. The smaller input
  `[1,0,0,0,1]` also failed, but the original result changed from
  `GoodEnoughSoFar` to `NotGoodEnough`. Replay rejected it as a different
  transition. See `first-replay/negative-controls.log` and
  `first-replay/transition.log`.
- The combined CLI test passed in 540 seconds. The protected repair
  killed 20 mutations with zero survivors and three invalid. Its
  comparison returned bounded UNSAT. The ordinary verdict remained
  `not_judged` with publication pending. The handoff retained the first
  refusal, witness and distinct test identities. The helper target went
  from 108 to 66 tokens. The eight declared files went from 3,718 to
  3,696 tokens and 2,868 to 2,851 nodes. The 20-file assessment belongs
  to group 7.
- Independent inspection of the saved records found ten differences
  on the literal fault and zero on the repair. The 4,109 ordered inputs
  and all original outputs matched across plans. Query and answer bytes
  matched the earlier run on both edits. See `manual-check.log`,
  `validate-replay`, `unprotected/`, `protected/` and `review.md`.
  These local captures preserve test evidence for review. They do not
  provide a publication manifest.

## Linux checks and storage

Both Linux Dagger runs passed. The final export has 24 zero exit codes
including the overall result. It covers 734 native tests, one installation
check, 124 model tests and both optimizer dry runs. The 21 skipped native
tests include opt-in trials. The 5.3 CLI test ran separately with the local
solver. See `ci-summary.log`, `ci/`, `check.log` and `ci-sources.sha256`.
An isolated copy of the pipeline disabled incremental builds and dev/test
debug symbols to stay under the storage limit. See `ci-profile.diff`.
Repository CI settings are unchanged. Hosted Windows and macOS results
remain unverified.

Identified targets started at 36.60 GiB. Before the final reruns Cargo
cleaned the inactive `lesscode-core` package in the local target. The
subsequent local builds used that same target with incremental output
disabled. The 90 MiB trial directory `~/.cache/lesscode/sg56-group5-rest`
was removed after checking ownership, mounts and open files. The retained
`native/target` (1.22 GiB) and Dagger native cache (1.28 GiB) support
compatible rebuilds. Model snapshots in the shared Dagger engine occupy
35.88 GiB. No shared volume or engine was pruned. Total targets are
38.38 GiB with 246 GiB free on home and 204 GiB on root. Check storage
again before building. See `final-storage.log`. Retained evidence grew
by about 1.4 MiB and 8.1 MiB in the two evidence directories, separately
from build caches. All 42 unrelated paths matched the initial hashes.

## Next step

Clear context before starting group 6. Begin with **6.1** on local main.
Validate the immutable receipt set from one selected attempt before
issuing the manifest proof. Keep reviewed publication blocked until that
gate passes. Append and committed-object guard checks follow in 6.2 and
6.3. Installed workflow qualification remains in group 7.
