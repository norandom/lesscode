# Handover: task group 8 of `report-set`, the example and the documentation

Written 2026-11-30, about 13:50 Europe/Berlin (from the clock). Start the next group (9, the gate's
expectations on the tool itself) from here. Spec: [tasks](specs/report-set/tasks.md),
[design](specs/report-set/design.md). Record: [R210](../docs/research/2026-11-30/05-example-and-docs.md).

## What was done

- **8.1, `5528602`.** The example in `docs/examples/report-set/`:
  - inputs: five step files in the amended format, the six receipts four of them name, `check.html`
    (the fixture page) and `notes.json`;
  - `set.json`/`.html` across projects, `drift-rdp.json`/`.html`, `display-path.json`/`.html`;
  - `README.md`, with the commands that make it again;
  - `native/tests/report_set_example.rs` (2 tests): all three made again from the inputs and compared
    byte for byte, the tool's version aside; the six titles; no `python-finance` or old placeholder
    name in a set or page;
  - the real-browser test of `report_set_pdf.rs` prints the example's `set.json`;
  - `.dagger/main.go` takes `docs/examples/report-set` in; `.gitattributes` keeps its bytes (`-text`).
  - Settled from sources: 7.5% is the lifecycle monitors', 9.8% the report envelope's (R87);
    `SharedFrame` has 12 calls at the accepted commit `e02154e` (11 was the refused `18c9043`); its
    tokens are 4,495 to 4,552 (R173).
- **8.2, `d058adb`.** A section in `docs/steps.md` ("Several refactorings in one report"), and
  `docs/report-set.md` with the three formats and the rule for names. Every command of the section was
  run as written in a copy of the example, the load in the page through Playwright.
- **The group's record** (this commit): R210, amendments to R173 and R199, the index, `spec.json`.

## Deviations for the owner to accept or reverse

Those of groups 2 to 7 (`task_96` to `task_101`) are still open. New, as R210 lists them:

1. Two custom metrics in the example, not three: `SharedFrame`'s size is `token-count`.
2. The custom metrics' definitions stand in the step files, not in the notes file.
3. The check is a test file of its own, not part of `report_set.rs` / `report_set_vocabulary.rs`.
4. The tool's version is not compared.
5. The Python project is called `python-finance` in the committed step files.
6. The recorded run of 7.4 still prints `set-six.json`; the automated test prints the example.
7. Three numbers differ from the progress report's table, each from its source.
8. The section's commands are written in full on one line, and write `my-*.json` beside the example.
9. Dagger's source includes `docs/examples/report-set`.

## Open finding: a stop that took longer

In the first full Windows run, `a_real_browser_on_a_page_that_never_finishes_is_stopped_and_nothing_of_it_is_left`
failed: one Edge process 10 s after the stop. Not repeated in the second full run or in 20 runs under CPU
load. Keyed by number and start time, every child of Edge ended within 5 s of the main process; no escape is
shown. The owner decides: (a) leave it; (b) wait longer in the test; (c) stop through a Windows job object in
`adapters::driver::process` (new direct dependency `windows-sys`, unsafe code, affects every mutation run).
The monitor scripts and logs are in `D:\BuildArtifacts\lesscode\report-set-group8\stop-monitor\`.

## Evidence

`D:\BuildArtifacts\lesscode\report-set-group8\`:

- `8.1-fmt.log`, `8.1-clippy.log`, `8.1-nextest.log` (662 passed, 1 failed, 1 skipped),
  `8.1-nextest-2.log` (663 passed, 1 skipped).
- `group8-browser.log` and `page-group8\` (78 passed); `check-reports\` (the reports the browser checks
  read, written by `run_page_check` and `run_page_list` with `LESSCODE_CHECK_REPORTS`).
- `group8-budgets.json` (112 within, 7 disposed, none exceeded).
- `dagger-group8\` and `dagger-group8.log` (on `d058adb`).
- `stop-monitor\`: the monitor, the load scripts and their logs.

## How the checks were run

As in `task_96_handover.md`, with `$env:CARGO_TARGET_DIR='D:\BuildArtifacts\lesscode-cargo-test'`.

- The browser checks need `LESSCODE_PAGE_CHECK_OUT` (a directory under `D:\BuildArtifacts`),
  `PLAYWRIGHT_BROWSERS_PATH='D:\BuildArtifacts\playwright'`, and, for the five checks of the list and of
  the fixture reports, `LESSCODE_CHECK_REPORTS` naming a directory that `cargo nextest run --test
  run_page_check --test run_page_list` filled with the same variable set. Without it those five skip.
- The example is made again with the commands in `docs/examples/report-set/README.md`. A change of the
  page, the reader or the vocabulary makes `report_set_example` fail until it is.
- Linux: `dagger call evidence --source . --revision <sha> export --path <dir>`.

## Current state

- `main` is ahead of `origin/main`; nothing is pushed. Push only on the owner's word.
- Linux through Dagger on `d058adb`: overall 0 in 517 s, every check 0, 662 passed and 1 skipped (the two real-browser tests pass without a browser, as skipped inside), model workspace 85 passed.
- Containers: only the shared Dagger engine. No image, volume or network of this group.
- Untracked and not from this group: as found at the start; nothing added.

## Storage

- D: 92.4 GiB free (92.8 at the start).
- `lesscode-cargo-test` 31.1 GiB, `D:\BuildArtifacts\lesscode` 6.1 GiB, of which
  this group's evidence is 0.03 GiB. Together under 40 GiB.
- No isolated build directory was made. The session's scratch copies are in its own temporary directory.

## Next

1. Group 9: the gate's start script with the tool's commands on the example; the names of the Python
   project read afresh from the owner's private page and searched in the set, the page and both PDFs; the
   three PDFs of the example on Windows and Linux beside the prototype's three of R202, shown to the owner;
   a person reads the printed example for cut drawings or rows; all suites through Dagger.
2. Open with the owner:
   - the deviations above and those of groups 2 to 7;
   - the stop that took longer (a, b or c);
   - the leak of names before `0089a41` (task_100);
   - a look at the example's page (`docs/examples/report-set/set.html`) and its PDF;
   - whether to push.
3. Carry-over:
   - Release 2.2.0 waits for the owner's approval of the `release` environment.
   - The endpoint guard (R203) follows report-set.
