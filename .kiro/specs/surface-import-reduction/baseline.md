# Import reduction baseline

## Environment and revision

The approved base is `7581b4c75cc92e7c1b2d7c26bef484ffd96fe550` on
`main`. Its native tree matches the [protected revision](../../task_135_handover.md).
A local clone reproduced 24 apparent changes on checkout. For those paths
only, the clone's private Git attributes disable text conversion. The
original checkout and its evidence files remain untouched.

On 2026-12-13 the Linux home filesystem had 257 GiB free. No D: mount
was available. Existing outputs included a 1.1 GiB native target and
179 MiB in the Lesscode cache. The external working directory is
`~/.cache/lesscode/import-reduction/`. Each worker builds in its own copy.

The network-isolated container uses Rust 1.98.1 on Debian Bookworm,
cargo-nextest 0.9.152 and the locked dependencies. The host runs
lesscode-core 2.5.1 and Kiro CLI 1.1.0. Kiro configuration and the full
check are in `config.txt` and `kiro.txt` in the external working directory.
The check exited 1 with 580 errors and 895 warnings. It measured 627 of
631 selected files. Four failed to parse. The existing `scan_imports`
findings are cyclomatic complexity 14 and nesting depth 6.

## Joint scope and tests

The locked `scripted_model` example built before two consecutive nextest
runs of the surface and regenerator suites. Both passed 86 tests with
zero skips. See `build.log`, `test1.log` and `test2.log`.

One Rust `deconvolute measure-scope` receipt (`scope.json`) covers the
six files below. It reports 133 functions, 303 call occurrences, 323
possible edges and 16 module hops. Name matches can overcount calls.
Manual inspection confirmed that the CLI dispatches to `surface::cli_run`,
then `derive_surface`. Both `top_level_kinds` and `scan_imports` call
`imported_names` for from-imports. Plain imports currently decode their
own children. Each scoped module marker precedes its `upsert`. The final
alias map feeds `scan_uses` after import events have been added to the
report. The CLI serializes that report through `receipt::dumps`.
The parser reads Python as data. These measurements do not check
Python recovery or report equality.

| Rust source under native/src | Lines | Statements | Decisions | Leaves |
| --- | ---: | ---: | ---: | ---: |
| surface.rs | 1149 | 305 | 191 | 8131 |
| main.rs | 167 | 28 | 35 | 1094 |
| receipt.rs | 122 | 48 | 22 | 841 |
| jsonval.rs | 128 | 18 | 33 | 947 |
| regenerator.rs | 2622 | 587 | 372 | 19583 |
| lib.rs | 638 | 131 | 73 | 4709 |
| total | 4826 | 1117 | 726 | 35305 |

Lines include blanks and comments. The external `counts.rs` uses the
locked Rust grammar and rejects parse errors. Statements count let
declarations, expression statements and empty statements. Decisions count
if expressions, match arms, for, while and loop expressions, try expressions
and short-circuit operators. Leaves count nonmissing syntax leaves outside
comments. Use the step verdict's own token measure for the zero growth gate.
Keep tests and measurement tooling separate from these production totals.
