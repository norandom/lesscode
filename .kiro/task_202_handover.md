# Task 202 · SG56 group 4 · Attempt selection and concrete replay

2026-12-15 · Local main from `c4113cf`. The owner requested Kiro
agents. The lead retained sequencing, integration and commits. The
[approved task plan](specs/solver-guided-reduction/tasks.md) and
[routing policy](specs/solver-guided-reduction/agent-routing.md)
govern the scope. Each subtask used a fresh Astra high implementer
and a fresh Astra xhigh reviewer. See the routing log in the evidence
directory. No push or hosted platform verification.

## Changes

- `261e595` clarifies the project instructions after the lead initially
  opened a product skill for development. Follow the local Kiro spec
  and steering for implementation. Reserve the Lesscode analysis
  workflow for explicitly requested product use. `8623379` removes the
  stale Kiro skill path. This checkout supplies the spec and steering
  under `.kiro/`. No Kiro `SKILL.md` is present there. Use the local
  spec, CLI and review gates. Do not use another checkout.
- **4.1** · `a5ad7d4` persists the current attempt under Git's private
  directory. A writer lock covers each reviewed check. Starting over
  invalidates the previous selection before ordinary checks. Keep the
  planned work directory with its `obligation.json` for `step check`.
  Refusals keep their reasons and link to the preceding refusal.
  Production cannot issue proof of a validated manifest yet.
- **4.2** · `4174ddf` builds one committed observer per isolated arm.
  Bind the revision, eleven input hashes, eleven locked dependency
  archives, flags, compiler, Cargo, observer and executable digest.
  Capture each input in a new process. Verify the executable path and
  use a sealed copy for execution. Keep raw diagnostic bytes and
  distinguish absent tools from project compilation errors.
- **4.3** · `7ce0179` checks the arithmetic bounds and the digest of
  the reviewed order before allocating the corpus. Preserve the full
  input and the consumed prefix of each script. Rebuild the original
  independently and require stable outputs. This is enumeration with
  zero mutation or search credit.
- **4.4** · This commit compares full records independently of the
  coverage decision. Derive and check each model against its own arm.
  A changed snapshot invalidates model coverage without losing the
  observed differences. The timing field distinguishes positive and
  negative zero. A complete calibration means both predictions matched
  their own executions. Check differences separately.

## Verification

The local evidence directory is `~/.cache/lesscode/sg56-group4-evidence`.
Check its manifest there with `sha256sum -c SHA256SUMS`. Project input
lists use paths relative to the Lesscode checkout. Retain the R289
archive, including the original and faulty revisions, without edits.

- The 4.1 test failed on the old check because the expectation was
  missing. The first new test exceeded Kiro's statement limit.
  Extracting the dirty retry resolved it. The independent review reran
  16 tests. A real plan verified 21 function rows and preflight with
  local Z3. Four checks of that candidate were killed after
  one second, two from a linked worktree. Each left a different
  incomplete selection. The unit
  tests cover missing selection, stale proof, conflicting writer and
  failure to persist the next attempt. See `41b-*`, `41-review.log`,
  `interruption.log`, `linked-interruption.log` and the incomplete JSON files.
- The 4.2 trial initially rejected Cargo's successful artifact path
  containing `source/../target`. Canonicalization resolved the mismatch.
  Seven checks passed on independent review. The diagnostic-only edit
  remained observable on every case even when its working copy was
  restored to the original. See `42-path.log`, `42-review.log` and
  `42c-*`. Substituting executable bytes and changing a fixed input
  were refused. Linux x64 needs the default sparse crates.io cache,
  a trusted Rust 1.98.1 toolchain, procfs and executable sealed memfds.
  The caller stops waiting after ten minutes. A stalled Git helper
  can outlive that wait. Late results cannot qualify the arm.
- The 4.3 corpus has 3,962 count tuples, 20 high-product cases and
  127 histories. Verified all 12,327 records from the original, repeat
  and literal fault against the archive. Splitting settings from input
  compatibility resolved the Kiro cyclomatic finding. See
  `43-archive-domain.log`, `43-real-final.log`, `43-review.log` and
  `43c-*`. Test formatting during earlier 4.2 and 4.3 audits invalidated
  intermediate hash lists. The final receipts use fresh source hashes.
- With calibration disabled, three 4.4 tests failed, including the same wrong prediction
  on both sides. A closure lifetime in a scripted test was corrected.
  Separating the event and report comparisons resolved the complexity
  finding. The final implementation passed all 12 comparison unit tests.
  See `44-red.log`, `44-final3.log` and `44c-audit.log`.
