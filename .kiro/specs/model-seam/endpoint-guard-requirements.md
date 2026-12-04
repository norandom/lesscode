# Proposed amendment: Requirement 11, the endpoint guard

Written 2026-12-03 by the agent from [R203](../../../docs/research/2026-11-27/04-llm-iteration-and-endpoint-guard.md)
and the owner's four choices of 2026-11-27. ~~Proposed, not approved.~~ **Approved by the owner on
2026-12-04 ("Approve as proposed") and added to [requirements.md](requirements.md) as Requirement 11
(Amendment 3).** This file stays as the proposal's record. Its riskiest assumptions were tested first by
the [prototype gate](endpoint-guard-gate.md).

Terms: an *integration point* is a place where lesscode uses a model (for example the planned
simplification step). Its *task set and check* are its own, in the form `measure` takes (10.11). The
*reference* is the measurement recorded when the point was adopted.

## Requirement 11: A guard against the endpoint

**Objective:** As a person who relies on results made with a model, I want each run to show whether the
endpoint behaved as when its use was adopted, so that a result resting on a changed endpoint is never
reported as valid.

### Acceptance Criteria

1. When an integration point is adopted, the model seam shall record a reference: one full measurement of
   its task set (10.2, 10.3), the share of trials the endpoint failed, the share of answered calls cut off,
   and the model name the endpoint reported.
2. The model seam shall record, for every call, the model name the endpoint reported beside the name it
   sent (9.1 as amended).
3. The model seam shall set each tolerance from the measured spread of the unchanged endpoint, at the size
   of measurement it is used for, and shall state each tolerance and the measurements it came from.
4. Before and after a run that uses a model, the model seam shall make a short check of five trials and
   compare it with the reference within the tolerances for five trials.
5. During a run, the model seam shall count the endpoint's failures, the replies cut off, the calls and the
   time from the record of the run's own calls, and compare them with the reference.
6. When the reported model name differs from the reference, the model seam shall report a breach without
   a further measurement.
7. When the short check or the counts of the run lie outside a tolerance, the model seam shall make a full
   measurement and compare it, pooled with the counts of the run, within the tolerances for that pooled
   size. *(Changed 2026-12-03 after the gate: [R213](../../../docs/research/2026-12-03/01-endpoint-guard-gate.md)
   showed that the short check alone missed 13 of 20 refusing endpoints and 4 of 20 weaker models. The
   earlier text compared the full measurement alone, within the tolerances for twenty trials.)*
8. When a full measurement lies outside a tolerance, the model seam shall run the repair loop and the
   optimiser of the integration point within their bounds and measure again.
9. While a measure still lies outside its tolerance, the model seam shall report the verdict "endpoint
   lowered the process", naming each measure that moved, its value, its reference and its tolerance, and
   the results made under it.
10. When no measure lies outside its tolerance, the model seam shall report the verdict "endpoint as at the
    reference" with the measured values.
11. The model seam shall let the run go on after a breach, mark its results as not valid and not stable,
    and end the command with an exit code of its own that no other outcome uses.
12. The model seam shall include the guard's verdict in every report that rests on model output, whether
    the guard passed or not.
13. The model seam shall make no full measurement while the short check and the counts of the run lie
    within their tolerances.

### Open points for the owner

- 11.5 assumes the run's calls are of the integration point's own kind and judged by its check, and the
  reference is made of the same kind of work. A reference of the built-in task set does not fit a run of
  another kind (R213).
- 11.3: a tolerance taken from a spread in which the unchanged endpoint never failed is one trial's worth,
  which a real endpoint with rare failures will cross. A floor taken from the real spread is proposed;
  its size needs the measurement of a real endpoint (R213).

- 11.8 names the optimiser of an integration point; none exists yet, and the prototype gate does not
  exercise it.
- The exit code of 11.11: the seam uses 0, 2, 3 and 4 today; 5 is proposed.
- The words of the verdicts are those the report set already shows (`report-set`, Requirement 13).
