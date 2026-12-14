# R261 · Win64 binaries reproduced the source-derived dictionary ID under Wine

Written and executed 2026-12-14 UTC. The offline check ran from 16:43:12
to 16:43:35 UTC after toolchain setup. Follow-up to the
[Linux LP64 trial](18-compiler-derived-byte-order.md), under the
[C and C++ target contract](../../../.kiro/specs/solver-guided-reduction/targets.md).
The [protocol](sg29/protocol.md) froze the ABI, corpus and controls before
compilation and scoring.

## Decision

The byte-order result transfers to the Windows x64 data model in the
cross-compiled specimen. With a 32-bit unsigned long the witness remained
0x00010000. The public C++ probes returned 256 on the upstream and candidate
C libraries and 0 on the narrowed control. These are Windows PE binaries
executed by Wine 8.0 on Linux. Native Windows and macOS runs remain open.

## Checks and boundaries

Clang 14 parsed both real C macro expansions with the Windows GNU target
and MinGW headers. Its target definitions and the compiled C++ caller
independently required 8-bit bytes, 16-bit shorts, 32-bit ints and longs,
and 64-bit pointers. The Rust extractor used the SG27 expression subset
with the operand and hold widths set for LLP64. The solver model's input
sort was 32 bits. Each arm's two source expansions produced identical
expressions. Replacing the macro argument with a post-increment was
rejected before execution.

| Check | Observation |
| --- | --- |
| Derived models versus independent byte reversal, including narrowed reference | UNSAT for disagreement |
| Derived original versus candidate | UNSAT for disagreement |
| Derived original versus adverse | SAT, witness 0x00010000 |
| Windows C++ callers of the three MinGW C libraries | All returned Z_NEED_DICT, consumed six input bytes and produced zero output bytes. Dictionary IDs were 256, 256 and 0. |
| Upstream Windows example.exe | Original and candidate exited 0. The adverse executable exited 1 with uncompress error −3. |
| Upstream C++ iostream3 application | Original and candidate stdout matched. Both compressed files per arm decoded to the expected bytes. |

The upstream ordinary example already detects the adverse fault. The
solver gives a localized witness and the compiled replay verifies its
effect. This is one pinned library, GNU Windows ABI, fixed expression
subset and emulated runtime. The Linux native Z3 process and Rust extractor
ran on the build host. Windows-native installer behavior, MSVC compatibility
and production integration were outside the trial.

## Replay

From the repository root export TRIAL as a new absolute scratch directory.
Run [setup.sh](sg29/setup.sh) and [run.sh](sg29/run.sh) with bash. Setup
downloads the pinned zlib archive and the [56 package files](sg29/packages.sha256).
The build container installs those packages offline and runs the experiment
as the invoking user. The [receipts](sg29/receipts.tar.xz) include the
three formulas, both expansion locations per arm, ABI definitions, solver
query and answer, executable identities, dictionary IDs, ordinary example
outputs, and compiler and Wine versions. The archive was extracted and
checked against the original results. Keep the [prototype gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md)
at **revise**.
