# R237 · Native step commands enforced the solver result on one Rust edit

Written 2026-12-13 UTC. Completed Linux x86-64 trial. Setup from
17:21 UTC, planning from 17:24:44, checks 17:31:04–17:42:58, controls
through 17:43:13. [SG12](../../../.kiro/specs/solver-guided-reduction/sg12.md)
frozen at d8af2e7 after [R236](14-step-smt.md). See
[requirements 1–3](../../../.kiro/specs/solver-guided-reduction/requirements.md).

## Decision and falsification

The patched engine scheduled SMT without a declared criterion, refused a
rounding regression missed by the tests, accepted the repair and checked
the receipts at record and guard. This establishes feasibility for the
frozen accounting loop. Any accepted invalid control, missing difference,
incorrect prediction or rejected repair would invalidate that conclusion.
The installed CLI has not changed.

## Replay

From the repository root use the Linux prerequisites and [pinned inputs](sg11/inputs.sha256)
from R236 with the same Rust 1.98.1 bookworm image, a new absolute
directory and Docker. Keep enough space for roughly 5 GiB of trial data.

```sh
TRIAL="$HOME/.cache/lesscode/sg12-$(date +%s)" sh docs/research/2026-12-13/sg12/replay.sh
```

[Replay](sg12/replay.sh) assembles the tested stages. The single wrapper
was syntax checked. The recorded execution overlapped the repeat plan
with the first check. The wrapper runs them sequentially. Fetch locked
dependencies before the offline builds. [Preparation](sg12/prepare.sh)
extracts MIT-licensed 69d8764 into a disposable tree. Apply the
[nine-file patch](sg12/native.patch) only to its separate engine copy.
The resulting executable replaces the launcher in the trial. All
bound-check calls use the patched binary. The pinned release binary
remains present for the inherited SG11 setup checks.

[Planning](sg12/plan.sh) uses the [same seven files](sg12/config.json)
and caller functions as SG11. The native planner recognizes the pinned
measure.rs, checks Z3 and emits a [required check](sg12/evidence/plan.json).
The harness copies the plan into the test branch. The [declaration](sg12/evidence/step.json)
contains no criterion. The check independently recognizes the baseline
Git blob and requires the committed plan to match the trusted original.
It invokes the SG11 observer in a copy. The Rust extractor generates
the targets and the native bounded driver checks every integer prediction
before comparing pairs. SG7 still supplies the four scripted events,
one repair and the request-count contract. The full observed records
include replies, billing, counts and attempted calls. No live endpoint.

## Results

| Stage | Observation |
| --- | --- |
| Plan | Missing Z3 stopped planning. The [repeat](sg12/evidence/recheck.log) matched after normalizing the work path. |
| [Fault](sg12/evidence/rounding-verdict.json) | Ordinary tests and planted fault checks passed. SMT refused 180 of 1,365 histories with witnesses 30, 300 and 0030. Recording refused. |
| [Repair](sg12/evidence/repair-verdict.json) | All six lengths UNSAT, zero concrete differences. All three original inputs reproduced the baseline after repair. |
| [Shared model error](sg12/evidence/wrong.txt) | The native driver rejected predicted one against observed zero before emitting a successful pair receipt. |
| [Ledger](sg12/evidence/saved-ledger) | One acceptance, six receipt digests and a verdict hash. Repeating record left it unchanged. |

[Step transcript](sg12/evidence/steps.log), [fault receipts](sg12/evidence/rounding-receipts.txt)
and [repair receipts](sg12/evidence/repair-receipts.txt) cover 2,730
predictions per attempt. Independently checked unique histories, baseline
stability across attempts and full differences by length of 0, 0, 4, 28,
148 and 0, then all zero. Recomputed the ledger binding and checked
[96 output hashes](sg12/evidence/outputs.sha256). Binary paths, commit
IDs, timings and artifact hashes are local to the run.

[Controls](sg12/controls.sh) and [observed refusals](sg12/evidence/controls.log)
cover a missing receipt, a receipt from the faulty edit, a missing verdict
binding, a disabled obligation, changed receipt bytes after acceptance,
changed verdict bytes after acceptance and a later commit with identical
scope. Both record and guard refused all seven. Restoring evidence restored
acceptance. The ledger stayed unchanged during refusal.

## Failed attempts and revisions

The native directory triggered an offline rustup refresh. Selecting the
installed exact toolchain fixed it. The initial test run lacked toy_check
and caught a process launch outside the allowed runner. Built the fixture,
used the existing solver preflight and moved the observer command to
check_runs in a copy. [All 13 selected nextest tests](sg12/evidence/regressions.txt)
passed. The first planner used the initial preflight. The final engine
repeated both planner controls on a fresh checkout. The final patch
reapplied byte-for-byte. Host verification initially failed on absolute
container symlinks. Relative links fixed it and the hashes matched.

## Limits and next decision

The repaired seven-file step fell from 15,044 to 15,009 tokens as in
SG11. This is the same candidate. No new adoption or tool-size saving.
Research added 227 Rust lines, 214 shell lines and 14 configuration
lines plus the reused SG11 apparatus. Inline review only.

Hash recognition and local trial paths constrain this result. The
prototype trusts its plan directory and observer, specializes the missing
declaration check to the trial branch, and binds exact commit IDs.
It does not establish protection against coordinated rewriting, portable
storage, compatibility with other integer report encodings or general
Rust extraction. No other language or platform was qualified. Review
the [integration design](../../../.kiro/specs/solver-guided-reduction/design-proposal.md#bounded-smt-workflow-after-sg12)
before production planning. The overall gate remains **revise**.
