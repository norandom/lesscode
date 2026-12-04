# Prototype gate: the endpoint guard (proposal of R203)

Written 2026-12-03, committed 20:36 Europe/Berlin (`6724b54`), **before any run** (the run started 20:40:53). Status: preregistered. Basis:
[R203](../../../docs/research/2026-11-27/04-llm-iteration-and-endpoint-guard.md) and the owner's choices in
its amendment of 2026-11-27 (the guard is an amendment to this spec; tolerances from measured spread; a
short check of five trials before and after a run, the full twenty only when the short check moves; on a
breach the run goes on with its results marked). Proposed requirements:
[endpoint-guard-requirements.md](endpoint-guard-requirements.md) (not approved). No production code changes
before the gate is assessed and the owner approves.

## The riskiest assumptions

1. A short check of five trials, with the endpoint's failures and costs counted from the record of the
   calls, notices each kind of endpoint change named in R203, and stays quiet on an unchanged endpoint.
2. Tolerances set just above the measured spread of the unchanged endpoint separate "unchanged" from
   "changed" at both sizes, five and twenty trials.
3. The seam can see the model name the endpoint reports. It does not today: `Reply` and the call record
   hold only the name that was sent. The prototype reads it from the client library's response
   (`provider_model_iden`, genai 0.7.4) by a call of its own.

## Frozen inputs and method

- Seam: `model/` at `31801ca`, used as a library and not changed: `lesscode_model::measure` with `call`
  (the record of every call on), the built-in task set and its core check, two repairs.
- Stand-in endpoint: a local server in the prototype that speaks the first request style. Per request it
  picks the task by its function names and answers with a passing answer (copied from
  `model/tests/measure.rs`) or a reply that is not the answer's shape. Its draws come from a seeded
  generator, a new seed per guard run. Its settings:

  | Setting | Reference | Changed in |
  |---|---|---|
  | first reply passes with probability | 0.85 | D3 weaker: 0.45; X1 slightly weaker: 0.70 |
  | a repair passes with probability | 0.80 | D3: 0.50; X1: 0.80 |
  | answer held for | 40 ms | D4 slow: 400 ms |
  | output limit of the endpoint | none | D1 cut off: 30 tokens, reply ends with "length" |
  | requests refused with status 500 | 0 % | D2 refused: 30 % |
  | model name it reports | `standin-1` | D5 renamed: `standin-2` |

- Guard (prototype): the reference is one full measurement (20 trials) of the unchanged stand-in, with its
  reported name. A guard run makes a short check (5 trials). It moves when the reported name differs, or a
  measure lies outside its tolerance for five trials. When it moves, a full measurement follows; a breach
  is a different name or a measure outside its tolerance for twenty trials. The measures:
  first-reply share, share passed within repairs, share of trials not run (the endpoint failed), share of
  answered calls cut off (from the record), calls per accepted answer, seconds per accepted answer.
- Tolerances: from the spread of the unchanged stand-in, measured before any changed run: 10 full
  measurements and 20 short checks. For each measure and size, the tolerance is the largest distance of a
  measurement from the reference, plus one trial's worth (1/5 or 1/20) for shares, plus a tenth for calls
  and seconds per accepted answer (relative to the reference).
