# R210: The example of six refactorings is made again by the checks at three widths; the documentation says how to make a set and what its files hold; one stop of a real browser took longer than the test waits

- Report date/time and timezone: 2026-11-30, about 13:45 Europe/Berlin
- Execution interval: 2026-11-30, about 12:52 to 13:45, from the clock (commits `5528602` at 13:22,
  `d058adb` at 13:29, then the group's checks)
- Status: completed
- Spec: [report-set](../../../.kiro/specs/report-set/tasks.md), task group 8 (tasks 8.1 and 8.2), as amended
  and approved on 2026-11-27
- Hypothesis ID and predecessor: the PDF by command, [R209](04-set-pdf.md); the six refactorings of the
  progress report, [R199](../2026-11-26/03-progress-report.md), and the open points of the prototype gate,
  [R200](../2026-11-27/01-report-set-prototype-gate.md)
- Type: exploratory (implementation against stated expectations)

## Decision

The repository holds the example the requirements ask for: the six refactorings of the progress report
of 26 November as one report set, in [docs/examples/report-set](../../examples/report-set/README.md). It
holds the inputs (five step files with the receipts four of them name, the report page of the display-path
refactoring, the notes file) and the set and page at three widths: across the three projects, for drift-rdp,
and for the display-path refactoring alone. The Python project is shown by counts only, and none of its
names is in a committed file.

A new test makes all three again from the committed inputs through `step set` and fails when a set or a
page differs by one byte, the tool's version aside. Changing one number of one input makes it fail. The
real-browser test of task 7.4 now prints the example's set.

The two points R200 left open are settled from their sources, and a third came with them:

- the lifecycle monitors (7 files) are 7.5% smaller in tokens, the report envelope (6 files) 9.8%
  (R87 and its receipts);
- `SharedFrame` has 12 calls after the refactoring. The 11 of R173 and R199 is the count of the first
  commit, which the tool refused; the accepted commit made `publish` call `version()`;
- R173 reports `SharedFrame`'s size, 4,495 to 4,552 tokens, so the prototype's custom metric "tokens
  more than before" (0 to 57) is the term `token-count` in the example.

The documentation has a section in [docs/steps.md](../../steps.md) with one command for each thing a set
is made for, and [docs/report-set.md](../../report-set.md) describes the step file, the notes file and the
set for another program. Every command in the section was run as written on the example.

Found on the way: in one full run of the suite on Windows, the real-browser test of a page that never
finishes failed, with one process of Edge still there 10 s after the stop. Twenty runs of that test under
a CPU load and two full runs did not repeat it. A process that escaped the stop is not shown; one that ends
slowly under load is. The test is left as it was, for the owner (below).

Group 9 (the gate's expectations on the tool itself) may start.

## Hypothesis and falsification

Expected, as the tasks state them:

1. 8.1: one report page of the tool, five step files and a notes file give the six refactorings, with no
   name of the Python project in any committed file. Rejected if the set differs from the prototype's in
   anything but the points settled from sources, or if a name is found.
2. 8.1: a check builds the set at all three widths again from the committed inputs and each equals its
   committed file; the check of 7.4 prints the example. Rejected if the check cannot fail.
3. 8.1: R200's open points are settled from sources: which subsystem is 7.5% and which 9.8%; 11 or 12
   calls.
4. 8.2: the section has one command each for making a set, leaving names out, notes and labels, loading a
   set in the page, the PDF, and the three widths; it names the browsers and how to point at one. Every
   command gives the result the text says when run as written on the example.
5. 8.2: the formats are described so that another program can write them, with the rule for names and its
   limit said plainly.
6. The existing suites and browser checks pass on Windows and through Dagger on Linux.

## Frozen inputs and method

- The prototype's inputs, `D:\BuildArtifacts\lesscode\report-set\inputs\`: its four step files of the Python
  and drift-rdp refactorings, their receipts `e5-*` and `e6-*` (already with numbers in place of names),
  and its notes. Rewritten in the amended step-file format of R206.
- From the fixtures: `check.html` (the page of the display-path run, SHA-256 `c1d1717b…`),
  `step-shared-frame.json` and its two receipts.
- Sources of the settled numbers: R87 and
  `docs/experiments/annotation-driver/results/density-v2/python-e5-lifecycle.json` and
  `python-e6-report-envelope.json`; R173; the copies of `shared_frame.rs` at the refused and the accepted
  commit, `D:\BuildArtifacts\lesscode\run-dashboard\shared-frame\mid` and `after`, measured again with
  `deconvolute measure-scope` of this build.
- The search for names: the file names of the 13 Python files and the 216 names of functions and classes in
  them, read from the project's own checkout and from the two candidate trees (read only), searched as whole
  words in every file of the example.
- Checks: cargo-nextest, clippy, rustfmt, the complexity budgets, Playwright with Chromium from
  `D:\BuildArtifacts\playwright`, and Dagger against Docker Desktop for Linux.

## Evidence and results

Evidence directory: `D:\BuildArtifacts\lesscode\report-set-group8\`.

| Expectation | Seen | Where |
| --- | --- | --- |
| 1. The six refactorings, no name | Held. The six titles and projects as in the prototype; the numbers as in `set-six.json` except the points of 3. Of the 216 names and 13 file names, only ordinary English words are found (`state`, `entry`, `events`, `standing`, `evidence`, `refuse`, `fail`, `load`), in the page's own text, in the inputs' sources and in the drift-rdp page | test `the_example_holds_the_six_refactorings_and_no_name_of_the_python_project`; commit `5528602` |
| 2. Made again, can fail | Held: all three sets and pages equal the committed files. With one number of `step-4-batch.json` changed, the test fails; restored, it passes. Edge printed the example in 2.3 s | test `the_example_is_made_again_at_three_widths_from_its_committed_inputs`; `8.1-*.log` |
| 3. Open points | Settled: 7.5% is the lifecycle monitors (11,241 to 10,400 tokens), 9.8% the report envelope (11,132 to 10,036). `measure-scope` of this build counts 17 functions and 11 calls at the refused commit and 17 and 12 at the accepted one; the fixture's receipts equal the new measurement in names and calls | R87; `shared_frame.rs` copies |
| 4. The section, run as written | Held. In a copy of the example: the five `step set` commands end with 0, and their sets and pages equal the example's byte for byte; the narrowed sets have 3 and 1 refactorings and no set notes; a project or place that names nothing ends with 3 and writes nothing. Loading `my-drift-rdp.json` into `my-set.html` (Playwright) shows "report loaded from my-drift-rdp.json", width "project", no request. `step set-pdf` ends with 0 in 2 s (1,841,697 bytes, nothing left beside it), with 3 when the PDF is there, with 2 and the list when `LESSCODE_BROWSER` names nothing | `docs-run-*` in the session's scratch directory, removed |
| 5. The formats | Written from the reader's own rules (`set_read`, `set_inputs`, `set_stated`, `set_map`); every rule of refusal in `check` is listed | `docs/report-set.md`; commit `d058adb` |
| 6. Existing checks | Windows: nextest 663 run, 662 passed and 1 failed in the first full run (below), 663 passed in the second; browser 78 passed. Linux through Dagger on `d058adb`: overall 0 in 517 s, every check 0, 662 passed and 1 skipped, model workspace 85 passed; the two real-browser tests return at once there, as no browser is installed | `8.1-nextest.log`, `8.1-nextest-2.log`, `group8-browser.log`, `dagger-group8/` |

Budgets: 112 files within, 7 disposed, none exceeded (`group8-budgets.json`). No file under `native/src`
changed in this group.

### The stop that took longer

The first full run failed one test: `a_real_browser_on_a_page_that_never_finishes_is_stopped_and_nothing_of_it_is_left`,
"16 processes while it ran; 1 left". It had passed alone before the run, and passed in the second full run.
Minutes later no process of that test was left.

The tool stops a browser with `taskkill /PID <pid> /T /F`, which walks the tree by parent at the moment it
runs. A process started during that walk, or whose parent had already gone, could be missed. To tell an
escaped process from a slow one, a monitor logged every process whose command line names the test's
directory, its kind and its parent, every 200 ms, while the test ran 20 times beside 20 busy processes on the
24 threads:

- All 20 passed, in 12 to 41 s.
- The first two monitors keyed processes by their number. Windows gives a freed number to the next process
  soon, and the next run's Edge took some of them, so children seemed to live 35 to 99 s after their parent.
  Keyed by number and start time (12 runs), every child of Edge ended within 1.1 to 4.7 s of the main
  process. No child outlived it longer.
- Every child carries the test's directory in its command line, as the test searches it.

So the observed stop is whole, and under load the last children take up to about 5 s to go. The failure is
one process that took more than the 10 s the test waits, under the heavier load of the full suite (663 tests
and the builds of the mutation tests). Whether it would have ended by itself or had escaped the walk is not
known. The test is unchanged.

## Limits and interpretation

Deviations, for the owner to accept or reverse:

1. **Two custom metrics, not three.** The task names three. The third, "tokens more than before" of
   `SharedFrame`, is the term `token-count` now, because R173 gives both totals. The definition the
   prototype carried ("the totals before and after were not reported") was wrong.
2. **The definitions of the custom metrics stand in the step files**, as the step-file format of R206 has
   them. The notes file's `custom` part is for rows of report pages, and the example's page has none.
3. **The check is a test file of its own**, `native/tests/report_set_example.rs`, not part of
   `report_set.rs` and `report_set_vocabulary.rs` as the design's table says.
4. **The tool's version is not compared.** The committed set is compared with the running tool's version in
   place of its own, so a release does not break the check. Everything else is compared byte for byte, and
   the committed set must be as the tool writes it.
5. **The Python project is called `python-finance` in the committed step files**, and the commands give
   `--without-names-of python-finance`. That is not a name of the project; the set holds no name for it.
6. **The recorded run of 7.4** (`docs/experiments/report-set/pdf/run.ps1`) still prints `set-six.json`; it
   is that task's evidence and stays as it was. The automated real-browser test prints the example. The
   three PDFs of the example on both systems are task 9's.
7. **Three numbers differ from the progress report's table**, each from its source: the Python sizes, the
   12 calls, the token totals of `SharedFrame`. The README of the example says so.
8. **The commands of the section are written in full on one line**, so that they run alike in a shell and in
   PowerShell, and write `my-*.json` beside the example. They are long.
9. **Dagger takes `docs/examples/report-set` into its source**, because the check reads it.

Other limits:

- The page's notes about place 5 and 6 tie the notes file to the order of the inputs; a set of fewer inputs
  needs another notes file.
- The PDF's text of the example was not read in this group. Task 9 reads the three PDFs on both systems.
- The search for Python names used the names of the 13 files and their functions and classes, not the
  owner's private page, which task 9 reads.

## Tool/spec consequence and next gate

- Group 9 runs the gate's expectations on the tool with the example, makes its three PDFs on both systems
  and shows them to the owner.
- For the owner: the nine deviations, with those of R204 to R209; and the stop that took longer. Three ways
  are open: (a) leave it, as a test that can fail under heavy load; (b) let the test wait longer than 10 s,
  which weakens it; (c) stop the browser through a Windows job object, which stops what is started during
  the stop as well. (c) changes the runner every mutation run uses and needs a direct dependency on
  `windows-sys` and unsafe code.
- R173 and R199 carry amendments for the 12 calls.

## COBESY check

Results first, each with its place of evidence. The open points of R200 are answered from sources and a new
measurement, and the earlier figures are corrected by amendments, not overwritten. The one failure is told
with the experiment that tried to explain it, the artefact of that experiment, and what stays unknown. No
claim is made for the PDF's content of the example.
