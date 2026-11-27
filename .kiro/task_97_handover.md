# Handover: task group 3 of `report-set`, the set as a file

Written 2026-11-27, about 15:45 Europe/Berlin (from the clock, checked against `Get-Date`). Start
the next group (4, the inputs of a set) from here. Spec: [tasks](specs/report-set/tasks.md),
[design](specs/report-set/design.md). Record: [R205](../docs/research/2026-11-27/06-set-file.md).

## What was done

- **`bef3fac`.** The guide optimiser's lock (`model/Cargo.lock`) gains the core's `toml_edit` dependency
  line, at the locked 0.25.19; 2.0 had left it out. No package changed.
- **3.1, `4280881`.** `native/src/dashboard/set.rs`: the set's types at format version 1 and `write`
  (same set, same bytes). `native/src/dashboard/set_read.rs`: the one reader and its refusals, each
  naming the part. The four fixed sets of `native/page/` are read and written again unchanged. Before
  that, three of them were corrected: the mutants-killed row's result `null` now says "not judged".
- **3.2, `1058a4a`.** `native/src/dashboard/set_build.rs`: `build(entries, notes, narrow, tool)`. Steps
  stay in input order, numbered from 1, every dimension gets rows or "not measured", the run is cut
  down, "as of" is the newest run's end, narrowing works by project, by place or both.
  `vocabulary.rs` gained `Vocabulary::carried`, `sha256` (over LF text) and `REPORT_TOPIC`.

## Deviations for the owner to accept or reverse

Those of group 2 (`task_96_handover.md`) are still open. New:

1. `build` takes `Entry`, `Notes` and `Narrow`, defined in `dashboard`. The design's `StepInput` held
   `step`'s `StepFile`, which the dashboard may not name (R201's border test).
2. The vocabulary's hash in a set is taken over its text with LF line ends, so CRLF checkouts give the
   same set.
3. The reader is `set_read.rs`, split from `set.rs` under the 2,800-token ceiling.
4. The fixed sets' mutants-killed rows were corrected from `null` to "not judged".

## Evidence

`D:\BuildArtifacts\lesscode\report-set-group3\`:

- `3.1-nextest.log` (570 passed, 1 skipped), `3.1-browser.log` (78), `3.1-clippy.log`,
  `3.1-budgets.json`; `3.1-first.log` (the reader's first eight tests, passing).
- `3.2-clippy.log`, `3.2-budgets.json` (105 within, 7 disposed, 0 exceeded).
- `group3-nextest.log`: 577 passed, 1 failed, 1 skipped. The failure,
  `step_protect::begin_gives_the_base_run_and_the_check_their_own_figures`, is a timing figure
  ("0 s" read "1 s") under load; rerun alone it passed in 0.79 s (not logged to a file).
  `group3-browser.log`: 78 passed.
- `dagger-group3/`, `dagger-group3.log`: the group's Linux run (see "Current state").
- `page-3.1`, `page-group3`, `check-reports`: records of the browser checks.

## How the checks were run

As in `task_96_handover.md`, with one slip: the timing rerun and the eight `set_build` tests ran with the
global `CARGO_TARGET_DIR` (`D:\BuildArtifacts\cargo-target`), not `lesscode-cargo-test`. Both rebuilt
the current source. Set `$env:CARGO_TARGET_DIR='D:\BuildArtifacts\lesscode-cargo-test'` per command.

## Current state

- `main` is ahead of `origin/main`; nothing is pushed. Push only on the owner's word.
- Linux, the group's run through Dagger on `1058a4a`: overall 0 in 470 s, every check 0, 577 passed and
  1 skipped, model workspace 85 passed (`dagger-group3/`).
- Untracked and not from this group: `native/adapters/java/lesscode/`,
  `native/budget-report.json.sha256`. Left as found.
- Nothing is running.

## Storage

- D: 98.1 GiB free (group 2 ended at 103.2).
- `lesscode-cargo-test` 30.03 GiB, `D:\BuildArtifacts\lesscode` 5.94 GiB, of which the group's evidence
  is 0.05 GiB. Together 36.0 of 40 GiB.
- The shared `D:\BuildArtifacts\cargo-target` holds 643 fingerprint directories of `lesscode-core`, most
  from before this group. It is shared, so it was not cleaned.
- No isolated build directory was made. The evidence is kept.

## Next

1. Group 4, task 4.1: a report page as an input, with its label from the notes file, turned into an
   `Entry`; then a step file stated by hand (4.2) and the notes file with inputs that contradict each
   other (4.3).
2. Open with the owner:
   - the deviations above and those of group 2;
   - a look at the tool's page (pictures in `report-set-group2/page-group2/pictures`);
   - whether to push.
3. Carry-over:
   - Release 2.2.0 waits for the owner's approval of the `release` environment; the agent does not
     approve it.
   - The endpoint guard (R203) follows report-set.
