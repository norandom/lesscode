# R325 · One attempt from test to visible effect

Owner approval on 2026-12-17 covers [this isolated instrumentation trial](../../../../.kiro/specs/unified-language-support/validation-plan.md#execution-evidence)
only. H-ULS-243 for B.1–3, C.1–3 and D.2. Can a runner distinguish
a test's own call and effects from a separately sampled path while
keeping plain outcomes and rejecting mismatched evidence?

## Fixed scope

Use the [R322](../uls-transfer/README.md) reviewed slices, licences,
tools and regression files. Python itsdangerous 2.2.0 BSD-3-Clause,
MIT uuid JS v8 and TS v11, Apache-2.0 Commons CSV and MIT or Apache-2.0
qrcode 0.14.1. Use the same offline Linux x64 image, CPython 3.11,
pytest 9.1.1 with xdist 3.8.0, Node 24.22.1, TypeScript 5.0.4,
Temurin 21, JUnit 1.10.2, Rust 1.98.1 and nextest 0.9.152. No
additional package. Use [R321](../uls-recheck/README.md) fresh.bundle
main parent as the Python recheck. Keep additional files visible.
Retain R322's provider challenges as unresolved.

Run Python and both Node targets first. Require at least two runtimes
to separate successful and faulty observations and reject the swap
before starting independent Java and Rust controls. No production edits.

## Oracle and interventions

- Use clean copies. Run the existing suite separately on original
  and fault. Both must pass. Run the focused regression alone plain
  and observed on each, also observed on an independent restored copy.
  Require one executed regression, passing on original and restoration,
  failing on fault by assertion. Compare with R322 logs and manifests.
- The worker writes ordered events tagged with attempt and process.
  Capture paths and hashes for loaded modules or compiled artifacts
  separately from the reviewed inputs and observer transformations.
  Keep a separate runner selection and publish only complete evidence
  for that attempt. Never infer a call from loading a module.
- Python loader and trace hooks must separate construction from
  loads → encoding.want_bytes on bad input. Observe cursor 0 then
  3 or 0 at loads and BadSignature. Node loader probes must see both
  v4 writes (64 then 128), no rng call on supplied bytes, then
  TypeError in JS or RangeError in TS with caller bytes 64,128 or 0,0.
  Keep authored TS and emitted JS separate.
- If transferred, use compiled probes in disposable source copies.
  Java must distinguish both read signatures and retain EOF position
  5 or 4 before the caught exception. Rust must witness the call hidden
  inside assert_eq!, the Mode call, one or zero bits and DataTooLong.
  Identify the class or executable used. No solver or equivalence claim.
- Challenge identical bytes under a different test path, changed
  emitted bytes, absent call or worker, substituted observation from
  an earlier successful check, and interrupted selection. Include live
  alternate-path and changed-emit checks in Node. Challenge each
  target's evidence offline too. Require a located gap or refusal.
  Keep recorded commands and timings. No claim against a hostile worker.

## Limits

Per target from live start allow 20 minutes, two CPUs, 2 GiB memory,
2 GiB scratch, 40 calls at 45 seconds each and 360 command seconds
total. One diagnosed setup correction per target, no outcome retries.
Stop a target for different plain behaviour, unknown worker identity,
accepted substitution, unrecognized failure or a limit. Preserve other
targets. Two offline audits. Target at most 630 new executable lines
including setup, probes, decisions and audit. Replace the separate
observer join. Count remaining hand-authored probes and dependencies.
