# R244 · Keep the scheduled trial count when replaying a witness

**Disposition: revise the bounded design.** R243 settles the SG4 private
layout decision under R241. For design approval the outstanding question
is whether ordinary plan and check recognize that accounting operation
from its callers and definitions. The previously proposed recognition
trial can now use a checked example of a moved method. [Prior review](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#bounded-design-review--2026-12-14)

Written 2026-12-14 UTC. Inline retrospective review at a3dd85e, including
inspection of archived observations at 09:10–09:11 UTC. The review used
the existing Linux Rust runs. No new solver or installation run.

## Disposition by requirement

| Requirement | Finding | Design consequence |
| --- | --- | --- |
| 8.1–8.3, usefulness | The private layout removed a duplicate match across the seven files. It saved two decision increments and 12 tokens, kept physical lines flat, and passed the paired tests and applicable solver checks. | Accept this single scoped reduction. Count the private and earlier SG4 layouts as alternatives. Native density rates the private layout marginal. [R242](01-trial-accounting.md) and [R243](02-private-accounting.md) |
| 1.2–1.4 and 2.1, recognition | SG12 plan recognizes one working-file hash, while check recognizes one base blob. Stock SG11 rejected the private move. R243 adapted its extractor to a literal constructor path and inline module. | Use the same classification of the resolved base at both stages. Bind the candidate call to the actual method and report an unsupported body as invalid evidence for an existing obligation. [SG12 patch](../2026-12-13/sg12/native.patch) and [R243 adapter](sg4-solver/adapter.patch) |
| 2.3 and 3.1, fidelity and witnesses | The clean pair matched on 1,365 histories. The inclusive-stop and moved-method faults changed 700 and 900 records. The receipts give a reproduced input and final report. | Retain per-arm checks. To report the earliest visible difference, compare ordered observations in the execution with the original budget. [R243 receipts](sg4-solver/receipts.tar.xz) |
| 5.1, current run | With B selected, SG13 rejected a complete A bundle for identical source. The producer supplied the expected attempt to the verifier. | The invoking step owns the expected attempt from check through record and guard. A retry selects B before it starts. A failed B leaves the step without an accepted current result. Independent registration is optional. Integration through the ordinary commands remains open. [R240](../2026-12-13/18-smt-checkout.md) and [R241](../2026-12-13/19-reduction-decision.md) |

## Why the scheduled count belongs in a replay

The runner uses the total scheduled trials in its one-fifth stop test.
The archive contains these two baseline observations from the clean pair.

| Event word | Scheduled trials | Requests observed | Second trial |
| --- | ---: | ---: | --- |
| 30 | 2 | 1 | Stopped after the failed request |
| 30000 | 5 | 5 | Started the next task |

Both inputs begin with the same failed request and direct acceptance.
One failure exceeds one fifth of two but equals one fifth of five.
Running a shorter word can therefore change which events execute. In the
inclusive-stop witness `23010`, both arms issued the same first three
requests. The baseline then requested task A for the third trial and the
faulty arm stopped. This locates an observable difference using the
original five-trial records. The final counters alone give no event index.

To inspect the two rows, read `pair-clean/run2/all-base.json` and
`pair-clean/run5/all-base.json` from the R243 archive. Select the records
whose words are `30` and `30000`. For the fault compare `record.asked` in
both `pair-inclusive/run5/witness-base-edit-{base,edit}.json` files.
Falsify the diagnosis if the second request occurs in both clean rows or
the witness traces differ before the fourth request.

## Next bounded check

Use the original, a local-variable rename and the private module layout
as positive controls for plan and check. Keep the four events, lengths
zero to five, one repair and the seven-file scope. Each baseline must
schedule its obligation before solver preflight. On the private layout,
exclude the file containing the required outcome definition at plan time,
then independently introduce an unsupported write inside the moved method
after a valid plan. Require the first case to name the missing coverage
and the second to retain the obligation and refuse acceptance. A literal
list of specimen hashes cannot satisfy the recognition question. Keep
the existing cross-platform and installation gates for release. [Amended proposal](../../../.kiro/specs/solver-guided-reduction/design-proposal.md#private-accounting-review)
