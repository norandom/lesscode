# Group C · Observed checks and publication

## 3.1 · Isolated comparisons

The [independent review](../production-review-authority.md) binds the
original source and tests, project observer, expected states, commands,
tool identities and assumptions. The operator must trust the reviewed
observer and toolchain. The check runs local code in disposable copies.
These copies provide isolation from stale build products, not a sandbox
against hostile project commands.

The schema 2 path checks one ordered projection and one mutation as
an execution control alongside ordinary fault comparison. Each arm
gets a fresh source copy, reviewed inventory and scope digest, one
worker and a separate event stream. No reused worker result counts.
The mutation receipt is hashed and saved byte for byte before reading
the events. Both baseline observations must agree. Worker entry, test,
provider, loaded bytes including the planted change, initial state,
recorded input, exit and event count must match the contract. The
first differing state is zero based. Missing events, a void run or a
timeout leave obligations open. No model or general equivalence claim
follows from matching this input.

[Command tests](../../../../native/tests/step_observed.rs) cover
the exact receipt including an otherwise insignificant trailing byte,
a timeout classification, unexecuted mutation, missing test, stale
snapshot, equivalent edit, changed tool, missing events and a missed
fault. The existing private writer revokes selection before a retry
can fail. Publication is withheld in this child.

Inline review found that the ordinary JavaScript arm also needs a
reviewed snapshot. Both ordinary and observed runs now derive that
snapshot and the selected files from their own isolated copies. A
reused plan directory correctly failed. Two overlong functions were
split before rerunning the [whole inventory](3.1-budgets.json.xz).
No limits or dispositions changed.

The five [fixture histories](observed/five.py) run actual Python
pytest-xdist, JavaScript, compiled TypeScript, Java and Rust nextest
with a [reviewed launcher](observed/worker.py). An initial JavaScript
project lacked module context and was refused. Returning zero added
a literal mutation and ordinary comparison already refused the change.
With explicit CommonJS and a return of seven, ordinary checks passed
and all five [runs](observed/faults.json) refused at state zero.
The recorded pairs identify the run and compact sorted evidence digest.
These are controls for the interface, separate from real target and
release evidence. Formatting, strict Clippy and the doctest command
passed. Nextest passed 369 selected tests with 30 opt-in cases skipped.
