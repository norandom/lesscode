# Group 288 · Corrected native Python edge · 2026-12-18

[R370](../docs/research/2026-12-18/39-corrected-native-python-edge.md) produced five actual Python test-call proposals in a scratch native overlay. Four adverse variants produced none, source and manifest staleness was refused, and all prior baseline fields matched R367. Focused nextest did not execute after missing compile-time files in the disposable tree and growth beyond the trial's 2 GiB target cap. The [gate](specs/unified-language-support/prototype-gate.md#corrected-native-python-edge) remains revise.

## Whole assignment review

The requested five-language A–D bundle remains active. The [phase](specs/unified-language-support/spec.json) has requirements approved, design unapproved and no tasks. The next eligible work is a bounded test of the native overlay with complete compile-time inputs and dynamic alias counterexamples, followed by actual execution effects and four-language transfer. R370 supplies partial proposals only and does not approve production work. The owner selected the versioned shared receipt; no new architecture preference is pending. No production edit or push.

## Verification and storage

The baseline, four adverse, two stale and legacy equality controls passed. Focused nextest failed to compile its test targets before any test ran; no verification claim is made for it. Kiro CLI status/check found zero errors or warnings; review was inline. The checkout native binary was restored by building unchanged source after the scratch build. Home had 239 GiB free, lesscode cache 1,616,948 KiB and shared `native/target` 4,805,984 KiB at completion, below operating limits. The target's 2,330,348 KiB growth exceeded the trial cap and is retained as compatible shared output; no other agent's data was cleaned. Removed verified inactive 168,100 KiB scratch under `~/.cache/lesscode/uls-native-python-edge-288`; retained the frozen 156 MiB debug binary under `~/.cache/lesscode/uls-native-python-edge-288-evidence/core` and about 50 KiB indexed JSON and overlay evidence.
