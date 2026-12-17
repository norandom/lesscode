# R322 · Reaching a declaration does not identify a regression

**Revise.** In all five slices the project suite and observer reacted
to an edit in the expected declaration. Two focused regressions
bypassed that declaration. One suite used both overloads. Python
reached the edited function during setup. Do not transfer a call
witness from an observer to a particular test.

Written and executed 2026-12-17, live 19:56–19:57 UTC, for
[group 240](../../../.kiro/task_240_handover.md) and the
[gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#test-transfer).

## H-ULS-240 and method

[Protocol](uls-transfer/protocol.md) at 1b350c8, [controller](uls-transfer/compare.py)
at 27d0365. Test the prediction that the observer, suite and isolated
regression react to the same declaration alone. A different outcome,
an earlier call or a competing overload defeats that inference.
Use the [R300 bindings and providers](../2026-12-16/uls-b/effects.md),
[R303 inputs](../2026-12-16/uls-c/README.md) and
[replay kit](uls-transfer/README.md). Original, named callee throwing
a marker, alternative throwing it, state fault and restored copies
were built separately. In each copy run the existing slice and the
focused regression separately before the observer. Each failure in
the declaration comparison had to name the marker. Source manifests
retain the changed path. No new tracing code.

## Evidence

| Slice and passing tests at baseline | Where the chosen change surfaced | Alternative and limit |
| --- | --- | --- |
| itsdangerous 2.2.0, 41 | Serializer construction reached want_bytes through signer._make_keys_list before loads. The cursor test also stopped early. | The observer namesake was outside the test process. No witness for the intended call in this failure. |
| uuid v11 TS, 10 | The options test avoiding native randomUUID failed. The buffer regression passed with supplied bytes. | Browser rng had no observed effect. The original unconditional throw broke narrowing at rng-browser.ts:22 with TS2722. Kept the failed build and used [one setup correction](uls-transfer/correction.sh) for that arm alone, retaining strict compilation. |
| uuid v8 JS, 5 | The distinct UUID test failed. The frozen array regression passed. | No observed effect from browser rng. This slice uses the R303 module scope and globals bridge. |
| Commons CSV, 33 | The no-argument read affected LexerTest, the position test and the observer. | The array overload broke testBackslashWithEscaping through isEscapeDelimiter. The position test and observer still passed. |
| qrcode 0.14.1, 49 | Mode affected test_data_too_long and overflow_keeps_indicator. | Other is confined to the observer. The slice uses R303's reduced crate and smoke test. |

All five state faults passed existing suites and failed the respective
focused regressions. The same application errors left cursor 0 instead
of 3, bytes 0 and 0 instead of 64 and 128 in the two UUID paths,
position 4 instead of 5 and zero bits instead of one. Restored stdout
matched all originals. The five earlier provider contrasts remain open.
This experiment cannot infer exhaustive dispatch or the loaded tests
of another attempt. Preserve the Rust solver obligations separately.

[Two audits](uls-transfer/audit.txt) agreed on 86 calls, 62.928
cumulative seconds including the failed build. Scratch 586,592 KiB.
180 new lines including setup and audit, reusing the 54-line runner
and R300 observers. The [tools](uls-transfer/tools.sh) used the earlier
hashes except for pinned cargo-nextest 0.9.152. No installed path,
ordinary native verdict or production change follows.
