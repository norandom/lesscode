# R211: The prototype gate's expectations hold for the tool itself on the example; the page takes a set with a field it does not know, which the command refuses

- Report date/time and timezone: 2026-11-30, about 14:30 Europe/Berlin
- Execution interval: 2026-11-30, about 13:45 to 14:30, from the clock. The run recorded here went from
  14:05:32 to 14:10:47; two earlier runs of the same script were stopped by faults of the script (below)
- Status: completed, except the owner's look at the PDFs (G8), which decides
- Spec: [report-set](../../../.kiro/specs/report-set/tasks.md), task group 9, as amended and approved on
  2026-11-27; its [prototype gate](../../../.kiro/specs/report-set/prototype-gate.md)
- Hypothesis ID and predecessor: G1 to G8 of the gate, first run on a research program in
  [R200](../2026-11-27/01-report-set-prototype-gate.md); the page's look accepted in
  [R202](../2026-11-27/03-report-structure-and-vocabulary.md); the example of
  [R210](05-example-and-docs.md)
- Type: preregistered (the gate's expectations, unchanged since 2026-11-26), run on the tool

## Decision

The start script of the prototype gate was run again with `lesscode-core step set` and `step set-pdf` in
place of the research program, on the committed example. G1 to G7 hold for the tool. G8, how the PDF looks
on paper, is the owner's: the three PDFs of the example on Windows and on Linux lie beside the prototype's
three of R202 for that look.

What each kind of evidence shows, kept apart:

- **Making a set** at three widths from one report page and five step files: shown, by the tool. The three
  sets and pages equal the committed example, and the same inputs give the same bytes twice.
- **The reader**: the tool refuses eight changed copies of a set with exit 3, each naming the part.
- **Names kept out**: shown on the example and, new against R200, on the Python project's real names
  restored from the owner's private page. The control with the names left in is caught (177 names).
- **The page**, from inside and with a set handed to it: shown in a browser at all three widths.
- **The PDF by command**: shown with Edge 158 on Windows and Chromium 156 in a Debian 12 container
  without a network. No browser process is left, also after a stop at a time limit of 1 s.
- **How the PDF looks**: not judged by me. My own look at some sheets found no cut drawing or row; that
  is not the person's reading the task asks for.

One difference between the tool's two readers was found. `step set-pdf` refuses a set with a field the
format does not know, as [docs/report-set.md](../../report-set.md) says ("Every object is read
strictly"). The page, given the same file through **Load another set**, shows it. The design has the page
check only `kind`, `schema` and the required parts, so the page does what the design says, and the
document says more than the page does. The owner decides (below).

## Hypothesis and falsification

The eight expectations and their rejection conditions are in the gate file, unchanged since 2026-11-26.
Task 9 adds: the three PDFs set beside R202's (sheets, first sheet, headline numbers); a person's reading
of the printed example for drawings or rows cut across two sheets; all suites and browser checks
unchanged on Windows and through Dagger on Linux; a run that asks for no set writes none. Rejected if any
expectation fails for the tool where it held for the prototype.

## Frozen inputs and method

- lesscode at `8e652fc`. `lesscode-core` 2.2.0, a debug build of that commit (sha256 `d516d10f…`).
  Linux: the same source built in `rust:1.98.1-bookworm` into a volume.
- The example as committed: `docs/examples/report-set/inputs/` (five step files, six receipts, the report
  page `check.html`, `notes.json`).
- The names: read on 2026-11-30 from the owner's private page "Two Bowls" (an artifact of 2026-11-23),
  by the research program's `names` command: 181 names (R200's 180, and `python-finance`). The four
  receipts of the Python project were made again from that page with the real names, in a private copy
  of the inputs. Names and that copy were removed after the run; no file kept from this run holds them.
- The research program of R200 is used only as an independent checker (`names`, `receipt`, `leak`). It
  made no set, read none and printed none.
- The base for the name search: the set made by the tool from inputs 3 to 6, without the Python project.
- Browser checks: Playwright 1.64 of `verification/`, Chromium, on Windows.
- Windows: Microsoft Edge 158.0.4370.45, found by the tool. Linux: Chromium 156.0.8078.108 in
  `debian:bookworm-slim` with `poppler-utils`, through Docker Compose, no network. `pdftotext` and
  `pdftoppm` of that container read and drew the PDFs of both systems and the prototype's.
- Everything is under `D:\BuildArtifacts\lesscode\report-set-group9\`: `gate-tool.ps1` runs it,
  `out\gate.json` holds what was seen.

## Evidence and results

| # | Expectation | Result on the tool |
| --- | --- | --- |
| G1 | The report page alone gives a refactoring its metrics, faults per function, drawing, commits and outcome | **Holds.** The sixth refactoring has four of six dimensions measured (size, call graph, behaviour preservation, test strength) and two marked not measured; 27 functions, 21 with faults on both sides; 7 and 6 files, 83 and 84 calls; both commits; "Accepted". Its project and title come from the notes file's label (R200's point 1) |
| G2 | One JSON file; changed copies refused, each naming the part | **Holds.** `set.json` 204,084 bytes, equal to the committed file, and the same bytes twice. `step set-pdf` refused with exit 3 and the part named: `colour`, `schema`, `steps`, `vocabulary`, `steps[1].colour`, `steps[2].run`, a file of another kind (`schema`), a file that is not JSON. No browser was started for them. The unchanged copy reached the browser step (exit 2 with a browser that is not there) |
| G3 | No name of the Python project in the set, the page or the PDF | **Holds.** No name more often than in the base, in the three sets and pages and in the set made from the real names. That set equals the example's up to the numbering and order of the hidden names; its PDF text holds the same words. In the PDFs' text two names that are also words of the page, `run` and `fail`, stand more often than in the base. Each place was read: the verdict "lesscode did not run its check" of the two Python refactorings, a function `run` of drift-rdp, a cargo command, and the word "fail" of a legend. None is from the Python project's data. The tool itself refused a note naming a project function (exit 3, nothing written) and warned for a note with the everyday word "run" |
| G4 | The page shows the set from inside and a set handed to it; what is not a set leaves the first and says so; no address | **Holds.** The three pages open with 6, 3 and 1 refactorings and 8, 4 and 2 drawings (the renderer's 70 functions with 83 and 84 calls). A picked set and a dropped set replace the shown one; reloading shows the set written in. R200's four wrong files and a set without its vocabulary each leave the shown set and name the part. No request leaves the disk; the one address-like text is the SVG namespace. **Differs from the command:** a set with an unknown field, in its head or in a refactoring, is shown, not refused |
| G5 | A headless browser writes the PDF within 60 s, every drawing as shapes with text, no control | **Holds on both systems.** Windows: 1.4 to 2.0 s; Linux: 1.6 to 3.0 s. Every drawing's count of functions and every name along the rims is in the text; no text of a control. The set page has no folded part (R209) |
| G6 | No browser process left, also after a stop at the limit | **Holds on both systems.** None 1 s and 10 s after each of the 12 prints. Stopped at 1 s: exit 2, no PDF, nothing beside it. The real-browser tests pass on Windows (suite) and in the container (2 of 2; Chromium had 10 processes while the page that never finishes ran, none after) |
| G7 | At most 400 KiB; first screen within 2 s | **Holds.** The page across projects is 215 KiB (drift-rdp 182, display path 171). Drawn 135 to 144 ms after opening, five openings |
| G8 | How it looks on paper | **The owner's.** The nine PDFs are in `out\look\` |

### Beside the prototype's three PDFs (R202)

| Width | Sheets, tool on Windows / Linux | Sheets, prototype | Headline numbers of the tool on the prototype's first sheet |
| --- | --- | --- | --- |
| Across projects | 21 / 22 | 19 | 5 of 6; "Values measured by lesscode" was 18 of 36, is 18 of 41 |
| drift-rdp | 15 / 16 | 15 | 5 of 6; 12 of 22, is 12 of 23 |
| Display path | 10 / 10 | 10 | 6 of 6 |

All six headline numbers of each tool PDF stand on its first sheet. The first sheets have the same parts
in the same order: head, table of refactorings, six headline numbers, then bars.

What the tool prints that the prototype did not:

- the title says how many refactorings lesscode judged and how many their authors reported;
- one sentence under the headline numbers: how many values are reported and not checked by lesscode;
- the sizes of the two Python refactorings and of `SharedFrame` in tokens (R210), hence five more values
  and the two more sheets across projects;
- the vocabulary's corrections of R204: "Cyclomatic complexity" for "Branches per function", "Date" for
  "As of", a corrected definition of "Mutants not judged"; 52 terms where the prototype carried 51;
- "Notes written by hand; lesscode did not check them." above the notes;
- a part "Custom metrics of this report" where a set has one;
- `lesscode-core 2.2.0` as the writer.

What the prototype printed that the tool does not: the custom metric "tokens more than before" (now the
term `token-count`), headings of a dimension with its only metric ("Cost: size", "Safety: test suite
result pass → pass", now "Cost:"/"Safety:" with the dimension's result), and "expected: …, measured" on
each row (now "expected change: …").

### The rest of task 9

- **Suites, Windows:** 663 passed, 1 skipped (`group9-nextest.log`); the 12 tests that write the check
  reports, then 78 browser checks passed (`group9-browser.log`).
- **Suites, Linux through Dagger** on `8e652fc`: not shown. The run was started and stopped after 5
  minutes with no result when the session was paused; Docker Desktop was not running afterwards. It is to
  run again before anything is pushed. Group 9 changed no file that Dagger takes in, so the last passing
  run on `d058adb` (R210) stands for the code, not for this group.
- **A run that asks for no set writes none:** `dashboard::set::write` has one caller,
  `native/src/step/set.rs:188`, the command `step set`. The reports of `step plan` and `step check` are
  unchanged by the suites above.
- **Reading the printed example for cut drawings or rows:** for the owner. I looked at sheets 1, 2, 4
  and 5 of the Windows PDF across projects; their drawings and rows are whole.

### Three faults of the gate script, not of the tool

The first run stopped in the script's last step on a check that read a headline number from a missing
record. Playwright starts a new worker after a failed test, so the record kept in the module was lost;
each test now writes its own. The failed test was mine: it required the page to refuse a set with an
unknown field, which the design does not ask (the finding above). The second run's Linux real-browser test
failed because the container did not have the example mounted; the test reads it since task 8.1. The note
controls of that run used the committed inputs, where the tool never sees a real name, and lacked
`--force`. All three were fixed before the run recorded here.

## Limits and interpretation

- The name search is a search for 181 names of one page in one project. It shows that these names are
  out; it says nothing about a name the page never held.
- A caption that breaks at "cross-" beside its neighbour loses its last part in the extracted text on
  Linux and once on Windows; the function counts and the rim names, the gate's criterion, are all there.
- Sheet counts on Linux are one higher than on Windows for two of three widths; the fonts differ.
- The timings are of one machine at one time of day.

## Tool/spec consequence and next gate

- Task 9's evidence is recorded; the task is complete when the owner has looked at the PDFs and read the
  printed example.
- For the owner: should the page refuse a set with an unknown field, as the command does and the format
  description says? (a) Leave it, and say in `docs/report-set.md` that only the command reads strictly;
  (b) make the page refuse it, which changes the page, makes the example again and adds browser checks.
  I recommend (b): one format should have one rule, and a set that one reader refuses should not look
  valid in the other.
- The prototype gate file gets a dated amendment pointing here.

### Owner's decisions, 2026-12-01

Asked after the run, before the context was cleared:

- The page refuses a set with an unknown field, in its head and in a refactoring, as the command does
  (choice b). The design's `checkSet` and a task are to be amended before the change.
- The stop of real Edge that took longer once (R210) is left as it is; acted on only if it repeats.
- The deviations of groups 2 to 8 (`task_96` to `task_102`) are accepted as listed.
- Nothing is pushed yet.
- The report lists that `step reports --without-names-of` wrote before `0089a41` are to be found and
  listed for the owner; nothing is deleted without the owner's word.

### Amendment, 2026-12-01: Linux through Dagger, and the report lists

Written and run 2026-12-01, about 17:37 to 17:52 Europe/Berlin.

- **Suites, Linux through Dagger** on `df15556` (this entry's commit; the code is that of `8e652fc`):
  overall 0 in 859 s, every check 0; 662 run, 662 passed, 1 skipped; model workspace 85 passed. Evidence:
  `D:\BuildArtifacts\lesscode\report-set-group9\dagger-group9\` and `dagger-group9-run2.log`. The stopped
  run above stays in `dagger-group9.log`. Windows runs one test more, as in the groups before.
- **Report lists written before `0089a41`.** `step reports` wrote 20 list directories, all under
  `D:\BuildArtifacts\lesscode\`; none is in the repository or under `D:\BuildArtifacts\Temp`. Ten were
  written with `--without-names-of`, six of them before `0089a41`: `run-dashboard\reports-g7` (2026-11-23),
  `run-dashboard\reports-g9` (2026-11-24), `report-set-group2` and `group3` (2026-11-27), `group4` and
  `group5` (2026-11-30, before 11:35). All ten list only the fixture project `repo`, and no copy in any of
  them holds the sentence "No test noticed any fault before the step in:", the only place the names
  leaked. The one report there with that sentence, `lc-step-page-bare-pins.html` (function `helper`), was
  never an input of a list. No list holds a leaked name; nothing was deleted.
- **The finding above, choice b:** done as task 2.5, recorded in
  [R212](../2026-12-01/01-page-refuses-unknown-parts.md).

## COBESY check

The result comes first, each expectation beside what the tool showed and what differs from R200. The
private names were read for the run and removed after it, and the record names the words found only where
they are also words of the page. The one difference between the two readers is stated with the design text
that allows it and a choice for the owner. The faults of the script are told with what they changed.
