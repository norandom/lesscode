# R316 · A second check displaced the first on the same commit

- Report written 2026-12-17 at 15:56 UTC.
- Execution on 2026-12-17, UTC. Build 15:49:48–15:50:55,
  live commands 15:51:37–15:55:21 with two interruptions.
  Two offline audits completed by 15:55:31. Replay checked again
  by 15:56:00.
- Completed · **revise** · group 234, ordinary changes (C).
- [Requirements](../../../.kiro/specs/unified-language-support/requirements.md)
  6.2–6.3, 8.2–8.3, 9.2 and 9.5.
- H-ULS-P · preregistered [protocol](uls-selection/protocol.md).
  Follows [R315](07-observation-publication.md).

## Decision

Two successful checks of the same Python repair observed the same
public results. After the second check, both record and guard refused
the first intact verdict and evidence. Starting a third check revoked
the second result even though setup failed. **A fresh clone needed
the selection supplied separately.** Keep selection separate from
the submitted files. The trial identified the selected Lesscode check.
It did not establish which modules the observer actually executed.

## Hypothesis and falsification

R315 detected disagreements within a pair. It had no independent
answer to which pair to use. Reuse the native attempt writer to
choose one run per declaration, before validating a retry's inputs.
Reject that choice if either command accepts the prior pair, rejects
the current pair, accepts mixed observations, falls back to local
evidence for a missing committed file or retains a selection through
a failed retry. Preserve earlier decisions on legacy declarations.
Keep the public oracle, regression and mutation checks fixed.

## Frozen inputs and method

dad3521 fixed the [inputs](uls-selection/inputs.sha256) and protocol
at 15:49:06 UTC. The export used native and .kiro/vocabulary.toml
from 98d1402aa12ec03df181b49bf7b0e0b937ca1a5f. The 42 unrelated
working paths were excluded. Their porcelain listing hashed to
`8df2521e8f13e4bdc1f3121c6be24d7f63f3826fd5e0ae065713c71c43b17895`.
Applied the [R315 patch](uls-receipt/native.patch) and the
[selection changes](uls-selection/selection.patch) to the export.
b9ca4c1 froze the [programs](uls-selection/freeze.hash),
[tools and source hashes](uls-selection/frozen.sha256) and
[candidate revisions](uls-selection/heads.txt) at 15:51:36 UTC.

- Use the [R315 population](uls-receipt/protocol.md) of itsdangerous
  2.2.0 at 096c8d42545d3b68ea21a4f890fb2b2d8979c0bd
  ([BSD-3-Clause](uls-planning/itsdangerous-LICENSE.txt)).
  Eight Python sources, pyproject.toml and test_serializer.py,
  with test_cursor.py for the protected fault and repair. Keep
  Serializer.load as the only mutation focus. Other suites,
  documentation and packaging excluded.
- [Preparation](uls-selection/prepare.py) reconstructs the original
  six commits and opts each into selection in a declaration-only
  commit. Use R314's [criterion](uls-criterion/cursor.py), reference,
  [observer](../2026-12-16/uls-b/observe.py) and runner throughout.
  Use the same candidate and a fresh work directory on the second
  repair. Keep output commits on local branches in the fixture.
- [Locked offline build](uls-selection/build.txt) with Rust 1.98.1,
  no new dependency, [Linux Docker](uls-receivers/run.sh), two CPUs,
  2 GiB and no network. Git 2.39.5, Python 3.11.2, [pytest 9.1.1
  and xdist 3.8.0](uls-receivers/packages.sh), two step workers,
  driver 2.5.1 and the same Python pack. No grammar change, solver
  or random case sampling.
- The [existing writer](../../../native/src/step/attempt.rs) issues
  a run identity and invalidates the last selection on retry.
  The prototype uses a separate directory under Git's common
  directory for ordinary observations. It records the candidate,
  run and accepted verdict digest there. Both files carry the run.
  Record checks the working pair. Guard reads the committed pair.
  Both compare the pair with the separate selection.

## Evidence and results

See the [raw commands and Git bundles](uls-selection/records.tar.xz),
[controller](uls-selection/live.py), [replay guide](uls-selection/README.md)
and [audit output](uls-selection/audit.txt).

