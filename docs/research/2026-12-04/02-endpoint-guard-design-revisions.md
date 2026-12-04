# R215: The median call time makes a doubled response time visible on GLM 5.3; a reference of one measurement hid a weaker model, and a reference pooled over the spread catches it

- Report date/time and timezone: 2026-12-04, about 21:10 Europe/Berlin
- Execution interval: revision 2 from 20:24:07 to 20:41:29; revision 3 from 20:42:41 to 21:00:10 (clock)
- Status: completed. Revision 2 rejected (one expectation failed); revision 3 passes every expectation
- Spec: [model-seam](../../../.kiro/specs/model-seam/endpoint-guard-gate.md), Requirement 11; the
  [design](../../../.kiro/specs/model-seam/design.md) written from it (not approved)
- Hypothesis ID and predecessor: the owner's design decisions 1 and 2 of 2026-12-04, proposed in
  [R214](01-endpoint-guard-real-spread.md); revision 1 of [R213](../2026-12-03/01-endpoint-guard-gate.md)
- Type: preregistered (revision 2 in `a797b86`, revision 3 in `a340b6e`, each committed before its runs)

## Decision

1. **Revision 2 is rejected as run.** It is revision 1 with the median seconds per answered call in place
   of seconds per accepted answer, and a floor of two trials' worth for the tolerances of failed trials
   and cut-off replies. On the plain stand-in the weaker model was reported in 17 of 20 runs; 19 were
   needed. On the noisy stand-in and on GLM 5.3's recorded run every expectation held.
2. **Revision 3 passes.** One change: the reference is the reference measurement pooled with the ten
   spread measurements of 20 trials (220 trials). Every change was reported in 20 of 20 runs on both
   stand-in bases, the unchanged endpoint in 0 of 40, and every breach named what moved. On GLM 5.3's
   recorded run no measurement of 40 trials was flagged.
3. **The owner's two decisions hold.** With the median, GLM 5.3's time tolerance at 40 trials is 0.24
   (0.94 before): a doubled response time would be a breach. The floor cost no detection.
4. **This permits** offering the design of Requirement 11 for approval with a pooled reference. That
   differs from the words of criterion 11.1 ("one full measurement"), which the owner has to settle.
5. **Found:** the record of a call holds its seconds rounded to a tenth. The guard takes the time of a
   run's calls from the record, so the design asks for milliseconds there.

## Hypothesis and falsification

As preregistered in the gate: G1 to G7 with their thresholds on the stand-in's reference base and on its
noisy base, and R3 and R4 on GLM 5.3's run 4 computed again from its records (R4's time limit read for the
median). A single failure rejects the revision.

## Frozen inputs and method

- Prototype [docs/experiments/endpoint-guard](../../experiments/endpoint-guard/): revision 2 at `ce6f9d8`
  (modes `r2`, `n2`, `recheck <run>`), revision 3 at `bc90745` (modes `r3`, `n3`, `recheck <run> pooled`).
  The seam is used as a library, unchanged. Built with
  `CARGO_TARGET_DIR=D:\BuildArtifacts\lesscode-cargo-test`.
- The stand-in, its two bases, its changes and 20 guard runs per condition are those of R213. Fresh seeds:
  offsets 3,000,000 (R2), 4,000,000 (N2), 5,000,000 (R3), 6,000,000 (N3). The two bases ran side by side.
- The prototype timed each answered call itself, because the record's tenth of a second cannot show the
  stand-in's 40 ms. For GLM 5.3 the record's seconds were used (calls of 1 to 39 s). No paid call.

## Evidence and results

