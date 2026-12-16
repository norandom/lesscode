# SG61 · Does a fixed mix uncover more missing checks?

Preregistered on 2026-12-16 after [R294](../05-matched-date-conversions.md)
under the [source mutation criteria](../../../../.kiro/specs/solver-guided-reduction/acceptance.md#what-each-result-means).
Review inline. Use fresh code inspected before the experiment. No blinded
score, solver, production approval or upstream change.

## Scope and controls

The Rust library qrcode 0.14.1 appends an alphanumeric segment to a
bit stream. Use Cargo archive SHA-256
`d68782463e408eb1e668cf6152704bd856c78c5b6417adaee3203d8f4c1fc9ec`
and its lock. Preserve default features and all original tests. Linux
x64, offline Rust 1.98.1, nextest 0.9.143 and R294's evaluator by hash.
Measure related modules together. Limit changes to these full bodies
in src/bits.rs, including shared code even when a branch is unused.

| Inclusive lines | Work |
| --- | --- |
| 33–73 | Append a number and check its width |
| 76–79 | Reserve storage |
| 192–212 | Write the mode |
| 323–329 | Write a segment header |
| 420–454 | Map digits and append the alphanumeric payload |

Freeze the input file, independent expected results and public caller
before enumerating changes. Check result, bit length and all stored
bytes, including partial state on error. Use every single and ordered
pair from the 45-character alphabet on normal version 1. Challenge
empty input, prior state, normal and micro versions, unsupported modes
and length field limits on both sides. All other single bytes are an
unscored diagnostic because the method documents an alphabet constraint.
Repeat clean runs. Require equivalent spelling to agree, a deliberate
wrong hyphen to change the example bytes and fail an original test.
Exclude controls from scoring.

## Allocation and decision

Enumerate native mutations with the frozen Rust pack. Independently
increment each decimal match result by one as in R294. Filter to each
reviewed range and deduplicate by entire changed-file SHA-256. Sort
each pool by ascending digest. Require at least 12 files per pool.
Use ranks 1–6 in round one, 7–12 in round two. Per round run six native,
six integer and a fixed mix of the first three of each, interleaved.
Rerun the mixed changes independently. Verify repeated observations and
test outcomes. Every slot costs one even on a duplicate or failed build.
Do not replace changes. Do not select by test outcomes.

Run the original suite, doctests and public caller for each buildable
change. Freeze the first changed scored input for each surviving change.
Replay all slots with one shared regression suite. Require clean passes
before and after. Count a finding for a distinct output sequence across
the scored inputs only when the original suite passed and the first
difference failed its new assertion. Count identical behaviour once per
arm. Never count the shared slots as independent evidence.

Prefer the mix for further study only if its distinct total beats each
single rule across the two rounds and it loses to neither in either
round. Otherwise retain the stronger single rule on this example, keep
ties unresolved and report contributions unique to the other rule.
Describe sensitivity to which three of each six enter the mix by
enumerating all 400 such subsets per round from measured outcomes.
Those are derived comparisons only.

Stop on drift, missing outcomes, unstable controls or timeouts. Record
compiler errors separately. Allow 25 minutes from enumeration, 4 GiB
scratch, 600 seconds per native command and 120 per build, suite or
observation. Use serial trials. No new input cases after the freeze.
