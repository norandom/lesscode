# R363 · Shared receipt integration stopped at fixture and effect boundaries

- Written and executed: 2026-12-18 UTC
- Status: integrated claim stopped; compile and two evidence unit tests passed
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#shared-receipt-integration)
- Hypothesis: [frozen protocol and apparatus correction](uls-shared-receipt/protocol.md)
- Type: preregistered with one apparatus correction

## Decision

The owner-selected versioned shared receipt remains a feasible direction, but this trial did **not** pass its integration gate. The R341 Python archive has an `observed` selection in the earlier private observation format. The current native publication reader requires a `complete` selected attempt and a sealed `step-manifest-v1`. Translating that fixture by hand would not test an automatic path. The current Rust threshold publication test needs an installed SG56 package and solver fixture absent from this checkout. No v2 record reached an ordinary `step record` or `step guard`, so the feature gate remains **revise**.

## Hypothesis and falsification

A native producer should derive a v2 record from checked inputs, and the ordinary readers should accept the current attempt while refusing changed source, missing effect, mixed attempt and unknown version, without changing v1 decisions. A missing real input, failed baseline, accepted adverse record or altered v1 decision stops the claim. The first condition occurred.

## Frozen inputs and method

The [protocol](uls-shared-receipt/protocol.md) selected the R341 Python responsibility. Its archived `repair.expected.json` says `status: observed`; the current native `attempt.rs` requires `Status::Complete` and the manifest path. The one correction selected the current `threshold_preflight` test fixture for an integration check and explicitly retained Python transfer as open. In a disposable kit copy, the [overlay script](uls-shared-receipt/modify.py) added a [shared-record producer](uls-shared-receipt/shared_receipt.rs), v2 manifest writing and version dispatch in the reader. The [four diffs](uls-shared-receipt/manifest.rs.diff) and [hashes](uls-shared-receipt/hashes.txt) identify the scratch source and binary. The main native checkout was not edited.

## Evidence and results

The scratch native binary compiled offline with the pinned Rust toolchain. The first [nextest invocation](uls-shared-receipt/nextest.log) failed before test execution because the isolated source lacked two compile-time fixture files. Exact copies were added with matching SHA-256. The repeated [nextest invocation](uls-shared-receipt/nextest-retry.log) compiled but selected zero tests because the desired integration test is ignored and needs `SG56_PACKAGE`, `SG56_Z3` and an output capture. Two nonignored [evidence unit tests](uls-shared-receipt/unit.log) passed. They check file collection and link refusal; they do not exercise v2 publication. No v1 decision sample, v2 acceptance, changed-source refusal, missing-effect refusal, mixed-attempt refusal or unknown-version refusal was observed in the new reader.

## Limits, costs and next gate

Scratch peaked at 1,284,176 KiB against 2 GiB and used one offline build and two focused test attempts. The overlay added a 22-line producer and changed four existing native files and one test expectation; the script was 51 lines. It removed no existing code or manual review. Its `effects` field contains coverage gaps, not the ordered observed effects required by the approved criteria. It also uses Git source identities without a distinct loaded artifact identity. These are substantive contract gaps, independent of the unavailable fixture. The next prototype must obtain a current real responsibility with a complete publication fixture, derive actual ordered effects and loaded identities, and run record/guard plus version controls. No production edit, new production dependency or push.

## COBESY check

The original Python fixture mismatch, one correction, compile-only result, absent installed fixture and unrun controls are explicit. The v2 design claim is withheld.
