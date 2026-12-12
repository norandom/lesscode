# Discovery CLI replay

On 2026-12-12 the Rust 1.98.1 Linux debug CLI reproduced 30 expected
direct sites from five seeds. [Results](results.jsonl) include physical
paths and owners. These are known locations from the research sample.
They measure no population-wide success rate. The expected lines enter
the evaluator only after the CLI has run.

Use clean checkout directories named click, itsdangerous and werkzeug at
the [R219 pins](../../research/2026-12-12/02-located-discovery.md), and
flask at the [R222 pin](../../research/2026-12-12/05-flask-seeds.md).
With jq on PATH run from the repository root

```sh
sh docs/evidence/discovery/replay.sh lesscode-core /path/to/trees > /tmp/discovery.jsonl &&
cmp /tmp/discovery.jsonl docs/evidence/discovery/results.jsonl
```

The script also checks wrapper separation, field evidence, a public export,
a helper and indirect test leads. Roles, repeatability, missing inputs and
the import counterexamples have offline coverage in native/tests/discovery.rs.
