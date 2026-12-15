# Solver-guided reduction requirements

A responsibility comprises the observable operation, relevant
callers, helpers, state, effects and tests across the reviewed boundary.

## Requirement 1 — Plan the check automatically
<a name="1-plan-the-check-automatically"></a>
1.1 During discovery, the agent shall survey all components without a default
language. Discovery stays read-only. Report candidate pure decisions, state
transitions, effect boundaries and unknown edges with source locations.

1.2 During planning, the engine shall classify each selected pair as supported,
partially modeled or unsupported, with reasons and affected observations.
Record input ranges, valid and deliberately invalid cases, initial state,
history length, observations, resource limits and the baseline identity.
Apply this per component, including mixed-language boundaries.

1.3 For supported pairs the ordinary workflow shall schedule SMT automatically.
Separate the obligation from tool availability. Detect an absent or mismatched
solver before editing and explain the blocked phase and setup command. Never
downgrade a required check because a tool, model or adapter failed.

1.4 The engine shall keep ordinary checks available on unsupported code. Report exactly which
behavior lacks solver evidence. If that behavior is essential to a required
claim, withhold that claim and allow the agent to decline the reduction.

## Requirement 2 — Derive and challenge the model
<a name="2-derive-and-challenge-the-model"></a>
2.1 Rust shall derive each version's constraints independently from its own
source and the frozen input contract. Map guards, state reads and writes,
initial values, returns and relevant errors to source spans. Preserve target
semantics including overflow, short circuiting and evaluation order or declare
the construct unsupported. No substitution of candidate logic into the oracle.

2.2 The normal path shall require no user-written formulas, target JSON or
per-change invocation scripts. Apply the same checks to agent abstractions.
Run the production engine, generation and orchestration in
Rust with a native solver. Python is permitted for disposable prototypes or
as the runtime of a Python specimen. No Python tooling prerequisite.

2.3 Before trusting a verdict, the checker shall require multiple explored paths per side,
stable baseline recordings, concrete driver agreement on shared inputs,
a detectable planted change, an equivalent refactoring control and concrete
replay of every reported witness. Check each arm's predicted observations
against that arm's actual execution. Agreement on which pairs differ alone
cannot establish fidelity. Report driver disagreements as concrete evidence.

## Requirement 3 — Guide the edit
<a name="3-guide-the-edit"></a>
3.1 For eligible pairs, the solver query shall ask whether any admitted input or history distinguishes
original and candidate. Preserve the query, pinned solver identity, bounds,
answer and any witness. Include the first divergent event and observation.

3.2 Replay a witness on fresh copies. A confirmed observable difference shall
refuse the edit even if all existing tests pass. Return a reproducible case to
the editing agent, retain it as a regression input, and rerun the check after
repair. Link attempts without changing the original reference or shrinking
the domain. Stop at the declared budget. Require authorization for edits.

3.3 A negative solver result shall cover only the validated model and bounds.
An unknown answer, timeout, invalid control, stale source, inconsistent replay
or missing evidence invalidates the affected solver claim. Preserve
independent test and mutation results. Keep any confirmed divergence visible.

## Requirement 4 — Evaluate mutation of inputs
<a name="4-evaluate-mutation-of-inputs"></a>
4.1 Distinguish changes to input values and operation histories from planted
source faults used to evaluate test sensitivity. The evaluation shall compare
fresh generation, seed mutation, solver guidance and their combination under
matched budgets, including a no-new-crate control. Preserve the original corpus.

4.2 The generator shall record generator version, seed, parent case, operator, arguments, minimized
input, validity, trace and replay outcome. Support exact replay without the
generator. Version corpus additions and keep held-out faults out of feedback.

4.3 The evaluation shall judge strategies by distinct confirmed faults reached, time and executions
to first witness, missed faults, and additional coverage of observable transitions.
Report duplicates, invalid cases, cost and uncertainty. Require separate
evidence for strategy benefit and dependency adoption per [gate](prototype-gate.md).

## Requirement 5 — Enforce and ship
<a name="5-enforce-and-ship"></a>
5.1 Bind the declaration and receipt to baseline, candidate, scope, model,
solver, commands, corpus and budgets. Check, record and guard shall reject a
missing or altered required result, including one from a different run.
Keep existing tests, fault checks and explicit project policies in force.

5.2 The installer shall offer a verified native solver or validate a compatible
local binary, report platform gaps and respect noninteractive opt-out.
Document setup, diagnostics and the optional standalone command. Run deterministic checks
without a model API key.

5.3 Discovery shall hand the obligation to the appropriate reduction or state
skill. The protection skill retains confirmed cases. The editing skill
consumes the counterexample and repeats the check. Show bounded coverage,
unmodeled effects, old and new measurements, failed attempts and final verdict.

5.4 Release evidence shall include an ordinary installed workflow with a real
solver on supported platforms, a green-suite faulty edit refused, correction
and successful replay, missing-solver and stale-receipt failures, and a
Windows run without Python. A direct invocation of bound-check alone cannot
satisfy this requirement.

