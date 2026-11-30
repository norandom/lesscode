# Handover: task group 4 of `report-set`, the inputs of a set

Written 2026-11-30, about 09:30 Europe/Berlin (from the clock). Start the next group (5, a project
shown by counts only) from here. Spec: [tasks](specs/report-set/tasks.md),
[design](specs/report-set/design.md). Record: [R206](../docs/research/2026-11-30/01-set-inputs.md).

## What was done

- **4.1, `0146ca4`.**
  - `native/src/dashboard/set_map.rs`: `map_row(v, lens, at, custom)` turns one lens row of a page into
    metric rows: the dimension and metric by label or alternative label, three mutant metrics, and the
    tool's wordings as values. A wording without a term becomes a custom metric, with its definition from
    the notes file.
  - `native/src/step/set_inputs.rs`: `read(inputs, beside)` takes each input's `Named { name, bytes }`
    in order, tells pages, step files and the notes file apart, and gives `(Vec<Entry>, Option<Notes>)`
    for `dashboard::set_build::build`. Pages get their label, and their code comes from the run's subject.
  - Fixture `native/tests/fixtures/report_set/check.html` (kept byte for byte by `.gitattributes`).
- **4.2, `10d7d8d`.**
  - `native/src/step/set_stated.rs`: the step file in the amended format, with receipts of measure-scope
    giving the drawing and the rows of the call graph, the model part, and the refusals.
  - `set_map::stated_rows` and `StatedMetric`.
  - `dashboard::report::{Protection, Counts}` gained `Deserialize`; `check_handed::shapes` is
    `pub(super)`.
  - Fixtures `step-shared-frame.json`, `sf-before.json`, `sf-after.json`.
- **4.3, `e2948ca`.** Two inputs about one project at the same known commits with different outcomes
  are refused, with both files named. Added tests for notes at the set and at a step, a note about no
  step, and the author.
- Two exact checks against the accepted prototype's output: the page gives step 1 of
  `native/page/set-run.json`, and the step file gives step 5 of `native/page/set-six.json`.

## Deviations for the owner to accept or reverse

Those of groups 2 and 3 (`task_96_handover.md`, `task_97_handover.md`) are still open. New, as R206
lists them:

1. `map_row` and `stated_rows` are in `set_map.rs`, not `vocabulary.rs` (ceiling).
2. `map_row` takes the row as JSON and the custom definitions; no set of used terms.
3. An expected change the tool did not write, such as a handed-in "rises", is refused; the vocabulary
   has no value for it. That is a decision for the owner: add a value, or keep the refusal.
4. "do not pass" is read as the value "fail" of `test-result`.
5. A set takes one notes file; two inputs with one file name are refused.
6. A step file that states call-graph rows and names receipts is refused (the prototype dropped them).
7. Receipts are read through `beside`, given by the command; group 6 decides where a place is found.
8. A step file's rows are put in the order of the tool's report.
9. Contradictions are found only between inputs that name a commit.

## Evidence

`D:\BuildArtifacts\lesscode\report-set-group4\`:

- `4.1-clippy.log`, `4.1-budgets.json`, `4.1-nextest.log` (201 passed); `4.2-*` (219 passed);
  `4.3-clippy.log`, `4.3-budgets.json` (108 within, 7 disposed, 0 exceeded).
- `group4-nextest.log`: 618 passed, 1 skipped, in 294 s. `group4-browser.log`: 78 passed.
- `dagger-group4/`, `dagger-group4.log`: the group's Linux run (see "Current state").
- `check-reports`, `page-group4`: records of the browser checks.

## How the checks were run

As in `task_96_handover.md`, all with `$env:CARGO_TARGET_DIR='D:\BuildArtifacts\lesscode-cargo-test'`
set per command (no slip this time). Budgets:
`cargo run -q --manifest-path native\Cargo.toml -- budgets --config native/complexity-budgets.json --root native/src --out <file>`.
Linux: `dagger call evidence --source . --revision <commit> export --path <dir>`.

## Current state

- `main` is ahead of `origin/main`; nothing is pushed. Push only on the owner's word.
- Linux through Dagger on `e2948ca`: overall 0 in about 11 minutes, every check 0, 617 passed and 1 skipped, model workspace 85 passed (Windows runs one test more, as in group 3) (`dagger-group4/`).
- Untracked and not from this group: as found at the start (`git status` lists them); nothing added.
- Nothing is running. Containers: only the shared Dagger engine, which was running before; nothing removed.

## Storage

- D: 93.8 GiB free (93.9 at the start).
- `lesscode-cargo-test` 30.19 GiB, `D:\BuildArtifacts\lesscode` 5.97 GiB, of which the group's evidence
  is 0.03 GiB. Together 36.2 of 40 GiB.
- No isolated build directory was made. The evidence is kept.

## Next

1. Group 5, task 5.1: leaving names out gives back what it took; then 5.2 (names out of every step of a
   project, one number per name) and 5.3 (the last search: refused when distinctive, warned when an
   everyday word). The inputs now arrive as `Entry` values, so the names are taken out of entries or of
   the built set.
2. Open with the owner:
   - the deviations above and those of groups 2 and 3, chiefly 3 (a handed-in "rises");
   - a look at the tool's page (pictures in `report-set-group2/page-group2/pictures`);
   - whether to push.
3. Carry-over:
   - Release 2.2.0 waits for the owner's approval of the `release` environment; the agent does not
     approve it.
   - The endpoint guard (R203) follows report-set.
