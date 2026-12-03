# R203: Closing pack authoring did not close drift hardening; every model integration iterates, and a conditional loop guards against the endpoint

- Report date/time and timezone: 2026-11-27, about 13:45 Europe/Berlin
- Execution interval: not run. A correction of an earlier interpretation and the owner's concept; no measurement.
- Status: planned
- Spec: none yet. Touches the finished spec [model-seam](../../../.kiro/specs/model-seam/requirements.md)
  (Requirement 10, the indicator of whether a model is good enough) and the planned spec in which a model
  proposes a simplification and the step flow judges it.
- Hypothesis ID and predecessor: corrects the reading of [R104](../2026-11-12/11-guide-v4-result.md) (the
  closing note for pack authoring) and of the summary
  [docs/reports/slice-b-drift-hardening.md](../../reports/slice-b-drift-hardening.md) (R66 to R85). Builds on
  [R110](../2026-11-14/03-model-seam-indicator-on-real-models.md) (the indicator on real models).
- Type: retrospective correction, then a proposal

## Decision

1. **Correction.** The roadmap said since 2026-11-12 that drift hardening "stays closed by the owner (R104);
   only the drift of one model over time is unmeasured". That does not follow from the evidence. What was
   closed is narrow:
   - On 2026-11-11 the owner closed the work package on two things a model writes, the language pack and the
     choice of annotation sites, measured on two models within two days (R66 to R85).
   - R104 closed pack authoring: packs are published once with the tool and are not written again.

   A frontier reached in those cases (with GEPA's guide every first reply of one model was admitted, R71 and
   R74) says nothing about the other places where lesscode uses a model. Annotation selection did not even
   reach its target (0.74 to 0.96 agreement against 0.80 for every file, R85). And the summary's rule "let a
   model propose, never let it decide" is about soundness: a model cannot make a run unsound. It does not say
   whether a model's output is good enough, or what a good answer costs. That is what an iterative loop and an
   optimiser are for.
2. **Owner, 2026-11-27:** "so we do the iteration concept anyway, but I want a conditional loop to ensure the
   model endpoint doesn't negatively affect the process. and if so, report it. that ensures validity."

   Read here as follows; the owner may correct it:
   - Every place where lesscode uses a model gets the iterative loop (propose, judge, repair; an optimiser
     around the instruction, bounded and verified) as part of its design, not only when a measure asks for it.
     This replaces the reading of 2026-11-13 that an optimiser is proposed only on the verdict "not good enough
     as is".
   - A second, conditional loop watches the endpoint, meaning the service, the model behind its name, its
     limits and its failures. It checks whether the endpoint has changed the process. When it has, the loop
     reports it beside the result, and a result that rests on such an endpoint is not reported as valid.

This entry permits a proposal and a prototype gate for the endpoint guard. It permits no production work and
no paid run without the owner's go.

## Hypothesis and falsification

**H203.** A guard that measures the endpoint against a reference taken when the integration point was
adopted, before and after each run that uses a model, finds every endpoint change that lowers the process's
outcome. On an unchanged endpoint it stays quiet.

The concept, as a proposal:

1. **Reference.** For each integration point there is a small fixed task set with its check, the same kind
   of set and check `lesscode-model measure` takes. When the point is adopted, a measurement is recorded:
   - the share of first replies the check accepts;
   - the share accepted within the repairs allowed;
   - calls, output tokens and seconds per accepted answer;
   - the share of trials the endpoint itself failed (refused, cut off, timed out, unreadable reply);
   - the model name the endpoint reports.
2. **Condition.** Before a run, and again after it, the guard repeats the measurement in a short form. During
   the run it counts the endpoint's failures from the record the seam keeps of every call. It then compares
   all of them with the reference.
3. **Branches.**
   - Within tolerance: the run proceeds, and the report says "endpoint as at the reference" with the numbers.
   - Outside tolerance: iterate. That means the repair loop, then the optimiser within its bound, then measure
     again.
   - Still outside: the report names what moved, by how much, and which results were made under it, with the
     verdict "the endpoint lowered the process". Those results are not compared over time or with other runs
     as if they were stable. Whether the run stops or goes on marked is the owner's choice (open point 3).
4. **Report.** Every report that rests on model output carries this check, both when it passed and when it
   failed.

