# Task 215 · Unified language support requirements · 2026-12-16

**Next decision is owner review of [requirements](specs/unified-language-support/requirements.md).**
The owner prioritized aligning the existing language support and adding
independent JavaScript support. The [roadmap](steering/roadmap.md)
supersedes the proposed QR continuation in [214](task_214_handover.md).
Resume the experiment stream after alignment. C and C++ follow as a
separate extension with independent qualification.

## Specification work

- Local main `9805e11` records the prior handover. `03d57b0` adds
  [the brief](specs/unified-language-support/brief.md),
  [current gaps and proposed architecture](specs/unified-language-support/alignment.md),
  [proposed gate](specs/unified-language-support/prototype-gate.md)
  and [R298](../docs/research/2026-12-16/09-language-support-inventory.md).
  R298 is a retrospective of the earlier inventory. Its local binary
  has a known digest and unknown build revision. No fresh trial ran.
- Keep the native Rust engine, ast-grep, Tree-sitter and structural
  packs. Bring Python, TypeScript, JavaScript, Java and Rust under a
  common contract. Require distinct evidence for dialects, symbol
  resolution, ordered effects, concrete execution and real crossings.
  Preserve SG56 obligations and the older adapter audits.
- Requirements are drafted and unapproved. No design, implementation
  tasks or dependency selection. The gate is unrun. After requirements
  approval, reconcile the design and freeze the necessary alignment
  checks under [prototype steering](steering/prototype-first.md).
  Work through related checks iteratively to a group decision. One
  handover per parent group, one commit per completed numbered child.
  Keep research, implementation and release decisions separate.

## Review and storage

Kiro skills were unavailable. Used local guidance, foreground inline
review and Kiro CLI 1.1.0. Status shows nine requirements with 44
criteria and 17 resolved vocabulary references. Both the new and
solver-guided specifications checked with zero errors and warnings.
No guarded contradiction pairs were evaluated. See the manual review
table in the alignment document. All 65 added links, the example Bash
syntax and whitespace passed. Main is 18 commits ahead. The same 42
unrelated paths retain their hashes. No push, Dagger or hosted run.

No new build outputs or archived trial files. Existing local cache
486,816 KiB, native target 1,286,924 KiB and Dagger target 822,600 KiB
remain for reuse. Free space was 247 GiB on home and 241 GiB on root.
Clear context before the next task group and retain the review decision.
