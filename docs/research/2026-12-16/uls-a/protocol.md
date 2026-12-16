# Group A freeze · 2026-12-16 UTC

Question from the [validation plan](../../../../.kiro/specs/unified-language-support/validation-plan.md) —
can an ordinary caller use one language choice across analysis, scope,
discovery and planning? Reject that hypothesis on one conflicting
selection, missing target, unmarked recovery or incompatible identity.
Record static paths separately. Inspect all five rows. Isolate unsafe
acceptances and withhold that capability before further trials. Never
infer runtime or binding support from successful syntax.

## Limits and inputs

Start 18:09:41, deadline 18:54:41. One locked offline Linux x64 build
within 600 s including toolchain selection, 4 GiB scratch, 30 s per
probe, 85 of 150 core invocations planned, no retries. One exact clean
repeat of each real case. At most 100 source and test files per target,
including controls, counted as distinct input paths. Challenge truncation
by narrowing a source root and by crossing the one-hop limit. Inspect
the 100-file stop statically. No project execution, mutation, dependency
installation or change of production files. Compare manual tracing with
the supplied scope. Seek removal of a redundant selection list without
adding a grammar dependency for existing rows.

Use main `e679699f8ca70855c22f928dcbc5cb32eb693026`, tracked `native` and
`.kiro/vocabulary.toml`, Rust 1.98.1. Freeze binary, source, toolchain,
packs, archive digests, member lists, selected file bytes, controls and
argv before A1. `prepare.py` defines ordered scope, separate tests and
metadata. Exclude every other member, including other callers, build
tools and resources. These slices cannot establish repository coverage.
Obtain GitHub archives via `https://codeload.github.com/OWNER/REPO/tar.gz/refs/tags/TAG`
or the named Cargo crate. Verify against `out/archives.sha256`.

| Key | Source and licence | Archive revision | Independent source and test expectation |
| --- | --- | --- | --- |
| py | pallets/itsdangerous 2.2.0, BSD-3-Clause | 096c8d42545d3b68ea21a4f890fb2b2d8979c0bd | `url_safe.py` calls `encoding.py:28`. Decode via `want_bytes` or raise `exc.BadData`. See `test_encoding.py:21–30`. |
| ts | uuidjs/uuid v11.0.5, MIT | 46ada3cbc4acdc907dd6924eaedcc2c53dc6095a | `version.ts:3` calls `validate` via a .js specifier, reads the version digit or throws. See `version.test.ts` and `test_constants.ts`. |
| js | uuidjs/uuid v8.3.2, MIT | ed3240154759b748f6a3b7d545f3b10759ee4ba7 | `version.js:3` calls `validate.js`, reads a digit or throws. See `test/unit/version.test.js`. Versions are independent examples. |
| java | apache/commons-csv rel/commons-csv-1.11.0, Apache-2.0 | 74e12741b24e724bb2e60109daa0c834fd75a68a | `CSVParser.java:752` calls `Lexer.nextToken` on a reused token. Empty input yields null in `CSVParserTest.testEmptyFile`. |
| rs | qrcode-0.14.1.crate, MIT or Apache-2.0 | 0695f037c5b43999a6cdf08984974b8d0388ad78 | `bits.rs:446` calls `push_header` which consults `Mode` in `types.rs`. Inline tests at 465–481 cover `AC-42` and errors. Keep test contamination visible. |

## Readout rules

- A1 expects version and five help surfaces. Trace the actual dispatch,
  configuration, pack and receipt source. Distinguish embedded lookup
  from aliases and metrics.
- A2 and A4 expect the four admitted packs to analyze the first two
  scope files (0 clean, 1 declared gaps) and measure the listed files
  together (0). Compare names and edges with the trace. JavaScript
  should be unsupported (3). Only literal `python` should discover
  (0 with incomplete review, others rejected by argument parser at 2).
  Compare both streams, codes, pack identities and semantic fields.
- A3 expects canonical aliases on analysis, explicit rejection of unknown
  names, no implicit JavaScript admission and at most structural results
  when TypeScript is forced. `syntax-only` predicts acceptance without
  runtime assurance. Require refusal or a visible gap for broken syntax
  and JSX syntax through plain TypeScript. Compare identical bytes across
  suffix and nested package changes. Require ambiguity refusal, selection
  by line, and review of exclusions, missing helpers and indirect calls.
  Reuse the full discovery snapshot on unchanged input and then a changed
  second-hop helper. The latter must fail. `@full` is the only substitution.
- Keep failures and diagnostics. Repeat the independent A2 baseline only.
  No design approval follows from this inventory.
