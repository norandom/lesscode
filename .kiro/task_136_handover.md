# Task 136 · Import reduction baseline and declaration

2026-12-13 after [135](task_135_handover.md). The owner approved all
three phases. Group 1 of the [tasks](specs/surface-import-reduction/tasks.md)
uses approved revision `7581b4c`. See the [baseline](specs/surface-import-reduction/baseline.md)
from 39927c4 and fe4c4dd. The declaration follows this handover so that
the handover is outside the judged diff. Its base includes this document
and has the same native tree as the measured commit. Work stays on local
main. No production or test edits, push, hosted CI or reduction verdict.

## Fault plan

The four-worker plan exited zero. All workers passed their closing baselines.
The joint Rust scope includes all six production files. The extra caller
coverage added 21 faults to the original 48.

| Function | Caught | Missed | Timed out |
| --- | ---: | ---: | ---: |
| scan_imports | 10 | 0 | 2 |
| imported_names | 6 | 0 | 0 |
| top_level_kinds | 6 | 2 | 0 |
| derive_surface | 8 | 5 | 0 |
| scan_uses | 18 | 0 | 2 |
| upsert | 2 | 0 | 0 |
| module_text | 3 | 0 | 0 |
| module_name | 5 | 0 | 0 |
| omap_get | 0 | 0 | 0 |
| Total | 58 | 7 | 4 |

The plan planted no fault in `omap_get`. Matching the site, operator and
mutant SHA-256 identified all 48 prior faults. Prior timeouts 17, 28, 29
and 48 correspond to 25, 36, 37 and 56 at lines 301, 345, 363 and 426.
All four again hit 180 seconds. Their termination remains unresolved.

## Next group

Start group 2 with the seven fixture groups in the [design](specs/surface-import-reduction/design.md).
Review the caller gaps before changing code. Fault 6 changes decorated
definition lookup and 13 drops the re-export entry. Faults 57, 61 and 64
alter error propagation for source reads and directory scanning. Faults
62 and 63 remove recorder sorting and deduplication. Use the actual fault
numbers from the step's own run for pins. No exclusions or overrides.
Compare both scan roots independently. Check the actual event sequence
where aggregation hides order.

The [declaration](specs/surface-import-reduction/step.json) names main.
Its guard must refuse until a matching accepted verdict is committed.
Keep intermediate handovers outside the judged diff. The approved step
covers only its spec, the six Rust files, tests and named outputs.

## Storage and replay

After cleanup 257 GiB remained free. Removed the disposable Linux container,
four worker trees, baseline target and measurement executable. Retained
`~/.cache/lesscode/import-reduction/` with 1.4 MiB of new receipts, logs
and scripts plus a 168 MiB clean clone for the next group. Key files are
`run.json`, `plan/plan-run.json`, `plan.json`, `comparison.txt`, `scope.json`,
`counts.rs` and `counts.txt`. Prior evidence and original targets untouched.

Recreate the network-isolated `lc-import-reduction` container from
`rust:1.98.1-bookworm` with that directory mounted at its absolute host
path. Mount the host Cargo registry and cargo-nextest read-only under
`/usr/local/cargo/registry` and `/usr/local/cargo/bin/cargo-nextest`.
Use the host UID and GID with a named account, offline Cargo, five build
jobs and debug info disabled for dev and test. Run the declared setup
before tests. Keep each work copy's target separate.
