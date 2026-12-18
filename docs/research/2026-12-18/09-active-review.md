# R340 · Publication stopped when review changed or disappeared

**Revise.** Both commands refused the four new publications after
the review policy changed or disappeared. All 200 earlier comparisons
retained their outcomes and diagnostics. Missing review produced a
generic file error. The old reader reported an unknown field.

H-ULS-258 · Preregistered successor to [R338](07-invocation-compatibility.md)
and [R339](08-reviewed-revision.md). Written 2026-12-18 at 09:56 UTC.
Passes ran 09:54:33–09:55:07 and 09:55:07–09:55:39 UTC that day.
[Group 258](../../../.kiro/task_258_handover.md) covers C.3 and D.2
under the [approved scope](../../../.kiro/specs/unified-language-support/remaining-work.md#review-authority).
See the [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#active-review)
and [protocol](uls-recheck/protocol.md) frozen at e1be0d93.

## Hypothesis and falsification

A change of review policy should invalidate the new publication even
when the revision, local refusal and selected attempt still agree.
An acceptance without matching policy, changed ledger or altered
earlier outcome would defeat the corresponding claim.

## Frozen inputs and method

[Replay](uls-recheck/README.md) checks both frozen Linux tools,
the six historical archives and the prior matrix. Only Git was
on the reader command path. The earlier histories supplied five,
four, five, four and four publications from R331, R332, R333, R335
and R337. Four R339 publications brought the total to 26. The Java
gap in R332 and its incomplete results in R335, R337 and R339 remain.

The [controller](uls-recheck/matrix.py) ran record and guard on each
fresh clone, different selection, exact restoration and stale input.
Invocation receipts also required absent and modified counterexample
controls and a refusal without a selected attempt. These restorations
are fixtures only. A real fresh checkout needs a local recheck.

For the four R339 publications the [policy controls](uls-recheck/policy.py)
returned to the original publication with both local records intact.
Change the growth allowance from 40 to 39 and recompute the review
digest. Then remove the mounted review. Compare the ledger after
every command. These controls assume the separately generated policy
and its digest agree. They do not authenticate the policy provider.

## Evidence and cost

Two independently extracted passes gave byte-identical [matrices](uls-recheck/matrix.json),
[changed policy results](uls-recheck/changed.json), [missing policy results](uls-recheck/missing.json)
and [summaries](uls-recheck/results.txt). Each pass used 528 of 540
commands. No changed ledger and no apparatus correction.

| Population | Commands | Success | Refusal | Parse error |
| --- | --- | --- | --- | --- |
| 22 earlier histories, both readers | 400 | 88 | 312 | 0 |
| Four reviewed histories, R337 reader | 56 | 0 | 0 | 56 |
| Four reviewed histories, R339 reader | 56 | 8 | 48 | 0 |
| Changed review | 8 | 0 | 8 | 0 |
| Absent review | 8 | 0 | 8 | 0 |

R339 agreed with R337 on every earlier comparison, including the
R337 rows preserved in R338. Both commands required active review
for the new format. The experiment used 157 Python and shell lines
adapted from R338, 243,064 KiB total scratch and one offline container
at a time with two CPUs and 2 GiB. No build, new dependency or project
execution.

## Limits and next decision

Upgrade readers before changing declarations. Preserve earlier
claims at their original strength. Explain which review must be
restored and when a new check is necessary. A generic file error
cannot guide recovery. The [next scope](../../../.kiro/specs/unified-language-support/remaining-work.md#ordinary-replay)
concerns who orchestrates historical execution. Neither archived
reader exercises that workflow or establishes installed support.
