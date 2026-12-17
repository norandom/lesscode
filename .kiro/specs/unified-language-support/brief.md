# Unified language support

**Priority set and requirements approved by the owner on 2026-12-16.**
A developer tracing one observable operation should be able to find its
callers, understand its effects, protect it with tests and check a change
through the same Lesscode workflow in Python, TypeScript, JavaScript,
Java and Rust. Each conclusion must say which parts the tool established
and where it ran out of evidence.

[Requirements](requirements.md) · [Baseline](alignment.md)
· [Provisional design](design.md) · [Prototype gate](prototype-gate.md)
· [Validation plan](validation-plan.md) · [Roadmap](../../steering/roadmap.md)
· [Remaining work bundle](remaining-work.md)
· [Language progress](alignment.md#language-support-progress--2026-12-17)
· [Current evidence](../../../docs/research/2026-12-17/08-selecting-a-check.md)

## Current decision

The [phase record](spec.json) is at provisional design. The
[prototype gate](prototype-gate.md#current-disposition) remains
**revise**. The [command crossing](prototype-gate.md#compiler-and-crossing)
exposed an argument change before the same error. The [isolated JavaScript trial](prototype-gate.md#independent-javascript)
admitted the grammar and pack but missed a static import and a
module conflict. The [entry check](prototype-gate.md#entry-selection)
caught both, but narrowing the measurement root lost the package
context. A default import also passed empty. Production adoption
remains open. A [repeated check](validation-plan.md#selecting-a-repeated-check)
displaced an earlier result on the same revision. A fresh clone
needed the [selected run](design.md#selecting-a-repeated-check)
supplied separately. Its delivery and the origin of the observation
remain open. Retain the earlier
[planning decision](design.md#reviewed-planning-decision).
Follow the [phase rules](agent-routing.md)
and review open design gaps before selecting further work.
No production task group is available. The [language progress table](alignment.md#language-support-progress--2026-12-17)
tracks gaps across all five languages.

## Order of work

1. **Align the five languages.** Retain the native Rust engine, ast-grep,
   Tree-sitter and the language packs. Bring existing operations under
   one contract, add independent JavaScript support and make source
   bindings and observable effects available to the ordinary workflow.
   Preserve existing evidence and working paths during migration.
2. **Resume the experiment stream after alignment.** Revisit the
   [solver-guided research questions](../solver-guided-reduction/research-loop.md#decide-what-can-advance)
   against the aligned workflow. Keep the proposed longer QR segments,
   comparative input generation, hybrid search and further solver
   transfer in that backlog. Select by the decision a result can change.
3. **Handle C and C++ in a subsequent extension.** Preserve their
   [existing findings](../solver-guided-reduction/targets.md#c-and-c-qualification).
   Give each its own qualification and test the actual crossing separately.
   This feature schedules no work on their grammars, ABI or compiler models.

Only feasibility and acceptance checks needed for alignment belong in
the first stage. Continuing a specimen series cannot substitute for them.
The three stages describe delivery order. The five languages depend on
the shared contract and can qualify independently.

## What alignment means

For example, consider an order update that calls a helper, writes a
status and then reports an error. A caller can observe the status even
on failure. A structural search can find two helpers with the same name.
The workflow must show the competing bindings, identify which evidence
resolves the call and compare the write and the failure in order. If a
dynamic dispatch remains unresolved, the report must show exactly which
conclusion is unavailable. A missing JavaScript property, an explicit
undefined value and a thrown exception may produce different results.

The common minimum is a usable path for each language from a reviewed
function through discovery, structural analysis, measurement, mutation,
project tests, effect comparison, repair and committed evidence. A row
marked unsupported makes the gap visible. It cannot satisfy a required
capability. Language-specific features beyond the qualified subset may
stay open with explicit limitations. General program equivalence and
universal type inference are outside the claim.

## Review and completion

The [SG56 plan](../solver-guided-reduction/tasks.md#what-remains-outside-the-plan)
ends at installed Linux qualification. This is a separate specification.
The requirements review is complete. After a successful prototype
gate for the proposed scope, reconcile contradictions and submit
the revised design for owner approval. Only then generate production
tasks. Obtain owner approval of the task plan before implementation.

Treat the [A–D bundle](remaining-work.md) as one assignment under the
[owner's decision rule](../../../AGENTS.md#when-to-involve-the-owner).
Organize each parent around an observable outcome.
Include its criterion IDs, dependencies, adverse
controls, repair and verification. Work through all numbered children
without separate owner prompts. Commit each completed child on main.
Review the combined result against the requirements and write one
handover for the parent, then continue with the next eligible milestone.
A prototype run alone does not close a group.
If a required check cannot run, record the remaining work and its cause.
Resume the deferred stream only after reviewing the five-language
qualification and migration evidence against the approved scope.