- *Added 2026-12-03 at 20:37, still before any run:* the tolerances are one-sided, towards worse
  (the owner's words: the endpoint must not affect the process *negatively*). A share that passes, falls
  below its reference by more than its tolerance; a share of failures or cut-offs, calls or seconds per
  accepted answer, rises above it. An endpoint that got better is not a breach. With no accepted answer,
  calls and seconds per accepted answer count as infinitely high.
- Each of D1 to D5, X1 and the unchanged stand-in (U) gets 20 guard runs with fresh seeds.

## Expectations (each is a pass or fail)

| | Expectation | Fails when |
|---|---|---|
| G1 | D5 renamed is reported as a breach | fewer than 20 of 20 runs |
| G2 | D1 cut off is reported as a breach | fewer than 20 of 20 |
| G3 | D2 refused is reported as a breach | fewer than 19 of 20 |
| G4 | D4 slow is reported as a breach | fewer than 19 of 20 |
| G5 | D3 weaker is reported as a breach | fewer than 19 of 20 |
| G6 | U unchanged is quiet | more than 1 of 20 runs report a breach |
| G7 | each breach names the measures that moved and by how much | a breach without them |

X1 (slightly weaker) is exploratory: its share reported, no target. R203 expects it to be missed often.
The number of full measurements the short check starts on U (cost of false alarms of the short check) is
reported, with no target.

**H203 is rejected for this guard design** if any of G1 to G7 fails. The decision is then `revise` (a
different short check, more trials, or other measures) or `stop`.

## Not exercised here

The optimiser around the instruction (the second step after the repair loop, R203 point 3). Counting
failures during a run that is not a measurement. A real endpoint: no paid run is made; the spread of GLM
5.3 needs the owner's go.

## Budget and stop conditions

Local only. At most 90 minutes of running; at most 140 guard runs. Stop and record if the stand-in or the
seam fails in a way that makes a measurement not a measurement of the stand-in (for example a crash).

## Result of the first run (design 0)

Run 2026-12-03 20:40:53 to 20:48:10 (`D:\BuildArtifacts\lesscode\endpoint-guard\run1\`). G1, G2, G4, G6
and G7 hold; **G3 fails (7 of 20) and G5 fails (16 of 20)**. H203 is rejected for design 0. In every run
that missed, the short check of five trials did not move; every full measurement that was made found the
breach. Recorded in R213.

## Revision 1, preregistered 2026-12-03 before its run

What changes, and why: design 0 left out the counts of the run's own calls (proposed 11.5), which cost no
extra call. A run that uses a model makes calls of the integration point's own kind, each judged by its
check; their counts are a measurement the guard gets for free.

- The run's own work is modelled as one measurement of 20 trials on the task set, made between the short
  check before and the comparison.
- **Escalation:** a full measurement follows when the short check moves (tolerances for 5 trials) **or**
  the run's counts move (tolerances for 20 trials). A changed name is still a breach at once.
- **Breach:** the full measurement pooled with the run's counts (40 trials, counts added) lies outside a
  tolerance for 40 trials. Those tolerances come by the same rule from 10 further measurements of 40
  trials on the unchanged stand-in, made before any changed run.
- Unchanged: the stand-in and its settings, the conditions, the reference (one measurement of 20), the
  rules for tolerances, G1 to G7 and their thresholds, X1 as exploratory. Fresh seeds.

Revision 1 is rejected if any of G1 to G7 fails. It costs the integration point no call beyond design 0
on an unchanged endpoint, except where the run's counts start a full measurement; that number is
reported.

## Result of revision 1, and the assessment

Run 2026-12-03 20:50:09 to 21:04:20 (`D:\BuildArtifacts\lesscode\endpoint-guard\run2-r1\`, prototype
`5a78923`). G1 to G7 hold: 20 of 20 for each of D1 to D5, 0 of 20 on U, 120 of 120 breaches name what
moved. One full measurement was started on U, as in design 0. X1: 2 of 20.

**Assessment: proceed for the stand-in subset of revision 1.** Excluded and still blocking production
tasks: the spread of a real endpoint (needs the owner's go for paid calls), a reference made of an
integration point's own work, a floor for tolerances of rare events, the optimiser (11.8). Recorded in
[R213](../../../docs/research/2026-12-03/01-endpoint-guard-gate.md).

## Robustness run N, preregistered 2026-12-03 21:06 (`75db937`), before its run

Question: does revision 1 keep G1 to G7 when the unchanged endpoint is noisy in the ways a real one is?
R213 expected false breaches from rare failures. Revision 1 is unchanged; only the stand-in's base
behaviour changes, and every condition is the same change applied to that noisy base.

- Noisy base: the first reply passes with 0.95, 0.95, 0.85 and 0.65 for the four tasks (0.85 on
  average); a repair passes with 0.80; 1 % of requests refused with status 500; 1 % of answers cut off at
  half their length (reply ends with "length"); 40 ms plus up to 60 ms of jitter per answer; name
  `standin-1`.
- Changes on that base: D1 output limit 30 tokens; D2 30 % refused; D3 first replies 0.55, 0.55, 0.45 and
  0.25 with repairs 0.50; D4 400 ms plus the jitter; D5 name `standin-2`. X1 is not run.
- Reference, spread and tolerances from the noisy base, by the rules of revision 1. Seeds offset by
  2,000,000.
- Expectations: G1 to G7 with their thresholds.

Run N rejects revision 1's robustness to this noise if any of G1 to G7 fails. Whatever it shows, the
tolerance rule's floor for rare events stays an open point for the real endpoint.

**Result of run N** (21:07:29 to 21:24:59, `run3-n\`, prototype `31dc53a`): G1 to G7 hold.

## The real endpoint: spread of GLM 5.3, preregistered 2026-12-04 before any call

Owner's go of 2026-12-04 (menu): measure the spread of GLM 5.3 with paid calls, about 850. The endpoint
comes from the env file `.env` of the repository (the owner's proxy on localhost, model `zai-glm-5-3`,
reasoning `high`); nothing in the prototype names it. The task set and check are the built-in ones, as on
the stand-in; no integration point exists yet whose own work could be used (Requirement 11, open point).

- Measurements, in this order, sequential (parallel calls would change the waits and failures being
  measured): the reference (20 trials), 10 of 20, 20 of 5, 10 of 40. That is 720 trials, plus one call per
  measurement to read the reported name (41). The run stops when the record holds 1,000 calls.
- Tolerances by revision 1's rules, from these measurements.
- No changed endpoint: the stand-in's changes cannot be made to a real endpoint without a degrading
  proxy, which would cost calls outside this go. In their place the false alarms are estimated without
  new calls: each spread measurement in turn is compared with the reference within tolerances set from
  the others of its size (leave one out).

Expectations:

| | Expectation | Fails when |
|---|---|---|
| R1 | the endpoint can be measured | a measurement has more than a fifth of its trials not run |
| R2 | the reported name stays one name | two names in the 41 reads |
| R3 | few false alarms at the pooled size | more than 1 of the 10 measurements of 40 lies outside the tolerances set from the other 9 |
| R4 | the real tolerances leave room for the stand-in's changes | at 40 trials, the first-reply tolerance is 0.40 or more, the tolerance of the share not run is 0.30 or more, or the relative tolerance of seconds per accepted answer is 9 or more (D3, D2 and D4 would then be invisible) |

If R1 fails the gate is `not-run` on this endpoint. If R3 or R4 fails, revision 1 is `revise` for real
endpoints. If both hold, the gate passes for this endpoint and task set; production design may start,
with the integration point's own work still open.

**Result** (2026-12-04 17:27:26 to 18:01:47, prototype `5b5614f`, `run4-glm\`, 796 calls): R1 holds (no
trial not run), R2 holds (`zai-glm-5-3` in all 41 reads), R3 holds at its limit (1 of 10; the measurement
with one call cut off after 7,999 reasoning tokens), R4 holds (0.075, 0.025 and 0.94 at 40 trials).
**Pass for GLM 5.3 and the built-in task set.** Recorded in
[R214](../../../docs/research/2026-12-04/01-endpoint-guard-real-spread.md). D2 was caught
in 19 of 20, exactly at the threshold; the others 20 of 20; U 0 of 20 with 3 full measurements started;
99 of 99 breaches named what moved. The assessment stands. Recorded as an amendment to R213.

## Revision 2: the owner's design decisions 1 and 2, preregistered 2026-12-04 before its runs

The owner's design decisions of 2026-12-04 (recorded in [design.md](design.md)) change two things in
revision 1. Both are checked here before the design is offered for approval. No paid call is made.

- **Time:** the sixth measure is the median seconds per answered call, in place of seconds per accepted
  answer. Its tolerance is relative, by the same rule (largest distance in the spread plus a tenth).
  Pooled measurements pool their calls. With no answered call the median counts as infinitely high.
- **Floor:** the tolerances of the share of trials not run and of the share of answered calls cut off are
  at least two trials' worth at their size (0.40 at 5 trials, 0.10 at 20, 0.05 at 40).
- Everything else is revision 1.

The record of a call holds its seconds rounded to a tenth, which is too coarse for the stand-in's 40 ms.
So the stand-in is run again, with the prototype timing each call itself; GLM 5.3 answers in seconds, and
its run 4 is computed again from its records.

1. **Run R2:** the stand-in's reference base with all conditions of revision 1, seeds offset by 3,000,000.
2. **Run N2:** the noisy base with the conditions of run N, seeds offset by 4,000,000.
3. **GLM again:** the 41 measurements of run 4 with their records, no new call. Reference, tolerances and
   leave-one-out as in the real-endpoint section.

Expectations: G1 to G7 with their thresholds in R2 and in N2; R3 and R4 on run 4, where R4's third limit
now reads: the relative tolerance of the median seconds per call at 40 trials is 9 or more. Exploratory,
no target: whether that tolerance is below 1.0 (a doubled response time would then be a breach), and the
number of full measurements started on the unchanged endpoint.

Revision 2 is rejected if any of these fails. The failing decision (time or floor) then goes back to the
owner with the numbers; the design keeps revision 1 for that part until the owner decides.

**Result of revision 2** (2026-12-04, 20:24:07 to 20:41:29, prototype `ce6f9d8`; `run5-glm-recheck\`,
`run6-r2\`, `run7-n2\`):

- **Run R2 fails G5:** D3 weaker was reported in 17 of 20 runs (at least 19 needed). The rest holds: D1,
  D2, D4 and D5 20 of 20, U 0 of 20 with one full measurement, X1 0 of 20.
- **Run N2 holds G1 to G7:** 20 of 20 for each change, U 0 of 20 with no full measurement.
- **GLM again holds R3 and R4:** 0 of 10 flagged at 40 trials (1 of 10 before); tolerances at 40 trials
  0.075 (first reply), 0.05 (not run, the floor), 0.28 (median seconds per call; 0.94 before for seconds
  per accepted answer). A doubled response time would now be a breach.

**Revision 2 is rejected as run**, by the rule above. Looked at afterwards: in R2 the reference happened to
have 14 of 20 first replies pass (0.70) where the stand-in's chance is 0.85. The spread reached 1.0, so the
tolerances for 20 trials became 0.35 (first reply) and 0.36 (calls). The three missed runs had 10, 12 and
10 of 20 first replies pass and stayed inside them, so no full measurement was made. Seconds per accepted
answer, computed on the same data, would also have stayed inside its tolerance (0.36; the three lay 33, 18
and 31 % above), so revision 1 would have missed them too with this reference. The cause is that the
reference is one measurement of 20 trials, the limit R213 named. It is not the time measure or the floor.
This reading was made after the result and is not a test.

## Revision 3, preregistered 2026-12-04 before its runs

One change to revision 2: **the reference is the reference measurement pooled with the ten spread
measurements of 20 trials** (220 trials, counts added, calls pooled). The tolerances are the distances of
the spread measurements from that pooled reference, by the same rule. It costs no call beyond the spread.
Everything else is revision 2.

1. **Run R3:** the reference base, all conditions, seeds offset by 5,000,000.
2. **Run N3:** the noisy base, seeds offset by 6,000,000.
3. **GLM again:** run 4 from its records with the pooled reference.

Expectations: G1 to G7 in R3 and in N3; R3 and R4 on run 4 as for revision 2. Revision 3 is rejected if
any fails; the design is then not offered for approval and the numbers go to the owner.

**Result of revision 3** (2026-12-04, 20:42:41 to 21:00:10, prototype `bc90745`; `run8-glm-recheck3\`,
`run9-r3\`, `run10-n3\`): every expectation holds. R3: 20 of 20 for each of D1 to D5, U 0 of 20 with no
full measurement, 104 of 104 breaches name what moved, X1 4 of 20. N3: 20 of 20 for each change, U 0 of
20 with one full measurement, 100 of 100. GLM again: 0 of 10 flagged at 40 trials; tolerances at 40 trials
0.064 (first reply), 0.05 (not run), 0.24 (median seconds per call).

**Assessment: proceed with revision 3** for the stand-in and for GLM 5.3 with the built-in task set. The
design of Requirement 11 is written on it. Criterion 11.1 names "one full measurement" as the reference;
the pooled reference needs the owner's word. Recorded in
[R215](../../../docs/research/2026-12-04/02-endpoint-guard-design-revisions.md).