Evidence under `D:\BuildArtifacts\lesscode\endpoint-guard\`: `run5-glm-recheck\`, `run6-r2\`, `run7-n2\`
(revision 2); `run8-glm-recheck3\`, `run9-r3\`, `run10-n3\` (revision 3). Each stand-in run holds
`runs.jsonl`, `summary.json` and the record of every call.

Breaches reported in 20 guard runs each:

| Condition | Expectation | R2 | N2 | R3 | N3 |
|---|---|---|---|---|---|
| D5 renamed | 20 | 20 | 20 | 20 | 20 |
| D1 cut off | 20 | 20 | 20 | 20 | 20 |
| D2 30 % refused | at least 19 | 20 | 20 | 20 | 20 |
| D4 ten times slower | at least 19 | 20 | 20 | 20 | 20 |
| D3 weaker | at least 19 | **17** | 20 | 20 | 20 |
| U unchanged | at most 1 | 0 | 0 | 0 | 0 |
| breaches naming what moved | all | 97 of 97 | 100 of 100 | 104 of 104 | 100 of 100 |
| X1 slightly weaker | none | 0 | not run | 4 | not run |
| full measurements started on U | reported | 1 | 0 | 0 | 1 |

GLM 5.3, run 4 from its records:

| | Revision 1 (R214) | Revision 2 | Revision 3 |
|---|---|---|---|
| R3: flagged of 10 at 40 trials | 1 | 0 | 0 |
| flagged of 10 at 20 trials, of 20 at 5 | 1, 1 | 1, 1 | 1, 1 |
| tolerance at 40: first-reply share | 0.075 | 0.075 | 0.064 |
| tolerance at 40: share not run | 0.025 | 0.05 (floor) | 0.05 (floor) |
| tolerance at 40: time, relative | 0.94 | 0.28 | 0.24 |
| reference: first replies passed | 19 of 20 | 19 of 20 | 212 of 220 |
| reference: median seconds per call | | 1.9 | 2.1 |

Why R2 missed (read after the result, not a test): its reference had 14 of 20 first replies pass, where
the stand-in's chance is 0.85. The spread reached 20 of 20, so the tolerances for 20 trials became 0.35
(first reply) and 0.36 (calls per accepted answer). The three missed runs had 10, 12 and 10 of 20 first
replies pass and stayed inside; no full measurement was made. Seconds per accepted answer on the same data
lay 33, 18 and 31 % above the reference against a tolerance of 0.36, so revision 1 would have missed the
same runs. With the pooled reference in R3 (189 of 220, 0.86) the same tolerances were 0.21 and 0.21.

## Limits and interpretation

- **The reference's luck was known and not tested before.** R213 named it as a limit; revision 1 passed
  with a reference of 16 of 20. Its pass says less than it seemed: one draw of the reference decides.
  Revision 3 was run once per base. One low draw in three plain-base runs is the whole evidence on how
  often a single reference misleads.
- **Leave one out with a pooled reference** at 20 trials holds the tested measurement inside the
  reference (one eleventh of it). The count at 40 trials is not affected.
- **The slightly weaker model** was caught 4 times in 20 by revision 3 (2 by revision 1, 0 by revision
  2). It stays outside what the guard promises.
- **The floor** was never the deciding tolerance in a missed run. On GLM 5.3 it doubles the tolerance of
  the share not run at 40 trials (0.025 to 0.05), still far below the 0.30 of the stand-in's refusals.
- Everything in R213 and R214 about the stand-in, the built-in task set and one afternoon of GLM 5.3
  still applies. No changed endpoint was measured on GLM 5.3.

## Tool/spec consequence and next gate

- The gate records revision 2 as rejected and revision 3 as passed. The
  [design](../../../.kiro/specs/model-seam/design.md) of Requirement 11 is written on revision 3 and
  waits for the owner's approval.
- For the owner: criterion 11.1 says the reference is "one full measurement". The design pools it with
  the spread's measurements of 20 trials. Either 11.1 is reworded, or the design goes back to one
  measurement and accepts the miss shown here.
- No next gate before tasks. The tasks carry the checks the gate could not make: the short check after a
  run, and counts of a size other than 5, 20 and 40.

## COBESY check

The failed expectation comes first and is counted as a rejection, although the cause found afterwards
does not lie in the two decisions under test. That cause is labelled as a reading after the result. The
revision that followed was fixed before it ran. What one run per base cannot show is said.
