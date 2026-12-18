# Group 279 · Rust dual-role source · 2026-12-18

The [phase](specs/unified-language-support/spec.json) remains provisional design with only requirements approved. [R361](../docs/research/2026-12-18/30-rust-dual-role.md) used the pinned Rust syntax tree to recover product and embedded-test roles in `src/char.rs`. Removing only two `#[test]` attributes changed the source hash and removed its test role while preserving two product declarations. The Miri ignore attribute remains a test-execution limit. The [gate](specs/unified-language-support/prototype-gate.md#rust-dual-role) remains revise because native scope selection is not integrated. No project execution, production edit, new production dependency or push.

## Whole assignment review

The owner requested completion of the full five-language spec with few interruptions. Continue independent A–D feasibility while the [shared-record architecture choice](specs/unified-language-support/record-contract-decision.md) is pending owner input. The integrated producer and consumer depends on that choice. Python, JavaScript and TypeScript original paths have bounded tests; Java and Rust scope and binding limitations remain explicit. Continue independent source-role, effect and compatibility checks where a changed hypothesis can answer a gate decision. Design and tasks still require owner phase approval after a passing gate.

## Verification and storage

One scratch Rust build and two AST analyses succeeded. The original classification contained two product declarations and two test functions; the control retained product and removed tests. Kiro CLI status and check reported zero errors and warnings. Review was inline because Kiro skills are unavailable and subagents were not requested. Preserved unrelated edits. Home had 243 GiB free. Removed the verified inactive 248,108 KiB scratch under `~/.cache/lesscode/uls-rust-dual-279`, including its workspace-default Cargo target. Lesscode cache returned to 1,224,580 KiB. Retained research artifacts are 64 KiB plus this report. Shared `native/target` was not cleaned.
