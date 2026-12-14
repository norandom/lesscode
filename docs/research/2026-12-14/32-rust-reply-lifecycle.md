# R273 · Rust reproduced the selected reply ledger after a date correction

**Keep the product gate at revise.** A Linux Rust prototype reproduced
the released ledger and matched the research decisions for the archived
and fresh reply attempts. The first version rejected its own valid entry
on the following day. Using the stored day for existing entries corrected
both record and guard. The next question is whether a Rust invoker can
own selection and sealing on this same pair.

Written 2026-12-14 at 21:35 CET. The initial Rust build finished at
21:30:31 and the archived matrix at 21:31:01. The added live batch ran
21:31:32–21:33:18. The rollover probe failed at 21:32:10. Correction
checks finished at 21:33:38 and fresh verification at 21:34:26. This
completed exploratory [R272](31-declared-replay.md) follow-up tests
[§5.1](../../../.kiro/specs/solver-guided-reduction/requirements.md#5-enforce-and-ship)
and the [receipt contract](../../../.kiro/specs/solver-guided-reduction/design-proposal.md#what-travels-with-an-accepted-step).
See the [gate review](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#rust-lifecycle-result--2026-12-14).

## Hypothesis and falsification

Rust can verify the invoker's selection and derive the exact ledger line
from a single verdict snapshot. Require all expected decisions and reasons,
no write on refusal, one idempotent append and committed guard independence
from the working files. The [protocol](sg41/protocol.md) froze the archived
matrix first. Dated additions describe the live and calendar challenges
before those runs. All case definitions were known during development.

## Inputs and method

MIT lesscode 31902296e8c61ba30546dab1ecbef4c60cb343ad supplied SG40's
archive and pinned source, outside unrelated working edits. The same
SG20 Linux Rust 1.98.1 image and SG22 locked serde_json 1.0.154 build
supplied the executable. Rust uses Git and sha256sum subprocesses and
Unix mode checks. No new crates. Two hours and two harness repairs were
available, with 30 seconds per lifecycle call.

1. The [driver](sg41/matrix.py) restored each committed case and its
   predecessor. Only the selection, plan, UTC day, operation and guard
   revision crossed into Rust. The driver checked decisions, exit codes
   and ledger bytes externally. Guard read objects from Git.
2. The [bridge](sg41/bridge.py) then used the same executable during
   SG40's actual checks and challenges. The check still used Python for
   selection, validation, model lowering and sealing. The original CLI
   ran tests and fault checks. Rust replayed 399 histories on both rebuilt
   arms per success and returned bounded UNSAT via Z3. Withholding Z3
   on the third check left no eligible previous success.
3. [Calendar replay](sg41/calendar.sh) supplied December 15 for the
   December 14 entry. The first implementation regenerated the line with
   the current date on every read. Both boundaries returned a ledger
   content refusal. The [correction](sg41/calendar.patch) reserves the
   supplied date for creation, validates the stored Gregorian date on
   reads and still requires the exact canonical line. An impossible
   2026-02-29 failed without writing. Reverse the patch to inspect the
   initial implementation.

## Evidence and results

| Challenge | Observed |
| --- | --- |
| Clean repair | One append identical to released record, repeat unchanged, guard accepted |
| Fifteen invalid cases, including last success after failed retry | Both boundaries refused each case with unchanged ledger |
| Five extra commits | All refused by guard |
| Changed external plan | Record and guard refused |
| Symbolic link to correct solver bytes | Record refused, committed guard accepted |
| Valid entry on following day | Initially rejected twice, then unchanged at record and accepted at guard |
| Impossible day | Refused by record |

The corrected [Rust executable](sg41/lifecycle.rs) replayed both sets of
16 paired cases, one repeat, five extra trees and four additional
decisions per set. Fresh verification rebuilt it, verified both Git
bundles with strict fsck, checked hashes and ran the offline audit.
The two decision logs and the calendar log matched exactly. The live
check ran with the first build. The correction ran on both saved
sets, including the new live commits. These are repeated measurements
of one pair.

The [archive](sg41/receipts.tar.xz) retains both date outcomes, original
and revised build identities, raw decisions, graphs and the nested live
archive. SHA-256 is `9bc198436f6c4dccd0944ad3477d55d5de238cd9440c14634084c21dc0bd6d8f`.
From the repository root set TRIAL to a new absolute scratch directory
under `~/.cache/lesscode` and run `bash docs/research/2026-12-14/sg41/verify.sh`
for both matrices. [run.sh](sg41/run.sh) assembles the full experiment
for a fresh directory. Execution here used the individual stages and
reused SG40's Cargo target. The assembled full script was syntax checked.

## Cost, limits and decision

The original five Rust files still measured 2,001 to 1,995 tokens
(−6, 0.30%) and 1,591 to 1,588 nodes (−3, 0.19%). No additional production
reduction or edit. Added research support comprises 261 Rust lines,
23 Python bridge lines, 100 Python driver lines and 133 shell lines.
Kiro 1.1.0 measured the three new source files at +182 statements and
+291 lines, zero errors and four warnings on repeated or ambiguous
definitions. The initial full baseline had 631 errors and four parse
failures. Scope graphs cover the two Rust prototypes together and ten
Python modules together. The live archive retains both specimen graphs
and the CLI scope. The cross-process checks supply evidence that the
graphs cannot express. Shell has no adapter.

Review was inline. The trusted external selection, serial invoker, empty
ledger predecessor, path layout and fixed proof inventory limit the
claim. The calendar validates the stored day but cannot authenticate
when the operation happened. Concurrent writes, interrupted appends,
prior entries, overrides, Windows and macOS remain untested. The prototype
starts Git directly. Native integration must respect the existing
[revisions boundary](../../../native/tests/step_guard.rs). No installed
workflow, adapter expansion or production approval follows.
