# R294 · Two ways to find missing date conversion tests

**Keep both rules for research.** The Rust library `httpdate` converts
date strings into system times. With 15 source changes each, incrementing
returned numbers exposed 11 distinct behaviours missed by the original
tests. Lesscode's native operators exposed seven. The two sets had no
overlap. A separate check for malformed days and years exposed three
more native cases. The apparent advantage depended on which inputs we
tried.

Written 2026-12-16 at 15:56 UTC. The preregistered experiment ran
15:51:15–15:53:47 UTC. The exploratory follow-up ran 15:54:49–15:55:05
UTC. Reviewed inline. [Protocol](sg60/protocol.md) ·
[Prototype decision](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#sg60--matched-date-conversions--2026-12-16)
· [Source mutation criteria](../../../.kiro/specs/solver-guided-reduction/acceptance.md#what-each-result-means)
· [Predecessor R293](04-returned-key-codes.md).

## What the library did

One change made the RFC 850 parser read February as March. The original
tests still passed. The changed library rejected a valid Tuesday,
1 February 2000. It also accepted `Wednesday, 01-Feb-00 12:34:56 GMT`
as 1 March. The first difference became a regression test. The second
is input 144 in the saved observations for `rfc-literal-3`.

Six of the seven native findings turned a normal parse error into a
panic on malformed text. For example, `imf-native-2` replaced error
propagation with an unwrap. The hour in `Sat, 01 Jan 2000 x2:34:56 GMT`
then caused a panic. The seventh native finding changed Monday's code
in the RFC 850 parser. These are deliberately changed copies. The
original library matched all 1,539 expected results.

## Matched comparison

[R293](04-returned-key-codes.md) tried 31 integer changes versus one
native change. Here each rule had five slots per format. A finding
requires a change that passes the original suite, alters public output
and fails the added test on the first differing input. Count identical
output sequences once per rule. The rule for returned numbers qualified
for more investigation only if it yielded more findings overall and
added a unique finding on at least two formats.

| Format and rule | Available | Tried | Caught by original suite | Passed with no observed change | Distinct findings |
| --- | ---: | ---: | ---: | ---: | ---: |
| IMF-fixdate, native | 8 | 5 | 1 | 2 | 2 |
| IMF-fixdate, returned numbers | 19 | 5 | 4 | 0 | 1 |
| RFC 850, native | 24 | 5 | 3 | 0 | 2 |
| RFC 850, returned numbers | 12 | 5 | 0 | 0 | 5 |
| asctime, native | 9 | 5 | 1 | 1 | 3 |
| asctime, returned numbers | 19 | 5 | 0 | 0 | 5 |

The integer rule met both conditions, adding unique findings in all
three formats. Native changes found more gaps for IMF-fixdate. The
integer rule's four extra findings overall came from the two legacy
formats after accounting for that deficit. Two native changes already
caught in RFC 850 produced identical results on this panel. No selected
file was duplicated, failed compilation or remained unjudged.

The [comparison table](sg60/comparison.tsv) identifies the changed
source line, operator, original suite outcome, number of changed inputs,
first difference and failing new tests. The 18 distinct first inputs
became 18 tests in 95 lines. Replaying all 30 changes with the same
25 tests caught all 18 qualifying changes and retained the nine
original detections. The clean library passed before and after replay.
The crate had no doctests. No change was adopted upstream.

## Why the input choice mattered

**Exploratory amendment, 2026-12-16.** After saving the primary results
and checksums, I inspected the three apparently unchanged native edits.
They replaced error propagation with unwraps in day or year conversion.
The initial inputs included day zero, but zero still parses as a number.
Validation rejects it later. The tests needed a failure at the earlier
conversion.

The [supplement](sg60/supplement.py) replaced each digit in the day
or year of 1 January 2000 with `x` individually, across all three forms.
It added 15 tests in 74 lines and reran all 30 files with the same
40 tests. Two IMF-fixdate changes and one asctime change now panicked.
A fourth native change had already failed the original tests.
All previous outcomes held. Both clean runs passed. Including these
additional cases gives 10 native versus 11 integer findings. Keep the
original comparison separate because the extra inputs came from
inspecting the survivors.

## Frozen inputs and execution

The local Cargo archive of httpdate 1.0.3 identifies upstream revision
`638da761065df8b67282b0a1d139c0a7e4a02429`. Both licences are in
the archive. One manifest declares a library and a Criterion benchmark.
The package lacked a lockfile. I generated and froze one for the
existing dependencies before disconnecting networking. No benchmark
ran. Both Rust modules were measured together. The public
`parse_http_date` calls the FromStr implementation, which tries the
three formats in order, validates a round trip and converts to
SystemTime. The seven embedded tests include assertions for every
format. A change to an earlier parser can affect later formats.

Lesscode ran from local main `1010697` with 42 unrelated paths excluded.
Linux x64 used rust:1.98.1-bookworm, nextest 0.9.143 and Python 3.11.2
for the experiment. The frozen 2.5.1 evaluator matched R293 by digest.
Its exact build revision remains unknown. The native CLI generated
99 files for date.rs. The [selection script](sg60/select_cases.py)
filtered by parser and ranked each pool by whole-file SHA-256. It
also applied R293's decimal match result rule in those same ranges.
This compares the stock mutation operators under a common selection
policy. The ordinary planner did not choose the sample.

The initial malformed month label `Xxx` produced duplicate strings for
months starting on the same weekday. The uniqueness assertion stopped
setup. Before any suite ran I used `X01` through `X12` and compared
all 30 edits byte for byte with the first selection. They matched.
The input panel and selection were frozen before execution.

Python's UTC calendar supplied expected seconds for each day of 2000
and 1 January of 1970, 1999 and 2069 in all three forms. Another 432
strings challenged invalid components, separators, truncation and
weekday agreement. The [caller](sg60/observe.rs) recorded seconds,
error or panic. Two clean runs and an equivalent integer spelling agreed.
A wrong January mapping failed the original suite and changed 34 results.
The [runner](sg60/trial.py) alternated the rules serially and ran the
original tests, doctest command and public observations for every file.
All limits held. Equal counts of source changes say nothing about
relative execution speed or generation cost.

## Replay

The [archive](sg60/receipts.tar.xz) SHA-256 is
`391e02e638afbf97a8d6dbb44ec2de74f39428c887c9cfb15ee7af74fd274ea5`.
In a clean Linux container with the [SG60 files](sg60), check the
archive and reproduce the score without running the specimen. The
[audit](sg60/audit.py) also checks each supplemental test result.
A separate replay rejected a substituted failure log.

```bash
set -e
tar -xJf receipts.tar.xz
sha256sum --quiet -c SHA256SUMS
sha256sum --quiet -c support.sha256
(cd out && sha256sum --quiet -c ../primary.sha256)
sha256sum --quiet -c out/selection.sha256
python3 -B audit.py > verified.tsv
cmp comparison.tsv verified.tsv
```

For fresh execution, use an empty /trial with the archived base/,
the four Python files, observe.rs and the verified core and cargo-nextest
binaries on PATH. Use the digests in out/frozen.sha256. Fetch the
locked dependencies for x86_64-unknown-linux-gnu before disconnecting
networking. Run with the C locale and no previous output.

```bash
set -e
export CARGO_NET_OFFLINE=true LC_ALL=C
mkdir out
core deconvolute measure-scope --lang rust --root base --file src/date.rs --file src/lib.rs --out out/scope.json
core deconvolute mutate --lang rust --source base/src/date.rs --out-dir native --out out/mutations.json
python3 -B select_cases.py
cp -a base trial
python3 -B trial.py
python3 -B audit.py > primary.tsv
python3 -B supplement.py
python3 -B audit.py > verified.tsv
cmp primary.tsv verified.tsv
```

## Next decision

**Proceed with research only.** The rules covered different mistakes.
A useful next test would compare a fixed mix against each rule alone,
keeping the total change budget fixed and freezing invalid inputs
before selection. Use a new responsibility. This experiment used one
sample per format on one inspected crate. It establishes no general
ranking, blinded score, solver transfer or production approval.
