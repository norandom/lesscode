# R204: The tool's own page shows a report set; the vocabulary's definitions checked, and two faults of the prototype's page found

- Report date/time and timezone: 2026-11-27, about 18:00 Europe/Berlin
- Execution interval: 2026-11-27, about 15:45 to 18:00, from the clock (commits `b86a941` to `ba0f77a`)
- Status: completed
- Spec: [report-set](../../../.kiro/specs/report-set/tasks.md), task group 2 (tasks 2.0 to 2.4), as amended
  and approved on 2026-11-27
- Hypothesis ID and predecessor: the structure the owner accepted at the fourth look,
  [R202](03-report-structure-and-vocabulary.md); the gate, [R200](01-report-set-prototype-gate.md)
- Type: exploratory (implementation against stated expectations)

## Decision

The page inside the binary shows a report set in the structure the owner accepted (R202), in the shape
of the amended design, and it reproduces the prototype's headline numbers from the same six
refactorings. Group 3 (the set as a file, read by the tool) may start. Nothing of the tool writes a set
yet: the fixed sets of the checks were made from the prototype's sets.

## Hypothesis and falsification

Expected, as the amended tasks state them:

1. Every definition of the vocabulary can be stated from the code or the rule that computes its number.
   Rejected if one cannot (it would go to the owner).
2. The page reproduces the prototype's numbers on the six refactorings: simplicity improved in 4 and
   mixed in 2; tests pass before and after in 5 of 6; 1 accepted and 5 not judged; 18 of 36 values
   reported; 9 of 27 functions with no killed mutant before.
3. Every label of the kinds in requirement 10.1 that the page prints is a term of the set, and the
   glossary holds exactly the set's terms.
4. The run page's own 67 browser checks and the Rust suites pass unchanged, on Windows and on Linux.

## Frozen inputs and method

- Vocabulary `.kiro/vocabulary.toml`, 55 terms after the group, validated by `kiro-cli` 1.1.0 at
  `D:\BuildArtifacts\lesscode\tools\kiro-cli-1.1.0\x\kiro-cli.exe`.
- Fixed sets `native/page/set-{six,project,run,model}.json`, made by
  `D:\BuildArtifacts\lesscode\report-set-group2\make-set-fixtures.ps1` from the prototype's three sets in
  `D:\BuildArtifacts\lesscode\report-set\out-restructure` (R202's evidence, not changed). The script
  moves metric rows, code and the model part onto each refactoring, gives the three custom metrics a
  definition, and takes the terms as the repository holds them now.
- Checks: cargo-nextest with Rust 1.98.1 in `D:\BuildArtifacts\lesscode-cargo-test`; Playwright with
  Chromium from `D:\BuildArtifacts\playwright`; Dagger against Docker Desktop for Linux.

## Evidence and results

Evidence directory: `D:\BuildArtifacts\lesscode\report-set-group2\`.

| Expectation | Seen | Where |
| --- | --- | --- |
| 1. Definitions stated from the code | Held, with four corrections (below) | commit `b86a941` |
| 2. The prototype's numbers | Held: 4 improved, 2 mixed; 5 of 6; 1 of 6 accepted; 18 of 36; 9 of 27 | `set.spec.mjs`, first check |
| 3. Labels are terms; the glossary is the set's terms | Held: more than 100 marked labels, each a term; every printed value of an enumerated term is one of its values | `set.spec.mjs`, second check |
| 4. Existing checks unchanged | Held: 78 browser checks (67 earlier, 11 new), no skip; nextest 562 passed, 1 skipped (as before) | `group2-browser.log`, `group2-nextest.log`; Linux through Dagger on `ba0f77a`: overall 0, 561 passed, 1 skipped (`dagger-group2/`) |

The four corrected definitions:

- **State write sites** are calls that match a fixed list of database write calls (`measures.rs`).
  This was the counter behind the two Python refactorings (R135); the old text spoke of any assignment
  to state.
- **Lock-guarded fields** were counted by hand from the declaration (R161). No code computes them.
- **Function length** is `kiro-cli`'s code lines of a function.
- **Branches per function** became **Cyclomatic complexity**. The value it named, 1 to 3 in the
  SharedFrame refactoring (R173), is `kiro-cli`'s cyclomatic complexity. A function without a branch
  has 1, so the old definition (cyclomatic minus one) would have printed a number one too high. The
  owner kept the standard term.

**Mutants not judged** was right and now names every case: build or load failed, a time limit was
reached, a command or the machine failed.

Two faults of the prototype's page, found by the new checks and fixed in the tool's page:

- After a refused file had shown its message, the next loaded set was drawn with its refactorings above
  its summary. The page's parts were an unkeyed list with gaps, and the view library matched them by
  position. The gate's check had only counted the blocks. Each part now has a key, and each loaded set
  is drawn afresh (`9f62af4`).
- The address ending in `#print` was read and never acted on (`b153f98`).

The first sheet, laid out at the width of an A4 sheet with the page's margins (687 by 1,016 CSS
pixels), holds the title, the head, the code and the summary. The summary ends at 777 px for the six
refactorings and at 608 px for one run.

Failed attempt: the first Linux run of task 2.0 failed three checks of the guide optimiser, which builds
the core and keeps its own lock file. That lock needed the same one-line addition. An exact pin
(`=0.25.17`) would also have lowered the optimiser's `toml_edit` from 0.25.19, so the core asks for
0.25.17 or a newer compatible version, and its own lock holds 0.25.17. The first run's exported
directory was removed by mistake when the run was repeated; its log is kept (`dagger-2.0-first-run.log`).

## Limits and interpretation

- **Deviation, term added.** The vocabulary gains `report-date` ("Date"). The head prints a date, and
  requirement 10.1 wants every label of the head to be a term. The design had said that the spec adds
  no term.
- **Deviation, parts not shared.** The design named `PerFunction` and `Shapes` as shared with the run
  page. Both print the run page's words, so set mode draws mutation results and state spaces with
  parts of its own, in the vocabulary's words, as the prototype did. `Graph` is shared.
- The first-sheet check measures layout under print media at an A4 width. It does not print. The PDF
  by command is task group 7.
- Names of the Python project were searched for by the project's name and obvious stems only, not with
  the full list of its names, which is read from the owner's private page in task 9. The fixed sets come
  from sets made with the names left out. The title "Lifecycle monitors" is the refactoring's title, as
  in the committed progress report.
- The owner has not looked at the tool's page. Its pictures are in `page-group2/pictures` and
  `page-2.4/pictures`.

## Tool/spec consequence and next gate

- Group 3 builds the set's types and reader in Rust (`dashboard::set`). The fixed sets of this group
  must be read by it unchanged (task 3.1).
- The two deviations above are for the owner to accept or reverse.
- Pictures of the page are for the owner's look before group 3, if wanted.

## COBESY check

Results first, with each number's place of evidence. Failures and deviations are named with what was
done about them. Nothing beyond the page is claimed: the tool does not write a set yet.

## Amendment 2026-11-27, about 15:45 Europe/Berlin (R205)

The times above are wrong, although they say "from the clock". The group's commits are from 14:30
(`b86a941`) to 14:43 (`ba0f77a`), +01:00, and this entry was committed at 14:53 (`9f837a6`). The
execution interval was therefore about 14:02 (the owner's approval of the amended tasks, `97ecabc`) to
14:53. The times in `task_96_handover.md` and in the notes of `spec.json` are wrong in the same way;
the commit times are the ones to trust. The results are not affected. See [R205](06-set-file.md).
