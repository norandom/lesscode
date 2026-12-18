# Continuing unified language support

Read [spec.json](spec.json), the [brief](brief.md), the
[whole-spec release view](release-closure.md), the
[A–D assignment](remaining-work.md) and the
[current gate decision](prototype-gate.md#current-disposition).
Use the [whole-spec release view](release-closure.md#owner-review-contract)
for owner review granularity and the A–D group plan. The earlier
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
| Approved requirements and provisional design | Review the design against the criteria. For a research question use only the applicable [prototype gate](prototype-gate.md) and its bounded protocol. | Record the result, cost, gaps and decision. A negative result can end a study without closing a criterion. |
| Gate proceeds for a demonstrated scope | Revise the design for that scope, including exclusions, compatibility, dependencies and [contradictions](design.md#contradictions-and-disposition). | Obtain owner approval of the design before generating production tasks. |
| Approved design with applicable gate evidence | Generate tasks traceable to criteria, design components, dependencies and acceptance checks. | Owner approval of the task plan and readiness recorded in the phase record. |
| Approved task plan and ready for implementation | Execute eligible parents in dependency order with their children in the foreground. | Verify each parent and record its evidence, remaining gaps and handover. |

Apply the [decision rule](../../../AGENTS.md#when-to-involve-the-owner)
and [check before ending the turn](../../../AGENTS.md#before-ending-an-execution-turn).
The active assignment spans A–D. The twelve items organize evidence.
Keep the assignment active across commits, handovers and context
compaction. A single study may answer only part of an item or supply
evidence for several.

At each handover, record the remaining bundle scope and the next
eligible action or the precise reason none is available. Use the
[dependencies](remaining-work.md#one-bundle-four-decisions) to choose
the next action and take it immediately. Check other languages and
independent controls before treating a blocked path as a bundle stop.
Keep deferred research outside A–D.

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
