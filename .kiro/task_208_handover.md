# Task 208 · Software engineering vocabulary · 2026-12-16

The owner asked for a software engineering ontology and reserved
**tokens** for AI usage. Read [the ontology](../docs/ontology.md) and
[product steering](steering/product.md) before reporting results.
Name the system under test and the operation it provides first.

## What changed

Local main commit `202c4e0` maps Lesscode concepts to SEON, adds a
software engineering topic to [the vocabulary](vocabulary.toml) and
updates guides, CLI output, report pages and examples. The ontology
uses documented relationships and Kiro terms. No reasoner is required.
Use **syntax tree leaves** and **named syntax nodes** for native
source size. Keep published fields and old labels readable. Existing
standalone reports retain their original wording.

The [dated note on R291](../docs/research/2026-12-16/02-independent-palette.md)
explains that the Rust library `colored` chose a terminal colour.
Lesscode evaluated changes to that implementation. The research
receipts are unchanged. Task 207's handover was committed as `c7671c9`.

## Verification

- The Kiro skills were unavailable. Review was inline against the local
  report-set specification, especially requirement 10. Kiro CLI reports
  35/35 tasks and validates 70 terms in three topics without findings.
  The spec check still reports one error at requirements.md line 326
  (`EARS_NO_SHALL`) and 51 warnings. The local code check on the ten
  Rust files has the same four errors and eleven warnings as the baseline.
- In an isolated Linux container, 291 selected nextest checks passed
  and 480 were outside the filter. All 79 Playwright checks passed with
  generated reports. A pre-existing collapsed results pane at 400 px
  reproduced with either label. The mobile layout now reserves space
  for the pane. Rustfmt passed and no native budget was exceeded across
  149 files, including seven with recorded dispositions.
- The Rust example in the ontology produced byte-identical density
  receipts before and after the edit. The seven report sets match the
  originals outside their vocabulary and generator version. New local
  document links and the staged whitespace check passed.
- Main is four commits ahead of origin/main. No push, full Dagger
  validation or hosted CI run. The 42 unrelated paths retained their
  original hashes. No approval state changed.

## Storage and continuation

Cargo cleaned the isolated target. Removed `lc-ontology208` and the
2.6 GiB trial under `~/.cache/lesscode/ontology208` after ownership,
mount and activity checks. The open-file check warned about other
container namespaces. Local evidence grew by 1,424 KiB in
`~/.cache/lesscode/ontology208-evidence`. Retained `native/target`
(1,286,924 KiB) and the existing Dagger target (822,600 KiB) for reuse.
Free space was 247 GiB on home and 241 GiB on root.

Clear context before the next task group. No further experiment or
release is scheduled by this change.
