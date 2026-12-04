# R214: On GLM 5.3 the guard's tolerances are narrow enough for every change shown on the stand-in except a doubled response time; one reasoning runaway is the only false alarm

- Report date/time and timezone: 2026-12-04, about 18:10 Europe/Berlin
- Execution interval: 2026-12-04, 17:27:26 to 18:01:47 (clock)
- Status: completed. The gate on the real endpoint passes (R1 to R4); R3 at its limit
- Spec: [model-seam](../../../.kiro/specs/model-seam/endpoint-guard-gate.md), Requirement 11 (approved
  2026-12-04, Amendment 3), the gate's section "The real endpoint"
- Hypothesis ID and predecessor: the next gate named in [R213](../2026-12-03/01-endpoint-guard-gate.md)
- Type: preregistered (`c08eb24`, committed 10:31, before any call)

## Decision

1. **The gate passes for GLM 5.3 behind the owner's proxy, with the built-in task set.**
   - R1: no trial failed on the endpoint in 41 measurements.
   - R2: it reported one name, `zai-glm-5-3`, in all 41 reads.
   - R3: one of the ten measurements of 40 trials lay outside the tolerances set from the other nine,
     which is exactly the allowed number.
   - R4: at 40 trials the tolerances are 0.075 for the first-reply share, 0.025 for the share not run
     and 0.94 (relative) for seconds per accepted answer. All three are far below the changes D3, D2 and
     D4 made on the stand-in (a drop of 0.40, a rise of 0.30, ten times the time).
2. **This permits** the design of Requirement 11, for the owner's approval. The integration point's own
   work stays open: no point exists yet whose task set could replace the built-in one.
3. **Time is the guard's weak measure on a real endpoint.** Seconds per accepted answer spread so widely
   that a doubled response time is not a breach; ten times is.
4. **Found:** GLM 5.3 at reasoning "high" once spent 7,999 of 8,000 output tokens on reasoning and was cut
   off after 39 s. That one call caused the only failed trial, the only cut-off and the one leave-one-out
   alarm. It is the kind of rare event R213 expected; here it came from the model, not the endpoint.

## Hypothesis and falsification

As preregistered (R1 to R4 in the gate): the endpoint is measurable, reports one name, gives at most one
false alarm in ten measurements of 40 trials when each is held against tolerances from the other nine,
and leaves its tolerances below the sizes of the stand-in's changes. A failure of R3 or R4 would have made
revision 1 `revise` for real endpoints.

## Frozen inputs and method

- Prototype `5b5614f`, mode `real`, built with `CARGO_TARGET_DIR=D:\BuildArtifacts\lesscode-cargo-test`.
  The seam is used as a library, unchanged.
- Endpoint: the repository's `.env` (request style openai, the owner's proxy on `127.0.0.1:8765`, model
  `zai-glm-5-3`, reasoning `high`); started by the owner. Key not printed or recorded.
- Built-in task set and its core check, two repairs; output limit 8,000 tokens per call (the task set's).
- Sequential: the reference (20 trials), 10 × 20, 20 × 5, 10 × 40. Command:
  `endpoint-guard-prototype D:\BuildArtifacts\lesscode\endpoint-guard\run4-glm real D:\Source\lesscode\.env`.

## Evidence and results

Evidence: `D:\BuildArtifacts\lesscode\endpoint-guard\run4-glm\` (`runs.jsonl`, `summary.json`, `run.log`,
the record of every call under `records\`).

- **Cost:** 796 calls, 755 of them in the records and 41 name reads (the go was for about 850). 371,450
  output tokens, 180,931 of them reasoning. 2,061 s.
- **Calls:** none failed and none waited. Median 2.1 s, 90th percentile 4.9 s, longest 39.1 s (the cut-off).
- **Reference:** 19 of 20 first replies passed, 20 of 20 within repairs, 1.05 calls and 2.30 s per accepted
  answer.

The measurements, per size:

| Size | First-reply share | Passed within repairs | Cut off | Seconds per accepted answer |
|---|---|---|---|---|
| 20 trials (10) | 0.85 to 1.0 | 1.0 in all | 0 | 2.17 to 5.75 |
| 5 trials (20) | 0.8 or 1.0 | 1.0 in all | 0 | 1.60 to 4.40 |
| 40 trials (10) | 0.925 to 1.0 | 1.0, once 0.975 | once 1 | 2.44 to 4.24 |

Tolerances by revision 1's rules (shares absolute, calls and seconds relative):

| Measure | 5 trials | 20 trials | 40 trials | Stand-in, 40 trials (R213) |
|---|---|---|---|---|
| first-reply share | 0.35 | 0.15 | 0.075 | 0.17 |
| passed within repairs | 0.20 | 0.05 | 0.05 | 0.03 |
| share not run | 0.20 | 0.05 | 0.025 | 0.03 |
| share cut off | 0.20 | 0.05 | 0.048 | 0.03 |
| calls per accepted answer | 0.43 | 0.29 | 0.15 | 0.23 |
| seconds per accepted answer | 1.01 | 1.60 | 0.94 | 0.21 |

Leave one out: 1 of 10 at 40 trials, 1 of 10 at 20, 1 of 20 at 5. The flag at 40 trials is measurement 7:
4.24 s per accepted answer against a limit of 3.74. That measurement holds the 39 s call that was cut off.

## Limits and interpretation

- **The task set is too easy for this model.** The first-reply share sits at 0.95 to 1.0, so its
  tolerance is small (0.075) because there is little room to vary. That makes the share sensitive here.
  It also means a harder task set, an integration point's own, will have a wider spread and wider
  tolerances. R110 said the same of the verdict.
- **Time:** the tolerance for seconds is widest at 20 trials (1.60), where one slow measurement (5.75 s)
  set it. One slow call can move a measurement by more than a slower endpoint would. A guard that uses
  time needs a measure that is robust to single long calls, such as the median per call; this is open for
  the design.
- **One afternoon of one endpoint.** No waits and no failures occurred, so the tolerances for failures
  are one trial's worth. On a day with rate limits the same rule would read waits as a change.
- **The leave-one-out estimate is coarse:** ten measurements give 0 to 10 alarms. One alarm out of ten is
  compatible with a false-alarm rate anywhere from well under 5 % to over 30 %.
- No changed endpoint was measured. That the stand-in's changes would be caught here is read from the
  tolerances, not shown on GLM.

## Tool/spec consequence and next gate

- The gate's real-endpoint section is assessed as **pass for GLM 5.3 and the built-in task set**. With
  the stand-in gate (R213), the design of Requirement 11 may be written, labelled with these limits.
- Proposed for the design, for the owner:
  1. Time measured as the median seconds per call, not as total seconds per accepted answer.
  2. A floor for the tolerances of failures and waits, so that one rate-limited call is not a breach.
  3. The reference and spread taken again whenever the task set changes, because a harder set widens
     every tolerance.
- Requirement 11.2 (the reported name) and the design wait for the owner's approval of the design.

## COBESY check

The result is stated first, with the one expectation that held only at its limit. The cost is counted
against the go. The finding about the 8,000-token cut-off is reported as a property of the model. What
the run cannot show is said: changed endpoints and harder task sets.

## Amendment, 2026-12-04 about 21:10: the proposals were tested

The owner took proposals 1 and 2 as design decisions. Their check is
[R215](02-endpoint-guard-design-revisions.md): both hold, and the reference had to become a pooled one.
With the median the time tolerance at 40 trials is 0.24, so point 3 of the decision above no longer holds
for the design as written.
