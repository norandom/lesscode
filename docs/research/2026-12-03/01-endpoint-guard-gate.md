# R213: A five-trial check alone misses refusals and a weaker model; with the run's own calls counted, the endpoint guard catches all five changes on a stand-in and stays quiet when nothing changed

- Report date/time and timezone: 2026-12-03, about 21:10 Europe/Berlin
- Execution interval: design 0 from 20:40:53 to 20:48:10; revision 1 from 20:50:09 to 21:04:20 (clock)
- Status: completed. The gate passes with revision 1 on a stand-in endpoint; a real endpoint is not shown
- Spec: [model-seam](../../../.kiro/specs/model-seam/endpoint-guard-gate.md), the gate of the proposed
  [Requirement 11](../../../.kiro/specs/model-seam/endpoint-guard-requirements.md) (not approved)
- Hypothesis ID and predecessor: H203 of [R203](../2026-11-27/04-llm-iteration-and-endpoint-guard.md),
  with the owner's choices in its amendment of 2026-11-27
- Type: preregistered (design 0 committed in `6724b54` before its run; revision 1 committed in `b7a2474`
  before its run)

## Decision

1. **Design 0 is rejected.** A short check of five trials before the run, with a full measurement only
   when it moves, missed 13 of 20 endpoints that refused 30 % of requests and 4 of 20 weaker models. It
   caught every cut-off, slow and renamed endpoint and raised no false breach.
2. **Revision 1 passes all seven expectations.** It also counts the run's own calls against the reference
   and decides a breach on those counts pooled with the full measurement (40 trials). It caught 20 of 20
   for each of the five changes, raised no breach in 20 runs on the unchanged endpoint, and named what
   moved in every breach.
3. **This permits** a design for the guard around revision 1, for the owner to approve with Requirement
   11. Before production tasks, the spread of a real endpoint has to be measured. That needs the owner's
   go for paid calls (GLM 5.3). It also needs a reference made of the integration point's own kind of
   work, not of the built-in task set.
4. **Found:** the seam cannot see a renamed model. `Reply` and the record of every call hold only the name
   that was sent. The client library reads the name the endpoint reports (`provider_model_iden` in genai
   0.7.4); the seam drops it. The prototype read it with a call of its own. Proposed criterion 11.2 asks
   for it in every record.

## Hypothesis and falsification

As preregistered in the [gate](../../../.kiro/specs/model-seam/endpoint-guard-gate.md): five changes of a
stand-in endpoint must each be reported as a breach (G1 to G5: 20 of 20 for a renamed model and for
cut-off replies, 19 of 20 for refusals, slowness and a weaker model). The unchanged endpoint may be
reported at most once in 20 runs (G6). Every breach must name the measures that moved, by how much (G7). A
slightly weaker model (X1) was exploratory, with no target.

## Frozen inputs and method

- Seam: `model/` at `31801ca`, used as a library and not changed. `lesscode_model::measure` ran with the
  record of every call on, over the built-in task set and its core check, with two repairs.
- Prototype: [docs/experiments/endpoint-guard](../../experiments/endpoint-guard/), Rust only. Design 0 is
  at `01e756d`; revision 1 at `5a78923` (second argument `r1`; seeds offset by 1,000,000 so that no seed
  of design 0 is used again). It is built with the seam's lock file plus its own package.
- Stand-in: a local server in the first request style. Each request gets a passing answer copied from
  `model/tests/measure.rs` or a reply that is not the answer's shape, by a seeded draw. Reference settings:
  a first reply passes with 0.85, a repair with 0.80, 40 ms per answer, no output limit, no refusals,
  reported name `standin-1`. The changes: D1 output cut at 30 tokens; D2 30 % of requests refused with
  status 500; D3 0.45 and 0.50; D4 400 ms; D5 reported name `standin-2`; X1 first reply 0.70.
- Tolerances: for each measure and size, the largest distance of an unchanged measurement from the
  reference plus one trial's worth (shares) or a tenth (calls and seconds per accepted answer). They are
  one-sided, towards worse. Spread: 10 measurements of 20 trials and 20 of 5 trials, and for revision 1
  also 10 of 40 trials. All were measured before any changed run.
