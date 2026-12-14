# R259 · Compiler-derived byte reversal reproduces the dictionary ID

Written and executed 2026-12-14 UTC, between 16:29 and 16:37. This Linux
prototype follows [R235](../2026-12-13/13-integer-fidelity.md) and the
[C and C++ target contract](../../../.kiro/specs/solver-guided-reduction/targets.md).
The [protocol](sg27/protocol.md) was written after inspecting the pinned
source and baseline AST and before executing the three-arm comparison.

## Decision

The active C expansions support source-derived checking of this operation
on the tested Linux ABI. Z3 found no input on which the extracted upstream
and candidate expressions disagreed. It found a narrowing witness that
changed the identifier returned to a C++ caller from 256 to 0. Keep the
scope at this expression and ABI. Production pack support and a portable
replacement remain open.

## Source and controls

The zlib build at 51b7f2abdade71cd9bb0e7a373ef2610ec6f9daf compiles
inflate.c. The ZSWAP32 definition in zutil.h is used twice, to set the
dictionary ID and to check a trailer. The experiment changed that definition
in two disposable copies. The candidate byte-swaps an unsigned int and
widens the result. The control first narrows to unsigned short. The upstream
test program and C++ iostream3 test supplied external callers. The dedicated
[C++ caller](sg27/dictionary.cc) used the public C API and checked the
return status, input consumption, output count and observed dictionary ID.

The [Rust driver](sg27/lower.rs) reads Clang 14's C AST for the actual
inflate definition. The source locator selects both macro calls by the
ZSWAP32 and hold spellings. The two sites must yield the same formula.
The driver retains the expansion and spelling ranges and follows the
compiler's conversions, operand widths and casts. It accepts a limited
set of expressions; a repeated argument with a post-increment was rejected
as an unsupported unary operation before executing it. An early locator
also matched Clang's implicit builtin declaration. Restricting the search
to the function definition resolved that ambiguity. Setup additionally
required Clang's pinned libz3 shared library.

| Linux x86-64 check | Result |
| --- | --- |
| Source-derived versus independent SG10 models on all 64-bit inputs, three arms | UNSAT for disagreement |
| Source-derived original versus candidate | UNSAT for disagreement |
| Source-derived original versus narrowed control, restricted to 32-bit inputs | SAT at 0x00010000 |
| C++ call to each compiled C library on the witness | Original 256, candidate 256, adverse 0 |
| Compiled SG10 value matrix | 396 model matches per arm across 132 rows, including one repeated witness |
| Upstream static ordinary and 64-bit tests | Original and candidate passed both. Adverse failed the ordinary test with uncompress error −3 |
| Upstream C++ stream program | Original and candidate stdout matched. Both compressed files in each clean build decoded to the expected bytes |

The ordinary suite already caught the adverse change. The solver supplied
a localized input and an independent public-API replay. These checks do
not establish incremental detection beyond the suite. A repeat on the
same host produced the same solver query and answer. Clang's Windows
target reported a four-byte unsigned long and failed the LP64 precondition.
This was a compiler-target check. Native Windows behavior remains unverified.

## Reproduction and limits

From the repository root, export TRIAL to a new absolute scratch directory
and run [setup.sh](sg27/setup.sh) followed by [run.sh](sg27/run.sh) with
bash. The scripts fetch and hash the SG9/SG10 inputs and locked Rust
dependencies, then build and check offline in the pinned Linux image.
GCC built the upstream libraries and G++ built their callers. Clang
used the C11 translation unit. Native Z3 4.8.12 had ten seconds per query.
The [receipts](sg27/receipts.tar.xz) include the derived formulas, source
ranges, queries, answers, value matrix, ABI definitions, upstream tests,
binary and AST hashes, and C++ observations. AST dumps can be regenerated;
compiler-local declaration IDs may change between processes.

Portable adoption would require compilers without this builtin, the relevant
build configurations, C and C++ packs, and whole-scope measurement. No
production replacement was made. This result advances the source-derived
C operation and its C++ boundary within the [prototype gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md).
