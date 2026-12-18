# Prototype-first design gate

## Native-core solution unlock (2026-11-07)
Apply [U1-U7](../specs/deconvolution-native-core/prototype-gate.md) and
spec.json.solution_unlock. Matching evidence and independent review, not status
alone, control production eligibility. No -y waiver. Provisional design and
authorized disposable experiments use existing tools/explicit inventories;
do not require the future checker or runner to discover feasibility.
Unlock never replaces ordinary phase approval.

Owner direction, 2026-11-02: research-bearing features must fail early through
bounded prototypes before a production implementation task plan is approved.
A plausible architecture or successful parser/database setup is insufficient.
This rule applies to new compression mechanisms and material changes to their
analysis/modeling assumptions, not routine fixes or documentation changes.

## Usefulness for an extension · owner direction 2026-12-18

Choose the usefulness target from the feature being built. An additive
capability such as a new language or common workflow must demonstrate a
new qualified behavior on real code, preserve installed behavior and
account for the entire added implementation and manual work. It does
not have to delete working code to justify the capability. A reduction
claim still needs a measured smaller-and-simpler complete replacement
under the reduction workflow below. State which kind of claim the gate
tests before running it. Do not reuse a failed replacement candidate as
evidence that an additive extension passed.

For a multi-component feature, combine bounded prototype results into
one gate disposition and one owner-facing architecture review. Keep
failed experiments and their limits in the research log. Seek owner
input only for a material architecture, dependency or scope decision,
not for each apparatus correction or field-level result. The ordinary
design and task approvals still apply after the gate.

For an additive multi-component feature, a representative real-code
end-to-end result may support architecture approval while explicitly
unproved target or integration mechanisms remain blocked. A complete
grouped task plan may then be reviewed once with those parents marked
blocked. A blocked parent cannot run production tasks until its own
bounded real-code gate returns `proceed` for the mechanism it uses.
The feature and release gate remain `revise` until the common minimum,
crossing and qualification pass. A material change to the approved
architecture returns to the owner as one architecture-level revision.
This sequencing changes review granularity and task-plan timing; it
does not promote a partial result, waive an empirical check or let an
unproven group execute.

## Kiro sequence

1. Establish requirements and a provisional design proposal. Identify its riskiest
   assumptions, candidate real-world scope and declared usefulness mechanism.
2. Write `prototype-gate.md` in the spec: frozen inputs, observable behaviors,
   target-specific usefulness criteria, absolute and relative measurements, budget,
   adverse controls and stop conditions. For a reduction claim, explain why
   expected savings are plausible by naming the implementation that could
   disappear and the support that must replace it. For an extension, name the
   missing capability, installed paths to preserve and total cost to report.
   An estimate is not a measured result.
3. Run the smallest isolated research spike needed to challenge those assumptions.
   Prototype scripts, fixtures and a bounded experiment checklist may precede
   production tasks; this gate must not require a completed product to test it.
   Use the authorized research scope and preserve upstream specimen checkouts.
4. Record actual behavior, compression and failure evidence in the dated lab log.
   Assess the gate as `proceed`, `revise`, `stop` or `not-run`. A successful
   extraction or synthetic fixture alone cannot qualify as `proceed` for a
   real-code compression mechanism.
5. For a single-mechanism feature, only after `proceed` revise the design
   around the demonstrated subset and seek normal design approval before
   generating production implementation tasks. For an additive
   multi-component feature, use the blocked-parent sequence above.
   Retain unsupported cases as exclusions and bounded follow-up experiments.

## Required evidence for proceed

- At least one representative real-code responsibility is exercised end to end
  by the proposed mechanism, including relevant cross-function/state behavior.
- A concrete candidate meets its predeclared scope-level usefulness target after
  accounting for helpers, tables, wrappers and changed callers.
- Frozen behavioral checks and adverse controls support the declared boundary;
  source-model gaps and any restricted proof claims are explicit.
- The record distinguishes manual interventions from capabilities exercised by
  the prototype. A human-authored shortcut cannot prove an unexercised automatic
  modeling loop. Earlier trials cannot be inherited as proof of a new mechanism.
- Remaining implementation work is bounded and supported by these findings.

These are feasibility conditions, not proof of general efficacy. Larger/held-out
evaluation still follows. If a mandatory behavioral boundary cannot be checked,
the gate remains inconclusive and its decision is `revise` or `stop`.

## Enforce before task execution

`kiro-spec-design` may produce a provisional design and prototype plan before
the gate passes. For an additive multi-component feature, the owner may
approve the whole architecture after a representative real-code result
only when remaining group gates and reapproval triggers are explicit.
`kiro-spec-tasks` must mark every unpassed parent blocked in the one
grouped plan. `kiro-impl` must check that parent's gate before executing
dependent production tasks, even if the task plan is approved. A global
readiness flag does not unlock a blocked parent. The `-y` flag can
fast-track a human phase approval; it cannot create missing empirical
evidence or convert a failed gate to proceed.

On `revise` or `stop`, retain the results and change the hypothesis or scope
before another bounded attempt. Do not expand infrastructure, silently lower
targets or continue downstream tasks to make a failed experiment look complete.
Material source, model, dependency or semantic-boundary changes invalidate the
affected gate claims and require proportionate revalidation.

Every gate links to its dated evidence and the research index. Use COBESY's
conclusion-first, falsifiable framing. Record negative outcomes as valid research
progress. Do not mark a production feature complete merely because its hypothesis
was rejected.

## Cross-spec contradiction gate — 2026-11-09

Before design approval, surface conflicting scope, semantic claims, runtime
dependencies, contracts, budgets and approval states in a "Contradictions and
disposition" table. Record source authority, resolution, evidence and affected
consumers. Open contract contradictions block approval; empirical unknowns remain
explicit prototype blockers. A research checklist may precede production tasks,
but must not be mislabeled an executable production plan or a completed gate.

## Remaining headroom · owner clarification 2026-12-13

Set usefulness relative to the work that could disappear from this target.
Record its boundary and replacement costs before the trial. Report absolute
and relative changes across the complete replacement. Historical numeric
floors apply to the trials that declared them. Stop when no worthwhile
opportunity remains. Record that outcome separately from a failed check,
an unverified claim or a successful reduction. Preserve prior evidence and
explicit project policies. See [the decision guide](../specs/solver-guided-reduction/acceptance.md).

## Reduction workflow · owner clarification 2026-12-13

For an authorized reduction, compare the complete replacement with its
baseline. Proceed when the code is smaller and simpler and tests, fault
injection and applicable solver checks show no regression within the
reviewed scope. Require valid evidence for the run being judged. An
independent registration service is optional. Keep the
[reduction decision](../specs/solver-guided-reduction/acceptance.md#reduction-decision)
separate from approval of a production feature or release.
