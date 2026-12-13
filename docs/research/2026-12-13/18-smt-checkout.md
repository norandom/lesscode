# R240 · Checking the repair from Git objects

Written 2026-12-13 UTC. Preregistered [SG13](../../../.kiro/specs/solver-guided-reduction/sg13.md)
after [R239](17-smt-controls.md) for [requirements 1–3 and 5.1](../../../.kiro/specs/solver-guided-reduction/requirements.md).

## Question and scope

Can a second checkout accept the evidence child of the checked repair,
reject a different attempt at the same commit, and keep the recorded
bytes tied to validation? Any wrong standing, unintended ledger write or
execution of checkout code stops the trial.

Use bdc17e49746d91fa088d129f7fd2fd1c0b6e39ea and the unchanged MIT specimen
from [SG12](15-native-step-smt.md). The prior 24 modified files retained
the R239 fingerprint. Exclude local handovers and the active import.
The [build](sg13/build.sh) patches only a disposable copy. The native
[verifier](sg13/portable.rs) uses Git readers in revisions.rs and the
existing ledger row projection. It specializes record to the trial
declaration path, guard to step/trial and both to an empty predecessor.
The original native path handles the legacy test.

## Setup and replay

Setup began 19:00:47 UTC. The [first build](sg13/evidence/build-failure.log)
failed on a Rust map lookup. Borrowing the key fixed compilation. Reused
the same container target. The tracer needed libunwind in the verifier
image. Retained [the package pins](sg13/trace.sha256).
All [13 native tests](sg13/evidence/regressions.txt) passed. Two missing
solver probes blocked planning. Restoring Z3 produced the [same normalized
plan](sg13/evidence/recheck.log). The [engine](sg13/evidence/engine.sha256),
[build sources](sg13/build.sha256) and [producer inputs](sg13/inputs.sha256)
were frozen before the candidate runs. The [transfer scripts](sg13/checks.sha256)
were hashed before packaging. Use the same prerequisites as R237 and
a fresh absolute trial directory. The [replay](sg13/replay.sh) includes
the build fix and tracer dependency.

```sh
TRIAL="$HOME/.cache/lesscode/sg13-replay" timeout 2700 sh docs/research/2026-12-13/sg13/replay.sh
```

## Producer

The rounding check started at 19:05:24 UTC. It refused 0646f17 with
4, 28 and 148 differences at lengths two, three and four. The [raw
rounding records](sg13/evidence/rounding.tar.gz) include reproduced inputs
30, 300 and 0030. The first changes attempted requests from one to two.
Repair checks A and B started at 19:08:01 and 19:09:41 on the same
0500a56 against 1225227. The [producer](sg13/produce.sh) moves each
completed proof directory aside before the next check.

Both checks [accepted](sg13/evidence/produce.log) with zero differences
over 1,365 histories each. All 12 replay comparisons matched the original
base reports. These are repeated observations on one specimen. For the
shared wrong prediction the driver explicitly rejected row zero and wrote
no result. The [observer then panicked](sg13/evidence/wrong.log) reading
that absent file. Only the driver's diagnostic supports the refusal.

## Transfer and results

The [packager](sg13/package.py) checks six raw digest chains against each
native verdict. It adds the attempt ID to each result, retains the original
digest chains and binds the 66 [registered paths](sg13/policy.py) to a
manifest. Remove the added leading attempt field to recover raw result
bytes. The external fixture pins the plan, declaration, manifest, complete
verdict and ledger metadata. The [two records](sg13/evidence/package.log.gz)
per attempt produced one identical ledger line each. The earlier attempt
was packaged separately to construct a complete alternative at the same C.

The [clean checkout](sg13/evidence/clean.jsonl) accepted a61efa4 with sole
parent 0500a56 using [B](sg13/evidence/B). Its 69 additions were the
artifacts, manifest, verdict and ledger. No producer tree, solver, Git
alternates or network was available. Successful execs observed by strace
were confined to the pinned verifier and Git. The logs keep program sets,
counts and trace hashes. Raw syscall traces were ephemeral.

All 16 SG13 rows matched their expected outcomes through 19:11:31 UTC.
The [control log](sg13/evidence/controls.jsonl) covers 23 further guard
invocations. Every guard left the ledger unchanged.

| Cases | Observation |
| --- | --- |
| G1–G3 | Refused both empty children, a changed manifest input and a deleted declaration. |
| G4–G8 | Refused A's receipt, an omitted query, a disk-only verdict, the whole [A](sg13/evidence/A) bundle and missing external plan digest. |
| G9–G10 | Refused both ancestry changes, duplicate append and symlink. |
| R1–R2 | At the [barriers](sg13/evidence/variants.log.gz) record committed only the validated hash after verdict replacement. Guard refused the altered child. Moving HEAD or inserting a ledger predecessor stopped record without touching injected state. |
| L, U, O | Legacy disk test passed, unrelated branch remained outside the step, authorized reason gave overridden only. Blank reason and changed content failed. |
| SG12 regressions | Refused missing, foreign and modified receipts, removed binding, disabled obligation and changed verdict. Record exercised a substituted external plan digest and guard exercised the changed committed plan. |

The [archive](sg13/archive.sha256) includes the [producer records](sg13/evidence/producer.tar.gz)
and a [complete Git bundle](sg13/evidence/controls.bundle) with P, main,
foreign and altered refs. The smaller initial transfer contained P and
main only. Its SHA-256 was
`d4611e9260f702792ec8166787021d0efc3740df8f0362d987286927e7ba59e1`.
Replaying the 23 follow-up checks from the archived bundle passed.
Use [verify.sh](sg13/verify.sh) for mount boundaries and
[checkout.py](sg13/checkout.py) for exact expected diagnostics.

## Limits and next decision

Keep **revise**. This demonstrates transfer and snapshot checks given a
trusted fixture. The same producer constructs that fixture after the checks,
including the verdict digest. It supplies the authorization this experiment
consumes. The plan was checked twice but there was no independent registration
service, protection against producer compromise or hosted CI trial.
Record used a fresh empty ledger per attempt. The deterministic pauses do
not establish atomicity across arbitrary concurrent Git and filesystem writes.
The literal branch, declaration path and reason are specimen-specific.

The disposable apparatus adds 201 Rust, 426 Python and 99 shell physical
lines including the patching commands, beyond SG12. Kiro measured five
Rust and Python files and reported eight routine-limit errors and two
warnings in the frozen harness. No code reduction, broader language
eligibility, deployment, design approval or adoption follows. Next review
how an independent verifier obtains a required registration and selects
the current attempt before extending the adapter.
