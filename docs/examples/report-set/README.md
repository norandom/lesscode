# Example: a report set of six refactorings in three projects

Six refactorings from the [progress report of 26 November 2026](../../reports/progress-2026-11-26.md),
as one report set, made by `lesscode-core step set`. Open [set.html](set.html) in a browser to read it;
it needs no network. How sets are made and what their files hold is in
[Report sets](../../report-set.md).

| # | Refactoring | Project | Comes from |
| --- | --- | --- | --- |
| 1 | Lifecycle monitors, 7 files | a Python finance application, by counts only | step file |
| 2 | Report envelope, 6 files | the same, by counts only | step file |
| 3 | Clipboard lease | drift-rdp | step file |
| 4 | Batch progress | lesscode | step file |
| 5 | SharedFrame, one type | drift-rdp | step file |
| 6 | Display path, 6 files | drift-rdp | report page of `step check` |

Five refactorings are stated by hand from the research entries the progress report names, so the set
marks them as not judged by the tool. The sixth is the page `step check --page` wrote for that run.

## Files

- `inputs/`: what the set is made from.
  - `step-1-monitors.json` to `step-5-shared-frame.json`: five step files.
  - `receipts/`: the receipts of `deconvolute measure-scope` that four of them name. They give the
    drawings of functions and calls.
  - `check.html`: the report page of the sixth refactoring, as lesscode 2.1.0 wrote it.
  - `notes.json`: the author, the notes and the label of the report page.
- `set.json` and `set.html`: all six refactorings, across the three projects.
- `drift-rdp.json` and `drift-rdp.html`: the three refactorings of drift-rdp.
- `display-path.json` and `display-path.html`: the sixth refactoring alone.

The Python project is shown by counts only. Its inputs were committed with numbers in place of its
file and function names. In the step files it is called `python-finance`, and `--without-names-of`
takes that name out as well.

## Making it again

From this directory, with `lesscode-core` on the path:

```powershell
$in = 'inputs/step-1-monitors.json', 'inputs/step-2-envelope.json', 'inputs/step-3-clipboard.json',
      'inputs/step-4-batch.json', 'inputs/step-5-shared-frame.json', 'inputs/check.html',
      '--notes', 'inputs/notes.json', '--without-names-of', 'python-finance', '--page', '--force'
lesscode-core step set @in --out set.json
lesscode-core step set @in --only-project drift-rdp --out drift-rdp.json
lesscode-core step set @in --only-step 6 --out display-path.json
```

The PDF, with a Chrome, Chromium or Edge that is already installed:

```powershell
lesscode-core step set-pdf set.json --out set.pdf
```

The test `native/tests/report_set_example.rs` runs the three `step set` commands on the committed inputs
and fails when a set or a page differs from its committed file. Only the tool's version may differ.
The real-browser test in `native/tests/report_set_pdf.rs` prints `set.json` where a browser is found.

## Where the numbers come from

Each row of a step file names its source. Three numbers differ from the progress report's table:

- The progress report reports 7.5% and 9.8% fewer syntax tree leaves for the two Python subsystems without
  saying which is which. Research entry R87 and its receipts
  (`docs/experiments/annotation-driver/results/density-v2/`) say it: the lifecycle monitors go from
  11,241 to 10,400 syntax tree leaves (7.5%), the report envelope from 11,132 to 10,036 (9.8%). Both steps carry
  their size here.
- SharedFrame has 12 calls after the refactoring, where R173 and the progress report say 11. They
  counted the first commit, which the tool refused. The accepted commit `e02154e` changed `publish`
  to call `version()`, and `measure-scope` counts 12 there.
- SharedFrame's size is given in syntax tree leaves, 4,495 before and 4,552 after, as R173 has them. The
  prototype had only the difference, 57, as a custom metric.
