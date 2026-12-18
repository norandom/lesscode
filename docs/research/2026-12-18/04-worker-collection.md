# R335 · The worker caught a changed request behind an unchanged reply

**Revise.** The native check refused five protected state faults
and two changes to the JS launcher and TS handler. Four repairs
passed local publication. The Java queue returned the expected
state after repair, but two mutations timed out. Both publication
commands refused that result. The earlier criterion accepted it.

H-ULS-253 · Written and executed 2026-12-18 UTC. See the [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#native-worker-collection),
[group 253](../../../.kiro/task_253_handover.md) and the [follow-up bundles](../../../.kiro/specs/unified-language-support/remaining-work.md#follow-up-bundles).
The [protocol](uls-collection/protocol.md) was frozen at 5556576d,
the [native overlay](uls-collection/collection.rs) at 248c7cb6 and
[live controls](uls-collection/live.py) at c08e7780. This followed
the four matching pairs with different plans in [R334](03-receiver-history.md).

## Hypothesis and method

Can one selected run carry the generation plan through the actual
mutation worker and publication? A passing wrong plan, incomplete
mutation run, altered call or substituted observation would defeat
that claim. The [kit](uls-collection/README.md) reused the pinned
Linux image, experimental grammar, earlier receipt and selection
patches and [R333 inputs](02-receiver-selection.md). Test roles and
faults were known. The original and adapted static selections and
five generated plans reproduced byte for byte with PATH unavailable.
The original TS ambiguity and Java convention gap remain.

The disposable Rust check selected the digest of the committed plan.
The reviewed declaration included the expected event order, source,
test, pack and adapter digests. Both Git revisions included the
generated regression. For each side, one fresh worker ran the usual
tests and mutations. On a successful closing baseline the engine
retained the emitted state and output digest. It launched the
[pinned observer](uls-collection/observe.py) there and compared the
delimited calls and state against the plan. It retained both raw
mutation runs and their digests inside a versioned observation.
The same validation ran on working evidence at record and committed
evidence at guard, with the selected verdict checked separately.

The observer temporarily instrumented the operation and test and
restored both source files. Python reported module and test source
on disk. JS and TS used loader hooks to compare disk and module
bytes. Java read class resources. Rust supplied the path of the
running test executable, hashed after the run. These provide
different strengths of evidence. The loaded files and delimited
calls belong to the traced replay. The ordinary closing test
contributed its output. Neither establishes the complete loaded
program of every preceding mutation or arbitrary dispatch.

## Outcomes and controls

| Slice | Repair on each side, killed / survived / timeout | Publication | Commands | Summed seconds |
| --- | --- | --- | ---: | ---: |
| Python | 4 / 1 / 0 | Accepted | 13 | 107.162 |
| JS with v3 boundary | 5 / 1 / 0 | Accepted | 28 | 73.219 |
| TS | 3 / 0 / 0 | Accepted | 13 | 51.781 |
| Java | 10 / 2 / 2 | Open | 7 | 181.420 |
| Rust | 4 / 0 / 0 | Accepted | 13 | 99.989 |

The [audit](uls-collection/audit.txt) confirms five changed outputs
in the protected failures. The closing tests and traced runs on both
sides of each repair agreed with the sealed references. Java retained
the same two timed-out mutant digests on both sides. The engine
returned `not_judged` and wrote no ledger entry. The four others
each recorded one entry. All 24 missing, mixed and stale publication
challenges across those four were refused. Mixed reports carried
a recomputed outer digest. The committed guard saw the bad commit
even with a valid pair in the working tree.

The first launcher intervention was committed to f679ad1 while
the declaration selected main at 9cc434b. Both workers actually
ran the unchanged repair. Keep that acceptance outside the changed
population. The [harness amendment](uls-collection/resume.sh) at
e01f7436 preserved the first history and named each active control
branch main in the isolated repo. It checked the selected commit.
No completed fault or native check was retuned.

On the intended control the launcher passed !example.com to the
handler. The altered launcher changed the reply. A compensating
handler restored the reply. Both failed the native comparison
despite 19 isolated test passes and the expected direct handler
result. The sources were reviewed test inputs in the JS fixture.
The trial still supplies paths, stimulus and compiler invocation.
It does not establish automatic ownership of both endpoints.

Missing events, substituted JS module bytes and a missing runner
left the check open. A changed plan failed before execution.
The error on a load mismatch named the closing execution even
though the plain test succeeded. Retain the adapter diagnostic.
Two further successes at 9cc434b had different run IDs. Both
publication commands refused the earlier pair, a fresh clone
without selection and a retry interrupted by a dirty reference.
The selected JS result pointed to the most recent refusal, the
compensating crossing, while the initial acceptance pointed to
the state fault. A previous refusal alone cannot identify the
counterexample being repaired. Retain the full sequence.

## Cost and decision

The [build](uls-collection/build.txt) ran 08:36:08–08:37:12.
[Nextest](uls-collection/nextest.txt) passed 17 selected tests and
skipped 232. The 74 logged commands ran 08:38:38–08:46:22. The
resumed JS controller overlapped Rust in separate containers,
each capped at two CPUs and 2 GiB. No combined performance bound
was measured. Both [archive](uls-collection/records.tar.xz) reads
produced identical reports. No build fix or extra audit was used.

The overlay adds 132 native lines and removes five including
wiring. New support totals 545 lines including the harness fix,
adapters, audit and replay. The dev tool grew from 38,798,160 to
38,876,376 bytes (+78,216, 0.20%). It reuses the R333 generator,
runner, entry delimiters, pack, attempt and receipt infrastructure.
It removed the separate criterion command on five paths but still
requires a traced replay per successful worker. The five repair
evidence files grew from 5,973 to 117,563 bytes (19.7 times).
The nested reports preserve mutation details at a substantial cost.
No compression or production adoption follows.

Keep native ownership as a candidate. Verify the origin of the
reviewed declaration independently, associate observations with
the actual test invocation, and preserve the bounded identity of
each repaired fault. Earlier outcomes, SG56, the five divergent
dispatch examples, missing operators and installed checks remain
separate. Compare both receipt readers before assigning migration
semantics.
