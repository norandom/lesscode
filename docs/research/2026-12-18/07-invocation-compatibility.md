# R338 · Both local records mattered for the new repair

**Revise. Upgrade readers before writing invocation declarations.**
The new reader preserved all 144 earlier decisions and diagnostics.
For the four new publications it needed both the selected attempt
and its original refusal. A new clone needs a fresh check. Neither
published files nor a single local record sufficed.

H-ULS-256 · Preregistered successor to [R336](05-receipt-compatibility.md)
and [R337](06-ordinary-invocations.md). Written 2026-12-18 at 09:11 UTC.
Executed 09:09:33–09:09:54 and 09:09:54–09:10:14 UTC that day.
[Group 256](../../../.kiro/task_256_handover.md) covers C.3 and D.2
in the [assignment](../../../.kiro/specs/unified-language-support/remaining-work.md#follow-up-bundles).
See the [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#invocation-compatibility).

## Hypothesis and falsification

The [protocol](uls-upgrade/protocol.md) at 7e05129d predicts
identical outcomes on earlier histories, refusal of unsupported
declarations and no acceptance after removing or changing either
local record. Any false acceptance, changed ledger or earlier
decision would reject the corresponding claim.

## Frozen inputs and method

[Replay instructions](uls-upgrade/README.md) pin the archived
[R335](uls-collection/build.txt) and [R337](uls-invocation/build.txt)
Linux binaries, prior source histories and receipts. No recompilation
or project execution. The [controller](uls-upgrade/matrix.py) ran
guard and record in a fresh clone per reader and history. Only Git
was on the command path. Check the original ledger after each command.
Use the publication revision until the stale control advances it.

R331 supplied five publications, R332 four, R333 five and R335
and R337 four each. Java lacked a terminal read in R332 and had
unresolved mutations in R335 and R337. All three omissions remain.
The earlier histories cover fresh, different selection, exact
restoration and stale input. R337 adds refusal alone, selection
alone and an altered refusal with the correct selection. Restoring
local state is a controlled fixture, never a migration procedure.

## Evidence and cost

Both passes returned byte-identical [matrices](uls-upgrade/matrix.json)
and [summaries](uls-upgrade/results.txt). Each used 400 of 420
commands. The 80 successful commands accepted the original judgment
or confirmed it was already recorded. No ledger changed.

| Histories | Reader | Success | Refusal | Parse error |
| --- | --- | --- | --- | --- |
| 18 earlier | R335 | 36 | 108 | 0 |
| 18 earlier | R337 | 36 | 108 | 0 |
| 4 invocation | R335 | 0 | 0 | 56 |
| 4 invocation | R337 | 8 | 48 | 0 |

All 144 earlier results also matched the R335 rows retained by
R336. The old reader reported an unknown invocation field even
with the correct local records. The new reader distinguished a
missing counterexample from a missing selection and refused the
altered observation, different selection and stale source. No
controller fixes. Two passes used 222,444 KiB combined scratch,
two CPUs and 2 GiB in one offline container at a time. The kit
uses 91 Python and 14 shell lines adapted from R336. No new
production code, dependencies or binaries.

## Limits and next decision

The parse error prevents use but gives no upgrade instructions.
Keep older claims at their original strength. A new claim requires
new evidence. Neither reader establishes who may select the
reviewed reference or how to recover a protected repair from a
fresh checkout without supplied state. That choice affects the
[whole follow-up bundle](../../../.kiro/specs/unified-language-support/remaining-work.md#review-authority).
Installed migration and cross-platform delivery remain open.