Why the verdict alone is not enough: on the built-in task set all four real cases got the same verdict, with
first-reply rates of 85 % to 100 % that twenty trials cannot tell apart. The cost per accepted answer differed
by a factor of eleven (R110). A guard that compares only the verdict would therefore miss a slower or more
expensive model behind the same name, and probably a slightly weaker one. The guard has to compare the rates,
the costs and the endpoint's own failures.

**Rejected when**, in a prototype with a stand-in endpoint that can be made worse on purpose:
- one of these changes goes unreported: replies cut off at a lower limit, a share of requests refused, a
  weaker model put behind the same name, waits that are much longer, a model name that changes;
- or the unchanged endpoint, measured repeatedly, is reported as changed more often than the tolerance
  allows. The run-to-run spread is known from earlier runs and the tolerance must lie above it: two Opus
  annotation runs agreed on 0.69 to 0.92 of their sites (R83), and Rust packs from one model behaved in four
  ways in five runs (R68).

## Frozen inputs and method

None yet. The prototype would use the seam of `model-seam` (`lesscode-model` with `call`, `check`, `measure`
and its record of every call) and a stand-in endpoint on localhost. No paid endpoint is needed for the gate.
One run against GLM 5.3 at "high" would show the reference on the real endpoint (`.env`, model
`zai-glm-5-3`).

## Evidence and results

Not run.

## Limits and interpretation

- What "lowers the outcome" means differs by integration point. For pack authoring it is admission. For the
  planned simplification step it is whether the step flow accepts the proposal. The task set and its check
  must be that point's own; the built-in set of the seam is too easy to separate models (R110).
- A short measurement before a run costs calls. Five trials of the quick mode can only show large changes.
  How much measurement each run gets is a cost question for the owner.
- The guard can show that the endpoint changed the process. It cannot show why, nor whether the provider
  changed the model.

## Tool/spec consequence and next gate

- Roadmap corrected by a dated note (`.kiro/steering/roadmap.md`). The earlier wording stays visible. Dated
  note added to the Slice B summary.
- Requirements for the planned spec in which a model proposes a simplification: the iterative loop and the
  endpoint guard belong in it from the start.
- Open points for the owner:
  1. A spec of its own for the guard, or a part of the simplification spec?
  2. The tolerance per measure, and how much measuring each run gets.
  3. When the endpoint lowered the process: stop the run, or go on with the results marked?
  4. Order relative to the report-set spec, whose requirements are being amended. The report itself makes no
     model call. A report of model-driven work would show the guard's verdict.

### Amendment, 2026-11-27 about 14:00: the owner's choices on the four open points

Chosen by the owner from a menu of three options for each point:
1. **Placement.** The generic guard goes into the seam as an amendment to `model-seam`: reference, compare
   and report, built on `measure` and the record of every call. Each spec that adds a model integration
   supplies its own task set and check.
2. **Tolerance and cost.** The tolerances come from measured spread. First the unchanged endpoint (GLM 5.3)
   is measured several times, and each tolerance is set just above its spread. Each run then gets a short
   check of five trials before and after. During the run, the endpoint's failures and the cost are counted
   from the run's own calls. A full measurement of twenty trials runs only when the short check moves.
3. **On a breach,** after repair and the optimiser did not recover it: the run goes on. The report names
   what moved, by how much, and which results were made under it. Those results are not counted as valid or
   stable. The command exits with a code of its own, so that a pipeline can react unattended.
4. **Order.** The report-set spec comes first: requirements, design, tasks and task group 2. It gets one
   requirement now: a report of model-driven work shows the guard's verdict. The guard follows with its
   requirements and a prototype gate on a stand-in endpoint.

### Amendment, 2026-12-03: the gate on a stand-in

Requirement 11 is proposed beside the approved requirements of `model-seam`, and its prototype gate ran
on a stand-in endpoint: [R213](../2026-12-03/01-endpoint-guard-gate.md). H203 as concepted here (a
short check, a full measurement only when it moves) is rejected: it missed refusals and a weaker model.
With the run's own calls counted and pooled, every change was caught and the unchanged endpoint stayed
quiet. The real endpoint's spread is not measured.

## COBESY check

The correction comes first and says plainly what was wrong. The concept is labelled as a proposal and as the
agent's reading of the owner's words. Disproof is stated before any run. No result is claimed.
