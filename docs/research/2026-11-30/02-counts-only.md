# R207: A project shown by counts only loses its names across all its steps; a name left in a person's text is refused or warned

- Report date/time and timezone: 2026-11-30, about 10:30 Europe/Berlin
- Execution interval: 2026-11-30, about 09:50 to 10:40, from the clock (commits `1bd022a` at 10:07,
  `d1f2370` at 10:17, `077acf2` at 10:25, then the group's checks)
- Status: completed
- Spec: [report-set](../../../.kiro/specs/report-set/tasks.md), task group 5 (tasks 5.1 to 5.3), as amended
  and approved on 2026-11-27
- Hypothesis ID and predecessor: the inputs of a set, [R206](01-set-inputs.md); the amended criterion 3.5
  after the prototype gate, [R200](../2026-11-27/01-report-set-prototype-gate.md)
- Type: exploratory (implementation against stated expectations)

## Decision

The tool can take a project's names out of a set. The files, functions and types in the runs of all the
project's steps are numbered together, so one name has one number in every step. Counts, calls and rows of
faults per function stay. Repository and branch go, and the code is marked withheld. A command of the
project that measured a row is left out. The last search then looks for the names in what a person wrote:
a distinctive name refuses the set and names the part and the word, while a name that is also a word of the
page is a warning. Task 5.1 was marked as one that can fail, if the numbers of two runs of one project
could not be made to agree. They agree, so nothing goes back to the design. Group 6 (the command) may
start.

## Hypothesis and falsification

Expected, as the amended tasks state them:

1. The existing removal of names returns the names it replaced with their numbers. The list of reports
   writes what it wrote before. Rejected if the list's tests or browser checks change.
2. The numbers can be made to agree across two runs of one project (the condition under which 5.1 fails).
3. For a project named as counts only, no file, function or type name, source text, command or path stays
   in the set. Counts, lenses, faults per function and the drawing stay, with one number per name across
   steps. Code holds neither repository nor branch and is marked withheld.
4. A note with a distinctive name is refused with the word. "The first run of the tests took longer." is a
   warning and the set is written. A name inside a longer word is not found. A distinctive name left in a
   text of the project's step is refused.
5. The existing checks pass on Windows and on Linux.

## Frozen inputs and method

- Fixture project: drift-rdp, from `native/page/set-run.json`, the accepted prototype's one-step set. Its
  run has the function `run` in `src-tauri/src/lib.rs`. The second step of the tests is that step changed:
  the first file of the drawing removed, a function `pick_first` added, and one row made reported with a
  function's name in its source.
- The page: `native/page/run.html`, the page inside the binary.
- Checks: cargo-nextest, Playwright with Chromium from `D:\BuildArtifacts\playwright`, clippy, rustfmt,
  the complexity budgets, and Dagger against Docker Desktop for Linux.

## Evidence and results

Evidence directory: `D:\BuildArtifacts\lesscode\report-set-group5\`.

| Expectation | Seen | Where |
| --- | --- | --- |
| 1. Names given back | Held: the fixture run of the list gives back its six names, and each number is the one the run shows. List tests 4 passed, report tests 12 passed, browser 78 passed, all unchanged | test `the_removal_gives_back_each_name_with_its_number`; `5.1-*.log`; commit `1bd022a` |
| 2. Numbers agree | Held: `Names::of` numbers the union of the names of several runs; a name has one number in both steps, and no two names share one | test `one_number_per_name_across_two_steps_and_the_counts_and_calls_kept`; commit `d1f2370` |
| 3. Nothing of the project stays | Held: neither `drift-rdp`, `D:/BuildArtifacts`, `renderer-rework`, `src-tauri`, `cargo nextest`, `display_path` nor `get_frame` is in the written set; metric rows, numbers of calls and rows of faults equal; code withheld; another project untouched | `set_names` tests |
| 4. The last search | Held for each case; also a name in the last sentence of a refused run and in an input's file name is found, and the part `run` of a step and another project's step are not searched | `set_names` tests (8 in all); commit `077acf2` |
| 5. Existing checks | Windows: nextest 627 passed, 1 skipped (618 before the group); browser 78 passed. Linux through Dagger on `077acf2`: 626 passed, 1 skipped, every check 0 | `group5-nextest.log`, `group5-browser.log` |

Linux through Dagger on `077acf2`: overall 0 in 412 s, every check 0, 626 passed and 1 skipped, model
workspace 85 passed. Windows runs one test more, as in groups 3 and 4 (`dagger-group5/`).

Budgets: 109 files within, 7 disposed, none exceeded (`5.3-budgets.json`). `names.rs` 2,303 tokens and
`set_names.rs` (new, listed under report-set) 1,406, each of 2,800.

What the search finds in the fixture: of the project's names, twelve stand as whole words in the page
(`bytes`, `current`, `dimensions`, `draw`, `get`, `height`, `new`, `parse`, `path`, `run`, `version`,
`width`). The fixture's own title "Display path, 6 files" is therefore a warning, not a refusal. The run,
once its names are out, holds none of them in a text of the project.

## Limits and interpretation

Deviations, for the owner to accept or reverse:

1. **What a person wrote is searched, not rewritten.** The design has `without_names` call the removal
   per run; the task asks for "every file, function and type name" out of each step. The removal numbers
   the names in the runs. It does not rewrite the title, where an outcome is from, a row's detail, a
   custom metric, a reported source or a note, because the project's functions `path`, `new` and `run`
   would turn "Display path" into "Display function 47". The last search covers these texts. A
   distinctive name there refuses the set. An everyday word passes with a warning, which is the limit the
   owner accepted for notes in 3.5.
2. **A command of the project is known by its evidence.** A row whose evidence is "measured" has a
   command as its source (the vocabulary's definition of `evidence-source`). If that command is not the
   tool's own, it is left out ("a command of the project, left out"). The tool's own command keeps its
   words without the project's files. A reported row's source, such as "progress report of 2026-11-26",
   is the author's text and stays, under the last search.
3. **The tool of a step** is the tool named in its run, and the set's tool for a step file. The prototype
   wrote its sets as `report-set-gate`, but the tool that measured a page's rows was `lesscode-core`.
4. **`without_names` refuses a project it does not have**, and so returns a result, not a plain list.
5. **`names_in` takes the project's id**, because after the removal the project has no name.
6. **"Everyday" is measured against the page's whole text, its script included.** That is what the
   design says. `draw`, `height` and `width` are words of the script, not of its sentences. A name such as
   `width` in a note is therefore a warning.
7. **The last search stops at the first distinctive name.** A note with two such names is refused for the
   first. Once it is reworded, the second is refused.

Other limits:

- No command writes a set yet; group 6 calls `without_names` and `last_search` and prints the warnings.
- The search covers the notes of the set, the file names of all inputs, and the texts of the project's
  own steps. It does not cover the author or another project's name, as the task says.
- The tool's own sentences in a run are not searched, just as the removal does not rewrite them. A
  function named like a word of those sentences stays there and is not reported.

## Tool/spec consequence and next gate

- Group 6: `step set` with `--without-names-of <project>` calls `without_names`, then `last_search` with
  the page inside the binary, and exits 3 on a refusal or prints each warning on standard error.
- The seven deviations are for the owner, with those of R204 to R206.

## COBESY check

The results come first, each with where its evidence is. The gate condition of 5.1 is answered by a test,
not by argument. Deviation 1 changes what the task text asked for, so it stands first among the
deviations, with the example that forced it. Nothing is claimed for the command or the page.

## Amendment, 2026-11-30, about 11:50 Europe/Berlin

Expectation 3 ("nothing of the project stays") held for the names this entry lists, not for every name.
The last sentence of an accepted run is one of "the tool's own sentences" in the limits above. It lists
the functions no test protected before the step ("No test noticed any fault before the step in: connect,
run, …"), and those names stayed in the set. The fixture's run is accepted and has such a list. The test
of group 6 that checks every distinctive name through the command found it. The list is numbered since
`0089a41`, and the last search reads it. The same leak was in the copies of `step reports
--without-names-of`. See [R208](03-step-set.md). The text above is left as it was written.
