# Group 271 · Java release identity · 2026-12-18

The [phase](specs/unified-language-support/spec.json) remains provisional design with only requirements approved. [R353](../docs/research/2026-12-18/22-java-release-identity.md) found the Apache 4.4 Maven build root at a pinned release commit. All 543 jar Java paths exist there, but 538 differ by CRLF versus LF. All match after normalization. The frozen exact-byte condition stopped execution. The [gate](specs/unified-language-support/prototype-gate.md#java-release-identity) remains revise. No project test, production edit, new project dependency or push.

## Whole assignment review

The owner requested completion of the full five-language spec with few interruptions. Continue A–D feasibility in the foreground. Next, bind both raw source identities and an explicit line-ending transform in a new bounded protocol, then run the actual Java test if the source mapping holds. Preserve R352's missing native test edge. Design and tasks still require owner phase approval after a passing gate.

## Verification and storage

The release archive hash and all 543 file comparisons are retained. Kiro CLI status and check reported zero errors and warnings. Review was inline because Kiro skills are unavailable and subagents were not requested. Preserved unrelated edits. Home had 243 GiB free. Removed the verified inactive 7,380 KiB scratch under `~/.cache/lesscode/uls-java-build-271`. Lesscode cache returned to 1,224,580 KiB. Retained archive and identity receipts occupy 912 KiB plus this report. Shared `native/target` was not cleaned.
