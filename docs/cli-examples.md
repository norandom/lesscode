# CLI examples

These examples are independent. Start with the Rust comparison to see
a complete result without changing your project. For your own files,
check [language requirements](support.md) first. Save receipts outside
the source tree. An existing output file will be overwritten.

## 1. Measure the reduction

From the root of a Lesscode checkout, compare the two Rust examples.

```sh
lesscode-core deconvolute density --lang rust \
  --baseline native/adapters/rust/baseline_lifecycle.rs \
  --candidate native/adapters/rust/candidate_lifecycle.rs
```

This example exits with code 1 and prints a `marginal` receipt. For
your own files, change both paths and choose `python`, `javascript`,
`typescript`, `java` or `rust`. JavaScript also requires
[`--review-root` and `--expect-snapshot`](driver.md#reviewed-discovery).
Use `--out` to save a receipt outside your source tree. The Rust
receipt includes these values, rounded here for readability.

```json
{
  "receipt": "deconvolution-density-v2",
  "baseline_size": { "tokens": 1846, "nodes": 1460, "lines": 249 },
  "candidate_size": { "tokens": 1716, "nodes": 1350, "lines": 149 },
  "token_reduction_pct": 7.04,
  "tokens_removed": 130,
  "node_reduction_pct": 7.53,
  "line_reduction_pct": 40.16,
  "thresholds": { "min_token_reduction_pct": 20.0, "min_tokens_removed": 400, "min_node_reduction_pct": 10.0 },
  "passed": false,
  "verdict": "marginal"
}
```

Both counts exclude comments. The [size thresholds](results.md)
ignore layout. A file that fails to parse gives exit code 3.

## 2. List the write sites

```sh
lesscode-core deconvolute analyze --lang typescript \
  --source src/session.ts --out receipts/analysis.json
```

The receipt lists every place the file decides behaviour (`sites`), each state
write as `file:line`, the function boundaries, and each construct the
language pack declares it cannot follow (for example `unsafe` code) under
`gaps`. With `--frame-spec FILE` you supply a JSON file whose
`allowed_write_sites` lists the sites you allow (the file also needs
`permitted_shell_locations` and `failure_invariants`, which may be empty
lists), and any other site is reported under `violations`. Exit code 0 means no gaps and no
violations. Code 1 means at least one.

## 3. See which faults your tests catch

Save this [run configuration](driver.md#run-configuration) as `run.json`.
Adapt the file paths and commands to your project. Choose a work directory
outside the source tree and keep build outputs separate for each worker.

```json
{
  "language": "python",
  "source_root": "../my-project",
  "files": ["pkg/ratelimit.py"],
  "test_paths": ["tests/"],
  "setup": [["uv", "sync", "--quiet"]],
  "test": ["uv", "run", "--no-sync", "python", "-m", "pytest", "tests/test_ratelimit.py", "-q", "-x"],
  "runner_evidence_patterns": [" passed", " failed", " error"],
  "invalid_exit_codes": [2, 3, 4, 5]
}
```

```sh
lesscode-core deconvolute run --config run.json --work /some/scratch/dir \
  --workers 6 --out receipts/run.json
```

The driver copies the source tree into the work directory once per worker,
checks that your tests pass there unmutated, plants one fault at a time, runs
your commands, restores the file and verifies the restoration. The receipt
classes every fault as `killed`, `survived`, `invalid`, `timeout` or `error`.
Exit code 0 means the run is complete, 2 that some faults ended in `error`, 3
that the run is void and nothing in it may be relied on. Stopping the run with
Ctrl-C kills your commands, restores the copy and ends the run as void. Faults
already classed are kept and reused by the next run.

## 4. Hold files to size ceilings (Rust only)

The budget command measures Rust files.
Write a budgets file that names every `.rs` file under the root you govern.

```json
{
  "files": [
    { "path": "lib.rs", "owner": "core team", "allocation": "public arithmetic API" }
  ]
}
```

```sh
lesscode-core budgets --config complexity-budgets.json --root src --out receipts/budgets.json
```

Paths are relative to `--root`. The size limits exclude comments and
recognised test code. The defaults are 2,800 syntax tree leaves and 300
logical units per file, with 560 leaves per function.
Set `max_tokens`, `max_logical_units` or
`max_fn_tokens` per file to change that. A `.rs` file that is not
listed fails the check, as does a listed file that is missing or over a
ceiling. Exit code 0 means every file is within budget. This
repository's own file is [native/complexity-budgets.json](../native/complexity-budgets.json).

## 5. Stop a push that breaks the ceilings

```sh
lesscode-core deconvolute install-hook
```

This writes `.git/hooks/pre-push`. On each push the hook looks for
`complexity-budgets.json` with a `src` directory at the repository root (or
`native/complexity-budgets.json` with `native/src`) and runs the budget check.
A violation blocks the push and names the files.

Know the following before installing it.

- The hook calls `lesscode-core` by name. If the binary is not on `PATH`,
  every push fails with `lesscode-core: not found` until you fix `PATH` or
  delete `.git/hooks/pre-push`.
- `LESSCODE_SKIP_HOOK=1 git push` skips the check for one push. It only works
  when the binary can be found.
- In a repository without a budgets file the hook passes without checking
  anything.

`install-hook` refuses to replace an existing `pre-push` hook unless you pass
`--force`.

## 6. Refactor in checked steps

A step is one small change on one branch with one small
spec. You declare it in a file, commit the change, and
run the check.

```sh
lesscode-core step check --declaration .kiro/specs/one-exit/step.json --work ../work
```

The declaration names the language and your own test command, so the same
command judges a pytest project, a Node one, a Maven one or a Cargo one. Exit
code 0 means the change stays in the files you declared, the scope did
not grow beyond the limit you set, your tests pass before and after, and in no
function do more planted faults go unnoticed than before. Exit code 1 refuses
the step and names the reason. `step record` puts an accepted step on a ledger
in your repository, and `step guard`, as a pre-push hook or a pipeline job,
lets a step branch through only with a verdict for exactly the committed code,
tests and declaration.

Before a change, `step plan` shows per function which planted faults your
tests notice, and `step pin` tells you whether a new test pins one they did
not. See [checked steps](steps.md) for examples in TypeScript, Java and Rust.
The [refactor-in-steps skill](../.agents/skills/refactor-in-steps/SKILL.md)
guides the agent through the work. The CLI decides the verdict.

[Lesscode documentation](README.md)
