# R217: Main was red on macOS and Windows for eight days because of five tests, not the tool; with the tests corrected the pipeline is green on all six jobs and 2.3.0 is tagged

- Report date/time and timezone: 2026-12-05, about 15:30 Europe/Berlin
- Execution interval: 2026-12-05, 12:11 (the first of the commits) to about 15:00 (the tag pushed)
- Status: completed for the pipeline and the tag. The release itself is not published: its workflow
  waits, and the owner has to approve the `release` environment
- Spec: [report-set](../../../.kiro/specs/report-set/tasks.md) (task 9 closed),
  [model-seam](../../../.kiro/specs/model-seam/tasks.md) (group 9 closed in
  [R216](01-endpoint-guard-live-adoption.md)); release notes [2.3.0](../../releases/2.3.0.md)
- Hypothesis ID and predecessor: none registered. Predecessors: R216, and
  [R211](../2026-11-30/06-gate-on-the-tool.md) for the open look at the PDFs
- Type: **retrospective.** Nothing here was preregistered. The causes were found by reading the
  failing runs, the corrections were made, and the next pipeline run was the test

## Decision

1. **The five failures were faults of the tests.** Each assumed something about the machine that
   does not hold on the hosted macOS or Windows runners. No change of the tool was needed.
2. **The pipeline is green on all six jobs** on `97e78c2` (run 47525725898), for the first time
   since 2026-11-27. The tag `v2.3.0` is on that commit.
3. **Main was red for eight days and work was pushed on the Linux result alone.** The Dagger run
   on Linux, which every task group waited for, does not cover the macOS and Windows runners. The
   red state was found only when a release asked for a green run.
4. **Report-set is closed.** The owner looked at the printed report, asked for better line breaks,
   saw the change and said "the look passes, tick task 9".
5. **This permits** the owner to approve the release. It does not show that the corrected tests
   are steady: each ran once on each runner after the correction.

## Hypothesis and falsification

Stated after the first red run, before the corrections were pushed: every one of the five failures
has its cause in the test, so correcting the tests alone makes the run green. This would have been
wrong if a job stayed red on one of the five tests, or if a correction needed a change of the
tool. Neither happened. A single green run does not rule out that a timing test fails again on a
slower day.

## Frozen inputs and method

- Red run: 47513384481 on `07400d1` (the release preparation). Read with `gh run view --log-failed`.
- One cause was reproduced on the owner's machine: a child process on Windows gets `ProgramFiles`
  from `ProgramW6432`, whatever the parent set. The others were read from the test code and the
  runners' output.
- Corrections in `97e78c2`: three test files, no file of the tool. Locally: the three files pass
  (28 of 28), formatting and lints clean. The macOS corrections could not be run locally.
- Line breaks: one style rule in `native/page/run.html` (`f399be1`). Looked at on sheets 1, 2
  and 5 of the report across projects, printed again with the tool.

## Evidence and results

The five tests, by runner:

| Test | Runner | What the test assumed | Correction |
|---|---|---|---|
| a browser that never ends is stopped at the limit | macOS, both | processes can be read in `/proc` | `ps` where there is no `/proc` |
| no browser ends with 2 | Windows | setting `ProgramFiles` hides the installed Chrome | `ProgramW6432` is set as well |
| a real browser on a page that never finishes | Windows | listing processes takes less than the 3 s left of a 6 s limit | the limit in the test is 20 s |
| the protect stage's figures | macOS arm | the figure is made of unrounded seconds | seconds to one decimal place, as the tool makes them |
| signs of life never far apart | macOS Intel | a nap of 100 ms takes about 100 ms | interval 200 ms, 15 intervals, at least 7 signs |

Pipeline results on main, from `gh run list`: green last on `b004fd1` (2026-11-27 10:59), then red
on every commit that was pushed up to `07400d1`, green on `97e78c2`. In the red run of `07400d1` both
Linux jobs and the step guard passed.

The page's line breaks, before and after on the same set: "1. Lifecycle monitors, 7 / files" became
"1. Lifecycle / monitors, 7 files"; "3 measured, 5 / reported" became "3 measured, / 5 reported".
The page's browser checks: 74 passed, 5 skipped. One poor break is left: "call-graph" can break at
its hyphen in a caption.

Also made with the tagged tool, from the committed inputs of the example: one report per project
(the Python project by counts only, drift-rdp, lesscode), each as set, page and PDF, under
`D:\BuildArtifacts\lesscode\report-set-projects\`. They hold no new measurement.

## Limits and interpretation

- **One green run.** The two timing tests (signs of life, the real browser under a limit) were made
  less tight. They can fail again on a slower runner. The sign-of-life test asks for about half of
  the expected signs, as before, on a time scale twice as long; a heart that beats at half its rate
  would still pass, as it did before.
- **The no-browser test never ran as meant on a machine with Chrome under `Program Files`.** On
  the owner's machine the only browser is under `Program Files (x86)`, which a parent can hide. The
  tool's own search is not affected: it reads the variables it is given.
- **The real-browser tests are skipped on macOS**, because the tool looks for a browser on the
  search path there and the runners have none on it. `step set-pdf` has not printed on macOS.
- **Why nobody saw the red runs** is read from the history, not asked: handovers of the report-set
  groups name the Dagger run and no hosted run. That reading may miss a reason.
- **The owner's look** is recorded for the report across projects, before and after the change of
  line breaks. Which of the other eight PDFs were opened is not recorded.
- The release is tagged and not published. Nothing in this entry says the archives build or that
  the signatures verify.

## Tool/spec consequence and next gate

- Every task of report-set and of model-seam's group 9 is ticked. Deferred: criterion 11.8 of the
  model seam.
- **Proposed, for the owner:** a task group counts as pushed only when the hosted run of its last
  commit is green, or its handover names the red jobs. Today that check is not in the task rules.
  *Amendment, 2026-12-05 later:* the owner approved the proposal ("approved"); the rule is in
  `AGENTS.md`.
- *Amendment, 2026-12-05 later, found while looking at the release run:* release 2.2.0 was never
  published. Its release run (45847414249, of 2026-11-26) still waits for the approval of the
  `release` environment, and the run of `v2.3.0` waits behind it in the same concurrency group.
  The latest published release is 2.1.0. The docs and `.zenodo.json` speak of 2.2.0 as released.
- Next: the owner's approval of the `release` environment; afterwards the signatures and the
  digest of the published archives are verified, as for 2.2.0.
- Open from R216, unchanged: no changed real endpoint was measured by the guard.

## COBESY check

The entry is labelled a retrospective and claims no preregistered test. The hypothesis is dated
after the red run and names what would have refuted it. The uncomfortable finding, eight days of
red runs that were not looked at, stands in the decision and not only in the limits. Where a
threshold of a test was changed, the entry says what the test can no longer tell. The proposal at
the end is marked as a proposal; no rule was changed.
