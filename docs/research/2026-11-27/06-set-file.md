# R205: The report set is a file the tool reads and builds; three fixed sets were refused at first, and corrected

- Report date/time and timezone: 2026-11-27, about 15:45 Europe/Berlin
- Execution interval: 2026-11-27, about 14:55 to 15:44, from the clock (commits `bef3fac` to `1058a4a`,
  then the Linux run)
- Status: completed
- Spec: [report-set](../../../.kiro/specs/report-set/tasks.md), task group 3 (tasks 3.1 and 3.2), as amended
  and approved on 2026-11-27
- Hypothesis ID and predecessor: the page of the set, [R204](05-set-page.md); the accepted structure,
  [R202](03-report-structure-and-vocabulary.md)
- Type: exploratory (implementation against stated expectations)

## Decision

The report set of format version 1 is a type of the tool. One reader checks it and names the part it
refuses. `build` makes a set from inputs that are already read and gives the same bytes for the same
inputs. From the inputs of the four fixed sets it builds them again at the three widths. Group 4 (reading
report pages and step files as the inputs of a set) may start. The tool has no command that writes a set
yet; that is group 6.

## Hypothesis and falsification

Expected, as the amended tasks state them:

1. The four fixed sets of group 2 (`native/page/set-{six,project,run,model}.json`) are read and written
   again as the same set. Rejected if a fixed set has to change for a reason other than a fault in it.
2. The reader refuses each broken part named in task 3.1 and names that part.
3. `build` puts the steps in the order the inputs were named and numbers them from 1. It gives every
   dimension metric rows or one row "not measured". A refused step enters like any other. It reads no
   clock, and the same inputs give the same bytes.
4. The set carries the terms of the report's topic, the groups and dimensions, the metrics used and the
   terms of the drawings. A narrowed set numbers from 1, leaves out the notes about the whole set, and
   refuses a name that matches nothing.
5. The existing checks pass unchanged on Windows and on Linux.

## Frozen inputs and method

- Vocabulary `.kiro/vocabulary.toml`, as bundled in the binary by task 2.0, unchanged by this group.
- Fixed sets `native/page/set-*.json` from R204, corrected once (below).
- Checks: cargo-nextest, Playwright with Chromium from `D:\BuildArtifacts\playwright`, clippy, rustfmt,
  the complexity budgets, and Dagger against Docker Desktop for Linux.

## Evidence and results

Evidence directory: `D:\BuildArtifacts\lesscode\report-set-group3\`.

| Expectation | Seen | Where |
| --- | --- | --- |
| 1. Fixed sets read unchanged | Held after one correction: three of four were refused first (no log of the refusal was kept) | message of commit `4280881`; test `the_fixed_sets_are_read_unchanged_and_written_again_as_the_same_set` |
| 2. Refusals name the part | Held: seven tests cover the refusals of task 3.1, grouped by part (format version, head, step, dimensions, rows, withheld code and endpoint verdict, the vocabulary's groups) | `3.1-nextest.log` |
| 3. Order, every dimension, refused step, no clock | Held | `dashboard::set_build` tests (8); commit `1058a4a` |
| 4. Carried terms, narrowing | Held; the three widths from the set-six inputs equal set-six, set-project and set-run | same tests |
| 5. Existing checks | Windows: nextest 577 of 578 passed, 1 skipped; the one failure is a timing figure, passed alone; browser 78 passed. Linux through Dagger on `1058a4a`: overall 0 in 470 s, every check 0, 577 passed and 1 skipped, model workspace 85 passed | `group3-nextest.log`, `group3-browser.log`, `dagger-group3/` |

Budgets: 105 files within, 7 disposed, none exceeded. `set.rs` 1,041 tokens, `set_read.rs` 2,630 and
`set_build.rs` 2,071 of 2,800 (`3.2-budgets.json`).

The correction of the fixed sets: three of them gave the mutants-killed row the result `null`, where
the values of the result stand, and no expected change. The vocabulary calls that case "not judged",
so the reader refused them. The three rows now say "not judged". The page's counts did not change,
because the page had counted a `null` result as "unchanged or not judged" already. The fault was in the
fixed sets as group 2 made them, not in the format.

The one Windows failure:
`step_protect::begin_gives_the_base_run_and_the_check_their_own_figures` expects the check to be
estimated at "about 0 s" and read "1 s". The figure comes from the plan's measured times, and the full
suite ran 578 tests at once. Alone it passed in 0.79 s. The group did not touch `step`.

## Limits and interpretation

- **Deviation, signature of `build`.** The design gives
  `build(inputs: Vec<StepInput>, notes: Vec<PlacedNote>, tool: Tool)`, where `StepInput` holds a
  `Snapshot` or a `StepFile`. `StepFile` belongs to `step`, and the module border kept by R201 forbids
  the dashboard to name `step`. So `build` takes `Entry` (one refactoring as its input gives it),
  `Notes` and `Narrow`, all in `dashboard`. Group 4 turns pages and step files into entries.
- **Deviation, the vocabulary's hash.** The set's `vocabulary.sha256` is taken over the text with LF
  line ends. A checkout with CRLF line ends would otherwise give another hash and another set.
- **Deviation, the reader in its own file.** `set.rs` and the reader together passed the token ceiling
  of 2,800, so the reader is `set_read.rs`.
- **Correction of earlier records.** R204, `task_96_handover.md` and the notes in `spec.json` give
  times of about 14:30 to 18:10. The commits are from 13:44 (`387b765`) to 14:53 (`9f837a6`), +01:00.
  The commit times are the ones to trust. R204 carries an amendment.
- Two reruns of this group, the timing test and the eight `set_build` tests, were built in the shared
  `D:\BuildArtifacts\cargo-target`, not in `lesscode-cargo-test`. Both compiled the current source, so
  they test it.
- No set is written by the tool yet, and no set made by `build` has been shown on the page by a browser
  check. The fixed sets equal its output byte for byte, and the page shows the fixed sets.

## Tool/spec consequence and next gate

- Group 4 reads a report page and a step file into an `Entry`, with the label from the notes file.
- The three deviations are for the owner to accept or reverse, with those of R204.

## COBESY check

Results first, with each number's place of evidence. The refusal of the fixed sets, the one failing
test and the wrong times of the earlier records are named with what was done. Nothing beyond the format
and its builder is claimed.
