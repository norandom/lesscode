# R208: `step set` writes a set and its page from checked inputs; a list of function names in an accepted run's last sentence had escaped the removal of names

- Report date/time and timezone: 2026-11-30, about 11:50 Europe/Berlin
- Execution interval: 2026-11-30, about 11:20 to 11:55, from the clock (commits `1c531dc` at 11:25,
  `f03ae87` at 11:29, `0089a41` at 11:35, `ae37f51` at 11:38, then the group's checks)
- Status: completed
- Spec: [report-set](../../../.kiro/specs/report-set/tasks.md), task group 6 (tasks 6.1 to 6.4), as amended
  and approved on 2026-11-27
- Hypothesis ID and predecessor: the removal of names and the last search,
  [R207](02-counts-only.md); the inputs of a set, [R206](01-set-inputs.md)
- Type: exploratory (implementation against stated expectations)

## Decision

The tool now has the command that makes a set. `lesscode-core step set` reads every input, builds the
set, takes out the names of the projects shown by counts only, runs the last search, and only then
writes the set and, where asked, the page with the set inside. A refusal ends with exit code 3, names the
file or the part, and writes nothing. The same inputs give the same bytes. One command line gives the
three widths: across projects, one project, one refactoring.

The binary test of counts only found a leak that the tests of group 5 did not. When the tool accepts a
step, its last sentence may list the functions that no test protected before the step ("No test noticed
any fault before the step in: connect, run, …"). The removal of names treated that whole sentence as the
tool's own and left the list in. It did so in the set, and also in the copies that `step reports
--without-names-of` writes, from the day that command was added. The sentence with the list came first
(`d379cf0`, 2026-11-23 19:23), and the rule that the accepted sentence is the tool's own came with the
list of reports (`b41d903`, 20:38). The commit message of `0089a41` gives this order the wrong way round.
The list is now numbered like any text of the project, and the last search reads it. R207 carries an
amendment. Group 7 (the PDF) may start.

## Hypothesis and falsification

Expected, as the amended tasks state them:

1. 6.1: a set with markup and a script's end tag in a note is written into the page and read back
   unchanged; the same set gives the same page; pages of a run are written as before.
2. 6.2: through the binary, a set of three steps from two pages and a step file, and a set of one; an
   unfinished run, two contradicting inputs and a file in the way each end with 3 and write nothing; no
   input file differs afterwards; without `--page` no page.
3. 6.3: with a project named as counts only, none of its names is in the set or the page, and counts and
   calls are as before; a note with a distinctive name ends with 3 and names the word; a note with an
   everyday word ends with 0, writes the set and prints the warning on standard error.
4. 6.4: from the same inputs, the set across projects, one project and one refactoring, each with its
   page; a narrowed set numbers from 1 and holds none of the set's notes; a project or place that names
   nothing ends with 3 and writes nothing.
5. The existing checks pass on Windows and on Linux.

Rejected if any test above fails, or if an existing test or browser check changes.

## Frozen inputs and method

- Inputs: the fixture page `native/tests/fixtures/report_set/check.html` (drift-rdp, the display-path
  rework; its project has a function named `run`), copied as `a.html` and `b.html`, the second labelled as
  another project; the step file `step-shared-frame.json` with its two receipts. Each test copies them into
  a directory of its own under the temporary directory.
- The page: `native/page/run.html`, the page inside the binary.
- Checks: cargo-nextest, Playwright with Chromium from `D:\BuildArtifacts\playwright`, clippy, rustfmt,
  the complexity budgets, and Dagger against Docker Desktop for Linux.

## Evidence and results

Evidence directory: `D:\BuildArtifacts\lesscode\report-set-group6\`.

| Expectation | Seen | Where |
| --- | --- | --- |
| 1. The page with a set | Held: a note `<b>bold</b></script><script>alert(1)</script><!-- left open`, at the set and at a step, comes back unchanged; the page has as many script tags as a run's page; the same set gives the same page; a run's page holds no set and is refused as one | `tests/report_set_text.rs` (4); commit `1c531dc` |
| 2. `step set` | Held: three steps in the order of the inputs, the page holding the same set, inputs byte for byte unchanged, nothing written beside them; a set of one with no page; each refusal 3 with an empty output directory | `tests/report_set.rs` (7); commit `f03ae87` |
| 3. Counts only | First run failed: `connect is in the set`. Held after the fix: the set equals what the removal of names gives; no distinctive name in the set or the page; the warnings are exactly the everyday names; numbers, drawing, faults and functions keep their counts and shape; `try_gpu` in a note ends with 3 naming the word; "The first run of the tests took longer." ends with 0 and a warning | `tests/report_set_names.rs` (4), `tests/run_page_list.rs`; commit `0089a41` |
| 4. Three widths | Held, on the fixture inputs (deviation 1): across projects 3 steps, drift-rdp 2 renumbered 1 and 2 with their notes, one refactoring 1; four inputs that name nothing each 3 with nothing written | `tests/report_set_widths.rs` (3); commit `ae37f51` |
| 5. Existing checks | Windows: nextest 645 passed, 1 skipped (627 before the group, 18 new); browser 78 passed, unchanged. Linux: see below | `group6-nextest.log`, `group6-browser.log` |

Linux through Dagger on `ae37f51`: overall 0 in 543 s, every check 0, 644 passed and 1 skipped, model workspace 85 passed; Windows runs one test more, as in groups 3 to 5 (`dagger-group6/`, `dagger-group6.log`).

The page the command writes, in a browser: a set of the three fixture inputs, with a note at the set
holding `</script><script>window.bad=1</script>` and the second project shown by counts only, opened in
Chromium through Playwright. The page took the set (state "set", width "projects"), drew 3 rows, read
"withheld" for one repository, showed the note as text, and did not run its script. There were no page
errors and no requests (`page-command/look-result.json`). The browser checks of group 2 write the set into
the page from JavaScript. This is the first look at a page the tool wrote.

Budgets: 110 files within, 7 disposed, none exceeded (`6.4-budgets.json`). `step/set.rs` (new, listed
under report-set) 76 logical units and 1,557 tokens. `dashboard/names.rs` 2,558 tokens of 2,800, up from
2,303.

What was searched for other lists of names: the sentences that `step check` and `step plan` write and
the removal treats as the tool's own (`what`, `next`, `title`, the outcome detail of an accepted run).
Only the accepted sentence of `step check` names functions. The plan's sentence gives counts.

## Limits and interpretation

Deviations, for the owner to accept or reverse:

1. **The three widths are tested on the fixture inputs, not on the example's.** The task names the
   example's inputs, which task 8.1 commits. The prototype's inputs are under `D:\BuildArtifacts` and hold
   the Python project's names, and their step files are in the format from before the amendment. Task 8.1
   already asks that its check build all three widths again from the committed inputs.
2. **The fix of the accepted sentence changes `step reports --without-names-of`.** Its copies of an
   accepted report now show "function 3, function 5" where they showed the functions' names. The list of
   reports is otherwise unchanged, and so is any report whose project is not named. A report written
   before keeps what it holds. Only a new copy is numbered.
3. **A project named with `--without-names-of` that a narrowed set leaves out is passed over.** It must
   still be the project of an input, or the command refuses with the part `--without-names-of`. That way
   one command line makes all three widths of the example, with the Python project counts only.
4. **An input is never written over.** A place to write that is one of the inputs is refused, even with
   `--force`. So is one place for both the set and the page. The task does not name either case.
5. **`dashboard::text::set_of`** takes a set back out of a page and reads it with the set's reader. The
   design does not list it. The tests use it, and `step set-pdf` may.
6. **The warning does not name the project**, only the part and the word, so that it can stand in a log.
7. **"Everyday" is measured against the page without its view library.** The library's code has words
   such as `event`, which is also a function of drift-rdp. A name like that in a note is refused, though
   the word stands in the written page's library.

Other limits:

- If the page cannot be written after the set was, the set stays and the command ends with 3. Nothing
  removes it.
- `--page` without a place takes the next argument as its place when one follows. It is safest last on
  the command line or with `--page=<place>`.
- The binary tests of counts only use one fixture project, accepted. A refused run's sentences are
  rewritten as the project's text, as R207's tests showed.

## Tool/spec consequence and next gate

- Group 7: `step set-pdf`, finding a browser and driving it under a time limit (7.2 can fail).
- Task 8.1 makes the example and builds its three widths again from the committed inputs; deviation 1
  is checked there.
- The seven deviations are for the owner, with those of R204 to R207.

## COBESY check

The result comes first. The leak and its reach into an existing command stand in the decision, because
they change what was claimed before (R207, amended). Each expectation has its test and commit. The look
at the page in a browser is reported as what was seen once, not as a check that runs again.
