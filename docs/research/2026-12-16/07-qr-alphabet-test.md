# R296 · One alphabet test for QR encoding

**The alphabet test caught 16 additional mapping errors.** On 45
deliberately changed copies of the Rust library `qrcode`, the existing
tests missed 23 character swaps. The seven examples from R295 caught
seven of those swaps. One test covering the full alphabet caught all
23 and retained all earlier detections. It also used less code than
the archived examples. All three added suites missed a separate error
that affected only pairs.

Written 2026-12-16 at 16:44 UTC. Setup started at 16:37:58 UTC.
The preregistered comparison ran 16:39:28–16:43:28 UTC. Reviewed inline.
[Protocol](sg62/protocol.md) ·
[Prototype decision](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#sg62--qr-alphabet-test--2026-12-16)
· [Source mutation criteria](../../../.kiro/specs/solver-guided-reduction/acceptance.md#what-each-result-means)
· [Predecessor R295](06-mixed-qr-mutations.md).

## What the test checks

[R295](06-mixed-qr-mutations.md) found seven punctuation values that
could change without failing any existing tests in the Rust library
`qrcode`. Its seven new tests each append a single character to a clean
bit stream. They check the result, bit length and stored bytes.

The [replacement](sg62/alphabet.rs) uses the position of each character
in the ordered QR alphabet as its expected value. In normal version 1
the four mode bits encode 2, the nine length bits encode 1 and the next
six bits hold that position. Five trailing zero bits complete the third
byte. For example, `1` is at position 1, so it encodes as `20 08 20`.
A swapped mapping can leave both the success result and 19-bit length
intact while changing the bytes.

In `swap-10`, I exchanged the values for `0` and `5`. The library's
tests and both sets of seven checks passed. The alphabet test reported
`0` as the first failure. The stored bytes were `20 08 a0` in place
of `20 08 00`. This was a change to an isolated copy of the library.

The test exercises the public writer once per character. It reports the
first failing symbol. The seven separately named examples can report
several failures in one run. A [compact control](sg62/compact.rs) loops
over the same seven fixed byte triples to separate the cost of the old
test setup from the cost of covering the alphabet.

## Decision rule and results

The alphabet test had to preserve every previous and fresh detection,
add a distinct detection on the fresh changes and use fewer bytes and
syntax tree leaves than the archived tests. No production reduction
threshold changed. A fresh finding requires a changed sequence of public
observations that passed every original test. Identical sequences count
once. The [comparison](sg62/comparison.tsv) includes all trials. In its
three added test columns, a failure means the test detected the change.

| Changes | Tried | Caught by original tests | Passed with no scored change | Distinct misses | Of those, seven examples caught | Compact loop caught | Alphabet caught |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Previous | 24 | 14 | 3 | 7 | 7 | 7 | 7 |
| Fresh swaps | 45 | 22 | 0 | 23 | 7 | 7 | 23 |

Across all 45 swaps, including the 22 already caught, each seven-case
suite detected 13 and the alphabet test detected 45. The two seven-case
suites agreed on every file. The broader coverage came from checking
more symbols. For example, swapping slash and colon failed two archived
examples but counts as one changed behaviour. No earlier detection was
lost. The three earlier files without a scored difference were the two
capacity changes and the unsupported-byte fallback from R295.

## Cost of the complete test files

| Integration test file | Physical lines | Bytes | Syntax tree leaves | Syntax tree nodes |
| --- | ---: | ---: | ---: | ---: |
| Seven archived cases and their helper | 49 | 1,090 | 349 | 253 |
| Compact seven-case loop | 19 | 617 | 186 | 116 |
| Alphabet test | 15 | 629 | 150 | 110 |

The alphabet test removed 461 bytes and 199 leaves from the archived
file. The compact control alone saved 473 bytes and 163 leaves.
Against that control, the alphabet test costs 12 more bytes and uses
36 fewer leaves. All three native comparisons returned `marginal`. The
absolute minimum saving is 400 leaves, more than the entire original
file. The new tests are self-contained. No production helper, dependency
or caller changed. The scripts and observer belong to the experiment.

## Checks and limitations

The pair control changed only the two-character segment `00` to encode
as `01`. The independent caller saw `20 10 01` in place of `20 10 00`.
All 115 nextest cases passed. Correct mappings for individual symbols do
not establish correct pairing. Neither single-character loop checks
other versions, prior appends or errors. The broader public panel was
used to judge the changed programs. It would not ship with the test.

The identity control preserved all 2,432 observations. Changing the
hyphen to the plus value failed both the original example and the
alphabet test. Both seven-character suites passed that change. These
controls and the earlier files are separate from fresh detections.

## Frozen inputs and execution

Local main `ff35f50` excluded 42 unrelated paths. I verified the
[SG61 archive](sg61/receipts.tar.xz) and reproduced its comparison
before using its source, tests, inputs and public observer. The package
is qrcode 0.14.1 at revision `0695f037c5b43999a6cdf08984974b8d0388ad78`
with the packaged Cargo.lock, the default image, SVG and pic features
and MIT or Apache 2.0 licences. R295 records the library modules,
binary, examples and caller scope. The operation remains
`Bits::push_alphanumeric_data` in src/bits.rs. It writes the header,
maps each symbol with `alphanumeric_digit` and packs pairs in base 45.
Rendering and decoding remain outside the observation.

At 16:38:51 UTC, before writing the new tests, I froze the source
changes with [freeze.py](sg62/freeze.py). The script sorts the 45
documented characters by the digest of `SG62` followed by the raw
byte. Each change exchanges two neighbours in this circular order
before the original digit match. Each character participates twice.
This uses no previous failure labels. The swaps share characters and
target exactly the mapping the candidate enumerates. They are a
deliberate challenge on inspected code. They cannot estimate the
frequency or variety of natural errors.

The [runner](sg62/run.py) compiled three separate integration binaries
beside the original tests in one disposable crate. It ran nextest with
early exit disabled, doctests and the unchanged [observer](sg61/observe.rs)
for each file. The observer records the result, length and bytes or a
panic. For each fresh exchange, the [audit](sg62/verify.py) swaps the
positions in the independent [bit-string calculation](sg61/inputs.py)
and compares all 2,221 scored calls, including any earlier append.
The remaining 211 bytes outside the documented alphabet are unscored.

Trials used offline Linux x64 in rust:1.98.1-bookworm with nextest
0.9.143 and Python 3.11.2. The frozen Lesscode 2.5.1 evaluator matches
SG61 by digest. Its build revision is unknown. The archive records
tool hashes, test sources by hash, the selection and run order, all
test and observation logs and the native density receipts.

All 74 runs completed within the limits, including two clean runs and
three controls. The original clean crate passed 106 nextest cases and
19 doctests with two ignored. With all additions it passed 115 nextest
cases and the same doctests before and after the changes. The 24 earlier
files reproduced their previous test outcomes and public observations.

The first audit stopped because Rustdoc includes source line numbers
in test names. The identity, pair and swap changes insert a line above
three examples in bits.rs. I checked the original lines 604, 628 and
641 and mapped only their one-line shifts for those edits. The archive
retains the failure and verifier change in `out/line-check.log` and
`out/line-fix.diff`. The inputs, suites and results stayed frozen.
The corrected audit rejected both a clean log substituted for the
`swap-10` failure and a doctest log missing the required shift.
The replay verified 391 archived files and seven support files and
reproduced the comparison byte for byte.

## Replay

The [SG62 archive](sg62/receipts.tar.xz) SHA-256 is
`40ba7cf3e399f60729b7dd675c84ef4beef6f0e6a36c7a3afd830c917df885b1`.
It reuses the source and input evidence from SG61.
Start in an empty Linux container directory with copies of both
[sg61](sg61) and [sg62](sg62). Run the first block to reproduce the
comparison without building Rust code.

```bash
set -euo pipefail
cp -a sg61 old
cp sg62/{*.py,*.rs,*.md,comparison.tsv} .
(
  cd old
  echo 'f0c3a61b3fd68d184aa33bba197186236dcaa38378ecf773e9408066bc796d6e  receipts.tar.xz' | sha256sum -c -
  tar -xJf receipts.tar.xz
  sha256sum --quiet -c SHA256SUMS support.sha256
  python3 -B audit.py > verified.tsv
  cmp comparison.tsv verified.tsv
)
tar -xJf sg62/receipts.tar.xz
sha256sum --quiet -c SHA256SUMS support.sha256 out/frozen.sha256 out/runner.sha256
python3 -B verify.py > verified.tsv
cmp comparison.tsv verified.tsv
```

For fresh execution, use a separate empty `/trial` directory. Repeat
the first block only through the closing parenthesis. Place matching
`core` and `cargo-nextest` binaries on PATH, using the hashes from the
archived `out/tools.sha256`. In `old/base` run `cargo fetch --locked
--target x86_64-unknown-linux-gnu`. Disconnect networking and run
the following in Bash from `/trial` with the same time and disk limits.

```bash
set -euo pipefail
export CARGO_NET_OFFLINE=true CARGO_PROFILE_TEST_DEBUG=0 CARGO_PROFILE_DEV_DEBUG=0 CARGO_INCREMENTAL=0
mkdir out
cp -a old/base trial
(
  cd trial
  timeout 120 cargo nextest run --locked --offline --color never --no-fail-fast > ../out/setup.log 2>&1
  timeout 120 cargo test --locked --offline --doc > ../out/setup-doc.log 2>&1
)
python3 -B freeze.py
sha256sum protocol.md freeze.py out/choices.tsv old/out/{regression.rs,inputs.tsv} old/observe.rs old/base/Cargo.lock > out/frozen.sha256
date -u +%FT%TZ > out/frozen
sha256sum run.py alphabet.rs compact.rs > out/runner.sha256
date -u +%FT%TZ > out/start
timeout 1220 python3 -Bu run.py > out/run.log 2>&1
date -u +%FT%TZ > out/end
for pair in "old/out/regression.rs alphabet.rs original" "old/out/regression.rs compact.rs seven" "compact.rs alphabet.rs direct"
do
  set -- $pair
  core deconvolute density --lang rust --baseline "$1" --candidate "$2" --out out/"$3".json || test $? = 1
done
sha256sum --quiet -c out/frozen.sha256 out/runner.sha256
python3 -B verify.py > verified.tsv
cmp comparison.tsv verified.tsv
```

## Next decision

**Keep the alphabet test as a research example.** The exchanges
establish that these assertions observe wrong single-symbol mappings.
They do not justify a general test generator, solver qualification or
production adoption. The pair control exposes a specific next question.
Can a compact check of ordered pairs catch faults confined to the first
or second position while keeping the single-symbol detections? Freeze
independent pair faults, test size and execution budgets first. Keep
the known `00` control separate from any new findings.
