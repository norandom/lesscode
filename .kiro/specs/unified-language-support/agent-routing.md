# Continuing unified language support

Read [spec.json](spec.json), the [brief](brief.md) and the
[current gate decision](prototype-gate.md#current-disposition).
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
| Approved task plan and ready for implementation | Execute one eligible parent and all its children in the foreground. | Verify the combined outcome and record evidence, remaining gaps and one group handover. |

When the owner says “proceed”, apply the [group rule](../../../AGENTS.md#kiro-workflow-and-skills).
Resume unfinished work in the current group before selecting another.
For a bounded prototype, include its controls, analysis and gate
decision in the same group. For implementation, select child IDs,
review, verify and commit internally. Do not pause between children
for routine approval. At a phase boundary, present the exact decision and evidence.
Do not infer approval from a successful check, a research commit or
an instruction to continue. An approval for one scope cannot authorize
a broader scope. If a proposed change affects approved criteria, return
that change to requirements review and revalidate dependent decisions.

## Keep the work bounded

Before a prototype, identify the criterion IDs, unresolved design
choice, changed hypothesis or scope, frozen controls, budget, cost
target and stop condition. Apply [prototype-first steering](../../steering/prototype-first.md).
Close the question with a dated evidence link and disposition in the
gate. On `revise`, explain what must change. On `stop`, retire the
approach. A follow-up suggestion belongs in the decision record and
cannot extend the run or start a new workstream on its own.

Before reporting progress, run the following from the repository root.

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
