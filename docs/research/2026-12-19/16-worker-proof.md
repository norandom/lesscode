# R431 · Four protected replays and a false prediction about the Java queue

**Revise Group R.** Both project workers verified the expected loads.
TypeScript completed protection and fresh replay. Java stopped when
the faulty queue reported five instead of the predicted zero. The
[decision](../../../.kiro/specs/unified-language-support/worker-oracle-decision.md)
keeps the normal result at one. No production task or release cleared.

Written 2026-12-19 from 19:23 CET. Original evaluations ran 18:48:57
through 19:19:05 CET. The owner approved the [combined follow-up](../../../.kiro/specs/unified-language-support/integrated-route-decision.md)
at c9c0318e. Preregistered [H-ULS-364](uls-worker-proof/protocol.md)
at 052adb0a on 2026-12-19, 18:46:54 CET. [R430](15-integrated-route.md)
and all ten prior evaluations remain closed.

[Research index](../README.md) · [Gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#worker-follow-up)
· [R.1–R.3](../../../.kiro/specs/unified-language-support/qualification-amendment.md)

## Hypothesis and frozen inputs

Matching local Java class origins and checking named Mocha outcomes
against the raw exit should let both existing histories reach replay.
A changed state prediction, unverified load, missing case, incorrect
classification or improper publication defeats the affected claim.
The proposal also fixed the exact Java fault prediction in advance.

Reused the [native suite](uls-native-route/suite.py), prototype
binary, [original answer key](uls-original-scope/audit.json), licensed
[distributions](../2026-12-18/uls-inventory/dist/SHA256SUMS), project
locks and manually selected calls, helpers, manifests, tests and
mutations from R430. No change to production code. The archive retains
the runtime, prior receipts and two evaluated script sets with digests.
Each result records the tool hashes, roles, inventory, route and four
comparison arms. No solver or sampling. Unrelated workspace changes
were outside these inputs.

[Launcher](uls-worker-proof/run.py) · [Worker](uls-worker-proof/probe.py)
· [Validators](uls-worker-proof/validators.py) · [Preflight](uls-worker-proof/preflight.py)
· [Raw logs and receipts](uls-worker-proof/results.tar.xz)
· [Audit](uls-worker-proof/audit.json) · [Hashes](uls-worker-proof/SHA256SUMS)

## Evidence

Both isolated preflights passed two pytest-xdist tests. The original
evaluations used an offline Linux container with four CPUs and 6 GiB
memory. The evaluations used the same route, source populations,
test inputs and installed binary as the respective prior receipts.
All three rejected incomplete input, changed configuration, ambiguous
selection, reduced plans and tampering.

| Evaluation | CET | Seconds | Commands | Worker launches | Result |
| --- | --- | ---: | ---: | ---: | --- |
| Java 1 | 18:48:57–18:49:12 | 14.93 | 20 | 3 | Fault prediction disproved |
| TypeScript 1 | 18:48:57–18:57:54 | 536.50 | 36 | 72 | Refused added test title |
| TypeScript 2 | 18:59:20–19:19:05 | 1184.85 | 43 | 131 | Fresh replay passed |

### Java

Temurin 21, JUnit 4.12 and Hamcrest 1.3 ran the unchanged
CircularFifoQueueTest suite on each of three arms. Both loaded class
locations matched the exact directory. The worker recorded the hashes
before and after testing. All 52 cases including testRemoveError1
passed on all three. After adding the sentinel and again after the
null insertion raised NullPointerException, the sizes were one on
the original, zero on the alternate receiver and five on the faulty
queue. The fault at line 246 suppresses both the write and the index
increment. Line 252 sees equal indices and sets the full flag.
The size method reports the capacity of five. The alternate receiver
returns early and leaves the flag clear. This explains the discrepancy.
The preregistered zero for the faulty queue remains a failed prediction.
No Java mutation, protection or publication credit beyond that stop.

### TypeScript

The compiler mapped all 17 library sources and the queue test to
emitted JavaScript. The worker checked the loaded artifacts and
Queue.dequeue caller. Mocha 3.5.3 reported three of six failures
and exited 3 for the selected omission at line 48. Enqueues, Gives
the right size and Peeks failed. The worker preserved the count and
returned a verified test failure. All six original tests missed the
sentinel fault. The correct return was preserved but the queue size
remained one instead of zero before and after the caller error.

**Apparatus correction, 18:59 CET.** The first evaluation stopped
when the new test failed with exit 1. The root suite's empty name
contributes a leading space to Mocha's fullTitle. The reporter returned
` sentinel removal`. The second preflight and worker require that
exact title. No trimming, test or state change. Both versions and the
failed report remain in the archive.

The equivalent edit passed. Each side classified 17 ordinary mutations
as three killed, four invalid and ten survived. The unchanged and
repair checks each retained three kills per side. The fault check
reported a difference at state zero **and** growth from 12,245 to
12,256 syntax tree leaves. The refusal cannot be attributed to
observation alone. The extra regression failed on the fault and
passed after restoration. Missing, reordered and altered evidence
failed publication. Duplicate recording preserved a single row.
Guard passed after commit. A fresh clone refused unselected and partial
evidence, reproduced the fault and published the repair with a new run,
a distinct negative witness and six new workers.

## Offline verification, cost and limits

From this directory, extract into an empty disposable directory under
the Lesscode cache. These checks only read retained evidence.

```sh
cd uls-worker-proof
sha256sum -c SHA256SUMS
evidence=$(mktemp -d "$HOME/.cache/lesscode/worker-read.XXXXXX")
tar -xJf results.tar.xz -C "$evidence"
python3 -B audit.py "$evidence" > "$evidence/summary.json"
cmp audit.json "$evidence/summary.json"
python3 -B review.py "$evidence"
```

The [audit](uls-worker-proof/audit.py) reproduced the summary byte
for byte. The [retrospective review](uls-worker-proof/review.py)
checked distinct workers, witnesses, refusals and the Java counterexample.
There were 99 command records and 206 worker launches. The longest
command took 444.045 seconds. Summed evaluation time was 1,736.28
seconds with concurrent first runs. The archive holds 4,989 files
in 219,820 compressed bytes. The six Python files add 424 physical
lines. Manual work included class path and suite selection, expected
states, load verification, title diagnosis and inline review. No
compression or adoption claim. Synthetic controls, selected project
tests and separate state probes cannot prove all runtime paths.

## Consequence and COBESY check

One Java evaluation and two TypeScript evaluations consumed. Preserve
the four successful histories across R430 and R431. No combined
rehearsal. A changed prediction requires an explicit decision before
further Java work. The original four-hour limit ends at 22:46:54 CET
on 2026-12-19. Keep the failed prediction visible regardless of that
decision. All production and release checks remain in force.