| Candidate | Seconds | Decision |
| --- | ---: | --- |
| Original | 24.081 | Accepted |
| Equivalent newline | 21.986 | Accepted |
| Unread stream | 22.199 | Refused by the criterion |
| Same fault with regression | 18.931 | Refused by project tests |
| Repair, first check | 22.291 | Accepted |
| Exit zero without a report | 21.949 | Not judged |
| Repair, second check | 22.888 | Accepted |

Both returns of 7 and the BadSignature stayed the same. The fault
left cursor positions 0, 0, 0 against 29, 3, 3. The protected fault
stopped before candidate mutation. Thirteen completed sides each
killed the same argument swap at 349:26. The missing report kept
exit zero and only the missing observation reason. Both commands
refused the faults and incomplete check.

Repair f7001a9 yielded run 75e1d2d9 and then 02765b6b. Apart from
the run and resulting evidence digest, the two decoded pairs matched.
Each selected repair recorded twice with a single ledger entry and
passed guard. Guard later refused the original publication d800f2b.
It accepted 49e86a4 under the second selection.

| Control | Record | Guard |
| --- | --- | --- |
| First intact pair after second check | Refuse | Refuse |
| Mixed pair, with or without recomputing the evidence digest | Refuse | Refuse |
| Changed reference or missing evidence | Refuse | Refuse |
| Old evidence on disk only | Refuse | Accept |
| Committed evidence missing, good working copy | Accept | Refuse |
| New clone with no selection or first selection | Refuse | Refuse |
| New clone with second selection supplied | Already recorded | Accept |
| Second pair after dirty input stopped the next check | Refuse | Refuse |

The clone already had a committed ledger. The controller copied the
first and second selections explicitly in turn. The local third check
found an uncommitted newline in tests/reference.txt and exited 3
before execution. Restoring that file left the new selection incomplete.
Five R314 pairs and two R315 pairs kept their historical answers.
R314's accepted substitution remains visible under its own format.

**Interventions.** [The inherited comparison stopped](uls-selection/interrupted.tar.xz)
because the second worker did not retry after another worker's
retry failed. Three logs each showed the same regression and 41
passes. 377d28f verified the exact logged attempts against the
[driver's retry rule](../../../native/src/adapters/driver/first_run.rs).
Later, Git declined a redundant commit of the unchanged stale fixture.
70c0a4d resumed at guard on the already committed ae3cdd0. The
[amendment](uls-selection/continuation.md) preserves both events.
No live command was repeated outside the planned controls. Unattended
execution failed. The revised uninterrupted sequence has not run.

Two [offline audits](uls-selection/audit.py) matched. Separate
changes to public output, run and selected verdict digest failed
the audit. A third audit of those records matched after the replay
edit for the duplicate commit.

## Limits and interpretation

The first five checks used 109.488 seconds against 112.392 in R315
and a ceiling of 150. Every complete check took under 25 seconds.
The slowest of 50 publication calls took 0.112 seconds. All 58 calls
took 156.556 seconds cumulatively within 480. The build took 66
seconds by Cargo. Scratch measured 493,096 KiB after replay within
2 GiB. One comparison with different worker retries cannot establish
a speedup.

The selection patch added 97 physical lines against 160 and deleted
eight. The six affected modules plus the new module grew from 1,445
to 1,534 lines, up 89 or 6.2%. Research support added 381 script
lines, 31 replay lines, 12 declaration lines and six edits inside
the reused controller. Including the fresh replay edit gives 431
of 440. The assembled continuation also copies 16 existing lines.
Charging those again to added support gives 447, seven above the
limit. Counting them once as reuse, plus 534 earlier script lines,
54 declaration and reference lines and 215 native additions across
both studies gives 1,250 of 1,350. No compression or adoption claim.

## Tool/spec consequence and next gate

The [design](../../../.kiro/specs/unified-language-support/design.md#selecting-a-repeated-check)
must distinguish local selection, delivery of that selection and
the actual execution behind a report. A copied file can reproduce
the decision. Its authority and freshness in a separate checkout
remain unproven. Serial trials cannot settle concurrent changes.
The observer, reference and dispatch coverage limits still apply.
The [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#repeated-checks)
remains at revise. No production change, installed qualification,
crossing, full migration or automatic follow-on.

## COBESY check

Compare both repair commits under the same selection and inspect
the archived selection files separately. The interruptions, manual
transfer and cost sensitivity remain visible alongside the decisions.
