# Group 305 · Java original add-state fault · 2026-12-18

[R387](../docs/research/2026-12-18/56-java-add-fault.md) passed its frozen effect-control gate. The original selected Apache Commons Collections queue test passed; a disposable `add` state-write mutation rebuilt the target class and made the same unchanged test fail on visible queue contents. The [feature gate](specs/unified-language-support/prototype-gate.md#java-add-fault) remains revise.

## Whole assignment review

The requested five-language A–D bundle remains active. The [phase](specs/unified-language-support/spec.json) has requirements approved, design unapproved and no tasks. The shared-receipt wire-shape decision is pending owner input; independent Rust, Java native binding, crossing and cost work remain eligible. The Java fault is caught by the existing suite and does not close ordinary protection. No production edit or push.

## Verification and storage

The pinned release and Maven image matched. One selected baseline test passed; one mutant test failed on the specified queue text. Target source and class hashes changed; test source and class hashes remained equal. Kiro CLI status/check found zero errors or warnings and graph completed; review was inline. Home had 239 GiB free, lesscode cache about 1.6 GiB and shared `native/target` about 4.7 GiB. Removed verified inactive 71,124 KiB scratch under `~/.cache/lesscode/uls-java-add-fault-305`; retained indexed reports, hashes, two compiled target classes, logs and summary. Shared and other agents' caches were preserved.
