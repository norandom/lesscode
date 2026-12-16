# SG60 · Do changes to returned numbers expose more untested date conversions?

Preregistered on 2026-12-16 before generating mutations. Follow
[R293](../04-returned-key-codes.md) and the [source mutation criteria](../../../../.kiro/specs/solver-guided-reduction/acceptance.md#what-each-result-means).
Review inline. This is a matched source mutation experiment on new
code chosen after inspecting the source and tests. No blinded score,
solver, input generation comparison, upstream edit or release decision.

## Population and selection

The Rust library httpdate 1.0.3 parses a string to SystemTime. Use
archive SHA-256 `df3b46402a9d5adb4c86a0cf463f42e19994e3ee891101b1841f30a545cb49a9`.
No lock was packaged. Freeze the generated Cargo.lock at
`d2cf47a18ecfd83f3cad80aed8704772df792968aa513e8066f232d95ff10fe6`.
Use both Rust modules, the full original suite, default features,
Linux x64, offline Rust 1.98.1, nextest 0.9.143 and the R293 evaluator.

Select five distinct changed files per rule per format inside
src/date.rs. Use inclusive ranges 277–314 for IMF-fixdate, 316–368
for RFC 850 and 370–416 for asctime. Include the nested weekday helper.
Require more than five available changes in each pool. Rank each pool
by ascending SHA-256 of the entire changed file and take the first five.
Freeze all 30 selections before testing. No replacements or early wins.

1. Enumerate the stock Rust operators using deconvolute mutate. Keep
   changes whose generating site lies entirely in the range and whose
   changed text stays there.
2. Use R293's decimal match result rule on the same ranges. Add one
   to a single result between the arrow and trailing comma. No changes
   to expressions, call arguments, labels or the original suite.

## Evidence and decision

For each change run the same original nextest suite and doctests, the
same external Rust caller and one shared regression suite. Alternate
rules within format and rank. Charge unbuildable changes to their slot
and report missed observations separately. Stop on infrastructure
failure, drift, timeout, nondeterminism, missing inputs or failed
controls. Do not equate no observed change with equivalence.

Before scoring, freeze valid dates for every day of 2000 in all three
formats plus 1970, 1999 and 2069 boundary examples. Challenge each
month with invalid components, separators, truncation and weekday.
Compare public seconds since the epoch, parse error or panic against
the clean library and independently computed expectations. Repeat clean
observations. Check an equivalent spelling and a deliberate wrong return
outside the score. No feedback into selection.

Count distinct changed output vectors per rule that survive the original
suite and whose first differing input fails an added test on replay.
Combine identical witnesses. Require the clean suite with the new test
before and after replay. Run all 30 again with the same test. Report
extra detections, overlap, unchanged outputs, invalid cases, test cost
and results by format. Support further investigation of the literal
rule only if it yields more distinct confirmed differences overall and
adds at least one unique difference on two or more formats. Otherwise
revise or stop. No production approval follows.

Allow 25 minutes from enumeration, 4 GiB scratch, 600 seconds per
native command and 120 seconds per build, suite or observation.
