# R339 · Fresh clones reproduced their own fault records

**Revise.** Each of the five histories reproduced its original
counterexample without a copied selection, supplied run ID or
submitted declaration as the review source. Pinned roots and
runner policy still came from the experiment. No production
or installed path changed.

H-ULS-257 · Preregistered successor to [R337](06-ordinary-invocations.md)
and [R338](07-invocation-compatibility.md). [Group 257](../../../.kiro/task_257_handover.md)
covers A–D under the [approved scope](../../../.kiro/specs/unified-language-support/remaining-work.md#review-authority).
See the [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#reviewed-revision)
and [protocol](uls-review/protocol.md) frozen at 7267d296.
Written and executed 2026-12-18 UTC. Build and tests 09:42:18–09:43:52.
Reference runs 09:43:58–09:44:09. Live sessions 09:45:10–09:52:44.
Two audits 09:52:48–09:53:01.

## Hypothesis and falsification

A separately selected revision and local policy should let the
workflow reconstruct the protected observation, replay a historical
fault and accept a different valid repair. Missing review context,
a lost or ambiguous counterexample, unresolved required evidence
or a changed request must prevent a positive decision. The controls
exercise a narrow linear history, with the fault immediately before
the repair.

## Frozen inputs and method

Reuse the [real projects, licenses and adaptations](../2026-12-17/uls-unseen/inputs.md),
R337 histories, pinned tools and [explicit Git roots](uls-review/roots.json).
The [kit](uls-review/README.md) records the [build](uls-review/build.txt),
[review inputs](uls-review/review.sha256), [session](uls-review/live.sha256)
and [adapter correction](uls-review/routed.sha256). The native
overlay and alternate edits were frozen at 6c1bca2b and session
controls at 7d82eb72. Earlier inputs and faults were known.

For each protected root the [reviewer](uls-review/review.py) read
blobs before judging a candidate, recovered the original test by
removing the verified generated suffix, reran discovery and plan
generation and executed the generated baseline without an assertion.
The result had to match the committed reference. Reconstruct the
declaration from the file inventory, project commands, policy and
roles. Hash the tree and declaration before adding the policy field.
The review file was read-only during checks. These roots already
contain role hints, generated test metadata and a saved reference.
This establishes reproducibility for those roots only.

Each new input history contains the protected root, declaration,
fault and [alternative repair](uls-review/variants.py). A new clone
must reject the repair before local replay. Check the fault locally
and advance to the proposed repair. The [native overlay](uls-review/wire.py)
selects exactly one local counterexample for the parent and compares
the observed operation digest to the corresponding Git blob on each
side. R337 expected the base digest on both sides, limiting repairs
to exact restoration. Ordinary test markers retain the R337 limits.
Mutation commands are still uninstrumented.

## Apparatus amendments

- Three initial opening controls stopped at a Python-only assertion
  I applied to every adapter. Both logs per target remain in the
  archive. Reserve the unused Rust seed before its pending launch.
  The missing directory in its log records this hold. Keep Python
  on its own route, restore the pinned JS, TS, Java and Rust adapter
  and regenerate their review digests. The original measurements,
  clocks and command counts carried forward. No earlier selection
  was transferred.
- The Python publication succeeded. The copy of the old reader lacked
  execute permission at launch. Its bytes matched the frozen tool.
  Preserve exit 126, restore its original mode and resume only the
  remaining controls on that publication.
- JS stopped before the crossing because the history retained a branch
  with the intended name. Verify identical tips, keep the partial
  bundle, rename the duplicate and continue without rerunning the
  original refusal.

## Evidence and cost

Both [audits](uls-review/audit.txt) matched across 110 logged
commands and 48 tagged calls. The [archive](uls-review/records.tar.xz)
retains failed attempts, both review sets, source histories, receipts
and command logs. The reconstructed declarations matched R337 after
removing the new policy digest. No previous baseline mutation lost
its operator, digest or classification.

All targets rejected unavailable revision input, a missing worker
input in the declaration, altered policy, extra file, relaxed size
limit and a repair attempted before local replay. Each replay
produced the same concrete difference as R337 under a new ID.
The JS duplicate refusal prevented selection. The changed request
still failed when its handler compensated and the reply matched.
The intended parent won over the subsequent unrelated refusal.
Both publication commands accepted four local repairs, refused their
fresh copies and stale successors and withheld the incomplete Java
result. The prior reader rejected the reviewed field on every target.

The mutation counts below apply to **each side**. Times are seconds.
The last column includes reference commands, diagnostics and controls
under the shared CPU limit. Fault and repair are separate commands.
Do not interpret the sums as elapsed wall time.

| Target and repair | Root files | Killed / survived / timeout | Replay | Repair | All commands |
| --- | --- | --- | --- | --- | --- |
| Python reversed the max operands | 13 | 4 / 1 / 0 | 51.591 | 59.509 | 116.246 |
| JS renamed the enqueued node | 55 | 5 / 1 / 0 | 24.267 | 15.769 | 84.676 |
| TS renamed the front element | 11 | 3 / 0 / 0 | 25.349 | 31.079 | 72.724 |
| Java reversed the null comparison | 9 | 10 / 2 / 2 | 86.512 | 126.445 | 229.475 |
| Rust reversed the capacity comparison | 16 | 4 / 5 / 0 | 58.095 | 63.940 | 123.934 |

Actual edits expanded the selected functions. Rust included five
callers of try_push_str and added five survivors on each side.
Java included offer. The two Java timeouts occurred at the same
sites on both sides, the wraparound condition and reset at lines
248–249 of CircularFifoQueue.java. Changed source produced different
mutant digests. Matching counts do not resolve those obligations.

Repair evidence grew from 104,324 to 104,767 bytes and the two
raw receipts per target from 143,146 to 158,792. Combined cost
rose 6.5% to 263,559 bytes, below the 300,000 byte target.
The 505,780 byte archive includes other histories and logs. The
overlay added 58 native lines and removed 13 across three files.
Support totaled 640 Python and shell lines including the edits,
controls and audit, in addition to earlier kits. The dev tool grew
34,416 bytes to 39,034,248. [Nextest](uls-review/nextest.txt)
passed 17 focused tests and skipped 232. No new dependency.

## Limits and next decision

The research controller still orchestrates history checkout,
reconstruction and replay. The controlled policy is separate from
the proposed edit. This does not establish automatic root selection,
general repair ancestry, signed provenance, complete dispatch or
equivalence outside the tested inputs. The earlier discovery gaps,
SG56 and per-mutant load limits remain. Compare earlier readers
and withdraw the active review while holding published files and
local evidence fixed. Keep installed delivery open.
