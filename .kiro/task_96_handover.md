# Handover: task group 2 of `report-set`, the set page

Written 2026-11-27, about 18:10 Europe/Berlin (from the clock). Start the next group (3, the set as a
file) from here. Spec: [tasks](specs/report-set/tasks.md), [design](specs/report-set/design.md), both
amended and approved on 2026-11-27. Record: [R204](../docs/research/2026-11-27/05-set-page.md). The same
day, before the group: [R203](../docs/research/2026-11-27/04-llm-iteration-and-endpoint-guard.md)
corrected the roadmap. Drift hardening was closed only for pack authoring; every model integration
iterates; the endpoint guard is a future amendment of `model-seam`, after report-set.

## What was done

- **Spec amended and approved, phase by phase:** requirements, design (decisions D10 to D14) and tasks
  (new 2.0 and 6.4). Commits `387b765` to `97ecabc`.
- **2.0, `b86a941`.** The vocabulary is inside the binary (`native/src/dashboard/vocabulary.rs`, read with
  `toml_edit`), and Dagger mounts `.kiro/vocabulary.toml`. Each of the five unchecked definitions was
  traced to the code behind it, and four were corrected. "Branches per function" became "Cyclomatic
  complexity", which the owner kept. A test fails while a `# verify` mark stands.
- **2.1, `c98f69d`.** The set mode of `native/page/run.html`, from the accepted prototype, in the
  approved shape: labels through `T` with `data-term`, marks with `data-value-of`, code, metric rows
  and model part read from the refactoring. Fixed sets `native/page/set-{six,project,run,model}.json`.
- **2.2, `9f62af4`.** Loading another set. The new check found a fault in the prototype's page: parts
  were drawn out of order after a refused file. Fixed with keys, and each loaded set is drawn afresh.
- **2.3, `b153f98`.** Paper. The `#print` address now opens folded parts (it did nothing before). The
  first sheet holds the title, head, code and summary, measured at A4 width.
- **2.4, `ba0f77a`.** Light and dark, 1,280 and 400 pixels wide, keyboard.

## Deviations for the owner to accept or reverse

1. One term added: `report-date` ("Date"), because requirement 10.1 wants the head's labels to be
   terms. The design said the spec adds none.
2. The set mode draws mutation results and state spaces with its own parts, in the vocabulary's words.
   The design named `PerFunction` and `Shapes` as shared; only `Graph` is.
3. The core's `toml_edit` is required as 0.25.17 or newer, not exactly. An exact pin would have
   lowered the guide optimiser's `toml_edit`. The core's lock holds 0.25.17.

## Evidence

`D:\BuildArtifacts\lesscode\report-set-group2\`:

- `2.0-*.log`, `2.0-budgets.json`, `2.0-lock.diff`, `verify-mark-trial.log` (the mark test failing on a
  mark).
- `dagger-2.0-first-run.log` (the optimiser's lock fault; its exported directory was removed by
  mistake), `dagger-2.0/` (overall 0).
- `make-set-fixtures.ps1`, the script of the fixed sets.
- `page-2.1` to `page-2.4`, `page-group2` (records and pictures of the browser checks).
- `group2-nextest.log`: 562 passed, 1 skipped. `group2-browser.log`: 78 passed.
- `dagger-group2/`: the group's Linux run (see "Current state").

## How the checks were run

- Rust: `$env:CARGO_TARGET_DIR='D:\BuildArtifacts\lesscode-cargo-test'`; nextest as in
  `docs/testing.md`. The global `CARGO_TARGET_DIR` points at the shared `cargo-target`, so set it per
  command.
- Browser:
  - Set `PLAYWRIGHT_BROWSERS_PATH=D:\BuildArtifacts\playwright` and `LESSCODE_PAGE_CHECK_OUT` to a
    directory under `D:\BuildArtifacts`.
  - Fill a directory named by `LESSCODE_CHECK_REPORTS` first, by running the nextest binaries
    `run_page_check` and `run_page_list` with it set. Without it, two report checks skip or fail.
  - Then run `node verification/node_modules/@playwright/test/cli.js test --config verification/playwright.config.mjs`.
- Vocabulary: `kiro-cli --project D:\Source\lesscode vocab validate` reports no findings.

## Current state

- `main` is ahead of `origin/main` (`bd77684`) by every commit of today since then. Nothing is pushed.
  Push only on the owner's word.
- Linux, the group's run through Dagger on `ba0f77a`: overall 0 in 378 s, every check 0, 561 passed and 1 skipped (`dagger-group2/`).
- Nothing is running.

## Storage

- Start of the group (15:45): D: 111.4 GiB free; lesscode's caches 28.3 GiB.
- End: D: 103.2 GiB free.
  - `lesscode-cargo-test` 29.28 GiB (+6.85, the rebuilds with `toml_edit` and the page).
  - `D:\BuildArtifacts\lesscode` 5.89 GiB, of which the group's evidence is 92 MiB.
  - Together 35.3 of 40 GiB. No isolated build directory was made.
- The group's evidence is kept (logs, records, pictures, the fixture script).

## Next

1. Group 3, task 3.1: the set's types and reader in `dashboard::set`, with the amended fields (author,
   vocabulary, code, metrics, model). The four fixed sets of `native/page/` must be read unchanged.
2. Open with the owner:
   - the three deviations above;
   - a look at the tool's page (pictures in `page-group2/pictures`);
   - whether to push.
3. Carry-over:
   - Release 2.2.0 waits for the owner's approval of the `release` environment; the agent does not
     approve it.
   - The endpoint guard (R203) follows report-set.
