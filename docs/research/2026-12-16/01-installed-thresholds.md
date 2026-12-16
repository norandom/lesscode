# R290 · Installed Rust trial thresholds on Linux x64

The installed CLI caught a wrong exit after all seven ordinary checks
passed. Two fresh checks accepted the same protected repair within the
reviewed domain.
The **22-token saving is marginal** under the existing density policy.
Leave the model source as it is. This result qualifies a bounded check
and gives no reason to adopt this particular edit.

Written 2026-12-16 at 08:53 CET. Runs took place on 2026-12-15 from 21:25 to 22:19
and on 2026-12-16 from 08:22 to 08:52 CET. This retrospective
records a repeat of [R289](../2026-12-15/14-threshold-transfer.md) against the
[approved group 7 plan](../../../.kiro/specs/solver-guided-reduction/tasks.md).
The [implementation boundary](../../../.kiro/specs/solver-guided-reduction/design.md#qualification)
excludes release. Review was inline.

## Hypothesis and falsification

An installed native CLI can make the reviewed decision without the
prototype scripts. Reject the claim on a missed literal fault, incorrect
replay, unexplained result, smaller domain, incomplete control, reused
selection, damaged ledger, accepted publication challenge, missing receipt
or Python invocation. The frozen original and faulty programs stay intact.
No mutation search, language transfer or platform comparison was attempted.

## Inputs and method

Group 7 started on local main at `b255545`. The final Dagger inputs
were the working tree after `a6bc454` with the 7.4 changes. The
[receipt](../../evidence/sg56-linux-x64.json) identifies the source list,
installed binary, two selections and evidence files by digest. The
42 unrelated paths retained their original hashes. The MIT-licensed
Lesscode project snapshot, archive checksum, tool pins, replay commands
and evidence layout are in [CI validation](../../ci-validation.md#installed-trial-thresholds-on-linux-x64)
and [R289](../2026-12-15/14-threshold-transfer.md#replay-review-and-limits).

To verify the source digest in the receipt, check out the qualification
commit and run this from its root in Bash. It covers the 443 tracked
files selected for the lane and its Dagger configuration.

```bash
git ls-files -c -- .dagger dagger.json native model tools/guide-optimizer \
  .kiro/{complexity-budgets.json,vocabulary.toml} \
  tools/{check_native.sh,install_nextest.sh,check_sg56.sh} \
  docs/research/2026-12-15/sg56/{receipts.tar.xz,domain.rs} \
  docs/experiments/annotation-driver/pack-guide-v3.md docs/examples/report-set |
  xargs -d '\n' sha256sum | sha256sum
```

Rust checked the full 331-file snapshot and all 926 archive checksums.
The original, first fault, literal fault, tests-only pin and repair came
from `965b155`, `24da6aa`, `1975c0c`, `70873e5` and `09c1960` in the
reviewed bundle. The harness applied each measurement edit to the full
project and the isolated fixture. The full crate uses one new regression. The
fixture adds the observer check too. Only the fixture supplies the
reviewed eight-source comparison. Both use locked offline builds.

The harness used cargo-nextest 0.9.143 with Rust 1.98.1. It installed
the CLI outside the source tree, verified its bytes, exercised help in
a minimal root and ran the project with the same executable. It used
the reviewed local Z3 4.8.12 with a ten-second limit per query and a
ten-minute limit per observer arm. The enumeration
has no random seed. It covers 3,962 count tuples, 20 high-product cases
and 127 call histories. It excludes invalid counts, arbitrary transport
errors and in-call repairs. Zero trials is library-only.

## Outcomes

The local Linux Dagger run passed all 26 exit-code checks. The ordinary
native suite passed 740 tests with 31 skipped. The installed lane ran
ten tests separately. All ten passed, as did 124 model tests and the
GEPA and MIPRO dry runs. No hosted job ran.

An independent check of the export verified all 39 file hashes and
the 18 artifacts in each repair manifest. Each manifest included
24 receipts covering three partitions for each of eight sources.
Both solver queries were byte-identical. The checks compared all
4,109 predictions to the observed records on each side.

| Program | Original full tests | Protected full tests | Protected fixture tests |
| --- | ---: | ---: | ---: |
| Original | 18/18 | 19/19 | 11/11 |
| First fault | 18/18 | 18/19 | 9/11 |
| Literal fault | 18/18 | 18/19 | 9/11 |
| Repair | Unrun in this repeat | 19/19 | 11/11 |

- The first fault left a `<=` to `<` mutation unnoticed. Replay
  distinguished seven inputs. The ordinary refusal kept the query pending.
- The literal edit survived the original tests and ordinary fault checks.
  The calibrated comparison found ten differences. Z3 selected
  `[1,0,0,1,1]`. Fresh processes confirmed the exit change from 0 to 3.
  The protected tests caught both faults without requiring a query.
- With protection on the original source, the shared helper passed the
  full domain twice on one candidate. Each attempt had zero differences
  and bounded UNSAT. The equivalent control had zero differences and the
  planted control had 126. Each clean record appended once, remained
  identical on retry and passed committed guard before the next check.
- Each saved checkout was replayed with its own selection before the first append.
  Four probes left the ledger absent. The other sixteen preserved the
  ledger bytes. Record and guard rejected missing or changed output, the
  wrong query, stale metadata, a fault result, a substituted capture,
  the previous complete run and an interrupted retry. A second clone
  with no working files and only Git on PATH required the separate selection.
- The installed compatibility checks preserved the historical ledger,
  ordinary step and override, supplied target and unrelated branch.
  Missing Cargo stopped the project run. Missing Z3 retained the same
  required obligation and the ordinary plan. The trace covered setup,
  replay, record and guard. No Python execution or model key was required.

## Corrections during qualification

The first harness expected only one failed fixture test. Both the new
regression and observer check failed as designed, so it now requires
both by name. Re-extracting Git timestamps once reused a protected binary
for the original suite. The 19-test count caught that stale build. The
harness now rewrites both inputs before the first run. An early tool
probe unpacked a Debian package at the root of a disposable image and
the next curl invocation failed. The harness now uses a private prefix for all three
packages. The compatibility preview named a branch that did not exist
and gave two fixtures ownership of one cleanup path. Creating an actual
unrelated branch and a separately owned checkout fixed those controls.

The initial traced Dagger run hit the two-check test timeout at 720
seconds after the literal refusal and the first repair guard. Its
incomplete evidence failed the lane. The installed test adds a fresh
third check and two publication cycles. A separate nextest profile
leaked into the nested frozen build, which rejected the unknown name.
The installed test now has a distinct name and an 18-minute limit in
the default profile. That preserves six minutes per check in aggregate.
The two-check test retains 12 minutes. Observer, solver and hosted job
deadlines are unchanged. Both failed exports and enforcement logs
remain in `initial-ci/` and `profile-ci/` under the local evidence directory
listed in [the handover](../../../.kiro/task_205_handover.md).
The final traced three-check test passed in 664.646 seconds.

## Whole replacement cost

| Population | Before | After |
| --- | ---: | ---: |
| Arithmetic helpers, tokens | 108 | 66 |
| Rest of measure.rs including five callers, tokens | 1,428 | 1,448 |
| Model production tokens, 20 files | 28,701 | 28,679 |
| Model syntax nodes | 22,417 | 22,400 |
| Model physical lines | 4,252 | 4,247 |
| Joint model call edges | 354 | 352 |
| Shared native production files affected since bd97e91 | 15 | 39 |
| Native production tokens in that scope | 19,583 | 64,788 |
| Native production lines | 2,533 | 7,944 |
| Native logical units | 1,014 | 3,321 |
| Embedded test lines | 124 | 724 |

The three strict and two inclusive calls added 20 tokens. Consolidating
the helpers removed 42. The net change is −0.077% of model
tokens and −0.076% of nodes. Density exited 1 under its independent
400-token, 20% token and 10% node thresholds. The whole native change
added 45,205 production tokens. Integration-test Rust added 3,263 lines
and removed four. The legacy fixture has four entries. The frozen archive
adds 717,924 bytes. The two shell checks and Dagger wiring added 103
lines and removed two. The nextest configuration added twelve lines.
No dependency lock or live model file changed.

## Limits and next decision

The [breadth map](../../../.kiro/breadth.toml) records only the installed
Linux x64 workflow. The demonstration uses a supplied observer, reviewed
source shape, fixed projection and a trusted serial publication writer.
Neither the finite result nor the small fixture saving establishes a
net product reduction, mutation benefit, LibAFL adoption, mixed-language
transfer, cross-platform installation or release readiness.
