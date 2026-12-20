# Checkpoint 372 · Lesscode 3.0 adopter guide · 2026-12-20

The [quickstart](../README.md#quickstart) now fits in a 62-line README.
A new user installs the binary and skills, checks the version and asks
an agent to trace a familiar behavior before editing. The
[documentation index](../docs/README.md) separates setup, changes,
review and maintenance. Installation options, the follow-up prompt,
command coverage, CLI examples and measured results have dedicated
pages. The adoption guide covers push checks.

## Verification

- Applied COBESY and reviewed inline. Checked 134 local links including
  63 fragments across the documentation changes. Validated fence pairs,
  shell syntax and JSON examples. The installer commands and CLI examples
  match the previously verified snippets. No new installation or live
  agent trial. Recomputed all five size comparisons from saved counts.
- Kiro skills were unavailable. CLI status showed all 20 items complete
  and check reported no errors or warnings for unified-language-support.
  The change affects documentation only. No release or spec changes.
- Check Native core correctness on the main commit after push. No
  production work remains in this assignment.

## Storage

Home had 219 GiB free. Shared native/target used 16,294,036 KiB, .dagger
36 KiB and ~/.cache/lesscode 2,913,620 KiB including retained evidence.
No local build, scratch checkout or additional evidence files were needed.
