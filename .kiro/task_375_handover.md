# Checkpoint 375 · Documentation-only CI · 2026-12-20

Owner direction. A README change needs link validation without a native
rebuild. The [workflow](../.github/workflows/native-core.yml) now runs
Documentation links first. It skips every native job only for a known
documentation-only diff. [Project instructions](../AGENTS.md#development-rules)
and [CI guidance](../docs/ci-validation.md#documentation-only-changes)
distinguish this outcome from full hosted qualification. No release change.

## Verification

- Reviewed inline. The [path selection and link check](../tools/check_docs.py)
  use Git and standard Python. Mixed edits, native fixtures, both sides of
  renames, missing comparison history and manual dispatch retain full checks.
  The link validator checks repository paths and fragments offline.
- All 48 tests in tests/ passed in a disposable Python 3.12 container with
  pytest-xdist, including [25 routing and link cases](../tests/test_docs_ci.py).
  Replayed the last seven documentation commits. A wider comparison found
  two stale fragment names. Added matching anchors to the original headings
  and rechecked all 50 affected and public guides.
- Kiro skills unavailable. CLI checks for gradual-refactoring-steps and
  unified-language-support passed without errors or warnings.
- [The CI change](https://github.com/norandom/lesscode/actions/runs/50619645767)
  at 6d04d83e passed the links job and selected all six native jobs.
  Verify that run separately from the documentation push containing this
  checkpoint. The latter must pass links with all native builds skipped.

## Storage

Home and Docker had 217 and 236 GiB free. Shared native/target used
16,294,036 KiB, .dagger 36 KiB and ~/.cache/lesscode 2,916,152 KiB before
the checks. No local Rust build. The disposable lesscode-ci-375 container
is removed after validation. Keep the small setup and test logs under
~/.cache/lesscode/ci-routing-375.
