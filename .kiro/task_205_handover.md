# Task 205 · SG56 group 7 · Installed Linux qualification

2026-12-15–16 · Local main from `b255545`, previously 88 commits ahead.
The owner requested the whole group. Kiro implementation, review and
completion skills were unavailable. Used the approved [task plan](specs/solver-guided-reduction/tasks.md),
[routing](specs/solver-guided-reduction/agent-routing.md), local steering,
Kiro CLI and fresh container checks. Foreground work and inline review only.

## Changes

- **7.1** · `874d930` checks the full project and reviewed fixture,
  drives the installed CLI, saves both pre-append states and requires
  idempotent record and committed guard before another check starts.
  The two installed attempts on `7feb914` reached bounded UNSAT and
  guarded evidence children `41e11bd` and `219aa04`. The combined
  Docker trial took 666 seconds. See `71-installed.log`, `suites.log`
  and `installed-out/`. The Git IDs here belong to isolated trial history.
- **7.2** · `e317485` reopens the pre-append states, restores clean inputs
  between probes, and exercises 12 record and eight committed guard refusals.
  Four checks leave the file absent. The other sixteen preserve its bytes.
  Check `72-matrix.log` and `installed-out/refusals.log`. A separate clone
  without working files still needs the trusted selection.
- **7.3** · `a6bc454` exercises the installed historical ledger, ordinary plan,
  check, record, guard, reasoned override, supplied target and unrelated branch.
  Missing Cargo and missing Z3 fail independently. Both scopes restrict credit
  to finite enumeration. The four tests passed on a network-disabled Linux
  container without Python. See `73-compat.log` and `installed-out/compatibility.exec.gz`.
- **7.4** · This commit integrates the locked full-project fixture and
  whole-replacement audit with [Linux Dagger](../docs/ci-validation.md#installed-trial-thresholds-on-linux-x64).
  Preserve [R290](../docs/research/2026-12-16/01-installed-thresholds.md)
  and its [compact receipt](../docs/evidence/sg56-linux-x64.json).
  It records the candidate outcomes, all 20 refusals and the implementation
  cost separately. The actual model sources are unchanged. Density is marginal.

## Review and verification

Raw local receipts live under `~/.cache/lesscode/sg56-group7-evidence`.
Verify `sha256sum -c SHA256SUMS` there and the nested SG56 digests in
`ci/sg56` against `../sg56.sha256`. Task source lists apply to their
respective revisions. Use `ci-sources.sha256` from the checkout root to
identify the final pipeline inputs. The CI trial was a new execution
with new Git revisions and selections. Never import these saved trial
selections into an active workflow.

Formatting, Clippy, 43 focused checks and all applicable native caps
passed per task. The native checker covers 149 paths, including seven
existing dispositions. The full diff since task approval at `bd97e91`
covers exactly the 39 registered production paths. Maxima were 390
physical lines, 152 units, 61 lines per function, 2,634 production tokens
and 558 tokens per function. See `costs.log`, `74-scope.tsv` and the
native before/after receipts. The Kiro code check measured 57 files.
Two pre-existing errors remain, six parameters in `check_runs.rs::compare`
and cyclomatic complexity 11 in `step/mod.rs::run`. No new blocking
findings. Go formatting, Bash syntax and explicit refusal probes cover
the CI wiring separately. See `negative.log` for omission and trace probes.
The spec check still skips topic-based terminology and contradictions.

Local Dagger passed on 2026-12-16 from 08:23 to 08:52 CET. All 26
exit codes were zero. There were 740 ordinary native passes and 31
skips, ten separate installed passes, 124 model passes and both
optimizer dry runs. See `ci-summary.log`, `check.log` and `verify.log`.
All 39 SG56 files matched their hashes. The 24 receipts and 18
artifacts per repair matched the manifests. Both checks of trial
candidate `3a17305` agreed on all 4,109 cases and produced identical
queries. The accepted evidence commits were `1f7370c` and `896446a`.
The inventory from `/tmp/sg56-budgets.json` matched both the local
and CI receipts. The retained copy is `sg56-budgets.json`.

The first run timed out during the third check. The second passed a
custom nextest profile to a fixture that lacked it. Preserve both
exports in `initial-ci/` and `profile-ci/`. The installed test now
has its own name with an 18-minute limit under the default profile.
The original two-check limit remains 12 minutes. The final installed
test took 665 seconds. The local run included an image download and
came close to the hosted Linux job's 30-minute timeout. Hosted
timing remains unverified.

## Storage and next step

Removed the 553 MiB disposable directory `~/.cache/lesscode/sg56-group7`
after checking ownership, mounts and active users. `lsof` warned about
unrelated container namespaces. Docker reported no mounts of this path.
The model and installed project used temporary Dagger mounts. Retained
shared targets total 2.01 GiB for reuse, including 1.23 GiB at
`native/target` and 0.78 GiB in Dagger's `lesscode-native-target-1.98.1`.
Home and root had 247 and 241 GiB free respectively. See `cleanup.log`
and `final-storage.log`. The group added about 19 MiB of local evidence
in `~/.cache/lesscode/sg56-group7-evidence`, separate from build caches,
plus the tracked 717,924-byte fixture and compact receipt.

The 42 unrelated paths retained their starting hashes. The local branch
has four new commits. No push or hosted checks. This closes the approved
Linux scope only. No cross-platform readiness, release approval or model
adoption follows. Clear context before any new group and get owner direction.

## Hosted verification · 2026-12-16

The owner authorized pushing the 92 commits from `37a9478` through
`afb8783` to `main`. GitHub confirmed the new tip. The push triggered
[Native core correctness 49752458822](https://github.com/norandom/lesscode/actions/runs/49752458822).
Four jobs passed and two failed. Linux x64 via Dagger passed in 19m 47s
including evidence export and enforcement. Windows 2025 passed 689 tests.
Both macOS 15 jobs passed 690 tests each. Each of those three native
jobs skipped one test.

- [Step guard](https://github.com/norandom/lesscode/actions/runs/49752458822/job/153266961352)
  built the CLI and failed `step guard --branch main --revision HEAD`
  with exit 1. No individual test failed in this job. The
  [surface-import-reduction declaration](specs/surface-import-reduction/step.json#L69)
  binds all of `native/tests/`. Its recorded digest matches `37a9478`
  (`4e19c5f6…`). Twenty test paths changed by `afb8783` (`74f200f3…`).
  The declared production scope and the two test files for `surface` and
  `regenerator` were unchanged.
- [Native core ubuntu-24.04-arm](https://github.com/norandom/lesscode/actions/runs/49752458822/job/153266961726)
  ran 720 tests with 718 passes, two failures and four additional skips.
  In `threshold_workflow`, both failures were in
  [threshold_plan.rs](../native/tests/step_support/threshold_plan.rs#L362).
  `threshold_plan::required_check_keeps_ordinary_refusal_and_blocks_stale_publication`
  expected `obligation.json` at line 372.
  `threshold_plan::check_recomputes_frozen_inputs_and_obligation_even_after_refusal`
  expected `uncovered plan` at line 400. The log shows the Linux x64
  requirement. The [comparison on other platforms](../native/src/step/reviewed_check.rs#L144)
  discards the plan verification result and reports only that requirement.

For follow-up, preserve the plan diagnostics alongside the platform
refusal and verify both cases on ARM64. After any test edits, rerun
the declared import check and record a fresh verdict for the final tree.
Verify the committed guard and all hosted jobs. No override, release or
follow-up implementation was part of this push.
