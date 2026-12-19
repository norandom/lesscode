# The agnostic driver

Part of `lesscode-core` from release 1.1.0. It replaces the text-matching analysers and operators of the
releases before, which were bound to this project's experiment specimens. Spec:
`.kiro/specs/agnostic-annotation-driver/`. Evidence: research entries R65, R67 and R73 under
`docs/research/2026-11-10/` and R75, R80 and R81 under `docs/research/2026-11-11/`.

The driver finds the places in a source file where behaviour is decided, plants small faults there
(mutants), and can run a project's own tests to see which faults they catch. Everything it knows about a
language's sites and operators is in a data pack. The current source tree
also admits JavaScript separately from Rust, Python, TypeScript and Java.
See [reviewed discovery](#reviewed-discovery) for the limits of this structural support.

## Commands

All are subcommands of `lesscode-core deconvolute`. Exit codes: 0 success, 1 finding, 2 incomplete, 3 bad
input, unsupported language or a void run.

| Command | What it does | Writes to the source tree |
| --- | --- | --- |
| `analyze --lang L --source F [--frame-spec S] [--out R]` | Lists the sites of a file by kind, the state-write sites, the function boundaries and the constructs the pack declares as gaps, and counts the calls the file makes to functions it declares (`call_occurrences`). Exit 1 on a gap or on a write outside the frame specification | no |
| `measure-scope --lang L --root D --file F... [--out R]` | Counts calls by name among the files of a scope: per file the distinct function names (`names`, and their number) and the calls to them, and the edges caller file, caller, callee file, callee. A repeated call counts again as an occurrence and once as an edge. Matching is by name, so an edge is not proof of a call at run time | no |
| `bound-check --target T --out D` | Compares versions of one behaviour inside stated ranges. The target file gives integer symbols with ranges and, per version, an SMT-LIB expression and a command that runs the real code. A pinned external solver is asked whether two expressions can differ; every case of the ranges is run through each command; a solver witness is run again on its own. Exit 1 when a pair differs and the difference was reproduced, 2 when expressions and commands disagree about where they differ | no; it writes into the new directory `D` |
| `mutate --lang L --source F --out-dir D [--out R] [--limit N --seed S]` | Writes every valid mutant of a file into `D`, with a receipt naming site, operator and hash. Exit 1 when there is none | no |
| `run --config C --work W [--workers N] [--annotations A] [--no-reuse] [--only N,...] --out R` | Mutates the configured files in copies under `W`, runs the project's commands against each mutant and classes it. With `functions` in the configuration (per file, a list of function names) only sites inside those functions are mutated; `--only` runs the mutants with the given numbers of a run with the same configuration. Both from release 1.2.0. Exit 2 when errors remain, 3 when the run is void | no; only the copies change, and each is restored and verified |
| `admit-pack --pack P --lang L [--controls K --source-root S] [--out R]` | Checks a language pack before it is used. Exit 1 when it is rejected | no |
| `merge-annotations --config C [--min N] --out M LIST...` | Validates several annotation lists and writes the annotations of the sites that at least N lists name (default 2), for use with `run --annotations`. Exit 1 when no site is kept. From release 1.1.1 | no |

`run` executes a project's commands. It refuses a work directory that
is the source root, lies inside it or contains it. The `step` commands `plan`, `pin` and `check`
([refactoring in checked steps](steps.md), from release 1.2.0) run the same engine under the same rule.
`bound-check` runs the solver and the commands its target file names, as they are written, with the output
directory as working directory. It makes no copy of a source tree; a command that writes to the tree it
reads is the target file's responsibility.

## Reading previous results

Existing pack names and legacy configurations keep their meanings.
The fifth pack adds JavaScript with tree-sitter-javascript 0.25.0 through
the existing ast-grep dependency. Release 2.5.1 had no independent
JavaScript pack. Never reinterpret TypeScript receipts as JavaScript.
Historical `measure-scope` edge counts remain name matches. Keep the
original receipt when comparing counts. Re-run discovery with a reviewed
snapshot to obtain current binding evidence.

Inventory, discovery, analysis, measurement and mutation generation can
run offline without a target toolchain or model service. A missing runtime
blocks the commands that depend on it. Node may serve both JavaScript and
TypeScript. Removing the TypeScript compiler alone need not block JavaScript.
For execution evidence and migration see [reviewed observations](steps.md#reviewed-observations).

## Reviewed discovery

Start at the repository boundary you intend to review. Keep reports,
the run configuration and work directories outside that tree. For example,
these commands inspect a JavaScript project without executing project code.

```sh
lesscode-core deconvolute inventory --root project
lesscode-core deconvolute discover --reviewed --root project --lang js \
  --source-root src --test-root tests --file src/queue.js --function shift
```

Inventory reports the files, overlapping roles, enclosing configuration,
pack hashes, parser versions, module references, gaps and exclusions.
It refuses links and stops at 16,384 entries, 48 directory levels or
128 MiB of input. Version control, dependency and build caches listed
in the output are excluded. Use a root that includes the parent package.
The inventory never searches above it. For ambiguous declarations use
`--line`. Python without `--reviewed` keeps discovery v1 and its 100-file
limit.

The reviewed form follows possible calls in both directions. Each
graph reference points into the file's calls and candidate declarations.
Locations use one-based lines and zero-based columns. Names, receiver
expressions, read candidates and test leads require review. The command
does not establish executed bindings, build equivalence or test coverage.
It indexes at most 256 files per root and 512 total. Inspect omissions
and test gaps before using its suggested source set. Truncation withholds
the scope digest.

In reviewed discovery, `bindings` separates static choices from the
graph's name matches. Each `use` identifies the path and zero-based call
index in `leads`. The caller includes its name and location, including
Rust test functions excluded from mutation. Look up a `static_target`
or alternative by file and zero-based function index. Each alternative
retains its basis or gap and points to configuration in the same snapshot.
The test flag describes a file role. Discovery leaves `observed_target`
empty. An observer name collision records where a proposed helper would
conflict. A clear name alone cannot authorize instrumentation.

The direct rules cover flat Python module aliases, explicit JS namespace
imports of exported functions, TS namespace value imports with an explicit
source extension under the supported bundler configuration, final Java
classes with a unique public static zero-argument method in the unnamed
package, and unconditional Rust file modules declared in a standard
crate root. Review the assumptions and gaps for each site. A missing
target leaves the call open. Historical name counts stay unchanged.

For JavaScript, supply the review root and snapshot to analysis,
measurement, mutation and density. For other languages these flags opt
into the same check. Set SNAPSHOT and SCOPE to the returned `snapshot`
and `scope_sha256`. Repeat `--file` for exactly the reviewed sources.

```sh
lesscode-core deconvolute measure-scope --lang js --root project \
  --review-root project --expect-snapshot "$SNAPSHOT" --expect-scope "$SCOPE" \
  --file src/queue.js --file src/consumer.js
```

Use the same directory as `source_root` in the external run configuration.
Set `expect_snapshot` and `expect_scope` to those same values and list
the related sources in `files`. Keep tests in `test_paths`. An omitted
function list allows all sites in the file. An explicit empty list
selects none. Both `step plan` and `deconvolute run` validate reviewed
inputs before dispatch. The run receipt identifies planned changes,
unexecuted jobs and test command digest. A changed input requires fresh
review. These structural checks alone cannot authorize publication.

### Start from a reviewed test call

When a name has competing declarations, identify the call in the
original test and pin the inventory snapshot. With a project rooted
at `project`, a test at `test.js` calling `queue.enqueue` on line 6
and the implementation in `index.js`, run

```sh
lesscode-core deconvolute discover --reviewed --root project --lang js \
  --expect-snapshot "$SNAPSHOT" --caller test.js --call-line 6 \
  --file index.js --function enqueue
```

This form uses the inventory root and the selected call in place of
the source, test and reference filters or a declaration line. Inspect
`route.sources`, `route.tests`, constructor assignment, receiver,
declaration, alternatives, local edges and external packages together.
Pass the returned `scope` digest to `--expect-scope` and supply every
source to measurement. Keep the tests separate. Pin `call_line` in
the [reviewed observation](steps.md#reviewed-observations) to repeat
selection on both committed trees.

The supported paths are direct Python package aliases and star exports,
JavaScript default class imports in ES modules, TypeScript namespace
imports through a value barrel with a CommonJS build and a setup hook,
packaged Java classes under main and tests, and inherent Rust methods
re-exported by an explicit library with a declared test and default std
feature. An extensionless relative TypeScript import requires a unique
local .ts file and supported compiler options. Declared external test
dependencies still need runtime checks. Ambiguous assignments, unresolved
local edges, missing roles and selections above 256 files or 4,096 edges
stop this lookup. Helper leads follow identifiers for two rounds. Review
further calls and state manually before accepting the scope. Only worker
observations can establish which artifacts actually ran.

## Annotations and why to merge them

`run --annotations A` mutates only the sites a list of annotations names; each annotation is validated and a
rejected one never becomes a mutant. Such a list usually comes from a model, and a model does not name the
same sites twice: two runs on one file shared 62% to 86% of their sites in one measurement, and the sites
that at least two of three runs name shared 74% to 96% (R83, R85). `merge-annotations` builds that steadier
list. It is steadier, not fixed. Without annotations the driver mutates every eligible site, and that
selection does not vary.

## Site kinds and operators

| Kind | What it is | Operators |
| --- | --- | --- |
| `branch_condition` | A condition that decides control flow, or a returned yes-or-no expression | negate the condition or swap paired operators |
| `failure_state` | A place that signals failure to the caller | remove or rewrite the signal; swap a returned literal |
| `state_write` | An assignment, an in-place update, or a call that stands alone as a statement | drop the statement |
| `error_order` | A check that is directly followed by another check | swap the two |
| `pure_shell_boundary` | A function or method definition | none; reported by `analyze` |
| `call_argument` | The argument list of a call (a pack may leave this kind out) | swap a literal argument for its partner; empty a string argument; swap the first two arguments (Python and TypeScript packs only: in Java and Rust the swap rarely builds). At most two literal changes and one swap per call. A pack may name fields no caller sees (`skip_strings_in`: the node kind that gives a field its value, and the names); a string argument of a call that is the value of such a field is not emptied. The Rust pack names `label`, the debug name of wgpu and egui descriptors (from release 2.2.0, R188). A pack may also name the kinds of argument that are bound by name (`named_kinds`); the first two arguments are not swapped when either is one of them. The Python pack names `keyword_argument`: two keyword arguments mean the same in either order, and a keyword argument put before a positional one does not compile (from release 2.2.0, R190) |

A mutant that does not parse, or differs from the original only in comments or white space, is not written
and not run. A swap that says the same as the negation at the same site is left out.

## Classes of a mutant in a run

| Class | Meaning |
| --- | --- |
| `killed` | The tests failed |
| `survived` | The tests passed: a gap in the tests, or a change that makes no difference |
| `invalid` | The mutant did not build, or the tests could not be loaded |
| `timeout` | A step reached its time limit |
| `error` | The command could not start, the machine ran out of a resource, or the test runner left no sign that it ran. This says nothing about the mutant; it is retried once and never stored |

A run is void, and nothing in it may be relied on, when the unmutated tests do not pass before or after the
mutants, when a mutant could not be run by any copy, when a restoration could not be verified, or when the
run was stopped from outside.

Stopping a run: on Ctrl-C, Ctrl-Break, a termination signal or a closing console the driver kills the
project command it is waiting for with everything that command started, writes the original file back into
the copy, writes the receipt as void and exits with code 3. Mutants classed before the stop stay in the
outcome store and are reused by the next run. A driver that is killed outright (`kill -9`, the task manager)
cannot do this; the file it had planted is then restored when the copy is next opened.

## Run configuration

A JSON file. Commands are argument vectors; nothing is passed through a shell.

```json
{
  "language": "python",
  "source_root": "../my-project",
  "files": ["pkg/ratelimit.py"],
  "test_paths": ["tests/"],
  "setup": [["uv", "sync", "--quiet"]],
  "build": null,
  "test": ["uv", "run", "--no-sync", "python", "-m", "pytest", "tests/test_ratelimit.py", "-q", "-x"],
  "env": {},
  "exclusions": [".venv", "__pycache__"],
  "timeout_floor_s": 20,
  "timeout_ceiling_s": 300,
  "timeout_factor": 5,
  "invalid_exit_codes": [2, 3, 4, 5],
  "invalid_output_patterns": [],
  "error_output_patterns": [],
  "runner_evidence_patterns": [" passed", " failed", " error"],
  "timeout_exit_codes": [],
  "workers": 6,
  "serial_only": false
}
```

- `source_root` is relative to the configuration file. `setup` runs once in each fresh copy.
- A copy under `W` is used again by later runs, with what its builds left in it. Before that, the files
  that changed or are new in the source root are copied into it and the files that are gone are removed;
  if anything changed, `setup` runs again. This is new in release 1.2.0. Releases 1.1.0 and 1.1.1 used the
  copy as it was, so after a change to a test or to a file that is not mutated they ran against the old
  files. With those releases, use a fresh work directory after such a change.
- The time limit of a step is `timeout_factor` times the slowest unmutated run of that step, at least the
  floor and at most the ceiling. An argument containing `{limit_s}` receives that limit in seconds; with
  `timeout_exit_codes` this lets a command that works inside a container stop itself and be classed as a
  timeout.
- Patterns are plain text fragments, not regular expressions.
- Each copy must build into its own directory. The driver copies the source tree; it cannot see a build
  cache that your tools share through the environment. Cargo with a global `CARGO_TARGET_DIR` is such a case:
  two copies then share compiled units, a copy can run tests against another copy's mutant, and classes come
  out wrong (16 of 133 in one measured run, R75). Set `"env": {"CARGO_TARGET_DIR": "target"}` so that each
  copy builds inside itself, or run one copy with `serial_only`. The driver notices the damage only through
  the closing run of the unmutated tests, which then fails and voids the run; the receipt names the copy and
  shows the end of the failing output.
- Outcomes are stored under `W/outcomes` by the hash of the original file, the mutated text, the
  configuration and, where `test_paths` are declared, the files under them; they are reused by later runs
  unless `--no-reuse` is given. A changed or added test file therefore makes the mutants run again (from
  release 1.2.0; a store written by an earlier release no longer matches and is left alone; the receipt records the hash as `test_files_sha256`). Two limits remain: without
  `test_paths` the tests are not part of the key, and a change to another source file that is neither
  mutated nor a test is not seen. In both cases use `--no-reuse` or a fresh work directory.

The configurations used for the five gate scopes are in
`docs/experiments/annotation-driver/results/native/`.

## Bounded comparison

`bound-check` reads a target file. Relative paths in it are relative to its directory.

```json
{"solver": {"path": "z3.exe", "sha256": "..."},
 "pins": [{"path": "src/a.py", "sha256": "..."}],
 "symbols": [{"name": "old", "min": 0, "max": 2}, {"name": "new", "min": 0, "max": 2}],
 "arms": [{"label": "baseline", "expression": "(= old new)",
           "command": ["python", "invoke.py", "{inputs}", "{output}"],
           "identities": {"source": {"path": "src/a.py", "sha256": "..."}}}],
 "compare": [["baseline", "candidate"]],
 "case": {"id": "{id}", "row": "d{old}"}}
```

- `expression` is what the version does, as a term over the symbols; `sort` (default `Bool`) is its sort.
  The driver does not derive it. Whoever writes the target file lowers it from the source.
- `command` runs the real code. `{inputs}` is a JSON list with one filled `case` per assignment of the
  ranges, `{output}` is where the command writes `{"reports": [{"id": ..., "value": ...}]}`, in the same
  order. `{out}` is the output directory. Each key under `identities` must be in the command's output
  with that hash, and with that file when a path is given.
- In `case`, `{name}` in a string stands for a symbol's value and `{id}` for the case number; a string
  that is nothing else becomes that number.
- `max_cases` (default 1024) limits the cases; a larger product of ranges is refused. `timeout_seconds`
  (default 60) limits each command.

Per pair the receipt `result.json` gives the solver's verdict, the cases on which the expressions differ,
the cases on which the reported values differ, and the cases where only one of the two shows. The verdict
is `same`, `different` (with a witness that was run again) or `inconsistent`. `same` means no difference
inside the ranges; it is not a proof. Every query, answer and command line is kept in the output
directory. The solver is not shipped; the target file names it.

## Language packs

The shipped packs are `native/packs/{rust,python,typescript,javascript,java}.json`, at most 50 lines and 3,200 characters each (40 and 2,500
until 2026-11-23). A pack names
the grammar's node kinds for each site kind and gives the operator templates. Its `calls` entry names the call
nodes (`nodes`) and, per node kind, the field that leads on to the name a call is made under (`via`); a pack
without it gets no call counts. Its `not_built_markers` entry names, per operating system, the attributes
under which code is not built on that system; the run page counts faults under them apart. Only the Rust
pack has it, and only whole conditions that are certain are named; the runs themselves still plant and
count those faults as before. `admit-pack` checks size,
shape, that every node kind exists in the grammar, the template placeholders, and, with a control file,
that recorded annotations get their recorded outcome and that accepted ones yield a real change.

A control file is `{"files": [...], "test_paths": [...], "cases": [{"label", "annotations": [...],
"expected": [...], "operators": [...]}]}`; `operators` is optional and names the operators a site must
offer. Hand-written control sets are in `native/tests/fixtures/driver/controls/`.

## What is not there yet

- Operators for an argument replaced by a value of another form, a dropped list element, a removed chained
  call, or what a process prints. Seven of the twelve hand-made controls of the earlier specimen gates had
  no driver mutant (R75); the call-argument operators added on 2026-11-11 reach one of them.
- An additional language needs a grammar compiled into the binary and an admitted pack.
- Faster Rust runs: each mutant rebuilds the crate.
