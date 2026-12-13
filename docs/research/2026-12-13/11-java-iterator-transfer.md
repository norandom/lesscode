# R233 · What Tree-sitter can transfer

Written and executed 2026-12-13 on Linux. [SG8 freeze](../../../.kiro/specs/solver-guided-reduction/sg8.md) at 1de64ad.

## Decision

Include C and C++ in [target qualification](../../../.kiro/specs/solver-guided-reduction/targets.md).
Both grammars build. Neither raw source passed. The JVM transfer passed
its bounded controls. Overall **revise**.

## Hypothesis and falsification

Enabling two grammar features should permit clean definition and call
extraction on each source. One error or missing node defeats that claim
for the file. Separately, the shared solver path should reproduce every
observation of the frozen Java protocol. One mismatch, missed witness,
false alarm or accepted negative control fails that transfer.

## Frozen inputs and method

Use the revisions in SG8 and [input hashes](sg8/inputs.txt).
Run [prepare.sh](sg8/prepare.sh) from the repository with a fresh directory
mounted as /trial. Place the zlib and GoogleTest checkouts under madler/zlib
and google/googletest. In rust:1.98.1-bookworm run sh context.sh and
`cargo build --manifest-path native/Cargo.toml --target-dir target --bin sg8`.
The first build lacked the vocabulary include. Preserving the native/
layout fixed it. The [context probe](sg8/context.sh) uses GCC and G++ 12.2,
checks the actual translation units and filters preprocessor output by
file markers to exclude headers.

Extract Commons CSV src/main/java (tree 8ca3a6cfdd9d1ed86508f5e8e61ffbb234ccad49)
in /trial. The local archive differed from the historical Windows ZIP.
The revision, parser content and IO jar match. Use io.jar, Temurin 21 at
jdk/, released Linux x86_64 lesscode-core as core and extracted Debian
Z3 and libz3-4 4.13.3-1 at z3/. Set LD_LIBRARY_PATH to
/trial/z3/usr/lib/x86_64-linux-gnu. In an offline Linux container run
[compile.sh](sg8/compile.sh), target/debug/sg8 and
`sh check.sh 0 1 2 3 4`. Length zero ran separately with the same empty
PATH. Use [verify.sh](sg8/verify.sh) with jq and awk. [regression.sh](sg8/regression.sh)
writes regression.smt2 for Z3 and stale.json for bound-check.

The [Rust probe](sg8/trial.rs) reuses the [R146 extractor](../../experiments/state-consolidation/iterator-discovery/guard_trial.rs)
and its independent GuardReplay JVM observer. Only the leading guard is
lowered. Supplied transitions track closure, pending record and count.
Each fixed-length word encodes successive observations as base 32 digits
of four times the outcome index plus the count (0 to 2). The observer
also asserts the initial count. The batch JVM starts a fresh parser per
history. A separate JVM replays each witness.

## Evidence and results

[Parser output](sg8/extraction.txt) uses tree-sitter-c 0.24.2 and
tree-sitter-cpp 0.23.4. Counts include recovery and macro artifacts.

| Source | Raw definitions / calls | First error | Preprocessed definitions / calls | First error |
| --- | --- | --- | --- | --- |
| zlib adler32.c | 5 / 12 | 41,10 at ZEXPORT | 5 / 3 | none |
| GoogleTest gtest-filepath.cc | 19 / 99 | 270,38 in Windows branch | 19 / 71 | 149,23 at path(*this) |

Both passed compiler syntax checks for the Linux configuration. The C++
error persisted in the active branch at original line 273. The counts
do not establish call resolution or recall.

[Five receipts](sg8/results.json) and [independent comparison](sg8/verified.json)
agree on all 363 arm histories. No clean differences. One changed history
at length three and seven at four. Both witnesses replayed. After
hasNext, close, next the [original](sg8/witness-base-changed-base.json)
throws and the [planted variant](sg8/witness-base-changed-changed.json)
returns oak. Both retain record number one. Unsupported OR and source
drift failed extraction. A stale class digest failed with exit 3.
[Controls](sg8/controls.txt) include SG7 length-two solver answers
unsat for shared and sat for rounding. This reused saved expressions
without rerunning Rust target executions.

## Limits and interpretation

One translation unit per language and one Linux build configuration.
The Java fixture has two records and a known injected defect. No new bug,
compression, production step integration or Windows result is claimed.

## Tool/spec consequence and next gate

Keep the shared Rust solver driver. Evaluate compiler-backed source
locations and binding on the rejected C++ declaration before trusting
scope. Test real mixed C and C++ calls and qualify each operation separately.

## COBESY check

The raw syntax prediction failed twice. Preprocessing recovered only C.
The independent JVM observation supports a bounded guard transfer.
A changed transition outside the guard remains outside the extractor.
