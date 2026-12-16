# Group B · Binding and effects · 2026-12-16 UTC

[Group A](../10-language-alignment-inventory.md) left five manual binding
decisions and five manual pre-error comparisons. Can the existing native
commands select the correct target in all five, distinguish the ordered
outcomes and withhold a complete verdict on a divergent dispatch after
one sample? A missing alternative, wrong binding, unavailable decision or
missed difference leaves that row open. A false acceptance stops expansion
of that mechanism for diagnosis. Test independently whether compiler or
runtime evidence and one ordered comparison can expose those differences.
Manual fixtures cannot demonstrate automatic extraction.

## B1 · Limits and isolation

Start setup 18:30 UTC, finish by 19:15 UTC. Linux x64, at most 2 GiB
scratch, 100 distinct source and test paths per target before cloning,
one Python discovery hop and no traversal outside the listed source roots.
External declarations and platform libraries are build inputs. Fifteen
read-only core calls at 30 s each. Up to 47 isolated command batches
at 45 s each plus one setup correction per affected language, preserving
failed logs. No retry on behavioural mismatch. At most 100 paired
comparisons and no search, solver or project test runs. No new product
dependencies or product edits. To replace manual work require all ten
decisions with zero per-edit translations, zero new runtime requirements
for structural use and at most 500 physical lines of research harness,
including preparation, probes, launch and checking. Charge all adapters
and supporting code. The budget limits this spike only.

Use [A's frozen build, revisions and licences](../uls-a/protocol.md).
Start at Lesscode 8231210, clean tracked inputs only. Preserve the A
scopes including the full TS export refusal. Verify the pinned sources
against A's archive digests. [Selected sources](sources.tar.xz) include
licences, support files and test leads. [Preparation](prepare.py) defines
the exact inclusion list. Exclude every other archive member. The Rust
harness replaces lib.rs and compiles four modules without features,
retaining inline test text. TS compiles a NodeNext subset without the
barrel. JS runs independently as ESM with a local package marker. Neither
exercises browser remapping or the release build. Scope includes the
Python, Java and Rust observers and both callback declarations for each
uuid version. The .mjs client stays external. Keep these controls separate
from upstream product counts.

[Inputs](inputs.sha256) bind sources, changed arms, commands from A,
the frozen core, Node 24.22.1 and package archives. Use only declared
target dependencies, TypeScript 5.0.4 and Node declarations from its
lock via [fetch.sh](fetch.sh), Commons IO 2.16.1 and Codec 1.16.1 from
the CSV POM. No package hooks. [Run](run.sh) in pinned offline containers
with CPython 3.11.2, Rust 1.98.1 and Temurin 21.0.13.1. Use stages
`scopes`, `sample`, `challenge` in order. Preserve exits and both streams.
Compare the original A scopes by exit and content, then inspect new
[scope and discovery calls](scope.py) for selected definitions, locations,
alternatives, test links, gaps and evidence of refusal. Unsupported
commands and incomplete review cannot establish a semantic refusal.

## B2–B3 · Predictions and independent observations

For each [command](arm.sh), start with fresh state. Compare unmodified
code, an appended blank line, each suppressed write and a fresh restored
copy. Compare stdout with a separate traced run of each. The traced copy
adds stderr markers or Python profiling. Require stable public outputs
on equivalent and restored copies. Inspect traces against these source
predictions. Require an unchanged error class and message or Rust variant
on the invalid input, and the predicted state difference. A valid input
need not hide the fault. Reorder two events and discard the state to
challenge the comparison. Never give the checker both arms from one model.

| System and test lead | Binding to check | Order and concrete oracle | Unresolved choice after sampling the first |
| --- | --- | --- | --- |
| itsdangerous · test_serializer.py test_file and test_bad_signature_exception | serializer.py:336 imports encoding.want_bytes over the observer namesake. Default Signer.unsign competes with TimestampSigner and Other. | Signed 7 returns 7. BytesIO containing bad starts at 0. Read advances to 3 before unsign raises BadSignature for absent dot. getvalue leaves 0. | Other.unsign returns the JSON bytes for 7 on the same invalid stream. |
| uuid TS · src/test/v4.test.ts buffer and range cases | v4.ts:15 imports rng.ts via ./rng.js over rng-browser.ts. Check compiler resolution, erasure and runtime stack. | Stub the pool refill with zeros. Direct and supplied zeros give 64 at 6 then 128 at 8. With a 15-byte destination, RangeError follows both writes to the supplied array. Omitting them leaves two zeros. | options.rng from ones gives first byte 1 instead of 0 on a fresh valid buffer. |
| uuid JS · test/unit/v4.test.js buffer and rng cases | v4.js:7 imports rng.js over rng-browser.js. Inspect the independent Node stack. | Same direct and supplied bytes. A frozen empty output array raises TypeError on copy after both writes. Omission leaves zeros. | Repeat the callback contrast on JS alone. |
| Commons CSV · LexerTest.testEOFWithoutClosingQuote | Lexer.java:107 selects ExtendedBufferedReader.getCurrentLineNumber over Lexer and CSVParser. Distinguish read() from bulk read in bytecode. | Strict a,"b starts the second token at 2. EOF advances position to 5 before IOException. Suppression leaves 4. Independently omit the EOF line increment, expect public line 0 instead of 1 after the same exception. Closing the quote returns b. | A failing Reader replaces StringReader on the same input. Expect reader failed instead of strict EOF. |
| qrcode · bits.rs:478–481 | bits.rs:324 selects types.rs Mode.length_bits_count over Other. Check MIR. | Empty Micro(2) accepts A. For ABCDEFGH expect one mode bit before three-bit count overflow, DataTooLong and [128]. Suppression leaves zero bits and []. | Select push_byte_data instead of push_alphanumeric_data, expect UnsupportedCharacterSet. |

## B4 · Review

Run the alternate dispatch only after the single-choice observations.
Check its prefix against the original sample, compare the last outcome
with the selected call, and audit whether native evidence retained both
possibilities and withheld completeness. Keep traces, local interventions,
gaps and historical A results separate. Require a reproducible adverse
case and a bounded revision before any further feasibility proposal.
Protected repairs, stale step evidence, suite survival and actual crossings
belong to later groups. No design approval follows from this work.
