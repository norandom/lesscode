# Group 304 · Shared receipt wire-shape audit · 2026-12-18

[R386](../docs/research/2026-12-18/55-shared-receipt-contract-audit.md) confirmed that six archived records use `uls-shared-v2` for incompatible wire shapes. Only R365's compact nested object matches its ordinary reader-tested format; R364 embeds calls, while R373, R378, R380 and R385 lack required run or side fields. The [wire-shape decision](specs/unified-language-support/record-contract-decision.md#wire-shape-follow-up--2026-12-18) recommends R365 as the canonical candidate and R385 as a separately named input witness. The [feature gate](specs/unified-language-support/prototype-gate.md#shared-receipt-contract-audit) remains revise.

## Whole assignment review

The requested five-language A–D bundle remains active. The [phase](specs/unified-language-support/spec.json) has requirements approved, design unapproved and no tasks. The canonical wire shape is a material architecture choice for the next shared-reader integration; it does not affect independent Java/Rust or crossing feasibility work. The owner selected the broader versioned shared receipt direction but has not selected this layout. No production edit or push.

## Verification and storage

One read-only audit inspected six pinned artifacts and found concrete wrong or missing fields in five. The R365 ordinary evidence retained six matching v3 decisions and four adverse refusals. Kiro CLI status/check found zero errors or warnings and graph completed; review was inline. Home had 239 GiB free, lesscode cache 1,616,948 KiB and shared `native/target` 4,805,984 KiB, within operating limits. No scratch directory or new build output was created; retained the 3,524-byte audit and 3,552-byte result. Shared and other agents' caches were preserved.
