# Group 272 · Java normalized build · 2026-12-18

The [phase](specs/unified-language-support/spec.json) remains provisional design with only requirements approved. [R354](../docs/research/2026-12-18/23-java-normalized-build.md) mapped all 543 Java source and test texts from the Maven jars to the pinned 4.4 release through an explicit CRLF-to-LF transform. The focused Maven command exited zero and Surefire reported 52 passing CircularFifoQueueTest cases. The loaded test and target classes came from that build's target directories. Verbose class tracing caused Surefire stream warnings, retained in the raw evidence. The [gate](specs/unified-language-support/prototype-gate.md#java-normalized-build) remains revise because R352's native test edge, mutation and installed qualification remain open. No production edit, new project dependency or push.

## Whole assignment review

The owner requested completion of the full five-language spec with few interruptions. Continue A–D feasibility in the foreground. Next Java work should resolve the native receiver-aware test edge using the reviewed source and this build root, then test ordered effects and a changed candidate. Other language binding and scope gaps remain. Design and tasks still require owner phase approval after a passing gate.

## Verification and storage

The release archive, jar and 543 source mappings are pinned. The focused Maven test reported 52 passes and named loaded class paths. Kiro CLI status and check reported zero errors and warnings. Review was inline because Kiro skills are unavailable and subagents were not requested. Preserved unrelated edits. Home had 243 GiB free. Removed the verified inactive 72,316 KiB scratch, including its Maven dependency and build caches, under `~/.cache/lesscode/uls-java-normalized-272`. Lesscode cache returned to 1,224,580 KiB. Retained research evidence is 220 KiB plus this report. The pulled Maven image has a recorded digest and size of 512,685,637 bytes; its cleanup point is after the Java feasibility stream and when no other container uses it. Shared `native/target` was not cleaned.
