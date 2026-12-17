# R324 · The Rust regression was hidden in a macro

**Revise.** The same native syntax walk retained all five pairs of
competing declarations. It found four focused test leads. The Rust
test that detected the state fault was missing from the call results.
Require an explicit gap at a macro before claiming complete discovery.

Written and executed 2026-12-17 between 20:01 and 20:04 UTC.
[Group 242](../../../.kiro/task_242_handover.md) covers A.3 and B.1
in the [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#static-leads).

## H-ULS-242 and method

[Protocol](uls-discovery/protocol.md) at 6fae341 and
[walk](uls-discovery/leads.rs) at b5e9b6b. Expect a lead to the
actual focused test as well as both declarations for every language.
Use the [R322 project slices](14-test-transfer.md), byte-checked
against the original baseline manifests including regressions and
observer-only alternatives. The [kit](uls-discovery/README.md)
layers over R320. It uses the same archived engine, project licences,
approved isolated JavaScript grammar, typed parsers and packs.
The command traverses files in sorted order, hashes inputs and
extracts declaration and access spans, imports, calls and possible
writes. All 30 invocations ran with no project tools on PATH.

## Evidence and falsification

| Target | Files | Declaration lines in archive order | Focused call lines |
| --- | ---: | --- | --- |
| Python | 13 | want_bytes 6 and 11 | test_cursor.py 11 |
| TypeScript | 18 | rng 9 and 6 | failure.test.ts 7 |
| JavaScript | 15 | rng 9 and 6 | failure.test.js 7 |
| Java | 17 | read 142 and 154 including annotations | PositionTest.java 12 and 14 |
| Rust | 13 | length_bits_count 10 and 217 | No call at indicator.rs 7 |

The two declarations stayed ambiguous even in the same Java file.
The Rust test invokes push_alphanumeric_data inside assert_eq!. The
ordinary call walk reported only Bits::new and Version::Micro there.
[R322](uls-transfer/audit.txt) independently shows the regression
failed on the fault. The missing call defeats the all-five prediction.
The two UUID tests call v4 but bypass the rng declaration. They are
leads to v4 only. No indirect call graph or effect proof follows.

Both [audits](uls-discovery/audit.txt) matched. Every repeat and
restoration was byte-identical. Changing a test alone invalidated
all five snapshots. Malformed tests and the 257th file each stopped
every language. The first [compile](uls-discovery/compile-failure.txt)
failed at pack error conversion. One [correction](uls-discovery/correction.sh)
restored the build. [Focused nextest](uls-discovery/nextest.txt)
passed 13 tests, 236 skipped. No production pack changed.

## Cost and limits

The corrected build took 24.47 seconds after partial compilation.
The dev executable grew by 48,392 bytes over R320. The 87-line
walk adds six CLI lines. Setup, wiring, scan and audit add 114 lines and reuse earlier
build scripts. CLI calls cost 2.747 seconds summed. Scratch reached
833,024 KiB. File roles are heuristic. Unparsed files retain digests.
The node limit checks a collected walk, so it cannot bound parser
allocation. Access sites include writes. Snippets can truncate at
128 characters. The review digest comes from the caller. The trial
cannot establish authoritative selection, parse macro expansions,
validate a loaded test, or replace ordinary discovery and planning.
