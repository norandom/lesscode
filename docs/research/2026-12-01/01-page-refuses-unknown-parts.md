# R212: The page refuses a set with a part the format does not know, in its head or in a refactoring, as the command does

- Report date/time and timezone: 2026-12-01, about 18:05 Europe/Berlin
- Execution interval: 2026-12-01, 17:53 (amendment committed) to 18:02 (change committed), from the
  clock; Linux through Dagger after it
- Status: completed
- Spec: [report-set](../../../.kiro/specs/report-set/tasks.md), task 2.5, added on the owner's decision of
  2026-12-01 with the design's State Management of the page amended the same day
- Hypothesis ID and predecessor: the finding of [R211](../2026-11-30/06-gate-on-the-tool.md) (the page
  showed a set that `step set-pdf` refuses), choice b
- Type: preregistered (the done-when of task 2.5, written before the change)

## Decision

The page and the command now agree on the head of a set and on each refactoring: a part that the format
does not know is refused, with the same words and the same name of the part. Inside those parts (`code`, a
metric row, `model`, and the head's `tool`, `vocabulary`, `inputs`, `projects`, `notes`) only the command
refuses an unknown part; the design says so, and so does [docs/report-set.md](../../report-set.md).

## Hypothesis and falsification

Task 2.5: the page's `checkSet` takes the reader's lists of known parts (`HEAD` and `STEP` in
`dashboard::set_read`). Rejected if a loaded set with an unknown part in the head or in a step is shown, if
a set written into the page with one is shown, if the notice does not name the part, or if any existing
check or the check that builds the example again fails.

## Frozen inputs and method

- Source: `89c08d5` (design and tasks amended), change committed as `2bd6e40`.
- The page: two lists and a function `unknownIn` in `native/page/run.html`, called after the format
  version in the head and after the record test of each step, the order of the command's reader. A step
  that is a list is now refused as "not a record" as well, as in the reader.
- A unit test (`the_groups_and_dimensions_are_those_of_the_vocabulary_and_the_page`) requires the page to
  hold `var HEAD = [...]` and `var STEP = [...]` equal to the reader's lists.
- Browser checks in `native/page/set.spec.mjs`: two more wrong files for loading (`overall` in the head,
  `lens` in the first step, the parts the reader's own tests use), and a new test that writes each of
  them into a page.
- The example made again with the commands of its README, with the debug build of `2bd6e40`'s tree.
- Commands as in `task_96_handover.md`; `CARGO_TARGET_DIR=D:\BuildArtifacts\lesscode-cargo-test`.

## Evidence and results

Evidence: `D:\BuildArtifacts\lesscode\report-set-2.5\`.

| Check | Result |
|---|---|
| Browser checks, new page (`browser.log`) | 79 passed: the 78 before and the new test |
| The set checks against the page of `89c08d5` (`browser-old-page.log`) | 2 failed (loading, at `unknown-in-head.json`; written in), 10 passed |
| Nextest, Windows (`nextest.log`) | 663 passed, 1 skipped; the example built again equals its committed files |
| Reports for the page checks (`check-reports.log`) | 12 passed |
| Budgets (`budgets.json`) | 112 within, 7 disposed, none exceeded; `set_read.rs` 327 production lines |
| Format and lints (`clippy.log`) | `cargo fmt --check` 0, clippy with warnings denied 0 |
| Example | the three sets byte for byte unchanged; each page differs only by the page's 14 changed lines |
| Linux through Dagger on `2bd6e40` (`dagger\`, `dagger.log`) | overall 0 in 403 s, all 23 checks 0; 662 passed, 1 skipped; model workspace 85 passed |

The first try of the old-page run wrote the old page through `Set-Content`, which joined its lines; all
checks failed and the run says nothing. It was made again with `git restore --source=HEAD`; that run is
the one in the table.

## Limits and interpretation

- The page checks the head and each step for unknown parts, not the records inside them. A set written by
  hand with an unknown part inside a metric row is shown by the page and refused by `step set-pdf`.
- The lists are kept equal by a test on the page's text, not by one source; a change to either list fails
  that test.

## Tool/spec consequence and next gate

- Task 2.5 is done. Task 9 stays open for the owner's look at the PDFs (G8) and the reading of the printed
  example; the PDFs of R211 were printed from pages without this change, which changes no printed part.
- R211's finding is closed by choice b.

## Amendment, 2026-12-04: the command that reads a set

The sentence added to `docs/report-set.md` with task 2.5 told the reader to let `step set` read a set
written by hand. `step set` builds a set from reports and step files and reads no set; the one command
that reads a set is `step set-pdf` (`native/src/step/set_pdf.rs:82`). Found in the plain-wording pass
before the push; the docs and the research index now name `step set-pdf`. "The command" in this entry
means the tool's reader, as before.

## COBESY check

The result is stated first, with what stays different between the two readers. The new checks were shown
to fail on the page before the change. The failed first try of that run is told, with why it says nothing.
