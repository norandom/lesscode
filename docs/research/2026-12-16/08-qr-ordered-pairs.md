# R297 · Checking both positions in QR character pairs

**The pair check exposed 23 additional mapping errors.** On 24
deliberately changed copies of the Rust library `qrcode`, the original
tests caught one fault and the alphabet test caught none. The new
pair check caught all 24. Keeping both singles and pairs preserved all
30 earlier findings and met the research size budget. A separate
four-character error escaped both checks.

Written 2026-12-16 at 17:07 UTC. Setup started at 16:59:53 UTC.
The preregistered trials ran 17:01:01–17:07:18 UTC. Reviewed inline.
[Protocol](sg63/protocol.md) ·
[Prototype decision](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#sg63--qr-ordered-pairs--2026-12-16)
· [Source mutation criteria](../../../.kiro/specs/solver-guided-reduction/acceptance.md#what-each-result-means)
· [Predecessor R296](07-qr-alphabet-test.md).

## Why position matters

The Rust library `qrcode` packs two alphanumeric symbols into 11 bits.
The first value contributes 45 times its position in the alphabet. The
second contributes its position directly. The writer uses six bits
instead for a final unpaired symbol. A calculation can be correct on
every single character and still give the wrong answer for a pair.

In [R296](07-qr-alphabet-test.md), a deliberate change made `00` encode
as `01`. All 115 tests passed. The new [test file](sg63/segments.rs)
caught the wrong bytes `20 10 01` in place of `20 10 00`. This known
case does not enter the fresh score.

The pair test counts from 0 to 2,024. Dividing by 45 gives the index
of the first input character and the remainder selects the second.
The expected payload is the counter itself. A separate test checks
the 45 single characters. Both call the public writer on a clean normal
version 1 stream, require success and compare the bit count and all
three stored bytes. The header uses four mode bits and nine count bits.
Only the single character needs five trailing padding bits.

## What would disprove the proposal

Require all earlier detections and both the single-only and pair-only
controls. Require a new detection in each position and no undetected
fresh public difference that passes the original suite. The complete
file must stay below 1,090 bytes and 349 syntax tree leaves. Allow at
most 2,070 public calls per clean candidate run. The two loops make
exactly that many calls, 46 times the earlier alphabet test's count.
A failure can stop a loop early. This experiment makes no speed claim.

## Results

| Changes | Tried | Caught by original tests | Passed with no scored difference | Distinct misses | Of those, alphabet caught | Pairs caught | Combined caught |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Earlier files | 69 | 36 | 3 | 30 | 30 | 30 | 30 |
| First position | 12 | 0 | 0 | 12 | 0 | 12 | 12 |
| Second position | 12 | 1 | 0 | 11 | 0 | 11 | 11 |

Only distinct changed sequences across 2,221 scored calls that passed
the crate's original tests and doctests qualify as misses. The
[comparison](sg63/comparison.tsv) lists all 100 runs, including earlier
changes, controls and clean repeats. The input index starts at zero.
The hexadecimal mapping column gives the source byte followed by
its replacement. A failing assertion means a detection. The earlier
alphabet test and the new single-character check agreed on every file.

The same substitution can reveal different gaps depending on position.
In `first-00`, a space in the first position took the value of `Q`.
Space followed by zero produced `20 14 92` instead of `20 16 54`.
Only the new pair check failed. The reverse order was unaffected.
In `second-00` zero followed by space produced `20 10 1a` instead of
`20 10 24`. Two original tests already detected that version.
Both changes were confined to disposable copies.

## Cost and limits

| Complete integration file | Physical lines | Bytes | Syntax tree leaves | Syntax tree nodes |
| --- | ---: | ---: | ---: | ---: |
| R295, seven examples with helper | 49 | 1,090 | 349 | 253 |
| R296, alphabet | 15 | 629 | 150 | 110 |
| R297, singles and pairs | 27 | 799 | 228 | 173 |

The combined file costs 170 more bytes and 78 more leaves than the
alphabet test. Against the seven original examples it saves 291 bytes
and 121 leaves. Both native comparisons returned `marginal`. Even the
larger baseline has fewer than the required 400 leaves of absolute
saving. The research size budget and the native reduction threshold
answer different questions. All candidate support resides in the
27-line file. No production code, dependencies or callers changed.

The pair check alone caught all 30 earlier misses. The single-only
control shows why that result cannot justify removing the single
check. When a one-character segment containing `0` encoded as `1`,
both single-character tests failed and the pair test passed.

The longer control made only `12AB` encode as `12AC`. All 117 nextest
cases and the doctests passed. The observer saw 18 differences across
versions and prior states. In normal version 1 with no prior append,
the last byte changed from `a0` to `c0` at a length of 35 bits.
Enumerating every isolated pair does not exercise a second pair in
the same segment. The changes here also say little about rendering,
version-specific limits or the prevalence of naturally occurring errors.

## Source and execution

Local main `20625a9` excluded 42 unrelated paths. I verified and replayed
the [SG61 archive](sg61/receipts.tar.xz) and [SG62 archive](sg62/receipts.tar.xz)
before running this comparison. The source remains qrcode 0.14.1 at
`0695f037c5b43999a6cdf08984974b8d0388ad78` with MIT or Apache 2.0
licences, its packaged Cargo.lock and default image, SVG and pic
features. [R295](06-mixed-qr-mutations.md) records the source inventory
and caller scope. The responsibility is `Bits::push_alphanumeric_data`
in src/bits.rs. It writes the header, maps characters, folds the values
in base 45 and appends the requested bits. The observer stops before
symbol construction, rendering and decoding.

At 17:00:31 UTC, before writing the tests, I froze the changes with
[cases.py](sg63/cases.py). It reconstructed the 24 SG61 edits and 45
SG62 exchanges. For fresh edits it sorted the 45 documented symbols by
SHA-256 of ASCII SG63 followed by each raw byte. Each of the first 12
maps to the corresponding character in the next 12. One file changes
the first position and a separate file changes the second, for every
complete pair in a segment. A trailing single character is untouched.
The two positions share the same 12 substitutions. These are selected
challenges on inspected code, with no sampling of real-world errors.

The [runner](sg63/experiment.py) adds the two checks to the previous
115 nextest cases and runs all tests without early exit. It runs
doctests and the unchanged [observer](sg61/observe.rs) on each file.
The [audit](sg63/review.py) applies each new substitution to the input
before using the independent [bit-string calculation](sg61/inputs.py).
It compares all scored results, lengths and stored bytes including
errors, earlier appends and version boundaries. The remaining 211
unsupported single bytes stay outside the score. Each fresh change must
alter exactly 45 ordered pairs and zero single characters.

Trials ran serially in offline Linux x64 using rust:1.98.1-bookworm,
nextest 0.9.143 and Python 3.11.2. The frozen Lesscode 2.5.1 evaluator
matches SG62 by SHA-256. Its build revision is unknown. The archive
includes versions, tool hashes, the frozen selection, test and runner
hashes, source order, logs, output sequences and density receipts.

All 100 runs completed within the limits. The original clean crate
passed 106 nextest cases and 19 doctests with two ignored. With all
test additions it passed 117 nextest cases and the same doctests
before and after the changes. All 69 earlier files reproduced their
previous test outcomes and public observations. The identity control
matched the clean library. The wrong hyphen failed the original
example and both candidate checks.

An interim check compared the identity control's raw doctest names
with the clean source and stopped on the line shifts recorded in R296.
I verified the three offsets, retained exact comparison with the
archived identity run and used R296's line mapping for comparison with
clean code. No test or trial input changed. The audit rejected a clean
log substituted for the known pair failure and second-position outputs
substituted for first-position outputs.

The archive audit verified 516 files and seven support files and
reproduced the comparison byte for byte. The fresh execution recipe
below assembles the commands used in the trial. I ran the audit mode
of the script and checked its Bash syntax. The 100-run budget did
not include a second full build through the script.

## Replay

The [SG63 archive](sg63/receipts.tar.xz) SHA-256 is
`eafd54d48b7ffb5dc1936de15b0446583ce9d6a8ca890b08e66f336138176612`.
In an empty Linux container directory with copies of
[sg61](sg61), [sg62](sg62) and [sg63](sg63), use Python 3.11 and Bash.
The [replay script](sg63/replay.sh) creates `verified`, checks all
three evidence sets and reproduces the tables without building Rust.

```bash
bash sg63/replay.sh audit
```

For fresh execution use a separate empty directory with the same
three folders and matching `core` and `cargo-nextest` binaries on PATH.
See `out/tools.sha256` in the SG63 archive. Extract the SG61 archive in
another directory and run `cargo fetch --locked --target
x86_64-unknown-linux-gnu` inside its `base` with the same Cargo cache.
Disconnect networking and use the same Rust toolchain and limits.

```bash
bash sg63/replay.sh execute
```

## Next decision

**Keep separate checks for singles and pairs in this research example.**
The complementary controls justify both. A useful next experiment
would test whether a small selection of longer segments detects fresh
errors after the first pair and in an unpaired final character. Freeze
those changes and the additional call and source budgets in advance.
Use the known `12AB` case only as a control. No solver qualification,
general coverage claim or production adoption follows.
