# A1 · Selection paths at e679699

The freeze at 18:15:23 UTC has SHA-256
`7a01444fd872f18d121ac9c98a49d630cea352ceea6cce22b4fc6f08c5d6b815`
for `out/freeze.sha256`. The six version and help probes returned 0.
The binary identifies as lesscode-core 2.5.1. The command list includes
`discover` even though the summary above the list omits it.

Source locations below are relative to `native/src` unless indicated.
Only help and version were executed in A1.

| Decision | Source | Current effect |
| --- | --- | --- |
| Compile | `native/Cargo.toml:12`, `out/build.jsonl` artifact ast-grep-language 0.51.0 | Java, Python, Rust and TypeScript grammar features. No dedicated JavaScript feature. |
| Load | `adapters/driver/tree.rs:23`, `registry.rs:7–34` in the same directory | Parse a grammar name, then require availability. Four embedded JSON packs. Lookup compares exact language strings. |
| Dispatch | `main.rs:147–148`, `cli_deconvolute.rs:167–177,205–239` | Analysis, scope and mutation lower-case four canonical names and accept py, ts and rs. The unsupported diagnostic restates the list. Neither js nor javascript maps to a pack. |
| Suggest | `cli_deconvolute.rs:23–47,181–204`, `scope/discovery.rs:7,53,122–160` and `scope/discovery/review.rs:41–68` | Literal python only. Python pack digest, .py inventory, refusal before reading file 101, snapshot check, one hop and mandatory review. |
| Report | `adapters/driver/cli.rs:115–160` and `calls.rs:102–112,141–174` | Analysis v2 reports canonical lang, digest, gaps and passed. Scope reports lang, digest, file facts and name edges. Neither establishes dispatch. |
| Configure | `adapters/driver/config.rs:25` and `run_command.rs:189,222–223` | One language selects the embedded pack and labels the run with language and digest. |
| Check | `step/declaration.rs:48,165`, `step/plan.rs:237`, `step/check.rs:139`, `step/repair_handoff.rs:15` | One declaration language flows into configuration and exact lookup. Help allows config or declaration for planning. No independent JavaScript choice. |
| Compare | `lib.rs:114–116` | Extension mapping includes pyi, mts, cts and tsx. This is a separate metrics path. |

A shared list alone cannot represent these differences. Preserve
operation-specific limits when reviewing any consolidation.
