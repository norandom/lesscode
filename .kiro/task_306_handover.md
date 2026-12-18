# Group 306 · Rust pre-error state fault · 2026-12-18

[R388](../docs/research/2026-12-18/57-rust-preerror-fault.md) passed its frozen effect-control gate. The original selected arrayvec test passed; a safe capacity-checked push before the same capacity-error return made the unchanged test fail on "x" versus empty. The test executable hash changed while test, manifest and lock hashes stayed fixed. The [feature gate](specs/unified-language-support/prototype-gate.md#rust-preerror-fault) remains revise.

## Whole assignment review

The requested five-language A–D bundle remains active. The [phase](specs/unified-language-support/spec.json) has requirements approved, design unapproved and no tasks. The shared-receipt wire-shape decision is pending owner input; independent Rust native observation, Java native binding, crossing and cost work remain eligible. The Rust fault is caught by the existing suite and does not close ordinary protection. No production edit or push.

## Verification and storage

The pinned crate and retained lock matched. One selected baseline nextest run passed; one mutant run failed at the original empty-string assertion. Source and executable identities differed as required; test and build inputs stayed fixed. Kiro CLI status/check found zero errors or warnings and graph completed; review was inline. Home had 239 GiB free, lesscode cache about 1.6 GiB and shared native/target about 4.7 GiB. Removed verified inactive 56,120 KiB scratch under ~/.cache/lesscode/uls-rust-preerror-fault-306; retained the exact diff, hashes, compressed logs and frozen executables. Shared and other agents' caches were preserved.
