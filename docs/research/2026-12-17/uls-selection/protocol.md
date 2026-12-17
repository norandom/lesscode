# Which check of the same revision stands?

**Group 234 · H-ULS-P · 2026-12-17.** Test C under the
[gate](../../../../.kiro/specs/unified-language-support/prototype-gate.md#current-disposition)
for [6.2–6.3, 8.2–8.3, 9.2 and 9.5](../../../../.kiro/specs/unified-language-support/requirements.md).
[R315](../07-observation-publication.md) tied an observation to its
verdict. Two successful checks of the same revision could still give
the same receipts. Does a selection held apart from those files
let record and committed guard distinguish them after a retry?

## Changed hypothesis

Reuse the existing attempt writer, fresh ID and check status in an
isolated namespace. Make the ordinary trial opt in explicitly.
Revoke a prior choice when starting a retry. Carry the run identity
in both files. Require the exact selected verdict at publication.
Leave the reviewed solver path and earlier declarations alone.
Distinguish command exit from an absent report. Do not change the
manual observer or claim that this identifies loaded modules.

## Frozen comparison

Export native and the vocabulary at 98d1402aa12ec03df181b49bf7b0e0b937ca1a5f.
Apply the [R315 patch](../uls-receipt/native.patch) only to the copy.
Use the [same scope, references and controls](../uls-receipt/protocol.md),
container, compiler, lock, workers, runner, criterion, test inputs and
selection of mutations. Compare with the preserved R315 runs. Freeze
the changes, tools, controller and candidate commits before live checks.

1. Repeat the six cases. Require the same decisions, observation bytes,
   mutation identities and protection failure. An exit-zero command with
   no report must leave the check open with no command failure claim.
   Keep the faults and incomplete check out of publication.
2. On the repair save the first good pair and record it twice with
   one ledger line. Require guard acceptance. Run a second check from
   a fresh work directory at the exact same candidate commit, without
   committing any outputs there. Require identical observations and
   different run IDs and digests. Both commands must reject the earlier
   intact pair, a mixed pair and a mixed pair with a recomputed digest
   under the second selection. The new pair must pass. Retain the R315
   stale reference, missing evidence and working versus committed controls.
3. Isolate publication commits on side branches in the same disposable
   repository. Guard must read those commits even when disk differs.
   In a fresh clone require refusal without selection, refusal on
   supplying the first selection for the second pair and acceptance on
   supplying the second. Count the manual transport. Recheck five legacy
   R314 bundles and at least the good and substituted R315 ones.
4. Last, begin a third repair check with a dirty judged input. Expect
   a setup error before execution. Restore that input and challenge
   the second intact pair. Both publication commands must refuse.
   Reconstruct two identical offline audits. Test altered copies of
   public output, run identity and the selected verdict digest.

## Limits

Allow 30 minutes from freeze, 2 GiB scratch, one offline build (420
seconds) plus one setup correction if necessary. Seven scheduled
complete checks, one setup refusal, at most fourteen generated faults,
90 seconds per check, 65 publication calls at 15 seconds each and
480 cumulative live seconds. No completed retries beyond the planned
pair. Stop live expansion on a wrong decision, missing mutation or
budget overrun. Preserve negative results and unexecuted controls.
Require the first five within 150 seconds against R315's 112.392,
each check within 60 seconds and each publication call under two.

Eliminate manual choice between local pairs with no second selection
writer, no manual verdict translation and no new dependency. Budget
160 additional native physical lines including callers, 440 added
support lines including replay and declarations, 1,350 total with
reused scripts and native prototype. Count manual clone transfer as
a remaining cost. One repository, one declaration, serial writers.
No concurrency, authenticity, remote transfer, automatic observation,
installed qualification or production claim. No automatic follow-on.
