# R417 · Six equal errors and five unresolved source paths

- Written 2026-12-19 at 09:59 CET. Executed 09:57:48–09:59:12 CET.
- Completed, preregistered [H-ULS-347](uls-state-comparison/protocol.md)
  at 17c4278c following [R416](01-native-producer.md).
- [B entry and bounds](../../../.kiro/specs/unified-language-support/prototype-gate.md#production-group-gates)
  and [implementation](../../../.kiro/specs/unified-language-support/verification/group-b.md)
  for 2.2–2.3, requirements 4.2–4.7, 5.1–5.4 and 9.6–9.7.

## Decision and disproof

Use the order-sensitive comparison for a verified three-event window
under a reviewed schema. Retain the gap as well as a witnessed change.
Directly applying 2.1 to the five R300 operations failed the admission
check on every project. Stop that shortcut. None of the archived
records supplies a current worker or a release result.

The comparison would fail if equal errors hid different later state,
if a stable control differed, if missing or reordered observations
allowed agreement or if unknown dispatch erased a difference. A
wrong affirmative binding would also stop the responsible resolver.
These tests separate extraction, dispatch and comparison.

## Method and evidence

Use the [R300 sources, licensing and observations](../2026-12-16/11-bindings-and-effects.md)
and [frozen kit](../2026-12-16/uls-b/README.md) with its checksums.
Extract sources.tar.xz and runs.tar.xz into empty scratch.
Use the [new kit](uls-state-comparison/SHA256SUMS) as /support, the R300
kit as /kit and scratch as /trial, the working directory. Mount the
locked Linux core built at fe3869d6 as /core. Run in offline Rust
1.98.1 bookworm containers with two CPUs and 2 GiB of RAM.

```sh
python3 -B /support/select.py
rustc --edition 2021 -D warnings /support/compare.rs -o compare
python3 -B /support/evaluate.py
python3 -B /kit/audit.py > expected.tsv
cmp expected.tsv /kit/observations.tsv
```

[Results](uls-state-comparison/results.tar.xz) include the five discovery
outputs, commands, timestamps, tool identities, raw comparison input
and decisions. The driver read committed files from the build archive
and verified R300 input hashes. No worktree edits or solver inputs.
The [caller windows](uls-state-comparison/evaluate.py) use manually
reviewed offsets. The [comparison](uls-state-comparison/compare.rs)
receives the prior state, error and later read from both arms with
a separate instrumented candidate output. No arm labels or expected
values enter the Rust decision. R300's own audit ran afterward.
Its output matched all eleven archived oracle rows byte for byte.

| Target | Production discovery result | After the same error in R300 |
| --- | --- | --- |
| Python | Serializer test and both want_bytes definitions retained. Relative import and dynamic scope remain unresolved. | Cursor 3 versus 0 |
| TypeScript | The explicit JS request for native.js needed emitted-module resolution. Seed refused. | Bytes 64 and 128 versus 0 and 0 |
| JavaScript | No declared package module mode. The experiment's imposed ESM mode is outside this snapshot. Seed refused. | Bytes 64 and 128 versus 0 and 0 |
| Java | Reader alternatives and LexerTest retained. CSVParserTest.java hit the reference limit. | Position 5 versus 4, line 1 versus 0 |
| Rust | Both length_bits_count declarations retained. The Mode receiver needs item evidence. | One bit and [128] versus zero and [] |

All 54 comparisons met predictions. Eighteen reference, equivalent and
restored controls agreed. All six edits changed a later read. Six each
of dropped state, reordered events, unresolved equal samples and
substituted plain outputs withheld agreement. Six differences survived
an independent dispatch gap. The longest discovery took 22.12 seconds
rounded up. One build, five discovery calls, no correction, 134 new
support lines, 22,704 KiB scratch and 262,164 compressed result bytes.
There is no code reduction claim.

## Consequence

The fixed positions and labels are trusted observer conventions.
This trial distinguishes the caller-visible state after an error.
It cannot recover intervening writes from final state or authenticate
attempts, loaded code or runtime selection. Keep the application-specific
observer separate from the shared comparison. A current producer must
supply source-linked events and sufficient binding and execution evidence
before either arm can contribute agreement.
