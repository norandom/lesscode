# Task group 236 · JavaScript parser evaluation · 2026-12-17

After [group 235](task_235_handover.md) the owner approved the
isolated evaluation of tree-sitter-javascript 0.25.0. [R318](../docs/research/2026-12-17/10-independent-javascript.md)
closes it at **revise**. The [bundle](specs/unified-language-support/remaining-work.md)
retains the five-language scope. Only requirements have phase approval.

## Evidence

- 8eb3159 froze the protocol, d7cd0a4 the export, 2ae9305 the
  admission controls and 80be4a2 the candidate and probe commands.
  1177e39 froze the exploratory message check after a mutant survived.
  0c6db2e archived the [replay kit](../docs/research/2026-12-17/uls-grammar/README.md).
  d2fcba8 records the result and provisional design consequences.
- The grammar added one package, zero upgrades and 1.14% to the dev
  binary. All seven pack checks passed. The 16 CLI cases for the
  original languages matched, including the TS export rejection.
  The targeted nextest run passed 12 of 13. The existing
  shipped_and_model_written_packs_are_admitted test expected four
  shipped packs, saw five and failed at driver_admission.rs line 65.
- Of nine mutants, five failed assertions, three raised TypeError
  on valid input and one survived. A separate message assertion
  caught it. The launcher passed empty and conflicting package
  contexts gave indistinguishable success. Discovery remained
  Python-only. Both audits agreed.
- Kiro skills were unavailable. Foreground review covered controls,
  source and pack identity, cost and contradictions. CLI status,
  check and graph gave no errors, warnings or unresolved references.
  All 44 approved criteria remain mapped once in the design and
  bundle. The CLI considered zero guarded pairs. No native CI,
  push or production edits. The initial 42 paths retained their
  porcelain digest.

## Storage and next decision

The isolated export under ~/.cache/lesscode/uls-grammar-236 was
removed after archive, user and mount checks. The frozen candidate
and digest under ~/.cache/lesscode/uls-grammar-236-evidence occupy
36,904 KiB. Total project cache grew from 625,020 to 661,928 KiB.
The existing native/target remains 1,286,924 KiB for reuse. Research
grew from 18,172 to 18,312 KiB. Free space after cleanup measured
247 GiB on home and 241 GiB on root.

Retain the parser candidate. Defer production adoption. The next
design question is how to represent an import-only entry and package
conflicts without treating an empty analysis as complete. Use the
[selection rules](specs/unified-language-support/design.md#selection-and-compatibility)
and preserve the failing controls. No further parser change, design
approval or production tasks follow from this isolated authorization.
