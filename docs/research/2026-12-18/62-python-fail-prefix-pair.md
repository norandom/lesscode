# R393 · Original Python fail-prefix pair verified as partial

- Written and executed: 2026-12-18 UTC, around 15:33–15:34
- Status: bounded current pair and four controls passed; ordinary publication open
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#python-fail-prefix-pair)
- Hypothesis: [frozen protocol](uls-python-fail-prefix/protocol.md), following [R392](61-python-paired-attempt-stop.md)
- Type: preregistered

## Decision

A fresh original-distribution Python clean/fault attempt passed a verifier that treats the public failure as an executed prefix. The clean side had five observed frames and passed its original test; the fault side failed on its first `0` versus `2` assertion and had one frame. Two native discoveries and two xdist worker receipts shared one attempt ID. The verifier retained 11 explicit open obligations and refused four altered inputs; restored evidence passed. This supports a **partial paired input**, not a protected repair or ordinary `step check`, `record` or `guard`. The full feature gate remains **revise**.

## Hypothesis and falsification

R392 stopped because its verifier assumed both sides would execute all five calls. The changed hypothesis was that one observed fault prefix can be kept without inventing four later frames, while binding each side to present source, test, native and worker identities. An admitted changed attempt, source, frame or false completion would reject the claim.

## Frozen inputs and method

The runner reused R392's SHA-verified [more-itertools 10.5.0 archive](uls-python-paired-attempt/evidence/source.tar.gz), single-line `max` to `min` source fault, R370 binary, pinned Python 3.12 slim image, pytest 8.3.4, xdist 3.6.1 and R385 worker plugin. The [R393 runner](uls-python-fail-prefix/run.py) changed only its scratch location, expected the fault's one executed frame, and added an `unexecuted-native-sites` obligation. It made two native calls and ran both original selected tests in one container with one attempt ID. The [verifier](uls-python-fail-prefix/run.py) checked present source/test against native inventory and worker hashes, native proposals, actual frame target and count, public outcomes, process and artifact digests, mount/worker identity and candidate equality. Four [read-time controls](uls-python-fail-prefix/controls.py) changed the worker attempt ID with its manifest digest rebound, changed present source, removed the sole fault frame with digest rebound, and falsely marked the candidate complete.

## Evidence and results

The [manifest](uls-python-fail-prefix/evidence/manifest.json) records attempt `dfe07108e01af5d856ef87dc574b481e`, clean test exit 0 and fault test exit 1. Both native discoveries proposed five receiver test sites and reported `complete=false`. The clean [worker receipt](uls-python-fail-prefix/evidence/worker-base.json) has five frames; the fault [worker receipt](uls-python-fail-prefix/evidence/worker-step.json) has one, at the same target method and with the fault source digest. The source hashes differ and the original test digest is unchanged. The [candidate](uls-python-fail-prefix/evidence/candidate.json) is `partial` with 11 open obligations, including the unexecuted sites, missing ordered effects and loaded artifact digests, missing ordinary test digest and absent protected repair. It has no R365 call pointers or reference hashes. All seven retained native, worker and log artifacts match manifest digests. The [control decisions](uls-python-fail-prefix/decisions.json) show four refusals and restored acceptance. No apparatus correction or retry was needed.

## Limits, cost and next gate

The 8,952-byte runner, 1,817-byte control driver and reused 2,140-byte plugin total 12,909 bytes of research apparatus. They remove no product code, prior reader, caller or manual review. The 52 KiB retained evidence and 9,260 KiB peak disposable tree were measured; the inactive tree was removed after validated ownership, location, mounts and process status. Home had 232 GiB free; lesscode disposable cache was 1,616,948 KiB and shared target 11,485,932 KiB. This checks current source at the time of capture/verification, but the archived manifest alone does not attest a later present tree. The R365 ordinary reader requires a complete invocation observation, two call references per side, ordered effect hashes and empty open obligations; this candidate cannot pass it. A next integrated prototype needs those observations and a protected repair, then real ordinary reader migration and whole replacement costs. No production edit or push.

## COBESY check

The observed prefix, four refusals, eleven open obligations, cost increase and publication gap are visible. A passing partial verifier is not treated as an accepted repair.
