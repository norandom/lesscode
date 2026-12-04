# Handover: `report-set` task 2.5 and the owner's open points of group 9

Written 2026-12-01, about 18:20 Europe/Berlin (work from about 17:35). Start the next session from here.
Spec: [tasks](specs/report-set/tasks.md), [design](specs/report-set/design.md). Records:
[R212](../docs/research/2026-12-01/01-page-refuses-unknown-parts.md), and a dated amendment to
[R211](../docs/research/2026-11-30/06-gate-on-the-tool.md).

## What was done

- **Linux through Dagger on `df15556`** (group 9): overall 0 in 859 s, 662 passed, 1 skipped, model
  workspace 85. Recorded as an amendment to R211 (`c4c8ff9`).
- **Decision 5, the report lists with leaked names:** none holds one. `step reports` wrote 20 list
  directories, all under `D:\BuildArtifacts\lesscode\` (`report-set-group2` to `group9\check-reports\`,
  `run-dashboard\reports-g7` and `reports-g9`); ten with `--without-names-of`, six of them before
  `0089a41`. All list only the fixture project `repo`, and no copy holds the sentence "No test noticed any
  fault before the step in:", where the names leaked. Nothing deleted. In the R211 amendment.
- **Decision 1, the page refuses unknown parts:**
  - `89c08d5`: design amended (State Management of the page) and task 2.5 added, on the owner's decision.
  - `2bd6e40`: task 2.5. `checkSet` in `native/page/run.html` takes `HEAD` and `STEP`, the lists of
    `dashboard::set_read`, and refuses an unknown part with the reader's words; a unit test keeps the
    lists equal; `set.spec.mjs` has two more wrong files and a test of a set written in. The example's
    three pages were made again (sets unchanged). `docs/report-set.md` says what the page checks and
    what only `step set` checks. *(Corrected 2026-12-04: the command that reads a set is
    `step set-pdf`; the docs now say so, see R212's amendment.)*
  - Records commit: R212, the index, the R211 forward note, the evidence link under task 2.5, this file.

## Evidence

`D:\BuildArtifacts\lesscode\report-set-2.5\` (0.04 GiB): `nextest.log` (663 passed, 1 skipped),
`check-reports.log` (12), `browser.log` (79 passed), `browser-old-page.log` (the two new checks fail on
the page of `89c08d5`), `budgets.json` (112 within, 7 disposed, none exceeded), `clippy.log`,
`dagger\` and `dagger.log` (on `2bd6e40`: overall 0 in 403 s, 662 passed, 1 skipped, model 85).
`D:\BuildArtifacts\lesscode\report-set-group9\dagger-group9\` and `dagger-group9-run2.log` (on `df15556`).
The scan of the lists: session scratchpad `scan-lists.ps1` (not kept; the result is in R211).

## Current state

- `main` is ahead of `origin/main`; nothing is pushed (owner: not yet).
- Task 2.5 ticked. Task 9 still open: its checkbox waits for the owner's look.
- Containers: only the shared Dagger engine `dagger-engine-v0.21.11`, started with Docker Desktop this
  session and left running, as in earlier groups. No image, volume or network of this work.
- Untracked files: as found at the start, none from this work.

## Still open with the owner

1. G8: look at the nine PDFs in `D:\BuildArtifacts\lesscode\report-set-group9\out\look\` and read the
   printed example for drawings or table rows cut across two sheets; then tick task 9. Task 2.5 changes
   no printed part.
2. Push, when the owner says so (format check and lints pass; Dagger passes on `2bd6e40`).
3. Carry-over: release 2.2.0 waits for the owner's approval of the `release` environment; the endpoint
   guard (R203) follows report-set.

## Storage

D: 92.4 GiB free. `lesscode-cargo-test` 31.1 GiB, `D:\BuildArtifacts\lesscode` 6.2 GiB (this work's
evidence 0.04 GiB). Together under 40 GiB. No isolated build directory was made.

## How the checks were run

As in `task_96_handover.md`, with `$env:CARGO_TARGET_DIR='D:\BuildArtifacts\lesscode-cargo-test'`. Budgets:
`lesscode-core budgets --config native/complexity-budgets.json --root native/src --out <file>`. Linux:
`dagger call evidence --source . --revision <sha> export --path <dir>` (the source is the working tree
at the moment of the call). To write an older page for a check, use `git restore --source=<sha> <file>`,
not `Set-Content`, which joins the lines.
