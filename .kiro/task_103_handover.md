# Handover: task group 9 of `report-set`, the gate's expectations on the tool itself

Written 2026-12-01 (the group ran 2026-11-30, about 13:45 to 14:35 Europe/Berlin). Start the next session
from here. Spec: [tasks](specs/report-set/tasks.md), [design](specs/report-set/design.md),
[prototype gate](specs/report-set/prototype-gate.md). Record:
[R211](../docs/research/2026-11-30/06-gate-on-the-tool.md).

## What was done

- The start script of the prototype gate (R200) was run again with `step set` and `step set-pdf` in place
  of the research program, on the committed example. The research program served only as a checker of
  names. G1 to G7 hold for the tool (table in R211):
  - the sets at three widths equal the committed files, and the same inputs give the same bytes twice;
  - `step set-pdf` refuses eight changed copies with exit 3, each naming the part;
  - no name of the Python project in a set, page or PDF, also on its real names, read afresh from the
    owner's private page "Two Bowls" and removed after the run. The control with names left in is caught
    (177);
  - the pages work from inside and with a handed set; R200's four wrong files and a set without its
    vocabulary are refused by the page;
  - PDFs on Windows (Edge 158.0.4370.45) in 1.4 to 2.0 s, on Linux (Chromium 156, no network) in 1.6 to
    3.0 s; every drawing's function count and rim name in the text, no control; nothing left after any
    print or after a stop at 1 s; Linux real-browser tests 2 of 2;
  - page across projects 215 KiB, first screen 135 to 144 ms.
- Beside the prototype's PDFs of R202: 21/22, 15/16, 10/10 sheets (Windows/Linux) against 19, 15, 10.
  What each prints that the other does not is listed in R211.
- **Found:** the page shows a set with an unknown field (in the head or a refactoring); the command
  refuses it, and `docs/report-set.md` says every object is read strictly.
- 8.3 (a run that asks for no set writes none): `dashboard::set::write` has one caller,
  `native/src/step/set.rs:188`.
- Records: R211, the index, a dated amendment to R200 and to `prototype-gate.md`, an evidence note under
  task 9 in `tasks.md` (checkbox still empty).

## Owner's decisions, 2026-12-01

1. **Unknown field:** the page refuses it too (b). Amend the design's `checkSet` (State Management of the
   page) and add a task, then change `native/page/run.html`, make the example again
   (`docs/examples/report-set/README.md`), and add browser checks for an unknown field in the head and in
   a refactoring.
2. **Edge stop that took longer (R210):** left as it is; act only if it repeats.
3. **Deviations of groups 2 to 8** (`task_96` to `task_102`): all accepted.
4. **Push:** not yet.
5. **Names leaked before `0089a41`** (task_100): find the report lists written by `step reports
   --without-names-of` before that commit, under `D:\BuildArtifacts` and in the repository, and list
   them for the owner. Delete nothing without the owner's word.

## Still open with the owner

- G8: look at the nine PDFs in `D:\BuildArtifacts\lesscode\report-set-group9\out\look\` (the tool's three
  on Windows and Linux, the prototype's three of R202). A person reads the printed example for drawings or
  table rows cut across two sheets; I looked at sheets 1, 2, 4 and 5 of the Windows PDF across projects
  only. Task 9's checkbox waits for this.

## Evidence

`D:\BuildArtifacts\lesscode\report-set-group9\`:

- `gate-tool.ps1` (run: `pwsh gate-tool.ps1 -Bowls <saved copy of Two Bowls>`), `checks\` (Playwright),
  `linux\` (compose, Dockerfile, build and print scripts).
- `out\gate.json` (run of 14:05:32 to 14:10:47), `out\gate-before-text.json`, `out\page-check\`,
  `out\text\` (text, first sheet and info of every PDF, the prototype's too), `out\sheets\` (pictures of
  every sheet), `out\pictures\` (screenshots of the pages), `out\look\` (the nine PDFs).
- `gate-run.log`, `group9-nextest.log` (663 passed, 1 skipped), `group9-check-reports.log` (12 passed),
  `group9-browser.log` (78 passed), `check-reports\`, `page-group9\`.
- `dagger-group9.log`: the stopped run, no result.

## How the checks were run

As in `task_96_handover.md`, with `$env:CARGO_TARGET_DIR='D:\BuildArtifacts\lesscode-cargo-test'`. The gate
script needs the private page saved to a file (`Artifact read` of "Two Bowls" saves it in the session's
tool-results); it copies it to `private\` and the names go with it at the end. I deleted `private\` after
the run by hand; delete it again after any new run.

## Current state

- Committed: this handover and the records above, one commit after `8e652fc`. No code changed in group 9.
- `main` is ahead of `origin/main`; nothing is pushed.
- **Dagger on Linux was not shown for this group:** the run on `8e652fc` stopped after 5 minutes without a
  result, and Docker Desktop was not running afterwards. Start Docker Desktop and run
  `dagger call evidence --source . --revision <sha> export --path <new dir>` before a push.
- Containers: the gate's compose project, image and volumes were removed, and so was the pulled
  `rust:1.98.1-bookworm`. Docker's build cache keeps the print image's layers (shared, not pruned).
- The saved read of "Two Bowls" remains in this session's tool-results folder (harness data, not touched).
- Untracked and not from this group: as found at the start.

## Storage

- D: 92.3 GiB free (92.4 at the start).
- `lesscode-cargo-test` 31.1 GiB, `D:\BuildArtifacts\lesscode` 6.2 GiB, of which this group's evidence is
  0.06 GiB. Together under 40 GiB. No isolated build directory was made.

## Next

1. Start Docker Desktop; run Dagger on the group 9 commit.
2. Decision 1: amend design and tasks for the page's refusal of unknown fields, then implement it (task
   numbers in the amendment), with the example made again and browser checks added.
3. Decision 5: find and list the report lists with leaked names.
4. The owner's look (G8) and reading of the printed example; then tick task 9.
5. Carry-over: release 2.2.0 waits for the owner's approval of the `release` environment; the endpoint
   guard (R203) follows report-set.