- The changed Rust scope grew from seven to sixteen production files.
  The budget receipts show 9,637 to 21,214 production tokens, 1,322 to
  2,832 production lines and 524 to 1,173 logical units. Unit tests in
  those files added 357 lines. Integration tests added 452 lines.
  No dependency or lock changes. See `before-cost.json`, `44d-cost.json`
  and `group-cost.tsv`. These are implementation costs.
- The final 141 budget paths have seven earlier dispositions and no
  missing, unregistered or exceeded entries. All 22 changed Rust files
  were measured by Kiro. Eight warnings and one unchanged dispatcher
  finding remain, cyclomatic complexity 11 against 10. The spec checker
  passed 32 EARS criteria. It skipped terms and contradiction checks
  because the spec declares no topics.
- The first independent review of 4.4 passed 14 tests. The full Dagger
  run found two additional failures. The shared step engine imported
  a language adapter directly and attempt selection launched Git
  outside the revisions module. See `ci/test.log`. The compiler,
  capture and identity checks now live in the Rust adapter. The
  revisions module resolves the common directory through its existing
  read-only Git commands. The tests and ceilings are unchanged.
  A fresh reviewer approved the corrections after 15 focused tests,
  Clippy with warnings denied and formatting. See `44d-review.log`,
  `44d-audit.log` and `44d-scope.tsv` for all 29 registered SG56 files.

## Concrete outcomes

The seven compiled controls each cover 4,109 cases on the original, an
independent repeat and the candidate. The tests use the frozen archive
for the expected results. Each full pass compares 86,289 records.

| Candidate | Concrete result | Model coverage |
| --- | --- | --- |
| Repair and renamed helper | No differences | Complete for both |
| Literal fault | Ten differences, including exit 0 to 3 on `[1, 0, 0, 1, 1]` | Complete on each side |
| Diagnostic call | All 4,109 differ on stderr | Withheld for the candidate |
| Early return | 3,279 differences | Withheld for the candidate |
| Unreachable branch and unsupported write | No differences | Withheld for each candidate |

Changing the original after running the early return leaves both reasons
and all recorded differences intact. The literal fault shows why accurate
predictions on each side do not establish equivalence.

## Linux checks

- The final group replay passed 11 offline tests, including all seven
  controls above. Three more checks passed for the solver preflight,
  real solver responses and the standalone target. See `44d-archive.log`
  and `44d-compat.log`.
- Dagger's native lane passed 725 tests. It skips 17 by default. Fifteen
  of these ran separately, the 14 above and the clean installation
  check without Python. This group did not repeat the Group 1 full
  measurement snapshot or the unrelated run-page test requiring an
  external record.
- Local Linux x64 used the repository's Dagger pipeline in a disposable
  copy. To fit the storage cap, the copy disabled Cargo debug symbols
  for dev and test builds and disabled incremental compilation.
  See `ci-profile.diff`. The checked-in CI files are unchanged.
  The first export covered 420 inputs. After the architecture fixes
  the second run used 421, recorded in `44d-ci-sources.sha256`. Keep
  the two input lists separate. Use the corrected run for this commit.
- The first wrapper's last checksum step rejected the old input list
  after the files moved. A separate export and check verified the
  corrected inputs before and after the run. All 23 Dagger checks and
  the overall result are green, including 124 model tests and both
  optimizer dry runs. See `44d-check.log`, `44d-ci/` and `recheck`.

## Storage and next step

The initial targets occupied 39.97 GiB. Cargo cleaned only the idle
Lesscode core package in Dagger's native cache. No shared volume or
engine was pruned. See `start-storage.log` and `clean-package.log`.

Removed the 320 MiB disposable copy at `~/.cache/lesscode/sg56-group4`
after checking for active users. Retained the local `native/target`
(2.96 GiB) and Dagger native target (1.26 GiB) for compatible builds.
Dagger model snapshots occupy 32.38 GiB in the shared engine. Total
identified targets occupy 36.60 GiB. Free space is 244 GiB on home
and 208 GiB on root. See `final-storage.log`. The new evidence directory
adds about 3.6 MiB of logs, hashes and receipts for replay and review.
Recheck the 40 GiB cap before another build. Preserve the 42 unrelated
paths that still match `unrelated-before.sha256`.

After clearing context, start **5.1** on local main. Encode the validated
difference, save the exact query and response, and replay the solver's
witness on fresh copies. Group 4 supplies calibration and observations.
The ordinary verdict still withholds acceptance. Solver integration,
publication and installed workflow qualification remain in groups 5–7.
