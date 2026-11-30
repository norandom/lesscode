# R206: Report pages and step files are read into a set; both give the prototype's steps exactly

- Report date/time and timezone: 2026-11-30, about 09:25 Europe/Berlin
- Execution interval: 2026-11-30, about 08:49 to 09:25, from the clock (commits `0146ca4` at 09:00,
  `10d7d8d` at 09:09, `e2948ca` at 09:11, then the group's checks)
- Status: completed
- Spec: [report-set](../../../.kiro/specs/report-set/tasks.md), task group 4 (tasks 4.1 to 4.3), as amended
  and approved on 2026-11-27
- Hypothesis ID and predecessor: the set as a file, [R205](../2026-11-27/06-set-file.md); the accepted
  structure and mapping, [R202](../2026-11-27/03-report-structure-and-vocabulary.md)
- Type: exploratory (implementation against stated expectations)

## Decision

The tool reads the inputs of a set. A report page of any version becomes one refactoring, with the project
and the title from its label in the notes file. Its rows are mapped to the vocabulary's terms. A step file
states a refactoring by hand, names its metrics by term id, and may name two receipts of the scope measure.
The notes file places notes, gives the author and defines custom metrics. Read from the prototype's own
inputs, a page and a step file give the steps of the fixed sets `set-run.json` and `set-six.json`, row
for row. Group 5 (a project shown by counts only) may start. The tool still has no command that writes a
set; that is group 6.

## Hypothesis and falsification

Expected, as the amended tasks state them:

1. A report page with its label is a step with the label's project and title, and with the run's rows,
   faults, drawing, commits and outcome. Rejected if a page the accepted prototype read gives another step.
2. Every lens wording `step check` writes maps to a term; the row of three mutant counts is three metrics;
   the wordings of an expected change and of `moved` are the vocabulary's values.
3. A wording without a term is a custom metric with its definition from the notes file, and is refused
   without one. A lens that names no dimension is refused.
4. A step file's rows are marked reported and the step is not judged. Two receipts give the drawing and
   the rows of the call graph, which are measured. Unknown terms, metrics under another dimension, rows
   with both kinds of metric or neither, and parts the format does not know are refused with the file and
   the term or part named. A model's part is carried.
5. Notes stand at the set and at a step. A note about a refactoring that is not there, an input that is no
   input, and two inputs that contradict each other are refused. The author is carried, or none.
6. The existing checks pass unchanged on Windows and on Linux.

## Frozen inputs and method

- Vocabulary `.kiro/vocabulary.toml`, as bundled in the binary, unchanged by this group.
- Fixtures under `native/tests/fixtures/report_set/`:
  - `check.html`, the page lesscode 2.1.0 wrote for the renderer rework of drift-rdp, the prototype's input
    for `set-run.json`, byte for byte (SHA-256 `c1d1717b…`, as `set-run.json` records it);
  - `step-shared-frame.json`, the prototype's SharedFrame step file rewritten in the amended format: rows
    by term id, `branch-count` as `cyclomatic-complexity` (R204's correction), the custom size row with
    the definition `set-six.json` carries;
  - `sf-before.json` and `sf-after.json`, its two receipts, unchanged.

  The prototype's other four step files belong to a project shown by counts only and were not copied.
- Checks: cargo-nextest, Playwright with Chromium from `D:\BuildArtifacts\playwright`, clippy, rustfmt,
  the complexity budgets, and Dagger against Docker Desktop for Linux.

## Evidence and results

Evidence directory: `D:\BuildArtifacts\lesscode\report-set-group4\`.

| Expectation | Seen | Where |
| --- | --- | --- |
| 1. A page is the prototype's step | Held: code, the 11 metric rows, the cut-down run and the input's hash equal step 1 of `set-run.json` | test `a_page_with_its_label_is_the_step_the_prototype_made`; commit `0146ca4` |
| 2. Wordings to terms | Held for the six measured wordings and four lenses not measured; three mutant metrics; five wordings of an expected change; four values of `moved` | `dashboard::set_map` tests |
| 3. Custom metrics, unknown lenses | Held, with the file and the row in each refusal | `set_map` and `set_inputs` tests |
| 4. Step files | Held: the SharedFrame step equals step 5 of `set-six.json` in code, its 10 rows and its run with the drawing; refusals as listed | `step::set_stated` tests (9); commit `10d7d8d` |
| 5. Notes, contradictions, author | Held | `set_inputs` tests (17 in all); commit `e2948ca` |
| 6. Existing checks | Windows: nextest 618 passed, 1 skipped (577 before the group); browser 78 passed. Linux through Dagger on `e2948ca`: overall 0 in about 11 minutes, every check 0, 617 passed and 1 skipped, model workspace 85 passed (Windows runs one test more, as in group 3) | `group4-nextest.log`, `group4-browser.log`, `dagger-group4/` |

Budgets: 108 files within, 7 disposed, none exceeded (`4.3-budgets.json`). `set_map.rs` 2,711 tokens,
`set_inputs.rs` 2,362 and `set_stated.rs` 2,148, each of 2,800. `from_receipts` came to 584 tokens, over
the 560 a function may have; the rows of the call graph became a function of their own.

## Limits and interpretation

Deviations, for the owner to accept or reverse:

1. **Where the mapping lives.** `map_row` and `stated_rows` are in `dashboard/set_map.rs`, not in
   `vocabulary.rs`, which would then pass its ceiling.
2. **The signature of `map_row`.** It takes the lens row as the page's JSON, because a page of any version
   is read, and the notes file's definitions of custom metrics. It takes no set of used terms: `build`
   finds them in the rows (R205).
3. **An expected change the tool did not write is refused.** The tool writes "falls", "stays", "does not
   rise" and two sentences, all mapped. A file given to `step check --measures` may hand in "rises" or any
   words, and the vocabulary has no value for them. Such a page cannot enter a set until the owner adds a
   value to the vocabulary or the wording is changed.
4. **"do not pass" is "fail".** The tool writes "do not pass" for a test suite that fails, and the set's
   reader takes only the values of `test-result`. The design named only the wordings of an expected
   change and of `moved`.
5. **One notes file, one file name.** A set takes one notes file. Two inputs with the same file name are
   refused, because labels and the set name an input by its file name.
6. **Receipts beside stated rows of the call graph are refused.** The prototype silently dropped the
   stated rows. Now the file has to choose.
7. **Where a receipt is.** `read` takes the bytes of a file a step file names through a function the
   command gives. The command (group 6) decides where a place is found; the prototype took it relative to
   the step file's directory.
8. **The order of a step file's rows** is the order of the tool's report (size, call graph, state, local
   complexity, behaviour, protection), as a page gives them. The fixed set has that order.
9. **Contradictions are found by commits.** Two inputs about one project are compared only when they name
   a commit. Step files without commits, such as four of the prototype's, are never taken as one
   refactoring.

Other limits:

- The step file's run has the prototype's form (`"command": "stated in a step file"`). `set-six.json`
  holds that form and the page shows it.
- `check.html` is 116 KiB in the repository. drift-rdp is named in the fixed sets already.
- A step file's shapes are checked by the rule of `--measures`; its planted faults per function are taken
  as written.
- No set has been written by a command, and no set made from read inputs has been shown by a browser
  check. The steps equal those of the fixed sets, and the page shows the fixed sets.

## Tool/spec consequence and next gate

- Group 5 leaves out the names of a project shown by counts only, in the set and in its inputs' texts.
- Group 6's `step set` reads the named files, passes their names and bytes to `set_inputs::read`, and
  finds a receipt by the place a step file gives.
- The nine deviations are for the owner, with those of R204 and R205.

## COBESY check

Results first, each with its place of evidence. Two exact comparisons against the accepted prototype's
output carry the claim that the inputs are read right. The refusal of a handed-in "rises" is named as
a limit with its way out. Nothing is claimed for the command or the page.
