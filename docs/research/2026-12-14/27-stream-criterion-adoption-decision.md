# R268 · Stop unattended use of the stream grouping criterion

**Decision: stop automatic selection and packaging of the R267 criterion as an acceptance check for arbitrary stream edits.** The released Linux CLI accepted a compiled reduction that erased a real public finding on 314 of 441 inputs. All eight checks passed. The candidate had 1,142 scoped tokens versus the original's 1,222, so it also met the size check. The clean 1,109-token reduction remains a separately tested candidate.

Executed on Linux x86-64 on 2026-12-14, 18:52–18:56 UTC.

## What was challenged

The [adoption protocol](sg36/protocol.md) froze two edits before execution. One removed a candidate-only sink key before reading the map. The other cleared the findings after reporting when an input used sink y. Both edits lie inside the modified function and outside the instructions modeled by the writer and reader slices. The [campaign](sg36/campaign.py) ran the actual R267 declaration and verified the hashes of its criterion, extractors and reference inputs. All sources were compiled in the locked Rust 1.98.1 specimen. The public oracle was the unmodified original binary. Its complete ordered JSON findings were compared across the same 441 two-sink inputs used in R265. The two challenge programs were deliberately selected. Their outcomes do not estimate a general false-acceptance rate.

| Source | Public responses changed / 441 | Archived criterion | Released step result on challenge |
|---|---:|---|---|
| Clean paired-map reduction | 0 | UNSAT | Previously accepted in R267 |
| Local rename | 0 | UNSAT | Direct criterion only |
| Remove candidate-only key y | 56 | UNSAT | Refused by planted-fault comparison; three additional faults survived |
| Clear reported findings when y occurs | 314 | UNSAT | Accepted; all eight checks passed |

The four compiler queries had identical bytes. Each proof was bound to its own candidate revision. Recompiling and hashing the right sources prevented reuse of stale evidence, but the extraction omitted the new effects. Z3 answered the same question about grouping each time. The key deletion shows that an operation can also change the grouped data after the qualified writer and before the qualified read.

## Concrete witness and recovery

With an empty baseline and one candidate event (sink y, payload a, sequence 1), the original returned one ContentMismatch with expected empty text and actual a. Both edited programs returned an empty findings array. The [regression test](sg36/regression.rs) was generated from the original binary's full JSON response. It passed on original, clean and renamed builds and failed on both changed builds.

The [recovery run](sg36/recovery.py) added that assertion to the existing stream integration target in a separate test commit before applying the exact same faulty source blob. The released CLI now refused it at the project-test stage. Restoring the clean 1,109-token candidate passed all eight checks, was recorded, and passed guard with the new test retained. This protects the reproduced behavior in the disposable specimen.

## Admission scope and consequence

A [conservative comparison](sg36/admission.py) of every candidate execution and cleanup block against the previously audited clean MIR admitted the clean and rename and declined both changed programs. This comparison recognizes a known compiler body. These four decisions do not qualify it as a new extractor. A [tagged source inventory](sg36/inventory.py) checked the existing criterion's module-prefix precondition across all 125 Rust files under native/src in release v2.5.1. Only native/src/stream_monitor.rs qualified even for that initial check. This counts source-file eligibility for this specific criterion; it says nothing about compression potential in the remaining files.

Retain the compiler comparison as a diagnostic for its declared grouping slice. Keep the concrete test with the candidate. A future general acceptance design would need to account for every relevant effect between input, state updates and returned findings, declining operations it cannot justify. More platform repetitions or packaging this version cannot resolve the false acceptance. The overall [prototype gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md) stays **revise**. The C byte-order results and guided-search comparison concern other mechanisms and retain their prior decisions.

## Reproduction

From the repository root set TRIAL to a new absolute scratch directory under the lesscode cache and run `bash docs/research/2026-12-14/sg36/run.sh`. The [receipts](sg36/receipts.tar.xz) include the complete specimen Git history, compiler bodies and queries, per-revision proof receipts, released verdicts, the public witness, test outcomes and recovery logs. [R267](26-released-compiler-criterion.md) records the positive lifecycle qualification that this challenge tested.
