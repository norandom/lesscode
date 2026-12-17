# I2 · Freeze the Python comparison · 2026-12-17 UTC

Use the [limits](limits.md), [R303](../../2026-12-16/14-ordinary-checked-steps.md),
[27 inputs](inputs.sha256), [runtime pins](tools.sha256) and
[installed Python source digest](python.sha256). No source or test
change inside the retained histories. The equivalent control commits
the frozen trailing newline on the original declaration. The two
R303 histories have distinct base IDs. Check their source contents
and the actual revision for each receipt. Use fresh work per check.

## Independent observations

The [controller](study.py) runs the unchanged test command with
pytest-xdist and the [R300 observer](../../2026-12-16/uls-b/sources.tar.xz)
with and without profiling. For each case compare both outputs.
Record start, size, result or exception and cursor in order. Verify
the profiling trace at entry to unsign. Demand the same BadSignature
message on bad bytes and return 7 on valid bytes. Challenge with
Other.unsign on the same bad bytes. Expect a return of 7 instead of
the exception. Keep dispatch open beyond the observed providers.

| Case | History | Passing tests and failure | End positions on valid, bad, alternate |
| --- | --- | --- | --- |
| Original | 600816e | 41 | 29, 3, 3 |
| Equivalent | newline on original | 41 | 29, 3, 3 |
| Fault | 79e1128 | 41 | 0, 0, 0 |
| Protected fault | b6246af | 41 and one failed cursor assertion | 0, 0, 0 |
| Repair | a5c836c | 42 | 29, 3, 3 |

Remove only the bad stream's terminal cursor line from a separate
copy of the original observation. The [external projection](project.py)
must leave its value absent. Compare this copy both with the original
and with the fault. Preserve other differences even with a missing
observation. Leave the prior verdict unchanged. This withdrawal is
external. It is not a new native attempt.

## Native paths

Probe discovery at load and loads. Compare structural facts before
and after the fault on the same ten files including the observer
with its unrelated want_bytes and alternate unsign. Inspect changes
in reported writes and candidate edges. Treat name matches as leads.
Compare the original and equivalent checks first. Run the unprotected
fault in isolation. If accepted diagnose before the independent
protected and repaired controls. Verify refusals, pass counts, source
hashes, faults run and reuse. No record or guard.

Finally commit a distinct observation request and observer sources
in a disposable base using the same product and upstream tests.
Declare load over all eight product files and explicitly request
the result, cursor and signer selection. Use the actual plan route
with the pinned solver to separate missing adapter coverage from
an absent executable. This local policy tests selection only and
carries no owner approval. Stop at incomplete planning. Inspect
the stored obligation, test and mutation receipts. A requested
observation name, a write site, or a retained test error does not
establish an ordered comparison. Never feed projected answers
into the native workflow. Check all records before interpretation.
