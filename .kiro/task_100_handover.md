# Handover: task group 6 of `report-set`, the command that makes a set

Written 2026-11-30, about 11:55 Europe/Berlin (from the clock). Start the next group (7, the PDF by
command) from here. Spec: [tasks](specs/report-set/tasks.md), [design](specs/report-set/design.md).
Record: [R208](../docs/research/2026-11-30/03-step-set.md), with an amendment to
[R207](../docs/research/2026-11-30/02-counts-only.md).

## What was done

- **6.1, `1c531dc`.**
  - `dashboard::text::set(&ReportSet)` writes the page with the set at `/*SET*/null`, every `<` as
    `\u003c`.
  - `text::set_of(page)` reads it back with the set's reader.
  - `text::own()` is the page's own text without the library.
- **6.2, `f03ae87`.** New `native/src/step/set.rs`, the command:
  - `lesscode-core step set <input>... --out <set.json> [--notes <file>] [--page [place]] [--force]`.
  - Every input is read and checked first; the set is written, then the page. Each written file is
    printed ("The set is at …").
  - Exit 3, nothing written: an input unreadable or refused, a file in the way without `--force`, a place
    that is an input (even with `--force`), one place for set and page.
  - Files a step file names (receipts) are read from that step file's directory. There is a budget entry.
- **6.3, `0089a41`.**
  - `--without-names-of <project>` runs `without_names`, then `last_search` against `text::own()`. A
    distinctive name gives 3; an everyday word gives a warning on standard error.
  - Fix in `dashboard::names`: the function list in an accepted run's last sentence is numbered, and
    `texts_of` hands it to the last search.
  - The scratch helper of the binary tests is `native/tests/set_support/`.
- **6.4, `ae37f51`.**
  - `--only-project`, `--only-step` through `set_build::Narrow`.
  - A `--without-names-of` project that the narrowing left out is passed over, but must be an input's.

Tests: `report_set_text.rs` (4), `report_set.rs` (7), `report_set_names.rs` (4), `report_set_widths.rs`
(3), and one more case in `run_page_list.rs`.

## Deviations for the owner to accept or reverse

Those of groups 2 to 5 (`task_96` to `task_99`) are still open. New, as R208 lists them:

1. The three widths are tested on the fixture inputs; the example's inputs come with 8.1.
2. The fix of the accepted sentence changes `step reports --without-names-of` for accepted reports with
   unprotected functions (numbers where the names leaked).
3. A counts-only project that a narrowing leaves out is passed over, not refused.
4. An input is never written over, even with `--force`; one place for set and page is refused.
5. `text::set_of` added (not in the design's interface).
6. The warning names the part and the word, not the project.
7. "Everyday" is judged against the page without its view library (`event` is a word of the library).

## Evidence

`D:\BuildArtifacts\lesscode\report-set-group6\`:

- `6.1-*` to `6.4-*`: nextest, clippy and budgets per task (`6.3-nextest.log` holds the run after the
  fix; the failing run's message, `connect is in the set`, is quoted in R208).
- `group6-nextest.log`: 645 passed, 1 skipped, in 141 s. `group6-browser.log`: 78 passed.
- `page-command/`: a page the command wrote, opened in Chromium through Playwright (`look.mjs`,
  `look-result.json`).
- `dagger-group6/`, `dagger-group6.log`: the group's Linux run.
- `check-reports/`, `page-group6/`: records of the browser checks.

## How the checks were run

As in `task_96_handover.md`, with `$env:CARGO_TARGET_DIR='D:\BuildArtifacts\lesscode-cargo-test'` per
command. `LESSCODE_CHECK_REPORTS` set for the full nextest run, then Playwright with
`PLAYWRIGHT_BROWSERS_PATH=D:\BuildArtifacts\playwright`. Budgets:
`cargo run -q --manifest-path native\Cargo.toml -- budgets --config native/complexity-budgets.json --root native/src --out <file>`.
Linux: `dagger call evidence --source . --revision ae37f51 export --path <dir>`.

In PowerShell, `git commit -F -` takes the message only when it is piped in (`$m | git commit -F -`).

## Current state

- `main` is ahead of `origin/main`; nothing is pushed. Push only on the owner's word.
- Linux through Dagger on `ae37f51`: overall 0 in 543 s, every check 0, 644 passed and 1 skipped, model workspace 85 passed; Windows runs one test more, as in groups 3 to 5.
- `dashboard/names.rs` is at 2,558 of 2,800 tokens. Another change there will likely need a split.
- Untracked and not from this group: as found at the start; nothing added.
- Nothing is running. Containers: only the shared Dagger engine, which was running before; nothing removed.

## Storage

- D: 93.0 GiB free (93.5 at the start).
- `lesscode-cargo-test` 30.89 GiB (+0.48), `D:\BuildArtifacts\lesscode` 6.04 GiB, of which the group's
  evidence is 0.03 GiB. Together 36.9 of 40 GiB.
- No isolated build directory was made. The evidence is kept. The look at the page also left a copy in
  this session's scratchpad (`set-look`), which is disposable.

## Next

1. Group 7, the PDF by command:
   - 7.1, finding a browser that is already there (`dashboard::pdf`);
   - 7.2, driving it under a time limit (can fail);
   - 7.3, `step set-pdf`;
   - 7.4, a real browser on Windows and on Linux.
   `text::set` writes the page that `set-pdf` prints.
2. Open with the owner:
   - the deviations above and those of groups 2 to 5;
   - that `step reports --without-names-of` leaked accepted reports' unprotected function names
     before `0089a41` (copies written before then still hold them);
   - a look at the tool's page;
   - whether to push.
3. Carry-over:
   - Release 2.2.0 waits for the owner's approval of the `release` environment.
   - The endpoint guard (R203) follows report-set.
