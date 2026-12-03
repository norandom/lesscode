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

## Result

Not run yet. The dated entry will be R213 under `docs/research/2026-12-03/`.
