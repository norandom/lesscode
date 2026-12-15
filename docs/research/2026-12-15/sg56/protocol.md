# SG56 · Transfer to trial thresholds

Freeze at 514016160919a419f229364d9a4449ae100b47ba before candidate
construction or evaluation. Linux x64, SG20 pinned Rust 1.98.1, native
2.5.1, cargo-nextest and Debian Z3 4.8.12 as in SG37. Allow two hours
including setup, ten minutes per arm, ten seconds per query, at most
two repairs after feedback. Retain setup failures, unsupported cases
and every attempted change. A false acceptance stops expansion. Never
edit the product. See the [transfer conditions](../../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#effect-coverage-transfer-test).

## One decision and its effects

model/src/measure.rs converts exact shares to strict and inclusive
decisions in two helpers at lines 95–103. Both duplicate four widenings
and two products. Replace both by one comparison and use Ordering
predicates at all five calls, including the early stop. Require one
owner of the widened products, no floating point or new dependency,
fewer production tokens and no extra nodes across the whole replacement.
Expect to save part of one helper after paying for five suffixes. Keep
the original if consolidation cannot pay for itself. Reversing the
ratio and negating the result makes the threshold harder to read.

Freeze model/src and model/tests, task inputs, manifest and lock, and
native dependency at this revision. Test the original measure suite on
the actual crate, including local stub command tests. For native step
checks extract the intact module with repair, request, error, real
task types, exit constants and the nine self-contained original tests.
Check the full production delta separately. Keep the report, JSON,
exit, billing and request path fixed. No remote model.

## Controls and outcomes

Replay SG37 against both original R268 edits without the regression
pin, including third-event deletion, wrong slot, rename and reordering.
Verify pin recovery separately from SG36. Keep its known historical
false acceptance as negative evidence. Never reuse that grouping test
to judge the new responsibility.

Derive both threshold implementations from Rust syntax with the same
interpreter. Cover each helper, branch, read and arithmetic operation
and bind surrounding invariant code. Require agreement with both
compiled arms and a stable repeated original. Enumerate all valid
counts (first passed ≤ passed ≤ ran ≤ trials) at trials 0 through
6 and 20 in both modes. Zero is a library boundary. Exclude impossible
counts and exercise large u32 products separately. Include failures
in different positions on scripted calls and observe request order,
counts and early termination. Compare complete verdict, explanation,
lines, JSON and exit. Validate the public path independently. Missing
or mismatched solver must block after scheduling. Reject a shared
wrong prediction. No solving on unsupported effects.

Keep the following cases outside model development. Hold the strict
first-trial boundary defect (treat one run as none) out of the default
5 and 20 trial corpus. Require green existing tests and source fault
checks, a distinguishing SAT assignment and a fresh compiled replay.
Pin the witness in a tests-only commit, exercise refusal without solving
and repair on the same baseline. Check an equivalent local rename.
Challenge a write, output call, unsupported branch and early return,
including an unreachable effect. Require withholding even on agreement.
Retain unexplained locations and any public differences. Require a real
bounded UNSAT on clean and repaired code. Use the ordinary plan, check,
record and guard with a Rust research adapter. Bind actual builds,
inputs, evidence and attempt, challenge missing and changed evidence,
the original fault query on the repair, different attempts on identical
source and interrupted retry at both publication boundaries. Require
append once, unchanged repeat and clean committed guard. No independent
registration or release claim. Seek independent review of the evidence.
