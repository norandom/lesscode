# Continuing unified language support

Read [spec.json](spec.json), the [brief](brief.md), the
[whole-spec release view](release-closure.md), the
[A–D assignment](remaining-work.md) and the
[current gate decision](prototype-gate.md#current-disposition).
Use the [whole-spec release view](release-closure.md#owner-review-contract)
for owner review granularity. The owner approved the [grouped plan](tasks.md).
Check [each production gate](prototype-gate.md#production-group-gates)
and dependencies independently of that approval. The earlier
[whole-replacement bundle](next-gate-bundle.md) stopped at Stage 1;
do not treat it as the active feasibility protocol or reopen its
additive overlay chain. The approved requirements are unchanged.
Use the latest handover to locate evidence. Resolve discrepancies
before acting on the affected scope. Keep the owner’s priority order
in the [roadmap](../../steering/roadmap.md). Work in the foreground
under the [repository instructions](../../../AGENTS.md).

## Select work by phase

| Condition | Permitted work | Exit evidence |
| --- | --- | --- |
| Requirements under review | Reconcile the requested change with the five-language scope. | Record the owner's approval and exact reviewed revision before designing against it. |
| Approved requirements and provisional design | Review the whole architecture against the criteria and the representative real-code result. Keep unpassed A–D gates explicit. | Obtain one owner approval of the full architecture; no blocked parent unlocks from that approval. |
| Approved architecture with blocked group gates | Generate one tasks.md with A–D parents, every child and the gate condition for each parent. | Obtain one owner approval of the whole task plan; retain blocked status until empirical proceed. |
| Approved plan with an unpassed parent | Carry out its bounded feasibility checks and independent controls in disposable copies. | Update the parent gate and evidence. Keep its tasks unchecked until production verification. |
| Approved task plan and a parent gate at proceed | Execute that parent and its children in the foreground. Other parents remain blocked. | Verify the parent and record its evidence, remaining gaps and handover. |

Apply the [decision rule](../../../AGENTS.md#when-to-involve-the-owner)
and [check before ending the turn](../../../AGENTS.md#before-ending-an-execution-turn).
The active assignment includes A–D and [R](qualification-amendment.md).
The twelve original items retain criterion ownership. R adds three
dependent checks before the 4.3 repeat.
Keep the assignment active across commits, handovers and context
compaction. A single study may answer only part of an item or supply
evidence for several.

At each handover, record the remaining bundle scope and the next
eligible action or the precise reason none is available. Use the
[dependencies](remaining-work.md#one-bundle-four-decisions) to choose
the next action and take it immediately. Check other languages and
independent controls before treating a blocked path as a bundle stop.
Keep deferred research outside the approved groups.

For each prototype, include its controls, analysis and gate decision
in the same milestone. For implementation, select child IDs, review,
verify and commit internally. At a phase boundary, present the exact
decision and evidence as one architecture or task-plan package. Do not
ask for owner review of a single receipt field, result or child task.
Do not infer approval from a successful check, a research commit or
an instruction to continue. An approval for one scope cannot authorize
a broader scope. If a proposed change affects approved criteria, return
that change to requirements review and revalidate dependent decisions.

## Keep the work bounded

Before a prototype, identify the criterion IDs, unresolved design
choice, changed hypothesis or scope, frozen controls, budget, cost
target and stop condition. Apply [prototype-first steering](../../steering/prototype-first.md).
Close the question with a dated evidence link and disposition in the
gate. On `revise`, explain what must change. Select a new bounded
trial only when a changed hypothesis or scope can resolve an open
bundle decision. On `stop`, retire the approach. Neither outcome
extends the original budget or authorizes a new workstream. Continue
other eligible work under the [gate rules](prototype-gate.md#decision-rules).

Before reporting progress, run the following
from the repository root. Continue working after the checks.

```bash
kiro-cli status unified-language-support
kiro-cli check --feature unified-language-support
kiro-cli graph unified-language-support --table
```

Compare phase flags with actual documents and approval evidence.
Check the [design traceability table](design.md#requirements-traceability)
against all approved criteria. Report task completion only against
approved tasks. Report qualification separately against requirements
9.1–9.7, including the actual crossing, migration and platform checks.
CLI validation alone cannot establish approval or behavioural coverage.
