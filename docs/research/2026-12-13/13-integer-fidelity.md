# R235 · A narrowing error changed zlib’s dictionary ID

Written 2026-12-13 UTC. Completed 16:43:55–16:44:56 UTC that day.
[Requirement 9](../../../.kiro/specs/solver-guided-reduction/requirements.md#9-qualify-each-target-independently),
[SG10](../../../.kiro/specs/solver-guided-reduction/sg10.md) frozen at
0cb77a8 after [R234](12-compiler-binding.md). The additional two modified
inflate builds were exploratory.

## Decision and falsification

Keep **revise**. The manual model predicted all 396 compiled values.
This justifies a small compiler extraction experiment. R234 established
binding only. Here a wrong width should produce a specific disagreement
visible through the public C API. A missed control, unexpected solver
answer or single value mismatch would reject the corresponding claim.

## Frozen inputs and method

Use the [R234 Linux image and zlib revision](12-compiler-binding.md#frozen-inputs-and-method)
under the zlib license. From the repository root with a fresh absolute
TRIAL directory, download the two inputs before disconnecting the runner.
The experiment uses only the hashed files. Existing local evidence,
handovers and the active import declaration are outside the inputs.

```sh
set -eu
probe="$PWD/docs/research/2026-12-13/sg10"
(cd "$probe" && sha256sum -c SHA256SUMS)
curl -fsSL https://codeload.github.com/madler/zlib/tar.gz/51b7f2abdade71cd9bb0e7a373ef2610ec6f9daf -o "$TRIAL/zlib.tgz"
curl -fsSL https://deb.debian.org/debian/pool/main/z/z3/z3_4.8.12-3.1_amd64.deb -o "$TRIAL/z3.deb"
timeout 900 docker run --rm --network none -u "$(id -u):$(id -g)" \
  -v "$TRIAL:/trial:ro" -v "$probe:/probe:ro" -w /tmp \
  rust:1.98.1-bookworm sh /probe/check.sh > "$TRIAL/replay"
sed '1d;$d' "$probe/results.txt" | diff - "$TRIAL/replay"
```

[Build and guards](sg10/check.sh) use GCC 12.2 C11 -O2 and Rust 1.98.1.
Makefile.in builds inflate.o and test/example.c calls inflate. The
[C harness](sg10/probe.c) links inflate, inftrees, inffast, zutil,
adler32 and crc32. In inflate.c:595 the buffer is unsigned long.
The active zutil.h:251 macro sees unsigned 64-bit operands after
conversion of the positive masks. Both left shifts follow masking and
each lane occupies distinct bits. The [model](sg10/model.smt2) uses
logical shifts and modular addition. The builtin takes the low 32 bits
and the return widens to 64 bits. The adverse arm loses bits 16–31
before zero extension. The [Rust driver](sg10/main.rs) invokes Z3
4.8.12 twice per arm with default settings and a ten-second limit each.

## Evidence and results

Initial archive extraction failed because the unprivileged process
could not change /tmp metadata. Creating a private work directory fixed
setup. The original caller passed at 16:44:03–09 UTC. The expanded
[run](sg10/results.txt) finished at 16:44:41 UTC and a fresh container
matched its output excluding timestamps. [Hashes](sg10/SHA256SUMS)
cover this final apparatus. Both the changed mask and incorrect
32-bit long assumption were rejected.

| Check | Observation |
| --- | --- |
| Clean model disagreement over all 64-bit words | UNSAT |
| Adverse model disagreement restricted to 32-bit inputs | SAT at 0x00010000 |
| 132 rows × three compiled functions | 396 matches, 83 rows differed between original and adverse |
| Header bytes 78 20 00 00 01 00 | Z_NEED_DICT, six bytes consumed, no output, IDs 256 / 256 / 0 for original / clean / adverse |

The witness duplicates one single-bit case, leaving 131 unique inputs.
The three builds repeat this matrix. In the two exploratory builds both
macro calls were redirected to the tested functions in disposable copies.
Only DICTID at line 812 executed. Its assignment to state->check and
strm->adler exposed the error before decompression.

## Limits and next gate

The proof concerns manually written formulas. The compiled checks sample
one Linux ABI. No upstream suite, CHECK trailer path at line 1197,
side-effecting macro arguments, C++ or Windows run was included.
The text guard checks the active definition, without tracing expansions.
No production or test changes, replacements adopted or savings claimed.
Research added 180 physical lines across Rust, C, shell and SMT-LIB.
C scope measurement remains unavailable. Inline review only.

Next freeze a compiler-derived version of the same model. Require
expansion locations, operand widths and casts to agree with the manual
reference. Test a changed conversion and reject repeated evaluation
of a side-effecting argument. Defer production planning under the
[prototype gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md).
