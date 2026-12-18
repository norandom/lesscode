# R341 · The native check replayed a parent without moving the checkout

**Revise.** One native check reproduced each protected fault.
Python, JavaScript, TypeScript and Rust accepted the alternate
repairs locally. Java retained both timeouts. All 21 check calls
left the measured checkout unchanged, including the interrupted retry.

H-ULS-259 · Preregistered successor to [R339](08-reviewed-revision.md)
and [R340](09-active-review.md). [Group 259](../../../.kiro/task_259_handover.md)
covers the [approved A–D scope](../../../.kiro/specs/unified-language-support/remaining-work.md#ordinary-replay).
See the [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#automatic-replay)
and [protocol](uls-automatic/protocol.md) frozen at 7ba44566.
Written and executed 2026-12-18 UTC. Report at 10:11.
Build and focused tests 10:00:22–10:01:50. Live checks 10:02:06–10:10:38.
Two audits 10:10:41–10:10:55.

## Hypothesis and falsification

One native check should identify a single protected predecessor,
reproduce the failure, then judge the proposed repair under the
same selection lock. No check may change the developer’s branch,
refs, index or files. Reject an acceptance after interrupted replay,
unavailable or ambiguous predecessor, missing counterexample,
changed crossing, altered policy or unresolved required mutation.
Keep independent controls running within their original limits.

## Frozen comparison

Use the [R339 input histories](uls-review/records.tar.xz), earlier
[root selection](uls-review/roots.json), reviewed policy, pinned
[real sources, licenses and adaptations](../2026-12-17/uls-unseen/inputs.md),
known faults and five different repairs. Each candidate clone
started without observation state. The [kit](uls-automatic/README.md)
pins the [build](uls-automatic/build.txt), [adapters](uls-automatic/live.sha256)
and [overlay](uls-automatic/wire.py) frozen at 6a91fdad. Use the
corrected Python observer only for Python. The active review came
from the R339 reconstruction. No new dependency.

The [native replay](uls-automatic/replay.rs) reads the candidate
commit object, requires a unique parent, checks the declaration,
root ancestry, operation and reviewed inputs and exports Git blobs
into external work. Both comparisons use the existing native worker.
The historical run has its own ID. Its local refusal is stored
under that ID without selecting it in place of the in-progress
candidate. The candidate binds the fresh counterexample directly.
A previous refusal is never an input to automatic selection.

The [controller](uls-automatic/live.py) constructs history controls
outside each measured command. Before and after each check compare
HEAD, symbolic branch, refs, index digest, working paths, modes
and file hashes. Include an untracked note and a staged JS file.
Git-private records and external copies are counted separately.
Only explicit record materializes the two successful results into
empty output paths, then applies the normal publication checks.
The fixture commits those outputs and the ledger to exercise guard.

## Adverse evidence and scope

The altered JS history changed both worker.json and index.js in
one commit. The existing mixed-change check refused it before the
anticipated historical input error. Preserve that narrower finding.
The [amendment](uls-automatic/protocol.md#historical-input-control-at-1002-utc)
and [resume procedure](uls-automatic/resume.py) checked the original
candidate and partial bundle before running only unstarted controls.

Both [audits](uls-automatic/audit.txt) matched across 50 workflow
commands and 56 tagged calls. The [archive](uls-automatic/records.tar.xz)
includes both sides of each measured checkout, private records and
Git histories. Every final repair reproduced the earlier mutation
operators, digests and classifications for both comparisons.

All targets refused a history missing the protected fault and a
two-parent merge. JS refused an inactive policy, a changed parent
that produced no fault and the compensated request change behind
the same reply. A deliberate kill after historical execution left
the selected attempt incomplete. Record and guard refused the
earlier success on the same commit. A fresh check recovered and
record rejected another run's evidence before writing anything.
Both commands withheld the open Java result. They also refused
fresh publication copies and stale successors on all four successes.

### Java timeout diagnosis

Both Java sides retained the two timeouts at lines 248–249 of
CircularFifoQueue.java. The comparison and reset mutations both
allow end to equal the capacity when the three initial entries
fill the queue. Adding D first removes A and then attempts an
out-of-range array write at end++. The generated check catches
the exception and proceeds to contains("A") on the damaged queue.

In the archived test at line 56 the missing value forces continued
iteration. The [pinned JDK disassembly](uls-automatic/java-iterator.txt)
shows contains calling hasNext until a match or exhaustion. In
the archived queue at lines 342–347 and 378–390, increment wraps
through 0, 1 and 2, while hasNext compares the index to the
out-of-range end. This explains a possible nonterminating read.
The receipt records a deadline without a stack trace. No mutant
was rerun or reclassified. A targeted follow-up could distinguish
the unexpected exception before attempting another state read,
while still requiring state after an expected exception.

## Cost and transfer limits

The first time column sums R339's separate fault and repair checks.
The second is the single final check. The last includes denials and
other controls. Single measurements under different scheduling on
two shared CPUs cannot establish a speedup. Operator counts below
apply to each side of the final repair.

| Target | Prior seconds | One check | All command seconds | Killed / survived / timeout |
| --- | --- | --- | --- | --- |
| Python | 111.100 | 108.904 | 113.053 | 4 / 1 / 0 |
| JS | 40.036 | 29.926 | 126.457 | 5 / 1 / 0 |
| TS | 56.428 | 55.516 | 56.969 | 3 / 0 / 0 |
| Java | 212.958 | 207.379 | 208.134 | 10 / 2 / 2 |
| Rust | 122.035 | 124.753 | 129.818 | 4 / 5 / 0 |

Candidate evidence and paired receipts totaled 263,498 bytes,
61 fewer than R339 and below the 300,000 byte target. Add 140,864
bytes for the historical receipt pairs. Private state after all
controls totaled 333,319 bytes including duplicate result content.
The compressed archive is 478,316 bytes. The overlay added 119 and
removed 40 native lines across five files. Python and shell support
totaled 435 lines including setup and audit on top of reused kits.
The dev tool grew 29,000 bytes to 39,063,248. [Focused nextest](uls-automatic/nextest.txt)
passed 17 tests with 232 skipped.

The measured checks preserved checkout contents between snapshots.
The trial uses a supplied review, immediate parent and fixed file
roles. It does not qualify arbitrary history, concurrent changes to
the checkout, partial publication recovery or output replacement.
The Java diagnosis remains open. Rust retained five survivors per
side. Keep earlier dispatch, per-mutant load and SG56 limits.
Compare both readers and the recovery messages before migration.
No production or installed qualification follows.
