# Report sets

A report set is one JSON file that holds several refactorings with their metrics before and after,
from one project or from several. `lesscode-core step set` writes it from report pages and step files.
The page inside the tool shows it, and `step set-pdf` prints it. The commands are in
[Refactoring in checked steps](steps.md#several-refactorings-in-one-report-step-set-and-step-set-pdf).
The [example](examples/report-set/README.md) holds six refactorings from three projects.

This page describes the three files a person or another program writes: the step file, the
notes file and the set itself. A program that adds a refactoring should write a step file and
let `step set` check it and build the set. Writing a set directly is possible within the rules below.

All three are JSON in UTF-8. The tool reads every object strictly: it refuses a field the format does
not know and names the file and the field. The page is less strict when it opens a set. It refuses an
unknown field at the top of the set or in a refactoring, but it does not look inside their parts, such
as `code` or a metric row. If you write a set yourself, run `step set-pdf` on it first; that command
reads it with the full check.

## The vocabulary

The [software engineering ontology](ontology.md) relates a refactoring
to its scope, revisions, measurements and checks. Use **syntax tree leaves**
for `token-count` and **named syntax nodes** for `ast-node-count`.
Existing sets retain the wording they carry. New sets resolve earlier
labels to the same metric identifiers.

Every word of a report is a term of the vocabulary, [.kiro/vocabulary.toml](../.kiro/vocabulary.toml),
which is built into the tool. A set carries the terms it uses, with their definitions. The page
links each label to its definition and lists them in a glossary.

The metrics fall into six dimensions in three groups:

| Group | Dimension | Metrics (term ids) |
| --- | --- | --- |
| simplicity | `mutable-state` | `state-write-sites`, `representable-states`, `reachable-states`, `tested-states`, `write-only-fields`, `lock-guarded-fields` |
| simplicity | `function-complexity` | `cyclomatic-complexity`, `nesting-depth`, `parameter-count`, `function-length` |
| simplicity | `call-graph` | `function-count`, `call-edges`, `cross-file-call-edges`, `coupled-file-pairs` |
| safety | `behaviour-preservation` | `test-result` (values `pass`, `fail`) |
| safety | `test-strength` | `mutants-killed`, `mutants-survived`, `mutants-not-judged`, `functions-without-killed-mutant` |
| cost | `size` | `token-count`, `ast-node-count` |

Every metric except `test-result` is a whole number. A step file names a metric by its term id, and
the tool finds its dimension. A number that fits none of these terms is a custom metric: its
author gives it a label, a definition and a dimension, and the page marks it and never adds it into a
sum.

## The step file

A step file states one refactoring by hand, with numbers measured elsewhere. The set marks every one
of its numbers as reported, and the refactoring as not judged by the tool.

```json
{
  "schema": 1,
  "kind": "lesscode step",
  "project": "drift-rdp",
  "title": "SharedFrame, one type",
  "before": "e4d3b2c",
  "after": "e02154e",
  "outcome": "Accepted, after one refusal for size",
  "outcome_from": "research entry R173",
  "metrics": [
    { "metric": "token-count", "before": 4495, "after": 4552, "expected": "falls",
      "command": "research entry R173" },
    { "metric": "test-result", "detail": "542 unchanged tests of the project",
      "before": "pass", "after": "pass", "expected": "stays" },
    { "custom": { "label": "cells holding the lease",
                  "definition": "Number of fields that hold a part of the lease, counted by hand." },
      "dimension": "mutable-state", "before": 3, "after": 1, "expected": "falls" }
  ],
  "scope_before": "receipts/shared-frame-before.json",
  "scope_after": "receipts/shared-frame-after.json"
}
```

| Field | Required | Meaning |
| --- | --- | --- |
| `schema` | yes | `1` |
| `kind` | yes | `"lesscode step"` |
| `project` | yes | The project's name. Two inputs about one project must use the same name. |
| `title` | yes | The refactoring's title, as the report shows it. |
| `before`, `after` | no | The commits compared. |
| `branch`, `uncommitted` | no | The branch, and whether tracked files had changes that were not committed. |
| `outcome`, `outcome_from` | no | What happened to the refactoring, and where that is written down. |
| `metrics` | no | The rows, as below. |
| `shapes` | no | The shapes of a type's state, in the format of `step check --measures`. |
| `functions` | no | Planted faults per function. |
| `scope_before`, `scope_after` | no | Two receipts of `deconvolute measure-scope`, as below. |
| `seconds` | no | How long the run took. |
| `model` | no | Present when a model's output went into the refactoring; see the endpoint check below. |

A row of `metrics` has either `metric` (a term id) or `custom` (`label` and `definition`) with
`dimension`. It also takes:

- `before` and `after`: numbers, or values of the metric's term, such as `"pass"`;
- `detail`: a few words shown beside the metric, such as "of 4 mutants";
- `expected`: a value of the term `expected-change` (`decrease`, `no change`, `no increase`,
  `no increase above limit`), or the tool's own wordings `falls`, `stays` and `does not rise`;
- `moved`: `true` or `false`, where the numbers cannot say whether the change went as expected;
- `command`: where the numbers come from.

The result of a row follows from the numbers and the expected change. A dimension that no row names
is shown as not measured.

Where `scope_before` and `scope_after` are given, the drawing of functions and calls and the three
rows of the call graph (`function-count`, `call-edges`, `coupled-file-pairs`) are taken from them and
marked as measured. Their places are taken relative to the step file. A receipt holds:

```json
{
  "files": { "src/frame.rs": { "functions": 3, "names": ["new", "publish", "version"] } },
  "edges": [ ["src/frame.rs", "publish", "src/frame.rs", "version"] ],
  "total": { "functions": 3, "edges": 1, "module_hops": 0 }
}
```

`module_hops` is the number of pairs of files with a call between them. `measure-scope` writes more
fields, which are not read.

## The notes file

One notes file per set, named with `--notes`:

```json
{
  "schema": 1,
  "kind": "lesscode notes",
  "author": "Your Name",
  "notes": [
    { "about": "set", "text": "Why these refactorings were taken together." },
    { "about": "6", "text": "Three mutants sit in glue code.", "by": "who wrote this note" }
  ],
  "labels": [ { "about": "check.html", "project": "drift-rdp", "title": "Display path, 6 files" } ],
  "custom": [ { "label": "a wording of a report page", "definition": "What it counts." } ]
}
```

- `author` is the person who answers for the report. Without it the set says "not stated".
- A note is about the set (`"set"`) or about the refactoring at a place among the inputs, counted from
  1. A note is plain text; the page shows it as written.
- A report page names neither its project nor its refactoring. Each report page needs one label,
  found by its file name, with the project's name and the refactoring's title. A label for a step
  file, two labels for one page, and a label for a file that is not an input are refused.
- `custom` defines a row of a report page whose wording names no term. Such a row without a
  definition is refused.

## The set

`step set` writes the set; the page reads it. The parts:

| Field | Meaning |
| --- | --- |
| `schema`, `kind` | `1`, `"lesscode report set"`. A newer `schema` is refused. |
| `tool` | `name` and `version` of the program that wrote the set. |
| `as_of` | When the newest run of the inputs ended, in UTC, or `null`. The set reads no clock. |
| `author` | From the notes file, or `null`. |
| `vocabulary` | `file`, its `sha256`, and `terms`: each term the set uses, with `topic`, `label`, `kind`, `definition`, `broader` and `values`. |
| `inputs` | Each input's file name, `sha256`, `kind` (`report`, `step file`, `notes`) and the end of its run. |
| `projects` | `id` (`p1`, `p2`, …), `name`, and `counts_only`. A project shown by counts only has `name: null`. |
| `notes` | The notes about the whole set: `text` and `by`. |
| `steps` | The refactorings, in the order of the inputs. |

Each step has:

- `id` (`"1"`, `"2"`, …), `project` (an id of `projects`), `title`;
- `judged`: `true` where the tool's own check judged the refactoring;
- `outcome_from`, `notes`;
- `code`: `repository`, `branch`, `before`, `after`, `uncommitted`, and `withheld`, which is `true`
  where a project's names were left out; then `repository` and `branch` are `null`;
- `metrics`: rows with `dimension`, `metric` or `custom`, `detail`, `before`, `after`, `expected`,
  `result` (a value of `metric-result`), `evidence` (`measured` or `reported`) and `source`;
- `model`: `null`, or the endpoint check of a model's part (below);
- `run`: the run as the tool wrote it, cut down. It holds the drawing, the faults per function and the
  shapes. A reader requires `schema: 1`, a string `command` and a boolean `ended`.

A set is refused when two projects or two steps share an id, a step names no project of the set, a
row's term is not in the set's vocabulary or not under its dimension, a value is not one of its
term's values, a row has both a metric and a custom metric, or a step has no row for one of the six
dimensions. A dimension that was not measured has one row with `result: "not measured"`.

### The endpoint check

A step whose code a model wrote can carry `model.check`: a `verdict`, either "endpoint as at the
reference" or "endpoint lowered the process", and the measures compared (`measure`, `reference`,
`now`, `tolerance`). With the second verdict the page counts the step's results as not valid. A step
with `model` and no check reads "endpoint not checked".

## Names: what is left out, and what is not

`--without-names-of <project>` shows a project by counts only:

- The names of its files, functions and types in its runs are replaced by numbers. One name has one
  number in every refactoring of the project. The drawing, the counts, the calls and the faults per
  function stay.
- Its repository and branch are removed, and the code is marked withheld. A command of the project
  that measured a row is left out. The project's own name goes too.
- What a person wrote (titles, notes, details, custom metrics, sources of reported rows, the file
  names of the inputs) is searched, not rewritten. A distinctive name of the project found there
  refuses the set, with exit 3 and the word. A name that is also an ordinary word of the page, such
  as `path` or `run`, is a warning, and the set is written with it.

The limit: the search knows only the names that stand in the project's runs. A name the tool never
saw, such as a subsystem's name in a title or a step file without receipts, is not found. Read the
texts of such a project before a set leaves your machine. The example commits its Python project's
inputs with numbers already in place of the names for this reason.
