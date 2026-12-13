# R234 · A compiler identified the reference that the grammar missed

Written 2026-12-13 UTC. Executed 16:30:46–16:32:04 UTC the same day.
Completed Linux research for [requirement 9](../../../.kiro/specs/solver-guided-reduction/requirements.md#9-qualify-each-target-independently).
[SG9](../../../.kiro/specs/solver-guided-reduction/sg9.md) was frozen at
45d4641 after [R233](11-java-iterator-transfer.md).

## Decision

Clang bound the active GoogleTest reference and a real zlib C++ caller
linked to C and replayed the expected file operations. Keep compiler
binding as a candidate for ambiguous declarations. The overall gate
remains **revise**. No production pack, solver model or reduction was tried.

## Hypothesis and falsification

R233 showed that preprocessing alone left a syntax error. A compiler
should identify the declaration and its use in the active branch and
distinguish a valid copy from a reference. A name match alone would
accept both. Separately, a call attributed to a C API must agree with
the object symbols and the executed call sequence. Any missing binding,
accepted negative control, unexpected call, failed byte comparison or
changed stdout rejects the corresponding claim.

## Frozen inputs and method

Use the [SG8 revisions](../../../.kiro/specs/solver-guided-reduction/sg8.md)
of GoogleTest (BSD 3-Clause) and zlib (zlib license, separate permission
in contrib/iostream3/README). Download GitHub codeload tar.gz archives
by full commit into a fresh trial directory as googletest.tgz and zlib.tgz.
In its llvm/ subdirectory use Debian bookworm amd64 packages from
`apt-get download clang-14 libllvm14 libclang-cpp14 libclang-common-14-dev libz3-4 jq libjq1 libonig5`.
Match [all archive hashes](sg9/inputs.sha256) before replay. No upstream
working tree, user configuration or system zlib installation is needed.
Use rust:1.98.1-bookworm, Linux x86-64 image ID
`sha256:93ce27a88655056a51dbdd8f5f2d7ddc071c7b0070fb288a37b5a285fc83971e`.
From the repository root set TRIAL to that absolute directory.

```sh
probe="$PWD/docs/research/2026-12-13/sg9"
(cd "$probe" && sha256sum -c SHA256SUMS)
out=$(mktemp -d)
docker run --rm --network none -u "$(id -u):$(id -g)" \
  -v "$TRIAL:/trial:ro" -v "$probe:/probe:ro" -v "$out:/out" \
  -w /out rust:1.98.1-bookworm sh /probe/check.sh
```

[Extraction](sg9/extract.sh) selects C++17 methods by qualified name.
[The query](sg9/binding.jq) joins Clang declaration IDs within one AST
and translates offsets using the pinned source. DirectoryExists checks
the path via Stat and IsDir. Its callers include recursive directory
creation and tests in googletest-filepath-test.cc. This arm checks only
the binding used by Stat. No GoogleTest suite ran.

[The replay](sg9/check.sh) uses the C sources listed by Makefile.in for
the static library with C11 and POSIX headers. The upstream iostream3
test opens output and input streams through gzfilebuf::open. Its mode
conversion precedes gzopen, which delegates to gz_open in gzlib.c.
The stream stores the returned handle and configures its buffer on success.
The C++ caller sets failbit on failure. A [linker wrapper](sg9/wrapper.c)
observes the paths, mode strings and result classes. The [missing file
control](sg9/missing.cc) checks stream state. These are manual probes,
with no search, random input, solver calls or changes to the Rust driver.

## Evidence and results

The first run used pre-extracted trees. The [recorded replay](sg9/results.txt)
extracted fresh inputs, explicitly ran the reference predicate against the
copy and repeated both arms within the 20-minute budget.

| Check | Observation |
| --- | --- |
| GoogleTest active branch | One const FilePath reference at line 273, initialized from `*this`. The c_str receiver at line 287 referenced the same declaration. |
| Copy control | Compiled and retained the receiver link. The reference predicate returned false. |
| C boundary | At zfstream.cc line 67 the callee takes two const char pointers and returns gzFile. nm reported undefined gzopen in zfstream.o and a text definition in gzlib.o. |
| Link control | Omitting gzlib.o produced an undefined reference to gzopen. |
| Buffered and unbuffered I/O | Both stdout hashes matched. All four decoded payloads matched the literal expected bytes. The trace showed write then read for each file in order. |
| Missing input | One failed read open. The stream failed, remained closed and created no file. |

## Limits and interpretation

These observations distinguish a reference from a value and observe one
C API. They do not establish general binding recall, Windows behavior,
macro provenance, ABI portability or complete stream semantics. The
checks use fixed locations, ASCII prefixes and a test-specific call list.
The comparison covers decoded bytes, not compressed file identity.
The probe added research apparatus only. Production source, callers and
tests were unchanged. No maintenance or compression benefit was measured.

## Tool/spec consequence and next gate

Keep the [target limits](../../../.kiro/specs/solver-guided-reduction/targets.md).
Before proposing an adapter, challenge one deterministic operation with
explicit widths, a clean rewrite and an adverse variant against compiled
results. Require independent handling of macros and target-dependent
integer conversions. SG9 supplies no evidence for automatic model
extraction, step integration or adoption.
