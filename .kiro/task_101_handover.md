# Handover: task group 7 of `report-set`, the PDF by command

Written 2026-11-30, about 12:40 Europe/Berlin (from the clock). Start the next group (8, the example and
the documentation) from here. Spec: [tasks](specs/report-set/tasks.md), [design](specs/report-set/design.md).
Record: [R209](../docs/research/2026-11-30/04-set-pdf.md).

## What was done

- **7.1, `ad326ed`.** `dashboard::pdf::find`. It looks at the path given with `--browser`, then
  `LESSCODE_BROWSER`, then `chrome`, `google-chrome`, `chromium`, `chromium-browser`, `msedge` and
  `microsoft-edge` on the search path, then on Windows the usual places below `ProgramFiles`,
  `ProgramFiles(x86)` and `LOCALAPPDATA`. A path given or named is the only one tried. `NotMade::NoBrowser`
  lists what was looked for.
- **7.2, `68df87e`.** `dashboard::pdf::print`:
  - The browser runs headless through `adapters::driver::process::run`, which stops the process tree at
    the limit.
  - A directory `.<pdf name>.print-<pid>` beside the PDF's place holds the profile and the print, and is
    removed in every case.
  - The PDF is moved into place only when whole (`%PDF` … `%%EOF`).
  - The stand-in browser is `native/examples/stand_in_browser.rs`. Its file name says what it does
    (`writes`, `broken`, `nothing`, `hangs`).
- **7.3, `4113784`.** `native/src/step/set_pdf.rs`:
  - `lesscode-core step set-pdf <set> --out <pdf> [--browser] [--seconds 60] [--force]`.
  - Exit 0 written, 3 refused or in the way, 2 no browser or no PDF.
  - The page is written into `.<pdf name>.page-<pid>` beside the PDF and removed.
- **7.4, `a973874`.**
  - Two real-browser tests: the set of six printed, and a never-ending page stopped with no process left.
  - The browser's last output line goes into `NotPrinted`.
  - The recorded run is in `docs/experiments/report-set/pdf/` (`run.ps1`, compose, Dockerfile,
    `page-record.mjs`).
  - Tasks 7.1 to 7.4 and group 7 are marked done.

Tests: `dashboard::pdf` unit tests (6), `tests/report_set_pdf.rs` (10, two of them with a real browser).

## Deviations for the owner to accept or reverse

Those of groups 2 to 6 (`task_96` to `task_100`) are still open. New, as R209 lists them:

1. The browser's directory stands beside the PDF's place, not in the working directory.
2. Two extra switches: `--disable-background-networking`, `--disable-component-update`.
3. A whole PDF is taken whatever the browser's exit code.
4. The browser's last line of output is in the message.
5. The PDF's text is checked by poppler in the recorded run, not in the Rust test.
6. The real browsers print `native/page/set-six.json`, not the example's set (comes with 8.1).
7. "The folded table" has nothing to show: no set page has a folded part.

## Evidence

`D:\BuildArtifacts\lesscode\report-set-group7\`:

- `7.1-*` to `7.4-*`: nextest, clippy and budgets per task.
- `7.4\result.json`: both real browsers. The text and info of both PDFs, the page record. Attempts 1
  and 2 are kept with their causes (vocabulary not mounted; Chromium as root without `--no-sandbox`).
- `7.4-other-sets\`: the page records of set-run, set-model and set-project (no folded parts).
- `group7-nextest.log` (661 passed, 1 skipped), `group7-browser.log` (78 passed), `group7-budgets.json`.
- `dagger-7.2\` (tree of 7.2), `dagger-group7\` and `dagger-group7.log` (on `a973874`).

## How the checks were run

As in `task_96_handover.md`, with `$env:CARGO_TARGET_DIR='D:\BuildArtifacts\lesscode-cargo-test'`.

- `nextest --test report_set_pdf` alone needs `cargo build --examples` first, because the stand-in is an
  example. The full run builds it.
- The 7.4 record:
  `pwsh docs/experiments/report-set/pdf/run.ps1 -Out <new dir> -Core <lesscode-core.exe>`, with
  `PLAYWRIGHT_BROWSERS_PATH` set. It ends with `docker compose down --volumes --rmi local`.
- Linux: `dagger call evidence --source . --revision <sha> export --path <dir>`. The source is the working
  tree at the moment of the call, not the revision named.

## Current state

- `main` is ahead of `origin/main`; nothing is pushed. Push only on the owner's word.
- Linux through Dagger on `a973874`: overall 0 in 542 s, 660 passed and 1 skipped, model workspace 85.
- Containers: only the shared Dagger engine, running before. The pulled `rust:1.98.1-bookworm` was
  removed; the compose project's image, volumes and network were removed. Docker's build cache keeps the
  layers of the print image (Debian, Chromium); it is shared and was not pruned.
- Untracked and not from this group: as found at the start; nothing added.

## Storage

- D: 92.9 GiB free (93.0 at the start).
- `lesscode-cargo-test` about 31 GiB, `D:\BuildArtifacts\lesscode` about 6.1 GiB, of which this group's
  evidence is 0.03 GiB. Together under 40 GiB.
- No isolated build directory was made. The evidence is kept.

## Next

1. Group 8:
   - 8.1, the example: inputs, set, page, three widths, and its PDF;
   - 8.2, the documentation. It must name the browsers, `--browser` and `LESSCODE_BROWSER` (Requirement
     7.4), and say that Chromium as root in a container needs `--no-sandbox` from the container.
2. Open with the owner:
   - the deviations above and those of groups 2 to 6;
   - the leak of names before `0089a41` (task_100);
   - a look at the tool's page and at a PDF (`7.4\set-six-windows.pdf`);
   - whether to push.
3. Carry-over:
   - Release 2.2.0 waits for the owner's approval of the `release` environment.
   - The endpoint guard (R203) follows report-set.
