# A2 · Five ordinary paths

The 20 invocations are in `real.tar.xz` under `out/A2`. Counts below
are analysis sites on the first two files and then functions, distinct
edges and module hops for the complete selected production slice.

| Target | Analysis | Scope | Discovery | What the source check adds |
| --- | --- | --- | --- | --- |
| Python | 36, 34 | 10, 4, 1 | Review | Both `load_payload → base64_decode` and `base64_decode → want_bytes` occur. Discovery visits four source files and two tests, excludes py.typed, identifies two test calls and leaves len, base64.urlsafe_b64decode and BadData unresolved. |
| TypeScript | 8, 4 | Parse refusal | Refused | Analysis of version and validate separately cannot establish their edge. NodeNext configuration and the .js import spelling need resolution against authored files. |
| JavaScript | Refused twice | Refused | Refused | The direct call at version.js:4 and the regex in validate.js are visible manually. No admitted ordinary path. |
| Java | 268, 295 | 60, 80, 6 | Refused | nextRecord reaches Lexer.nextToken and Token.reset by name. One unqualified getCurrentLineNumber in the INVALID branch produces three candidate owners including Lexer and ExtendedBufferedReader. Keep the receiver question open. |
| Rust | 270, 28 | 61, 99, 10 | Refused | push_alphanumeric_data → push_header → types.rs length_bits_count is present. The same scope links len to bits.rs even though data and chunk are slices at bits.rs:447,450. A name edge cannot prove this binding. Inline test text is present, with no test caller edge to push_alphanumeric_data. |

All eight successful analyses returned 0 with no declared gaps. Python,
Java and Rust scopes returned 0. Every refusal returned **3**. The four
non-Python discovery refusals contradict the predicted argument error
code 2 only. `native/src/main.rs:151–166` maps both argument diagnostics
and command errors to 3. Preserve the message to distinguish them.

## TypeScript scope blocker

`ts-scope.stderr` reports `src/index.ts:1:7`. Column 7 starts `type` in
`export type * from './types.js';`. The locked tree-sitter-typescript
0.23.2 `typescript/src/grammar.json` rule `export_statement` permits
`export *` and `export type` with an `export_clause` (braces). It lacks
this combination. See `native/Cargo.lock:684` and the error walk and
zero-based columns in `native/src/adapters/driver/tree.rs`. The failure
occurs in syntax parsing, before import resolution. The omission of
types.ts from the slice cannot explain the parser error. Retain the barrel in the repeat.
Require this form in a separate grammar evaluation before claiming this
project slice. No dependency change was tried.
