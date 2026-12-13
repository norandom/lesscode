# SG5 · Can the stop expression yield a missing test?

Freeze before running. Follow [SG4](../../../docs/research/2026-12-13/07-shared-trial-counter.md)
on the same sources and all four event types. Test one plausible rounding
fault in the shared candidate. Replace above(observed.not_run, trials,
NOT_RUN_AT_MOST) by observed.not_run > trials.div_ceil(5). Whole multiples
of five agree. Call counts on shorter histories may differ.

Use Rust syn on each actual source to lower its stop predicate and constant.
Reject unsupported operators or changes to required helper semantics. Retain
the SG4 transition model explicitly as manual. Require a clean UNSAT control
and a SAT rounding witness at a length from one to five. Ask for the shortest
length, replay against the actual loop, pin the case as a Rust regression
test and rerun before and after repair. Run the existing suite unchanged
against the fault first. If it detects the edit, report that result. Compare
all predicted counters to concrete histories. Ten seconds per query, thirty
minutes total. A guard-only probe cannot close general extraction, adoption
or the installed workflow.

## Outcome · 2026-12-13

[R230](../../../docs/research/2026-12-13/08-rounding-witness.md) reproduced a
two-trial witness after 124 passing tests. The guard was derived from source.
The transition model and regression test were manual. The full gate is open.
