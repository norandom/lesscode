# Task 199 · SG56 group 1 · Reproducible inputs and Linux installation

2026-12-15 · Local work on main. The owner approved the bounded
[plan](specs/solver-guided-reduction/tasks.md) in `bd97e91`. Group 1 closes
four of 24 subtasks. Work ran in the foreground with inline Kiro review.
No independent reviewer or other subagent ran.

## Changes and evidence

- **1.1** · `6c75a03` registered ten existing files in the SG56 scope and
  checked them against the native limits plus 400 lines, 300 units and 80
  lines per function. Missing entries and each exceeded cap failed the
  control. All 125 native entries passed with seven existing dispositions.
  The baseline and final receipts have the same SHA-256 digest
  `24a8207604ff7c3153cf4d9308895b368d09c14444a994b72cda7a19fc4c5789`.
- **1.2** · `c1889a5` checked the frozen archive digest and all 926
  checksums before restoring five revisions from the bundle. Altered
  inputs and a missing tool failed preparation. A separate offline Docker
  test verified 331 full-project inputs and passed all 18 measurement
  tests. To reproduce, extract `git archive 5140161 native model .kiro/vocabulary.toml`
  into an isolated root. Set `SG56_FULL` to it and `SG56_Z3` to the verified
  Z3 4.8.12 executable. With locked dependencies cached, run the ignored
  `threshold::original_measurement_suite` via cargo-nextest in the
  Rust 1.98.1 project container. This full snapshot is separate from the
  small Git fixture in the [research archive](../docs/research/2026-12-15/14-threshold-transfer.md).
- **1.3** · `33c9809` checked the reviewed Rust observer, projection and
  five sets of 4,109 ordered public records including diagnostic output.
  All 20,545 records matched the independent Rust calculation. The tests
  rejected a changed observer and a different exit status.
- **1.4** · This commit adds the Linux x64 installation test to Dagger.
  It verifies the package against the locked native CLI, then runs
  `--help` and `step plan --help` as uid 65532 with an empty environment
  in a fresh root containing just the CLI and three runtime libraries.
  The negative test initially accepted an extra helper. It now rejects
  both `setup.py` and a Python substitute. The toolchain, fixtures and
  solver stay outside the installed root.

## Validation

- Local Linux Dagger evidence on the 1.1 changes (base `bd97e91`) returned
  zero. The full Dagger check passed 691 native tests (three skipped),
  the separately enabled installation test, 124 model tests, the model
  control and both optimizer dry runs. The full check ran with the 1.4 changes on base `33c9809`
  before the checkbox and handover commit. No push or hosted platform run.
- All eight SG56 tests passed across the two focused Docker invocations.
  Earlier 32 SSH test failures traced to an unmapped container uid. A
  temporary passwd entry fixed the fixture and all 42 rerun tests passed.
- Rust formatting, Clippy, Go formatting and shell syntax passed. Kiro
  measured both new Rust files against `f34d3a1` with zero errors or
  warnings. Spec checks passed with the existing roadmap and vocabulary
  notices. Automated term and contradiction checks remain skipped.

## State and next step

The disposable `~/.cache/lesscode/sg56-group1` and isolated Cargo target
were removed. Retained `~/.cache/lesscode/sg56-group1-evidence` grew by
1.4 MiB for task logs, `baseline.json`, `group1-budgets.json`, the initial
`ci/` export and the final `check.log`. Verify with `sha256sum -c SHA256SUMS`
there. No frozen research artifacts changed. The shared `native/target`
grew from 1.1 to 2.5 GiB and stays for reuse. The Lesscode cache totals
431 MiB. The Dagger engine volume measured 25 GiB including shared data.
Home and Docker had 245 and 221 GiB free respectively after cleanup.

The 42 unrelated working paths retain their original bytes. Leave the
historical handovers and line-ending-sensitive evidence unstaged.

Clear context, then resume at **2.1** to verify a configured local Z3 by
version and digest. Keep deployment in Rust. This group exercised the test
harness and installed help only. The production checker, single-writer
attempt verification and installed replay of the missed fault, repair and
20 refusals are still open. Keep the scope of the [approved design](specs/solver-guided-reduction/design.md).
