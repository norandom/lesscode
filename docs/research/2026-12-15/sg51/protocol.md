# SG51 · Does each live check retain its own evidence?

Frozen 2026-12-15 11:54 UTC at de9accf before setup and execution.
Follow the [SG50 decision](../../../../.kiro/specs/solver-guided-reduction/research-loop.md#next-decision-after-sg50).
Use one serial Linux trial within 25 minutes, two harness repairs,
900 seconds per build, plan or check, 30 seconds per lifecycle probe.
Keep ten seconds per solver call and one witness rerun only on SAT.
Stop expansion on false acceptance or an unobservable link.

Use SG49 setup, discovery, declaration controls, native plan and checker.
Keep 5447a31, the three original source and test trees, the SG38
observer, supplied model, Z3 and 399 histories. Change the adapter
to bind an attempt before check, run Z3 against a separate saved
input per invocation and save stdout before returning it. Preserve
the actual plan, command, attempt chain, verdict and criterion evidence
outside the submission. Trust the serial research runner, its selection
store and pinned tools. Do not infer execution from submitted artifacts.

Require seven rows and 10 noticed faults with one missed for with_repairs.
Require 77 differences, shortest [6,0], first SAT then a witness request
and concrete replay, a pinned test refusal without solving, then one
UNSAT with zero differences. Check the original SG49 queries and answers
where available and compare trees by content when declarations change.

Use native clean record and guard for comparison. Retain R282 and R283
archives and repeat all SG50 challenges on the fresh evidence through
the Rust fixture. Test both parent shapes with the original changed
query bytes. Require clean append, identical repeat, clean committed
acceptance, and refusals without ledger writes. Remove and swap live
call files, substitute earlier evidence and interrupt another check on
the same repair and plan. The earlier success must no longer publish.
Keep native and research results separate. No concurrency, production,
new model, reduction, adoption, transfer or installation claim.
