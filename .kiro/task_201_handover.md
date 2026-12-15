# Task 201 · SG56 group 3 · Validate the finite Rust threshold model

2026-12-15 · Local main starting at `6a67573`. The owner requested
subagent execution. Each task had a fresh GPT-6.3 Astra implementer at
high effort and an independent Astra reviewer at xhigh. The lead owned
the independent tests, integration, audit and commits. No push or hosted
checks. See the [approved plan](specs/solver-guided-reduction/tasks.md).

## Changes

- **3.1** · `70e8610` derives a separate model from each Rust snapshot.
  The adapter parses typed arguments, ratios, immutable bindings,
  widened products, comparisons, helper calls, verdict returns and
  short-circuit conditions including the loop stop. It retains source
  spans and refuses unsupported syntax and unproved arithmetic. Forward
  references, nested helper calls and verdict-valued locals are excluded.
- **3.2** · `3a23df6` checks the v1 observer, independent projection,
  manifests and fixed caller context against the reviewed hashes.
  Two modeled regions and 13 invariant regions cover the decision file
  and surrounding inputs. The typed record preserves event order, stop,
  debug output, text, JSON, explanation, exit and stderr bytes.
  Fixed-region mismatches identify a range. Unsupported expressions
  report a line and column. The decision tests moved to their own file
  after the shared fixture crossed Kiro’s length warning.
- **3.3** · This commit connects the real adapter to reviewed planning.
  The planner persists the obligation before checking local Z3. Its
  preflight status is separate from coverage and ordinary fault results.
  A completed plan authorizes no edit verdict. The existing `step check`
  refusal to accept ordinary success alone stays in place. Discovery
  and legacy configuration plans keep their previous behavior.

## Reviewed planning

The qualified case is the [R289](../docs/research/2026-12-15/14-threshold-transfer.md)
Rust trial on Linux x64. Keep the eight source paths, ten observations,
observer `trial-counts-v1`, reviewed build inputs and exact ordinary
configuration. This includes the four functions in `src/measure.rs`,
one effective worker, Rust 1.98.1 and cargo-nextest 0.9.143. Reuse
the [integration fixture](../native/tests/step_support/threshold_preflight.rs)
or the captured `observers.json` and `step.json` with the correct Git base.
The work directory must be fresh and outside the project.

```sh
lesscode-core step plan --repo /trial/smoke \
  --declaration .kiro/specs/share/step.json \
  --work /trial/reviewed --out /trial/reviewed.json \
  --solver-path /trial/usr/bin/z3
```

All three CLI runs matched 21 archived function rows, including 18 killed
mutants and one invalid mutant. Each recorded eight covered pairs and the
same SHA-256 for `obligation.json` starting with `9afb86bff94d`. The
reviewed solver passed with exit 0. Omission and substitution each gave
exit 2, kept ordinary evidence and printed a fresh retry command. The
retry test also executes the command in a path containing a space and an
apostrophe. See `three-plan-audit.log` and the `valid`, `absent` and
`mismatch` receipts.

## Evidence and limits

The 159 files in `~/.cache/lesscode/sg56-group3-evidence` add 3.4 MiB
of audit evidence. Run `sha256sum -c SHA256SUMS` there. Source lists
are relative to the project.

- Verified the archive digest and 926 checksums before restoring the
  trial. Across 4,109 cases per source, the original, renamed helper,
  consolidated repair and two faults agreed with their respective
  independent calculations. All 20,545 archived output records decoded.
  Added write, diagnostic, branch and early return were refused at line
  103. The tests also exercise altered context, linked directories,
  unreviewed inputs, missing fields, ordering and non-UTF-8 diagnostics.
- The initial 3.1 derivation exceeded the function token limit.
  Splitting the work and separating type checks passed without any cap
  change. The 3.2 input inventory was separated to meet Kiro’s length
  check. For 3.3 the temporary feature flag put `plan` one token over
  its limit. The final function has 553 tokens. The first failing
  archive test exposed two owners cleaning the same directory. Separate
  checkout ownership removed the secondary failure. The first 3.3 review
  caught the Linux ARM diagnostic expectation. The corrected test checks
  both exact platform outcomes and preserves all retry assertions.
  A fresh independent reviewer approved the correction after 37 passes
  and five skips. Linux ARM was reviewed statically.
- `3.1d`, `3.2c` and `3.3d` receipts cover 17, 20 and 22 passing focused
  tests respectively, all-target Clippy and the per-task budgets.
  `group3-integration.log` records three additional passes for the real
  solver, standalone command and three-plan replay. The real solver
  configuration is independent of the product’s model endpoint.
- Linux x64 Dagger passed on the corrected sources in `final-tree`
  before the checkboxes and handover. See `final-check.log` for 709
  native passes with six skipped, the separate Python-free installation,
  124 model passes, the control case and both GEPA and MIPRO dry runs.
  Kiro reports 13 of 31 items complete including group headings,
  or 10 of 24 executable tasks. All 32 criteria passed the EARS check.
- The final audit covers 132 paths with seven prior dispositions, no
  missing entries or breaches. The changed production scope grew from
  four to ten files, 5,648 to 15,527 tokens, 732 to 2,024 production lines
  and 314 to 767 syntax units. Integration tests grew by 467 lines.
  Joint Rust scope receipts cover 22 and 28 files. This is feature cost.
  Dependencies and locks are unchanged.
- The changed-code gate measured 17 Rust files. It passed with 14 warnings
  and one unchanged dispatcher error, cyclomatic complexity 11. The
  specification check skipped terms and contradictions because the spec
  declares no topics. Hosted Linux ARM, macOS and Windows remain unverified.

## Storage and next step

The disposable 463 MiB copy at `~/.cache/lesscode/sg56-group3` is gone.
The Lesscode cache totals 437 MiB including earlier evidence and copies.
The shared Dagger engine grew from 32 to 44 GiB. Its Lesscode model
snapshots and native target account for 39.88 GiB. After the builds
crossed the limit, package-specific Cargo cleanup on the idle local
`native/target` reduced it from 4.3 GiB to 96 MiB of reusable dependencies.
No shared engine data was pruned. See `local-target-clean.log` and
`final-storage.log`. Home and Docker have 248 and 202 GiB free.

**Recheck storage before starting group 4.** Identified build targets
total 39.97 GiB, leaving only 29 MiB under the 40 GiB cap. Dagger's
engine-wide pruning cannot select only this project's snapshots.
If automatic collection has not freed space, arrange project-specific
reclamation or obtain an owner decision before a build that would exceed
the cap. Preserve the 42 unrelated paths, which still match their hashes.

After clearing context, start **4.1**. Persist the expected run separately
from submitted results. Invalidate the previous attempt at the start of
every check, even on identical retries. Interrupted attempts must stay
incomplete across restarts. Executable calibration, solver comparison,
acceptance, publication and installed qualification remain for groups 4–7.
