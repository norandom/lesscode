# Handover: task group 5 of `report-set`, a project shown by counts only

Written 2026-11-30, about 10:40 Europe/Berlin (from the clock). Start the next group (6, the command that
makes a set) from here. Spec: [tasks](specs/report-set/tasks.md), [design](specs/report-set/design.md).
Record: [R207](../docs/research/2026-11-30/02-counts-only.md).

## What was done

- **5.1, `1bd022a`.** `dashboard::names::leave_out` returns `Vec<Left { name, with }>`: each name with the
  number that stands for it ("file 2", "function 1"). `step reports` ignores it and writes as before.
- **5.2, `d1f2370`.**
  - `Names::of(&[&Value])` numbers the names of several runs together; `Names::apply` takes them out of
    one run; `leave_out` is that for one run.
  - New `native/src/dashboard/set_names.rs`: `without_names(set, project name) -> Result<Vec<String>,
    Refused>`. It removes repository and branch from the code and from the run's subject and marks the
    code withheld. A measured row's source is a command: the tool's keeps its words without files, the
    project's becomes "a command of the project, left out". The project gets `name: None`,
    `counts_only: true`.
  - Budget entry for `dashboard/set_names.rs` under report-set.
- **5.3, `077acf2`.** `names_in(set, project id, names, page) -> Vec<Found { place, word, everyday }>` and
  `last_search(...) -> Result<Vec<Found>, Refused>` (refuses at the first distinctive name, gives back
  everyday ones as warnings). `names.rs` walks the project's texts of a run in one place
  (`project_texts`), used by the rewrite and by `texts_of`; `stands_in` is the whole-word test.
- The 5.1 gate condition (numbers of two runs of one project cannot be made to agree) did not occur.

## Deviations for the owner to accept or reverse

Those of groups 2 to 4 (`task_96` to `task_98`) are still open. New, as R207 lists them:

1. What a person wrote (title, outcome source, detail, custom metric, reported source, notes) is searched,
   not rewritten: the function `path` would turn "Display path" into "Display function 47".
2. A command of the project is known by evidence "measured" and a source not of the tool.
3. The tool of a step is the one its run names, else the set's.
4. `without_names` refuses a project it does not have (returns a result).
5. `names_in` takes the project's id.
6. "Everyday" is measured against the whole page text, script included (`draw`, `height`, `width`).
7. The last search stops at the first distinctive name.

## Evidence

`D:\BuildArtifacts\lesscode\report-set-group5\`:

- `5.1-*` (list 4 passed, reports 12 passed, browser 78 passed, clippy, budgets), `5.2-*` (nextest 622
  passed, 1 skipped), `5.3-clippy.log`, `5.3-budgets.json` (109 within, 7 disposed, 0 exceeded).
- `group5-nextest.log`: 627 passed, 1 skipped, in 194 s. `group5-browser.log`: 78 passed.
- `dagger-group5/`, `dagger-group5.log`: the group's Linux run (see "Current state").
- `check-reports`, `page-5.1`, `page-group5`: records of the browser checks.

## How the checks were run

As in `task_96_handover.md`, with `$env:CARGO_TARGET_DIR='D:\BuildArtifacts\lesscode-cargo-test'` per
command. The directory named by `LESSCODE_CHECK_REPORTS` must exist before `run_page_check` runs (the
first try of 5.1 failed for that alone). Budgets:
`cargo run -q --manifest-path native\Cargo.toml -- budgets --config native/complexity-budgets.json --root native/src --out <file>`.
Linux: `dagger call evidence --source . --revision <commit> export --path <dir>`.

## Current state

- `main` is ahead of `origin/main`; nothing is pushed. Push only on the owner's word.
- Linux through Dagger on `077acf2`: overall 0 in 412 s, every check 0, 626 passed and 1 skipped, model
  workspace 85 passed (Windows runs one test more, as in groups 3 and 4) (`dagger-group5/`).
- Untracked and not from this group: as found at the start (`git status` lists them); nothing added.
- Nothing is running. Containers: only the shared Dagger engine, which was running before; nothing removed.

## Storage

- D: 93.5 GiB free (93.8 at the start).
- `lesscode-cargo-test` 30.41 GiB, `D:\BuildArtifacts\lesscode` 6.02 GiB, of which the group's evidence is
  0.05 GiB. Together 36.4 of 40 GiB.
- No isolated build directory was made. The evidence is kept.

## Next

1. Group 6, task 6.1: the page written with a set inside it (`dashboard::text`), then 6.2 `step set`, 6.3
   counts only through the command (`without_names`, then `last_search` with the page in the binary;
   exit 3 on a refusal, warnings on standard error), 6.4 the narrowed sets.
2. Open with the owner:
   - the deviations above and those of groups 2 to 4, chiefly R206's 3 (a handed-in "rises") and R207's 1
     (person's texts searched, not rewritten);
   - a look at the tool's page (pictures in `report-set-group2/page-group2/pictures`);
   - whether to push.
3. Carry-over:
   - Release 2.2.0 waits for the owner's approval of the `release` environment; the agent does not
     approve it.
   - The endpoint guard (R203) follows report-set.
