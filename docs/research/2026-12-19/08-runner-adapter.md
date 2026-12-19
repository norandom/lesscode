# R423 · The isolated runner preserves reader decisions but receipt digests drift

Written 2026-12-19 CET. Executed 11:57:41–12:13:36 CET. Preregistered
[H-ULS-354](uls-runner-adapter/protocol.md) at 61c83e33 after
[R422](07-installed-routing.md). [C entry](../../../.kiro/specs/unified-language-support/prototype-gate.md#production-group-gates)
for 6.1–6.5, 8.1–8.4 and 9.4.

## Decision and falsification

Revise. Retire the regenerated mutation digest. A typed observation
outside the driver can carry the decision across two projects. This
trial fails the combined gate on cost, independent identity and
installed evidence. No production or platform credit.

The hypothesis was that using the existing isolated runner in process
and returning worker observations separately would preserve the
decisions without changes to the common driver, process rules or caps.
Any changed legacy decision, lost effect, incorrect publication, missed
control or incomplete installed verification prevents entry.

## Method and evidence

Use the [kit hashes](uls-runner-adapter/SHA256SUMS),
[cycle three delta](uls-runner-adapter/trial-delta.tar.xz) over 88d7c099
and [results](uls-runner-adapter/results.tar.xz). The original MIT
distributions, lock, workers, edits and independent projections are
from [R416](01-native-producer.md). The [recipe](uls-runner-adapter/replay.sh)
uses the two [R421](06-review-version.md) histories. The first
successful equivalent ledger supplies the submitted row for the
partial guard. It grants no private selection. Original tests run
before the added regression. Inputs, image identities, code and
binary hashes, project logs, negative controls and all attempts are
in the archive. Extract results in an empty directory and invoke
[the audit](uls-runner-adapter/audit.py) with python3 -B there.
Expect a nonzero exit after the independent checks.

One setup correction located useradd under /usr/sbin. Cycle one placed
the witness in the reader, cycle two had two Clippy borrows and three
overages. Cycle three passed formatting and all-target Clippy but
check in step/publication.rs used 572 syntax leaves against 560.
Of 174 maintained files 166 passed, seven carried existing dispositions
and one exceeded. Cycle four put the upstream helper inside the reader.
Compilation stopped with E0425. The four-cycle budget is spent.

All independent controls used the retained cycle three binary. Its
driver tree matched main. The reconstructed source manifest matched
the package before and after the export attempt. Of 316 focused nextest
cases 312 passed and four failed, with 30 skipped. Both R422 architecture
checks and the override control passed. The CLI budget test, both hook
budget cases and SG56 source registration failed on the same limit.
The single Linux Dagger attempt stopped at the Docker Hub TLS handshake
for Rust before any installed check. R422's installed results do not
carry over.

## Behavior and limits

Per project, 47 step calls, 13 mutations, 37 workers, 62 independently
verified load and effect references and 27 reader decisions. Both
original suites missed the fault. The protected tests exposed it and
the second fault, retained the first witness, rejected the wrong
predecessor and allowed equivalent and exact repairs. Both readers
rejected all nine challenges per target, including the actual open
obligation despite passing tests. The final complete run could be
recorded twice without another append. A fresh copy without selection
refused. All 312 paired archived reader outcomes agreed with Group B,
including refusal of the earlier experimental declaration.

An extra cross-check compared Rust's serialized ordinary mutation receipt
with compact sorted JSON independently encoded by Python. Three of the
26 digests disagreed, all on JavaScript. Changing a baseline duration,
a mutant duration or both by one adjacent floating-point step reproduced
each discrepancy. This diagnoses the disagreement. The audit still fails
on any drift. Bind an opaque artifact to its exact bytes and keep typed
load and state references on their own canonical encoding.

The [cost comparison](uls-runner-adapter/cost.py) counts 1,093 added
and one removed line across all native source, tests and registration,
plus 406 lines of trial code. Gross 1,499, net 1,498. The three
fixture files add 295,554 bytes. Reused harnesses remain prerequisites.
This is an additive prototype. It assumes two pinned test commands,
known inputs, externally supplied observation tools and trusted isolated
copies. It demonstrates neither arbitrary project discovery nor a solver
model. A replacement needs exact artifact identity, a separately tested
decision under the existing limits and a verified installed package on
the same sources.
