# Solver-guided reduction · provisional design for review

**Decision:** use concrete exploration and bounded symbolic checking in one
edit loop. The generator produces replayable examples of the decisions a
real responsibility exercises. The solver checks whether the declared
representation is missing a reachable case and whether a candidate can
produce a different observable result. A concrete replay decides what
the counterexample means for the edit. The prototype gate remains **revise**.

## Inputs and ownership

A plan fixes the baseline revision, candidate identity when available,
reviewed callers and helpers, input alphabet, allowed histories, observable
outputs, resource limits and the concrete test driver. The adapter defines
how a case becomes a real call and records the events actually consumed.
The observer reports effects callers can distinguish, including reasons for
rejection when those are public. The [plan and receipt proposal](design-proposal.md)
covers the source snapshot, owned check attempt and lifecycle through guard.
[Requirements 1–3 and 5](requirements.md)

## Exploration and checking

1. **Calibrate on compiled code.** Replay valid, rejected and equivalent
   controls. Check the original and candidate independently against their
   model predictions. Keep a planted difference that reaches a public
   observation. Report any construct the adapter cannot represent.
2. **Build the corpus.** Give the scheduler typed inputs with explicit
   domains and a mutator that preserves the specimen’s calling contract.
   Admit an executed case when it covers a new decision or transition.
   Keep the full replay input and the consumed prefix separately. LibAFL
   is an evaluated backend; a small queue is sufficient for the FIFO
   policy demonstrated here.
3. **Challenge the representation.** Compare observed cells with reachable
   cells from the declared model of the actual operation. For the reply
   guard, stop reason and payload admissibility are separate dimensions.
   Query for a reachable cell missing from the corpus. If SAT yields a
   valid input the encoder cannot express, record the gap and extend the
   encoder before counting it as covered. Record distinct prefixes as a
   separate measure of history coverage.
4. **Check the edit.** Lower baseline and candidate semantics separately.
   Ask for a reachable difference in the declared observations. Store the
   actual query, solver identity, bounds, status and returned assignment.
   Replay SAT witnesses against both revisions. Put confirmed witnesses
   back into the corpus as mutation parents and keep them for subsequent
   repairs. A concrete disagreement outside the modeled outputs reopens
   the observation contract and invalidates the broader equivalence claim.
5. **Decide.** An UNSAT coverage query closes only its named gap in its
   declared domain. An UNSAT equivalence query applies only to its modeled
   observations. Timeout, unknown, missing evidence or inconsistent replay
   leave the affected obligation open. Accept a reduction only after
   ordinary tests, fault checks, applicable solver checks and the whole-scope
   size/complexity decision pass. [Acceptance criteria](acceptance.md)

## Observable contract and evidence

| Producer | Retained evidence | Consumer |
| --- | --- | --- |
| Plan and adapter | Revision, scope and snapshot; source bindings, input domains, effects, commands and tool versions | Generator and solver use the same baseline and input meanings |
| Concrete runner | Case bytes, execution trace up to termination, full public record, per-arm digest | Scheduler admits novelty; verifier can replay without the generator |
| Scheduler | Seed, parent, operator and arguments, target feature, proposal budget and elapsed time | Reproduction, comparison and repair |
| Solver | Source-derived predicates where supported; explicit supplied semantics; query, result, witness and bounds | Concrete runner checks each witness, report qualifies each claim |
| Offline scorer | Frozen clean/equivalent controls, separate training and held-out faults, first confirmed hit per seed | Judge comparative utility before selecting a backend |
| Step check, record and guard | Current run identity, accepted revision, receipt digests and unresolved obligations | Enforce the verdict throughout the ordinary workflow |

The trial logs parent, case, target, acceptance, observations and time.
Its simple mutation operators are reproducible from the seed and source;
explicit operator-argument receipts remain a production requirement.
The input-generation budgets and independent comparison protocol are in
the [prototype gate](prototype-gate.md#b-does-mutating-inputs-help).

## Evidence and limits

[R251](../../../docs/research/2026-12-14/10-hybrid-reply-search.md) exercised
real LibAFL scheduling and native Z3 on the compiled Rust guide adapter.
A coverage-guided corpus met the 35-cell criterion in 20/20 larger-scope
seeds; symbolic checking found a missing executed prefix in every corpus.
The hand-written queue/map reproduced all 6,080 proposals in the matched
control. Use transition information to choose inputs. This FIFO result
supplies no basis for adding a production dependency.

[R252](../../../docs/research/2026-12-14/11-hybrid-guard-transfer.md) then
tested the corpus against the refactored decision. Two payload/stop classes
were missing. The Boolean model explained 23 admission differences but
missed seven records with changed feedback. With the two additional inputs
and the rejection route included, source-derived guards and concrete
replay agreed on the 30 changed records. The tested domains and payloads
remain explicit. This exercise supplied no new accepted code reduction.

## Readiness and outstanding decisions

The generated design is provisional. The full training-mutant-guided
scheduler and its marginal benefit, transfer to an independent responsibility,
exact replay on a second platform, deployment without Python, and ordinary
lifecycle integration retain their own gates. Preserve C and C++ capability
limits separately. Before design approval, review these results alongside
the [contradictions and disposition](design-proposal.md#contradictions-and-disposition),
[language coverage](targets.md) and [platform requirements](requirements.md#6-deploy-without-python).
Production implementation tasks remain pending.
