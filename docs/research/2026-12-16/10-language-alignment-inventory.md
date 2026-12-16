# R299 · One language name cannot select every operation

**Close the Group A inventory and revise the proposal.** Four packs
analyzed both selected files. Three measured the full selected scope.
Only Python produced discovery evidence. JavaScript has no admitted
path. The TypeScript grammar rejected an actual package export. Even
on a successful scope, a name edge can point at an unrelated file.

- Written 2026-12-16 at 18:20 UTC. Setup through final core probe ran
  18:09:41–18:18:00 UTC. Case freeze at 18:15:23 UTC. Offline replay
  and substitution check at 18:19 UTC.
- Completed exploratory inventory H-ULS-A after [R298](09-language-support-inventory.md).
  The [protocol](uls-a/protocol.md) and case plan were frozen before
  core invocation. Interpretation and the audit were written afterwards.
- [Requirements 1–3](../../../.kiro/specs/unified-language-support/requirements.md),
  [validation plan](../../../.kiro/specs/unified-language-support/validation-plan.md)
  and [gate decision](../../../.kiro/specs/unified-language-support/prototype-gate.md).
  Design approval remains pending.

## Test and evidence

A single choice would suffice if every admitted name consistently
selected the appropriate grammar, scope, discovery and configuration.
One inconsistent choice or required file failure rejects that claim.
The [dispatch trace](uls-a/inventory.md) identifies static paths.
Planning and configured runs were inspected through help and source only.

[Replay instructions and archives](uls-a/README.md) include all expected
cases, hashes, licences, command lines, streams and timings. Main
`e679699f8ca70855c22f928dcbc5cb32eb693026` supplied a clean export,
native tree `97c161ad77262cb09706a75a78ae4da4fd484e49`. Local unrelated
changes were excluded. The single Linux x64 build used Rust 1.98.1,
Cargo.lock and ast-grep-language 0.51.0. Explicit selection of the
installed toolchain resolved an offline rustup preflight failure.
Cargo built core 2.5.1 in 30.01 s, SHA-256
`62675881c02a3301cae5e2512b5a8acb1615534785b4c9d88d0d0e8b389dee52`.

The five slices contained 24 measured files including five Rust files
with possible inline tests, seven separate tests and 23 context files.
The archives list 413 other regular files as omitted. The largest
selected slice had 15 files including context. Even counting all
synthetic inputs with it stays below 100. Truncation exercised a narrowed
root and one hop. The 101st-file cutoff was inspected in source and
`native/tests/discovery.rs:67` only. No target build, test, mutation,
solver, search, model, repair or publication ran.

| [Real cases](uls-a/real.md) | Two analyses | Selected scope | Function discovery |
| --- | --- | --- | --- |
| Python · itsdangerous decode | Both passed | 4 edges | Six files, two direct test calls, review required |
| TypeScript · uuid version | Both passed | Blocked by `export type *` in index.ts | Refused |
| JavaScript · uuid version | Both refused | Refused | Refused |
| Java · Commons CSV next record | Both passed | 80 edges including competing owners | Refused |
| Rust · qrcode alphanumeric data | Both passed | 99 edges including a spurious len candidate | Refused |

The [39 controls](uls-a/controls.md) narrow the interpretation. A TS
pack applied explicitly to identical .js source produced the same
analysis under two package modes after path normalization. In the mixed
case one explicit import yielded two name edges. Neither a suffix nor a
successful parse establishes module selection. Python refused stale
input after only a second-hop edit. Narrowing the root hid the helper
and left the call unresolved. Both review receipts remained incomplete.

All 85 [matrix rows](uls-a/matrix.tsv) ran, including six interface
queries and 20 exact A2 repeats. Each repeat matched exit, stdout and
stderr byte for byte. Of 36 refusals, nine discovery argument errors
returned 3 instead of the predicted 2. Both TypeScript scope refusals
were unexpected. The other 49 commands exited 0. Total probe time was
43.47 s, maximum 8.18 s. Sampled scratch including replay reached
619,620 KiB. No timeouts or retries. Offline replay reproduced the matrix
and rejected a substituted TypeScript receipt in a Python row. This
tests the research audit only.

## Reconciliation and cost

- [Driver parity](../../../native/tests/driver_parity.rs) loads five
  references across four languages, including two OpenUltraCode cases.
  Its Commons CSV revision `2bd66bf` has different Lexer bytes. Historical
  controls do not cover the new uuid export. Keep the [old adapter audit](../../../.kiro/specs/typescript-deconvolution-adapter/spec.json)
  open. R298 mutation results were separate snippet probes.
- The [architecture](../../multi-language-deconvolution.md) describes
  release 1.2.0. The pack list remains accurate. Its description of
  language independence concerns the shared driver. CLI selection,
  Python discovery and the bounded step obligation have their own rules.
  [Agent code rules](../../agents.md) and TSX comparison support are
  separate. The checkout and locally installed discovery and deconvolute
  guidance agree on Python discovery and four driver choices. They differ
  in terminology and cost guidance. No guidance was invoked or updated.
- First remove the repeated canonical name list and unsupported diagnostic
  in `normalize_lang` by using embedded pack identities plus explicit CLI
  aliases. Preserve exact stored names and the narrower discovery policy.
  Keep module context, declaration role and grammar evidence distinct.
  Recheck public error codes and historical receipts during migration.
- This inventory changed zero product files, callers, packs or dependencies.
  The proposed consolidation still needs compatibility checks and work
  on dialect selection, independent JS admission and TS grammar coverage.
  No measured savings, runtime behaviour, solver coverage, integration
  result or platform qualification follows.

## Next bounded question

For [9.6–9.7](../../../.kiro/specs/unified-language-support/requirements.md#requirement-9--qualify-alignment-before-claiming-delivery),
retain the Python and uuid paths as binding contrasts. They do not
supply the required pre-error state witness for every language. Freeze
additional stateful cases before B. One concrete starting path is Commons
CSV `LexerTest.testEOFWithoutClosingQuote` with strict EOF. Trace
`Lexer.nextToken` into `ExtendedBufferedReader.read`, track position at
lines 143–150 before the exception at `Lexer.java:386`, and distinguish
the three getCurrentLineNumber owners. Test whether a suppressed write
changes a subsequent observation with the same error. Require a separate
unresolved-dispatch case with divergent outcomes. Establish an independent
oracle, actual build inputs, limits and a cost target before execution.

Group A supplies adverse cases and a repeatable baseline. Groups B–D
remain unrun. Defer the separate experiment stream and subsequent C and
C++ extension. No production tasks or dependency changes are authorized
by this result.
