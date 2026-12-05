# R216: The endpoint guard adopts a reference on GLM 5.3 with 764 calls, and two checks of the unchanged endpoint report no breach

- Report date/time and timezone: 2026-12-05, about 11:00 Europe/Berlin
- Execution interval: adoption 10:16:44 to 10:48:16; two checks 10:48:29 to 10:48:54 (clock)
- Status: completed. Task 9.7 of the model seam is done; group 9 is closed except the deferred 11.8
- Spec: [model-seam](../../../.kiro/specs/model-seam/tasks.md), Requirement 11, tasks group 9
- Hypothesis ID and predecessor: the design of Requirement 11 (design Amendment 13) on the gate's revision 3,
  [R215](../2026-12-04/02-endpoint-guard-design-revisions.md); spread first measured in
  [R214](../2026-12-04/01-endpoint-guard-real-spread.md)
- Type: a live run of production code against the task's "Done when" conditions, fixed in
  `tasks.md` before the run (`b13e9f9`). Not a new gate. The owner's word for the paid calls: "go for 9.7
  when 9.6 is done" (2026-12-05)

## Decision

1. **The production guard works on the real endpoint.** `guard adopt` wrote the reference file for the
   built-in task set on GLM 5.3 behind the owner's proxy: 41 measurements, 764 calls, 31.5 minutes, exit 0.
2. **Two checks of the unchanged endpoint gave "endpoint as at the reference"**, exit 0, 6 and 5 calls,
   16 and 9 seconds.
3. **The tolerances agree with the gate's.** At 40 trials: first-reply share 0.064 (R215: 0.064), share not
   run 0.05 (0.05, the floor), median time 0.21 (0.24). The reference: 206 of 220 first replies passed
   (R215: 212 of 220), median 2.02 s per call (2.1 s).
4. **This permits** using `guard check` around runs on this endpoint with this task set. It does not show
   that a changed GLM 5.3 is caught: no changed real endpoint was measured, here or before.

## Hypothesis and falsification

From task 9.7: the reference file is written; its tolerances are set beside those of R215; both checks
give their verdict. A check that reports a breach on the unchanged endpoint is a finding and goes back to
the design. Two short checks are a weak test of that: R214 saw 1 of 20 measurements of 5 trials outside
its tolerances.

## Frozen inputs and method

- `lesscode-model` built from `7f5eccd` (tasks 9.1 to 9.6), debug profile,
  `CARGO_TARGET_DIR=D:\BuildArtifacts\lesscode-cargo-test`.
- Endpoint from the repository's `.env`, as in R214: request style openai, the owner's proxy on the local
  machine, model sent `zai-glm-5-3`, reasoning level high. The key was not read or printed by hand.
- Commands, from the repository root:
  `lesscode-model guard adopt --endpoint-env .env --point built-in --records <dir>` and twice
  `lesscode-model guard check --endpoint-env .env --point built-in --out <file>`.
- Call limit of the adoption: the default, 1,000.

## Evidence and results

Evidence under `D:\BuildArtifacts\lesscode\endpoint-guard\`: `run11-adopt\` (log, the record of every
call, start and end time) and `run12-check\` (two logs, two JSON reports, times). The reference file is
`.lesscode/endpoint/built-in.json`, committed with this entry.

Cost: 775 paid calls (764 for the adoption, 11 for the checks). The go was for about 800. Every reply
reported the model name `zai-glm-5-3`; no trial was left not run and no reply was cut off.

Tolerances written by the adoption, beside R215's recheck of the run of 2026-12-04 (in brackets where
R215 states them):

| Measure | 5 trials | 20 trials | 40 trials |
|---|---|---|---|
| first-reply share | 0.336 | 0.136 | 0.064 (0.064) |
| share passed within repairs | 0.40 | 0.05 | 0.025 |
| share of trials not run | 0.40 | 0.10 | 0.05 (0.05) |
| share of answered calls cut off | 0.40 | 0.10 | 0.05 |
| calls per accepted answer, relative | 0.74 | 0.18 | 0.14 |
| median seconds per answered call, relative | 0.64 | 0.33 | 0.21 (0.24) |

The two checks, each 5 trials held against the tolerances for 5:

| | Reference | Check 1 | Check 2 |
|---|---|---|---|
| first-reply share | 0.936 | 0.80 | 1.00 |
| share passed within repairs | 1.00 | 1.00 | 1.00 |
| calls per accepted answer | 1.068 | 1.20 | 1.00 |
| median seconds per answered call | 2.02 | 2.48 | 2.07 |
| reported model | `zai-glm-5-3` | same | same |
| verdict | | as at the reference | as at the reference |

The reference file holds neither the host nor the key (searched for the address, the port and the words
"key" and "token": no match).

## Limits and interpretation

- **Two checks say little about false alarms.** By R214 about one short check in twenty lies outside the
  tolerances for 5 trials; the guard then makes a full measurement before it decides. That path was not
  taken here, so it has run on the stand-in and the stub only.
- **The tolerances for 5 trials are wide** (a first-reply share down to 0.60 passes). That is as gated: the
  short check is a tripwire, and the run's own counts and the full measurement carry the detection.
- **One morning, one task set.** The reference is 31 minutes of GLM 5.3. Whether it holds over days is not
  known; a breach on a later day may be the endpoint or the reference's age.
- **`guard check` was run without a run's counts.** The check before and after a run with its counts was
  tried on the stub only.
- The reference of 2026-12-04 and this one differ by 6 first replies in 220 (212 and 206). Both lie inside
  each other's tolerances for 20 and 40 trials.

## Tool/spec consequence and next gate

- Task 9.7 and group 9 are ticked. Requirement 11 is implemented except 11.8 (the optimiser, deferred by
  the owner).
- Open and not started: the guard inside an integration point, which comes with the first spec that has
  one, and 11.8.
- No next gate is set. The first use around a real run should record whether the full measurement was
  started and what it decided.

## COBESY check

The run was held against conditions written before it. What it cannot show comes right after the result:
no changed real endpoint, two checks only, the escalation path not exercised live. The numbers are set
beside the earlier ones without claiming more agreement than three stated tolerances.
