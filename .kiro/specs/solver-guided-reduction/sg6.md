# SG6 · Derive the outcome transitions and invoke the released checker

Frozen 2026-12-13 after [SG5](sg5.md) before trial code. Reuse SG4's
69d8764 trees, the committed shared-counter patch, SG5's rounding control,
Rust 1.98.1 and the pinned Z3 4.13.3 binary. No live endpoint. The original
consolidation and [SG4 size result](../../../docs/research/2026-12-13/07-shared-trial-counter.md)
stand. The objective here is to remove manual counter equations, with one
shared Rust lowering procedure for all arms. Count the prototype separately.

## Frozen observations

Use the real measure loop with the same scripted one-repair alphabet. Run
all 1,365 words of lengths zero to five and the empty-task control. Require
the SG4/SG5 recording hashes for original, candidate and rounding fault.
Generate targets for the released 2.5.1 deconvolute bound-check. For each
length through five compare all real projected counts (not run, first passed,
passed) with each arm's predictions independently. Keep the recorded replies,
usage and report equality separate. Those effects are outside these formulas.
The event contract maps 0/1 to accepted after one/two attempts, 2 to rejected
and 3 to call failure. This contract remains supplied. No truth table in the
extractor, no hand-written per-arm SMT. Keep execution and extraction separate.

## Controls and decisions

Require UNSAT for the clean pair and SAT for the rounding fault at length
two, with witness replay and 180 distinct concrete report differences overall.
Also change the actual shared helper's first-pass comparison from one attempt
to two. Require a distinguishing witness at length one and exact per-arm
agreement, so reading only the loop or copying a fixed formula cannot pass.
A consistent local rename must preserve the result. Reject an unknown helper
receiver, a shadowed counter and an unrecognized write before solver use.
Verify a changed pinned input is refused. Report a manual boundary or a
failed control explicitly. A shared wrong prediction is a failure even if
the driver reports same.

Limit to 45 minutes, two corrective attempts per blocker and 60 seconds
per length. Use isolated Linux containers without Python in the runtime PATH.
Stop on unresolved mismatch. Success unlocks evaluation of integration only.
No production, broad language support, Windows or LibAFL claim follows.

## Result on 2026-12-13

[R231](../../../docs/research/2026-12-13/09-source-transitions.md) confirmed
the projected counts. The projection misses 45 observable differences.
[SG7](sg7.md) tests the missing request observation separately.
