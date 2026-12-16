# R295 · Mixing two rules missed four QR encoding test gaps

**Keep the integer rule for this operation.** The Rust library `qrcode`
appends letters, digits and punctuation to a bit stream. With 12 source
changes per strategy, increments of returned integers exposed seven
distinct behaviours missed by the library's tests. The fixed mix
exposed three of those seven. The native operators alone exposed none.
This result rejects a fixed equal split here.

Written 2026-12-16 at 16:34 UTC. Setup started at 16:26:28 UTC.
The preregistered comparison ran 16:27:59–16:33:45 UTC. Completed
and reviewed inline. [Protocol](sg61/protocol.md) ·
[Prototype decision](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#sg61--mixed-qr-mutations--2026-12-16)
· [Source mutation criteria](../../../.kiro/specs/solver-guided-reduction/acceptance.md#what-each-result-means)
· [Predecessor R294](05-matched-date-conversions.md).

## What the tests missed

For a single period in normal version 1, the original library returned
success and wrote 19 bits, stored as `20 0d 40`. Changing the value for
a period from 42 to 43 made those bytes `20 0d 60`, the encoding for a
slash. The return value and length stayed the same. All existing tests
passed. The new assertion for the period failed. This was an intentional
change to a disposable copy. The unmodified library matched every
expected result.

The same pattern held for `$`, `%`, `*`, `+`, `/` and `:`. Each of the
seven changes affected 106 scored inputs. The existing suite caught
changes to space and hyphen. The fixed mix found period, dollar sign
and colon. Its other integer slots went to the fallback for unsupported
bytes, hyphen and a numeric mode indicator.

## Hypothesis and comparison

In R294 the rules exposed different gaps in date conversion. Would
splitting the same budget uncover more than concentrating on one rule?
To qualify, the mix had to beat both single rules overall and lose to
neither in either round. Each finding required a change that passed
the original tests, changed a scored observation and failed an added
test for its first difference. Count identical sequences of scored
outputs once per strategy, including across rounds.

| Round | Strategy | Tried | Caught by original tests | Passed with no scored change | Distinct findings |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 | Native | 6 | 4 | 2 | 0 |
| 1 | Integer | 6 | 0 | 1 | 5 |
| 1 | Mixed | 6 | 2 | 2 | 2 |
| 2 | Native | 6 | 6 | 0 | 0 |
| 2 | Integer | 6 | 4 | 0 | 2 |
| 2 | Mixed | 6 | 5 | 0 | 1 |

The two surviving native changes removed capacity reservations. The
caller measured contents and length. It could not detect allocation
costs. The fallback integer change altered all 211 diagnostics outside
the documented alphabet and no scored call. Conversely, changing the
numeric indicator affected no call in this panel but failed eight
existing tests. Testing the whole crate mattered.

### Sensitivity to selection

Each round admits 20 ways to choose three of the six native changes
and 20 ways to choose three of the six integer changes. The
[audit](sg61/audit.py) recombines the observed outcomes. These 400
possibilities per round are derived from the same executions.

| Round | Zero findings | One | Two | Three | Best single rule |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | 0 | 200 | 200 | 5 |
| 2 | 80 | 240 | 80 | 0 | 2 |

Even the best such mix could only tie the integer rule in round two
and had to lose in round one. This calculation covers the selected
files only. Ten eligible native files never ran.

## Frozen inputs and execution

Local main `6d21c5c` excluded 42 unrelated paths. The local Cargo
archive for qrcode 0.14.1 identifies upstream revision
`0695f037c5b43999a6cdf08984974b8d0388ad78`. The archive includes the
MIT and Apache 2.0 licences, one manifest and the packaged lock.
I kept the default image, SVG and pic features. The source measurement
covered 13 library modules and the qrencode binary together. Five
examples sit outside that measurement. The structural report lists
149 functions and 307 edges. It does not establish runtime coverage.

`Bits::push_alphanumeric_data` calls the header writer, which reserves
storage, writes the mode and checks the length field. The payload
writer converts pairs to base 45 and appends their bits using the
number writer. The mode widths and casts involve types.rs and cast.rs.
Higher level callers include `push_segments`, `push_optimal_data`,
`encode_auto` and `QrCode` construction. The [caller](sg61/observe.rs)
stops at the public bit stream. It records errors, panics, length and
bytes. It does not observe rendering or scanner behaviour.

The [independent calculation](sg61/inputs.py) concatenates bit strings.
It covered all 45 single characters and 2,025 ordered pairs, 94 further
examples and 57 length cases. It included prior data, all four micro
versions, normal versions 1, 9, 10, 26, 27 and 40, and lengths below,
at and above the field limit. The clean results comprised 2,175
successes, 38 length errors and eight unsupported character set errors.
For instance, 512 letters on normal version 1 left four mode bits
stored as `20` after the length error. Diagnostics for the other 211
single bytes stayed separate throughout.

The clean runs and an equivalent integer spelling agreed on all
2,432 calls. A wrong hyphen changed 124 results including `AC-42` and
failed the original example test. The input file, expectations and
caller were frozen at 16:27:45 UTC before native enumeration.
The [selection script](sg61/rank.py) filtered 86 generated files to
22 native edits in the five declared ranges. Incrementing decimal
match results in those ranges produced 12 files. Every pool was
deduplicated and sorted by changed-file SHA-256. The first six of each
formed round one and the next six formed round two. Each mix alternated
the first three from each rule in its round. Selection was frozen at
16:30:13 UTC before any edited suite ran. The ordinary planner did
not select these changes.

The [runner](sg61/trial.py) used one serial offline Linux x64 container
with rust:1.98.1-bookworm, nextest 0.9.143 and Python 3.11.2. The
Lesscode 2.5.1 binary matches R294 by SHA-256. Its build revision is
unknown. The archive records tool hashes in `out/tools.sha256`, the
Rust pack hash in `out/mutations.json` and the dependency tree in
`out/tools`. All 36 slots compiled within the limits. The mixed arm
ran its 12 files again. Each matched its first execution on all calls
and original test outcomes. There were 24 distinct files. Equal numbers
of changes do not imply equal execution costs.

## Regression replay and review

The original suite had 106 nextest cases and 19 passing doctests with
two ignored. The [comparison table](sg61/comparison.tsv) uses zero-based
input indices. The first difference for each qualifying change became
one assertion in a shared 49-line integration test file. The clean
crate passed all 113 nextest cases before and after the second pass.
All 36 slots retained the original nextest outcomes and failed exactly
the predicted new tests. The seven cases caught all seven distinct
misses. Doctests ran during the original pass only.

The audit checks the choices against the pools, rebuilds the input
panel and assertions, compares repeated output sequences and checks
individual test names and results. I replaced one protected failure
log with a clean result in a separate copy. The audit rejected it at
`1-literal-1`. The archive replay verified 415 files and seven support
checksums and reproduced the table byte for byte.

## Replay

The [archive](sg61/receipts.tar.xz) SHA-256 is
`f0c3a61b3fd68d184aa33bba197186236dcaa38378ecf773e9408066bc796d6e`.
In an empty container directory with the [SG61 files](sg61), verify
the archived results without compiling the crate.

```bash
set -e
tar -xJf receipts.tar.xz
sha256sum --quiet -c SHA256SUMS support.sha256 out/frozen.sha256 out/selection.sha256 out/runner.sha256
(cd base && sha256sum --quiet -c ../out/files.sha256)
python3 -B audit.py > verified.tsv
cmp comparison.tsv verified.tsv
```

For fresh execution, use an empty `/trial` containing the archived
`base` directory, support files and matching `core` and `cargo-nextest`
on PATH. Fetch the locked dependencies from `base` with `cargo fetch
--locked --target x86_64-unknown-linux-gnu`. Disconnect networking and
run the following in Bash from `/trial`. Observe the protocol time
and disk limits. The archived time files describe the original run.

```bash
set -euo pipefail
export CARGO_NET_OFFLINE=true CARGO_PROFILE_TEST_DEBUG=0 CARGO_PROFILE_DEV_DEBUG=0 CARGO_INCREMENTAL=0
mkdir out
cp -a base trial
python3 -B inputs.py > out/inputs.tsv
(
  cd trial
  cargo nextest run --locked --offline --color never --no-fail-fast > ../out/setup.log 2>&1
  cargo test --locked --offline --doc > ../out/setup-doc.log 2>&1
  cargo build --locked --offline --lib > ../out/build.log 2>&1
  rustc --edition=2021 ../observe.rs -L dependency=target/debug/deps --extern qrcode=target/debug/libqrcode.rlib -o ../observer
  ../observer < ../out/inputs.tsv > ../out/setup-values.log
)
sha256sum protocol.md inputs.py observe.rs out/inputs.tsv base/Cargo.lock > out/frozen.sha256
timeout 600 core deconvolute mutate --lang rust --source base/src/bits.rs --out-dir native --out out/mutations.json
files=()
for f in base/src/*.rs base/src/render/*.rs base/src/bin/*.rs
do
  files+=(--file "${f#base/}")
done
timeout 600 core deconvolute measure-scope --lang rust --root base "${files[@]}" --out out/scope.json
python3 -B rank.py
sha256sum rank.py out/selection.json out/edits/* > out/selection.sha256
sha256sum --quiet -c out/frozen.sha256 out/selection.sha256
python3 -Bu trial.py > out/trial.log 2>&1
python3 -B audit.py > verified.tsv
cmp comparison.tsv verified.tsv
```

## Next decision

**Stop pursuing the fixed split on this responsibility.** The original
tests already detected most native changes. The remaining opportunity
was concentrated in punctuation values. R294 found complementary
errors elsewhere. Both experiments used inspected code. Neither
establishes a general ranking, a blinded score, solver capability,
compression or production approval.

A useful next experiment would measure whether one table-driven
assertion over the documented alphabet can replace the seven examples
and also detect previously untried mapping errors. Freeze independent
changes and the comparison budget before evaluating either test suite.
Report test size, new detections and any lost checks separately.