## Requirement 6 — Deploy without Python
<a name="6-deploy-without-python"></a>
6.1 A clean Linux, macOS or Windows installation shall support the complete
Lesscode workflow without Python, pip, a Python environment, Cargo or an AFL
tool installation. Shell and PowerShell can select, verify and launch the
appropriate native binaries. Implement skill installation, endpoint setup
and solver configuration in Rust. Preserve existing settings, secret handling,
interactive and unattended choices, conflict protection and upgrade behavior.

6.2 Ship the Rust implementation of observation, scheduling, typed input
mutation, constraint generation, execution control and replay. Any selected
LibAFL functionality shall be consumed as Rust libraries. Validate native Z3
separately. Do not fetch an interpreter, require a Python bridge or ship a
Python fallback for these functions.

6.3 Lesscode shall distinguish tool dependencies from project dependencies.
Parse Python source without Python. A project's Python tests can require
its own interpreter. Report missing project tools per component and keep
unrelated checks available. Apply the same rule to every target language.

6.4 On every supported release target, the release checks shall exercise the packaged installer with
Python unavailable. Verify all five skills, repeat installation, local changes,
mock endpoint validation without secrets, solver preflight and a checked
native edit with real solver invocation and witness replay. Exercise upgrade
from v2.5.1 settings. Confirm missing tools cannot silently skip selected steps.
Collect subprocess and artifact evidence. Test the installer and CLI separately
from any toolchain needed to compile the specimen.

## Requirement 7 — Evaluate hybrid feedback in Rust
<a name="7-evaluate-hybrid-feedback-in-rust"></a>
7.1 The evaluation shall test a Rust LibAFL observer and scheduler with native Z3 against
the controls in the [prototype gate](prototype-gate.md). A fault surviving
the suite is a search objective. Confirm reachability, a changed intermediate
value and an observable consequence separately before counting a detection.

7.2 The observer shall associate each input with observed site outcomes and state transitions.
Mark unobserved, unsupported and unstable sites. Keep source instrumentation
and input mutation distinct. Verify that observation preserves behavior.
Require a representative real workflow before adopting the framework.

## Requirement 8 — Stop when further reduction has no demonstrated value
<a name="8-stop-when-further-reduction-has-no-demonstrated-value"></a>
8.1 Before proposing an edit, the agent shall identify the removable burden,
necessary replacement costs and a [target-specific objective](acceptance.md#target-relative-usefulness).
No universal token or percentage floor applies to successive reductions.

8.2 The agent shall report target and whole-scope deltas separately. Distinguish net size
reduction, structural simplification, no worthwhile remaining change,
incomplete evidence and behavioral failure. A passing verification result
remains valid within its recorded bounds regardless of size outcome.

8.3 When the next change cannot justify its cost, the agent shall retain the current version
and explain why. Do not force edits, narrow the denominator, move code outside
the count or relax tests to keep reporting gains.

## Requirement 9 — Qualify each target independently
<a name="9-qualify-each-target-independently"></a>
9.1 The Rust implementation shall apply the same evidence contract
to Java, JavaScript, Python, Rust and TypeScript. Report inventory, discovery,
instrumentation, extraction, execution and replay support separately per
component. See [target coverage](targets.md).

9.2 Before claiming transfer, the team shall exercise the shared engine on another target
language with an independent concrete oracle. Before claiming mixed-language
support, validate the actual cross-language observations. A passing single
language or file cannot qualify another language or the whole repository.

## Requirement 10 — Validate the observable effect boundary
<a name="10-validate-the-observable-effect-boundary"></a>
Amendment of 2026-12-14 to §§1–3 and 5, following
[R268](../../../docs/research/2026-12-14/27-stream-criterion-adoption-decision.md)
and [R269](../../../docs/research/2026-12-14/28-stream-proof-repair-proposal.md).

10.1 For each planned equivalence claim, the planner shall identify all observations the caller
can distinguish, including ordering, returned values, errors, termination and
visible state changes. Cover the path from input through the final observation,
including effects before, between and after the operations selected for modeling.
Bind the reviewed helpers, callers, build inputs and toolchain to that boundary.

10.2 The checker shall validate each model against its own executable implementation using
compiler or runtime evidence appropriate to that component. Account for
each relevant instruction, call, write and control-flow edge by a modeled
operation or a verified invariant of the surrounding code. If any effect is
unexplained, report the location and affected observation, classify the pair
as incomplete and withhold the equivalence query. Keep the planned obligation
open. Diagnostic queries on a narrower scope cannot discharge it.

10.3 The checker shall independently replay the same frozen inputs against both real programs.
Compare complete public records, including their order. Preserve confirmed
differences and apply §3.2 even when model validation fails. A finite sample
can establish a counterexample. Agreement on that sample alone cannot close
a required proof obligation.

10.4 For a required solver check, the checker shall require complete coverage under
§10.2, valid replay under §10.3 and UNSAT for the validated difference query
within the declared bounds for acceptance. Apply the ordinary reduction checks as well.
Bind the coverage, replay and solver evidence to the same attempt under §5.1.
Use the [decision rules](acceptance.md#observable-effect-decisions) for
incomplete, conflicting and adverse results.