- 20 guard runs per condition. Commands:
  `endpoint-guard-prototype <out>` (design 0) and `endpoint-guard-prototype <out> r1` (revision 1), the
  binary built with `CARGO_TARGET_DIR=D:\BuildArtifacts\lesscode-cargo-test`.

## Evidence and results

Evidence: `D:\BuildArtifacts\lesscode\endpoint-guard\run1\` (design 0, 236 measurements) and
`run2-r1\` (revision 1, 406 measurements). Each holds `runs.jsonl` (every measurement, with what moved and
the verdict), `summary.json`, `run.log` and the record of every call under `records\`. Together 0.004 GiB.

Breaches reported in 20 guard runs each:

| Condition | Expectation | Design 0 | Revision 1 |
|---|---|---|---|
| D5 renamed | G1: 20 | 20 | 20 |
| D1 cut off at 30 tokens | G2: 20 | 20 | 20 |
| D2 30 % refused | G3: at least 19 | **7** | 20 |
| D4 ten times slower | G4: at least 19 | 20 | 20 |
| D3 weaker (0.45 / 0.50) | G5: at least 19 | **16** | 20 |
| U unchanged | G6: at most 1 | 0 | 0 |
| every breach names what moved | G7 | 63 of 63 | 120 of 120 |
| X1 slightly weaker (0.70) | none | 0 | 2 |
| full measurements started on U | reported | 1 | 1 |

What moved in the breaches of revision 1:

- D1: all six measures except the share not run.
- D2: the share of trials not run, in all 20.
- D3: first-reply share, calls and seconds per accepted answer in all 20; share passed within repairs in
  19. In the first run, for example, the pooled first-reply share was 0.425 against a reference of 0.80
  and a limit of 0.625, and calls per accepted answer were 2.30 against 1.20 and a limit of 1.47.
- D4: seconds per accepted answer.
- D5: the reported name.

Why design 0 missed:

- **D2:** in each of the 13 misses, the short check had 0 or 1 of its 5 trials not run, a share of 0.20
  at most. That is the tolerance itself. `measure` stops starting trials once more than a fifth have
  failed, so a five-trial check cannot show much more.
- **D3:** the 4 misses had 3 or 4 first replies pass out of 5, inside the short tolerance (0.40 below a
  reference of 0.80). In revision 1 the short check still moved in only 12 of 20 (D2) and 15 of 20 (D3);
  the run's own counts moved in 20 of 20 for both.

The tolerances that came out of the spread (revision 1):

| Measure | 5 trials | 20 trials | 40 trials |
|---|---|---|---|
| first-reply share | 0.40 | 0.20 | 0.17 |
| share passed within repairs | 0.20 | 0.05 | 0.03 |
| share of trials not run | 0.20 | 0.05 | 0.03 |
| share of answered calls cut off | 0.20 | 0.05 | 0.03 |
| calls per accepted answer (relative) | 0.27 | 0.23 | 0.23 |
| seconds per accepted answer (relative) | 0.29 | 0.24 | 0.21 |

## Limits and interpretation

- **A stand-in, not a model.** Its answers are right or wrong by a coin of known weight, one coin per
  request. A real model's failures cluster by task, its slowness varies by hour, and its refusals come
  with waits (429 and 503 are waited out by the seam; the stand-in refused with 500). The real spread is
  wider. Tolerances set from it will be wider, and changes of the size shown here may then be missed.
- **The run's work was modelled as the built-in task set.** In use, the run's own calls are of the
  integration point's kind, and they must be compared with a reference of that kind. Comparing them with
  the built-in set would show the difference between the two task sets.
- **Narrow tolerances for rare events.** Where the unchanged endpoint never failed in the spread, the
  tolerance is one trial's worth: 1 of 40. An unchanged endpoint with rare failures would then breach. It
  did not happen on U here; it is likely with real endpoints. The rule "largest distance plus one trial"
  needs a floor taken from the real spread.
- **The reference is one measurement.** Here it was 16 of 20 first replies against a true 0.85. A
  reference that happens to lie high makes false breaches likelier; one that lies low makes misses
  likelier.
- **A value exactly on its limit.** The one full measurement on U in design 0 came from a first-reply
  share of 0.40 against a limit of 0.40: floating-point rounding put the limit a hair above. It cost one
  measurement, not a breach.
- **Not exercised:** the optimiser after the repair loop (11.8), the short check after a run, a real
  endpoint, waits.
- **The slightly weaker model** (0.70 against 0.85) was caught in 2 of 20 runs. R203 said so in advance:
  smaller changes need more trials than a guard spends.

## Tool/spec consequence and next gate

- The [gate](../../../.kiro/specs/model-seam/endpoint-guard-gate.md) is assessed as **proceed for the
  stand-in subset** of revision 1. The proposed
  [Requirement 11](../../../.kiro/specs/model-seam/endpoint-guard-requirements.md) is amended in the same
  change: the run's counts trigger a full measurement and are pooled with it (11.5 and 11.7).
- For the owner:
  1. Approve, change or reject Requirement 11 as proposed.
  2. A go for paid calls to measure the spread of GLM 5.3: 10 measurements of 20 trials, 20 of 5 and 10
     of 40, about 700 trials. At the stand-in's 1.2 calls per trial that is about 850 calls, plus one call
     per measurement to read the reported name; a model that needs more repairs costs more.
  3. Whether the seam may record the reported model name (11.2). This is a change to the record that
     receipts already rely on (8.6 keeps old receipts readable).
- Next gate after approval: the same prototype against the real endpoint, with a reference of one
  integration point's own work, before production tasks.

## Amendment, 2026-12-03 about 21:30: robustness run N

Preregistered in the gate at 21:06 (`75db937`), run 21:07:29 to 21:24:59 (prototype `31dc53a`, mode `n`;
`D:\BuildArtifacts\lesscode\endpoint-guard\run3-n\`). Revision 1 was run unchanged on a noisier stand-in
base. That base had first-reply chances of 0.95, 0.95, 0.85 and 0.65 by task, 1 % of requests refused,
1 % of answers cut at half, and up to 60 ms of jitter. The same five changes were applied to that base.

| Condition | Expectation | Run N |
|---|---|---|
| D5 renamed | 20 | 20 |
| D1 cut off | 20 | 20 |
| D2 30 % refused | at least 19 | 19 |
| D4 slow | at least 19 | 20 |
| D3 weaker (0.55, 0.55, 0.45, 0.25; repairs 0.50) | at least 19 | 20 |
| U unchanged | at most 1 | 0 |
| breaches naming what moved | all | 99 of 99 |
| full measurements started on U | reported | 3 |

G1 to G7 hold. What the noise changed:

- **Wider tolerances.** For 20 trials the share not run went from 0.05 to 0.10 and the share cut off to
  0.09. For 5 trials seconds per accepted answer went from 0.29 to 0.65, from the jitter.
- **Refusals are caught at the threshold, not with room.** 19 of 20; the short check moved in 13, the
  run's counts in 19.
- **More full measurements on the unchanged endpoint:** 3 of 20 against 1. Two came from calls per
  accepted answer (1.6 against a limit of 1.54), one from the first-reply share (0.74 against 0.75). None
  became a breach.
- **Rare failures.** The background failures of 1 % showed in the spread (one measurement of 20 had a
  share not run of 0.05, one a share cut off of 0.04), so the tolerances took them in. The limit named
  above stays for failures rarer than the spread can show.

This changes no decision above. It narrows the stand-in's limit: per-task differences, background
failures and jitter of this size do not break revision 1. It says nothing about a real endpoint's size of
noise.

## Amendment, 2026-12-04: the owner's decisions and the real endpoint

The owner approved Requirement 11 as proposed, the paid spread of GLM 5.3, and the recording of the
reported model name (menu, 2026-12-04). The gate on GLM 5.3 passed: [R214](../2026-12-04/01-endpoint-guard-real-spread.md).

## COBESY check

The rejected design comes first with why it failed, then the revision that passed and what it permits.
Both runs were fixed before they ran, and both are kept. The limits of a stand-in are stated as reasons
the real spread may undo the result. No claim is made about a real endpoint.
