# Task 200 · SG56 group 2 · Plan the required comparison before editing

2026-12-15 · Local main, starting at `3d835c4`. Foreground implementation
and inline review. No independent review or push. The first two groups complete
seven of 24 executable tasks in the [approved plan](specs/solver-guided-reduction/tasks.md).

## Changes

- **2.1** · `2eb7066` added `Solver::preflight` for the reviewed Linux x64
  Z3 4.8.12 executable. Check the absolute path and approved SHA-256 before
  starting it, compare its version and repeat verification for each query.
  The shared process runner records commands, limits, elapsed time, output
  and timeouts. The reviewed limit is ten seconds. The standalone
  supplied-target command keeps its configured digest and existing timeout.
- **2.2** · `8820b9f` added `step plan --declaration` beside legacy
  `--config`. Resolve the committed declaration uniquely on its branch
  and read the trusted observer policy from the base. Check the selected
  files, directory membership, bytes and Git modes before copying blobs.
  The source snapshot and fault work are siblings. An earlier nested
  layout correctly failed the runner's separation check.
- **2.3** · This commit binds the full baseline by SHA-256 to a versioned
  obligation with the adapter, pair inventory, domain, controls, solver pin
  and budgets. The ordinary run and pending coverage remain visible.
  A regression first reproduced ordinary success accepting a reviewed
  step. Such success now leaves `step check` at `not_judged`. An ordinary
  refusal still stands. The real classifier and solver preflight wiring
  belong to group 3. Only a fixture can report covered in this revision.

## Planning contract

Use a fresh work directory outside the project. The committed
`.kiro/specs/<spec>/step.json` selects `observer` by identity. The
base-owned `.kiro/observers.json` array binds schema 1, branch, step,
observer, sources, tests, build inputs, observer source, projection,
tool identities and pairs. Each pair names a component, location,
language, crossing flag and observations. The project reviewer supplies
the closure. Automatic discovery and toolchain qualification remain open.
The [fixture](../native/tests/step_support/threshold_plan.rs) shows the format.

```sh
lesscode-core step plan --repo /trial/repo \
  --declaration .kiro/specs/share/step.json \
  --work /trial/reviewed-plan --out /trial/reviewed-plan.json
```

The work directory retains `baseline.json`, `obligation.json`, `run.json`,
the selected source and `faults/plan-run.json`. The output embeds the
obligation in `step-plan-v2`. Exit 2 is expected until the adapter verifies
coverage. Unqualified crossings and other languages cannot inherit a
covered result. Legacy configuration plans still use `step-plan-v1`.

## Verification

Receipts live in `~/.cache/lesscode/sg56-group2-evidence`. Run
`sha256sum -c SHA256SUMS` there. Source and test hashes in
`final-production-and-tests.sha256` are relative to the repository.

- Docker with Rust 1.98.1 and cargo-nextest 0.9.143 ran 19 checks for 2.1,
  25 for 2.2 and 40 in the final selection. The final run includes real
  SAT and UNSAT, a changed executable, wrong version, timeout, invalid
  answer, standalone command, declaration and policy changes, isolation,
  missing tools, partial coverage and the ordinary-success regression.
  See `2.1b.log`, `2.2-final.log`, `2.3-parity.log` and `final-focused.log`.
- After checking the [archive](../docs/research/2026-12-15/14-threshold-transfer.md)
  digest and 926 checksums, restored `965b155` in a disposable copy.
  Staged policy, projection and declaration in that copy only. Its source,
  tests and Cargo files stayed byte-identical. The initial discovery
  configuration focused only on `above` and planted no mutants. Using
  the reviewed `scope.json` with all four functions reproduced all 21 rows
  of `unprotected-plan.json` exactly, including 18 killed and one invalid
  mutant. Ordinary checks completed and the overall plan returned 2.
  See `smoke/verification.log`, `smoke/reviewed-plan.json` and the adjacent
  inputs. This was a build-tree CLI check. Installed replay remains open.
- `2.1-budgets.json`, `2.2-final-budgets.json` and `group2-budgets.json`
  passed. The first 2.3 count included the Linux unit test as production
  because the checker recognizes literal `cfg(test)`. Separate test and
  platform attributes preserved the test and counted 2,372 production
  tokens in the final obligation module. No cap or checker changed.
  All 126 paths were accounted for, with seven prior dispositions.
- The nine touched source files grew from 8,567 to 12,715 production
  tokens, 1,192 to 1,678 production lines and 460 to 693 syntax units.
  The separate integration tests grew by 305 lines. Joint Rust scope
  receipts `group2-before-scope.json` and `group2-after-scope.json` cover
  21 and 22 files respectively. This is a feature cost, with no compression
  claim. No new dependency or change to the locked crates.
- Kiro measured all 14 changed Rust files against `3d835c4`. The gate
  passed with 29 warnings and one existing error in the step dispatcher
  (cyclomatic 11, unchanged). The specification check passed with the
  existing roadmap and vocabulary notices. Automated terms and
  contradiction checks were skipped because the spec declares no topics.
- The first Dagger run caught a language literal in shared planning.
  Stopped that failed run after the native suite. The Rust adapter now
  owns its identity and domain. The unchanged language boundary test passed.
- The full Linux Dagger rerun passed on staged 2.3 sources over `8820b9f`.
  See `final-check.log`. It passed 701 native tests with five skipped,
  the separate Python-free installation check, 124 model tests, the model
  control and both optimizer dry runs. Hosted platform checks remain unrun.

## Storage and next step

Removed the 207 MiB disposable `~/.cache/lesscode/sg56-group2` including
isolated copies, project targets, solver and test runner. Retained about
2.4 MiB of new receipts for audit. The Lesscode cache totals 433 MiB.
The shared `native/target` grew from 2.5 to 3.2 GiB and stays for reuse.
The shared Dagger engine volume measured 32 GiB including other projects.
Home and Docker had 245 and 214 GiB free. The original 42 unrelated paths
still match their checksums. Keep them unstaged.

Clear context, then resume at **3.1**. Derive arithmetic and control flow
independently from each Rust snapshot. Keep the fixture classifier separate
from live eligibility. Task 3.3 connects real coverage and `--solver-path`.
Attempt selection, integrated comparison and installed fault and repair
qualification remain open.
