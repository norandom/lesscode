# R308 · Execution disagreements survived removal of the case labels

**A reader without the answers found 28 contradictions in 421 archived
TypeScript worker calls.** It matched all eight manual judgments.
Another 273 calls lacked enough evidence to establish agreement.
The reader missed its routine review cost target. Close the comparison
without adoption. The [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#reading-execution-evidence--2026-12-16)
remains **revise**.

- Written 2026-12-16 at 21:15 UTC. Setup began at 21:08 UTC.
  Direct inspection began at 21:10 UTC. The [two reader orders](uls-reader/times.txt)
  ran from 21:12:49 to 21:12:53 UTC. Fresh extraction and replay
  ran from 21:13:49 to 21:14:05 UTC on the same day.
- H-ULS-H follows [R305](16-executed-tests-and-modules.md),
  [R306](17-test-selection.md) and [R307](18-build-and-execution.md).
  Completed the bounded offline study under [limits](uls-reader/limits.md)
  at c48dd0e and the [protocol](uls-reader/protocol.md) at 5613be6.
  The process ID collision was an exploratory preparation finding
  documented before the reader and comparison.
- [Requirements 4.4, 6.1–6.3 and 8.2–8.3](../../../.kiro/specs/unified-language-support/requirements.md)
  inform the study. Only requirements are approved.

## Claim and disproof

Can a program tell whether the expected tests were emitted and ran
with those bytes, without being told which intervention took place?
Reject the result on a false agreement, a lost positive contradiction,
dependence on presentation order or disclosure of the expected answer.
Require the original refusal and mutation reuse to remain visible
separately. For adoption require at least half the routine review
files to disappear compared with direct inspection.

## Inputs and separation

Start at b6def2d with native tree
`97c161ad77262cb09706a75a78ae4da4fd484e49`. The 42 unrelated paths
retained manifest SHA-256
`0628964e4e45a00ab2ff6fe6e37ff314e9af46d17248ee47a12c3f97d77b0dd2`.
Use the checked [E](uls-execution/results.tar.xz),
[F](uls-selection/results.tar.xz) and [G](uls-emit/results.tar.xz)
archives and [frozen base](uls-c/inputs.tar.xz). The original studies
give the uuid 11.0.5 MIT source, nine-file TypeScript scope, tests,
histories, compiler flags, dependency lock, exclusions and [tool pins](uls-execution/tools.sha256).
This comparison includes every observed worker test command, including
the base side, retries and mutations. It excludes direct commands and
the separate CLI. No project, compiler, solver or publication ran.

[Direct inspection](uls-reader/direct.txt) produced eight
[manual judgments](uls-reader/manual.txt) at be07786 before reader
execution. The reviewer knew the prior studies. The display withheld
labels, but familiar test names, timestamps and process IDs can give
clues. This tests program inputs and order independence. It is not
an independent human review.

The [projection](uls-reader/project.py) kept source test names,
invocation times, a worker directory digest, available compiler JSON
and its worker digest, loader test digests and V8 top-level ranges.
It stripped command arguments, interventions, streams, statuses,
answers and verdicts. The [reader](uls-reader/read.py) received only
its code and a JSON stream in a read-only offline container. There
was no row key. The first order used seed 226. The second reversed it.
The [scorer](uls-reader/score.py) compared both outputs with the frozen
rules and joined the native outcomes afterward. Code froze at 60da264.

## What the evidence established

Counts in the [call table](uls-reader/calls.tsv) refer to commands.
They include multiple calls for a single revision. A contradiction
takes precedence over an independent gap, which remains in the row.

| Archived calls | Agree | Contradict | Gap only | Total |
| --- | ---: | ---: | ---: | ---: |
| E · Executed files | 0 | 8 | 56 | 64 |
| F · Selection | 0 | 0 | 206 | 206 |
| G · Compiler and execution | 120 | 20 | 11 | 151 |
| All | 120 | 28 | 273 | 421 |

E had eight executions of an extra test. Their source and execution
records established the contradiction despite missing compiler
evidence. F likewise lacked per-build compiler records. Even a known
omission from F remains a gap for this reader. A missing observation
alone cannot distinguish an omitted test from an incomplete record.
G had eleven blocked test commands and twenty executions of different
bytes at a required path. Those twenty include sixteen mutation calls.

The [native overlay](uls-reader/attempts.tsv) retained twenty accepted
and nine refused checks with 160 fresh and 340 reused candidate
classifications. In G late the check accepted despite the twenty
contradictions. In G recovery all four candidate calls ran the
intended tests and failed the array assertion. The refusal survived
with twenty reused classifications and zero fresh mutations. File
agreement makes no claim about correct behaviour.

## What breaks the comparison

Two commands shared worker, PID 216 and the regression path. Their
[load digests differed](uls-reader/projection.txt). Substituting the
recovery event into the late call would align that digest with the
compiler while preserving the PID and path join. The V8 ranges here
differ in length, which cannot establish byte identity in general.

The comparison used a checksum over projected loads, worker and call
start from the verified archive before exchanges. This additional
input caught the substitution. It depends on trusted extraction.
Recomputing it after a mix-up cannot establish which invocation
originally supplied those bytes. The study establishes no live
binding or general minimum evidence set.

All [twenty altered copies](uls-reader/changes.txt) withheld agreement.
Twelve individual withdrawals, six whole evidence exchanges and the
same-PID exchange yielded gaps. Withholding only the other suite's
coverage preserved the late contradiction alongside a gap. Both orders
matched. [Replay](uls-reader/README.md) from the original archives
reproduced the inputs, [outputs](uls-reader/results.tar.xz),
[scores](uls-reader/score.txt) and review tables byte for byte.

## Cost and decision

The eight sampled calls used 53 distinct raw files totalling
4,000,434 bytes excluding sample selection. Direct inspection already
combined those into one 4,997-byte display. The [eight-row result](uls-reader/sample.tsv)
uses one 555-byte table, 4,442 bytes smaller, about 89% less to read
by byte count. Both require one document. Against opening raw files
individually the drop is 52 of 53, but the available direct display
reduces the remaining file saving to zero. Five sampled calls still
need investigation or further evidence. Human time was not measured.

Projection consulted 1,722 distinct recorded files totalling
189,701,538 bytes plus the base directory listing. The 441-row stream
used 365,325 bytes. The two runs took 1.73 and 1.78 seconds including
container startup, excluding preparation and scoring. Each container
had two CPUs and 2 GiB. Scratch including replay used 404,716 KiB.
The reader used 70 physical lines. Projection, scoring, publication
of local tables and direct display used 123, 76, 17 and 54, for 340
lines total. The prior observers and compiler evidence remain necessary.
No product caller changed and no compression claim follows.

Reject adoption against the direct review minimum. Retain the
[distinction](../../../.kiro/specs/unified-language-support/design.md#executed-files)
between contradiction, missing evidence and ordinary refusal. Close
the TypeScript reader study. Return to the [five-language review](../../../.kiro/specs/unified-language-support/alignment.md#review-after-the-four-feasibility-groups).
A separate next question is whether the existing Python workflow
can preserve the cursor difference in R303 alongside the test outcome
and the limits of source binding. Keep all five qualifications open.
