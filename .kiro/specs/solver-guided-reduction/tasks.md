# Implementation plan for the SG56 Rust workflow

The owner approved the [bounded design](design.md) for task generation on
2026-12-15. **The owner approved these tasks on 2026-12-15.** This plan qualifies one installed
workflow on Linux x64. Keep every deployable part in Rust. Python is excluded
from setup, the package, execution, verification and fallback paths.

## Scope and completion rules

- Follow the [file plan](design.md#file-structure-plan) for each boundary.
  Work in the foreground on main, one numbered subtask per commit after
  approval. Parent checkboxes group work. Each child targets 1–3 hours.
- Use isolated project copies and the [reviewed SG56 evidence](../../../docs/research/2026-12-15/14-threshold-transfer.md).
  Run Rust tests through cargo-nextest and native CI through the existing
  Dagger pipeline. Preserve the original and the deliberately faulty variants.
- Run the stated budget command from the repository root with the current
  built binary on PATH and a fresh output location. Register new maintained
  files in the same change. Apply [complexity steering](../../steering/complexity.md)
  to the full touched files and keep existing token ceilings. Check physical
  lines, logical units and longest function as well. Stop on missing inputs
  or a breach. Keep per-task receipts and audit shared files again at the end.
- Test fixtures, test-only Rust harnesses and CI wiring are outside production
  caps. They cannot provide any installed behavior. Each task records its
  own test output. Stop on false acceptance or unqualified scope expansion.

## Work sequence

- [x] 1. Establish reproducible inputs and an installed test environment
  - [x] 1.1 Verify native scope and size enforcement
    - Use the existing pinned Rust build to produce the budget checker from the locked native crate. Reconcile the steering inventory, breadth map and executable budget configuration against the six boundaries.
    - Use the existing checker for baseline and changed-file receipts. Test missing entries and enforce the additional 400-line file, 300-unit and 80-line function limits on touched production code.
    - Show that an omitted file and a deliberately exceeded cap block the audit. Retain the baseline receipt and existing exceptions.
    - Pass all applicable caps and retain the receipt from `lesscode-core budgets --config native/complexity-budgets.json --root native/src --out /tmp/sg56-budgets.json`.
    - _Boundary: Qualification_
    - _Requirements: 5.1, 8.1, 8.2_
  - [x] 1.2 Recover the reviewed trial in a disposable Git repository
    - Verify the archive digest and its 926 checksums before consuming the reviewed history. Restore the original, both faults, tests-only pin and repair by identity. Test data and harness code remain outside the package.
    - Supply Git, Rust 1.98.1, the reviewed lockfiles, cached dependencies, cargo-nextest and local Z3 4.8.12 to the appropriate test stages. Keep the production checkout untouched.
    - Rebuild the original offline and reproduce its 18 measurement tests. A changed input or missing tool fails preparation with the affected stage.
    - _Boundary: Qualification_
    - _Requirements: 2.3, 5.1, 10.1_
  - [x] 1.3 Provide an independent observer and expected outcomes
    - Stage the frozen Rust observer and projection as reviewed project inputs. Keep the independent expected calculations and held-out faults in the test harness.
    - Recover the ordered corpus, five archived result sets and public outputs, including diagnostic bytes. Check all 20,545 archived records independently in Rust.
    - Reject a corrupt expected record and a changed observer before comparing a candidate. No research script participates.
    - _Boundary: Qualification_
    - _Requirements: 2.3, 3.2, 10.1, 10.3_
  - [x] 1.4 Integrate a clean Linux x64 installation fixture
    - Stage the locked native CLI and reviewed assets in the existing Linux Dagger lane. Supply the verified fixture through explicit build inputs. Keep project compilers out of the installation stage.
    - Install into a fresh user directory without Python, pip, Cargo, AFL, endpoint settings or credentials. Capture package contents and process invocations.
    - Run installed help outside the source tree. Reject any Python helper or fallback in the package. Verify that only the project stage receives its Rust toolchain.
    - _Boundary: Qualification_
    - _Requirements: 5.2, 5.4, 6.1, 6.3, 6.4_

- [ ] 2. Create the required check before the agent edits code
  - [x] 2.1 Verify the configured local solver
    - Use the existing process runner. Validate the absolute path and approved digest before invocation, then compare the reported version. Repeat validation at use.
    - Bound each query to ten seconds. Preserve commands, output, timeout and invalid answer diagnostics without contacting a model service.
    - Run a real satisfiable and unsatisfiable query. Refuse missing, substituted and wrong-version executables. Confirm the original standalone command still works.
    - Pass all applicable caps and retain the receipt from `lesscode-core budgets --config native/complexity-budgets.json --root native/src --out /tmp/sg56-budgets.json`.
    - _Boundary: Solver_
    - _Depends: 1.2_
    - _Requirements: 1.3, 5.2, 6.2_
  - [x] 2.2 Bind a reviewed scope and observer to the baseline
    - Accept a reviewed observer identity in the ordinary declaration. Resolve policy and the branch-to-step mapping independently of submitted results. Preserve legacy declarations.
    - Freeze the selected sources, helpers, callers, tests, build inputs, observer, projection, tools and limits before executing the isolated plan.
    - Exercise changed helpers, added or deleted tests, changed manifests and ambiguous steps. Reject affected inputs and allow unrelated changes.
    - Pass all applicable caps and retain the receipt from `lesscode-core budgets --config native/complexity-budgets.json --root native/src --out /tmp/sg56-budgets.json`.
    - _Boundary: Planning_
    - _Depends: 1.3_
    - _Requirements: 1.1, 1.2, 1.4, 2.2, 9.1, 10.1_
  - [ ] 2.3 Classify the selected pair and persist the solver obligation
    - Represent covered, partial and unsupported pairs with locations, affected observations and reasons. Preserve inventory and ordinary checks across unqualified components.
    - Persist a required obligation before checking availability. Bind the schema, source snapshot, domain, controls, solver pin and budget to the plan. Use test inputs for classification until the real adapter is connected in 3.3.
    - Fixture tests show that missing tools leave the obligation required. Another language or an unverified crossing never inherits the Rust result.
    - Pass all applicable caps and retain the receipt from `lesscode-core budgets --config native/complexity-budgets.json --root native/src --out /tmp/sg56-budgets.json`.
    - _Boundary: Planning_
    - _Requirements: 1.2, 1.3, 1.4, 5.1, 9.1, 9.2_

- [ ] 3. Validate the finite Rust threshold model
  - [ ] 3.1 Derive the arithmetic and decisions independently on both sides
    - Read the selected helpers and uses from each snapshot. Preserve source locations, typed arguments, widened multiplication, strict and inclusive ordering and local bindings.
    - Follow short-circuit evaluation, verdict returns and early stopping. Reject ambiguous bindings, unsupported widths, overflow or unknown control flow with a precise location.
    - Compare original, renamed and consolidated helpers with independent boundary cases. A changed predicate affects only its own model.
    - Pass all applicable caps and retain the receipt from `lesscode-core budgets --config native/complexity-budgets.json --root native/src --out /tmp/sg56-budgets.json`.
    - _Boundary: Threshold_
    - _Depends: 1.3, 2.2_
    - _Requirements: 2.1, 2.2, 10.2_
  - [ ] 3.2 Account for surrounding effects and public observations
    - Validate fixed caller and helper context through requests, state writes, reporting, errors and termination. Track which operations are modeled and which rely on unchanged context.
    - Bind the complete typed public record and ordering to the observer version. Keep output projection separate from the candidate expression.
    - Exercise an added write, diagnostic, branch and early return. Each reports an uncovered effect and withholds eligibility even when sampled values agree.
    - Pass all applicable caps and retain the receipt from `lesscode-core budgets --config native/complexity-budgets.json --root native/src --out /tmp/sg56-budgets.json`.
    - _Boundary: Threshold_
    - _Requirements: 2.1, 2.3, 10.1, 10.2_
  - [ ] 3.3 Integrate automatic eligibility and preflight with step planning
    - Combine the baseline classifier and fixed effect checks with ordinary planning. Accept a local solver path and report the exact corrective command when unavailable.
    - Keep discovery read-only. Plan without user formulas, target JSON or invocation scripts. Expose bounds and exclusions before editing.
    - Show the same required plan with a valid, absent or mismatched solver. Only the valid pin clears preflight. Unrelated ordinary steps still plan.
    - Pass all applicable caps and retain the receipt from `lesscode-core budgets --config native/complexity-budgets.json --root native/src --out /tmp/sg56-budgets.json`.
    - _Boundary: Planning, Threshold, Solver_
    - _Depends: 2.1, 2.3_
    - _Requirements: 1.2, 1.3, 1.4, 2.2, 5.2, 10.1_

- [ ] 4. Own the active attempt and calibrate concrete replay
  - [ ] 4.1 Persist the expected run separately from submitted results
    - Bind one trusted writer to the step, plan digest and candidate. Invalidate the previous attempt at the start of every check, including identical retries.
    - Persist incomplete state before running checks and close only a verified attempt. Retain the reason for refused attempts and their repair links.
    - Simulate an interrupted retry and missing selection. Both block reuse of the previous result, including after process restart.
    - Pass all applicable caps and retain the receipt from `lesscode-core budgets --config native/complexity-budgets.json --root native/src --out /tmp/sg56-budgets.json`.
    - _Boundary: Publication_
    - _Depends: 2.3_
    - _Requirements: 5.1, 10.4_
  - [ ] 4.2 Build and capture each committed implementation
    - Run locked offline builds in separate disposable directories. Bind compiler version, flags, source tree, observer, lockfile, resolved inputs and executable bytes to each arm.
    - Capture the complete ordered observations, including stderr, from fresh processes under the ten-minute arm limit. Distinguish tool failure from a project rejection.
    - Refuse mismatched build inputs and substituted executables. Verify a repeated original gives the same records.
    - Pass all applicable caps and retain the receipt from `lesscode-core budgets --config native/complexity-budgets.json --root native/src --out /tmp/sg56-budgets.json`.
    - _Boundary: Comparison_
    - _Depends: 1.2, 1.3_
    - _Requirements: 2.3, 5.1, 6.3, 10.3_
  - [ ] 4.3 Enumerate the complete reviewed domain
    - Verify the two locked build identities and repeat the original in isolated snapshots with ten minutes per arm. Use the same typed domain for both sides.
    - Check arithmetic bounds before allocating the 3,962 count tuples, 20 high-product cases and 127 scripted histories. Preserve the full input, initial state and consumed prefix.
    - Require 4,109 unique cases and stable public records. Reject duplicates, truncation, instability and unsupported histories. Label the run as enumeration with no mutation or search credit.
    - Pass all applicable caps and retain the receipt from `lesscode-core budgets --config native/complexity-budgets.json --root native/src --out /tmp/sg56-budgets.json`.
    - _Boundary: Comparison_
    - _Depends: 1.3, 3.2_
    - _Requirements: 2.3, 4.1, 4.2, 6.2, 10.3_
  - [ ] 4.4 Validate predictions and preserve concrete failures
    - Compare each model with its own executable on all cases. Independently compare both real executions even when lowering fails and execution is possible.
    - Include ordered events, counters, stop, text, JSON, explanation, verdict, exit and stderr. Retain the first divergence and any independent refusal.
    - Reject the shared wrong prediction before solving. Replay the stderr-only change and the early return. Preserve concrete differences alongside coverage gaps.
    - Pass all applicable caps and retain the receipt from `lesscode-core budgets --config native/complexity-budgets.json --root native/src --out /tmp/sg56-budgets.json`.
    - _Boundary: Comparison_
    - _Depends: 3.2, 4.2_
    - _Requirements: 2.3, 3.3, 10.2, 10.3_

- [ ] 5. Check the edit and guide the repair
  - [ ] 5.1 Solve the validated difference and replay its witness
    - Encode a bounded difference over the full record identities. Verify the partition against concrete outputs before invoking the pinned solver.
    - Save the exact query and response. Validate assignment range and replay SAT on fresh copies. Report first difference, input, event and location.
    - Reject unknown, timeout, malformed answers, inconsistent replay and a clean answer contradicted by execution. Require complete evidence for bounded UNSAT.
    - Pass all applicable caps and retain the receipt from `lesscode-core budgets --config native/complexity-budgets.json --root native/src --out /tmp/sg56-budgets.json`.
    - _Boundary: Comparison_
    - _Depends: 2.1, 4.4_
    - _Requirements: 3.1, 3.2, 3.3, 10.3, 10.4_
  - [ ] 5.2 Integrate the solver and ordinary step verdict
    - Begin a new attempt before check work. Recompute the obligation and verify the submitted plan and candidate closure. Preserve independent tests, fault checks, scope and size results.
    - Report unsupported effects even alongside an ordinary refusal. Mark a skipped required query pending. Expose bounded results and diagnostics through ordinary step outputs.
    - Verify a missing obligation, coverage gap or incomplete run blocks acceptance. A confirmed divergence always refuses. Keep publication blocked until the manifest is validated.
    - Pass all applicable caps and retain the receipt from `lesscode-core budgets --config native/complexity-budgets.json --root native/src --out /tmp/sg56-budgets.json`.
    - _Boundary: Comparison, Planning, Publication_
    - _Depends: 3.3, 4.1_
    - _Requirements: 1.3, 2.2, 3.3, 5.1, 10.2, 10.4_
  - [ ] 5.3 Integrate a reproducible agent handoff and protected retry
    - Return the original witness, first divergence and replay instructions to the editing agent. Validate any agent-minimized case against the same divergence, initial state and trial count.
    - Bind the tests-only pin to refreshed planning on the original source. Retain the original tests, protected tests, prior refusal and accumulated witnesses separately.
    - Show both target and whole-scope cost from reviewed measurements, pending work and the agent’s decision when no worthwhile reduction remains. Demonstrate that repair retains the full domain.
    - Pass all applicable caps and retain the receipt from `lesscode-core budgets --config native/complexity-budgets.json --root native/src --out /tmp/sg56-budgets.json`.
    - _Boundary: Comparison, Planning_
    - _Depends: 2.2_
    - _Requirements: 3.2, 5.3, 8.1, 8.2, 8.3_

- [ ] 6. Validate and publish evidence from a single attempt
  - [ ] 6.1 Validate one immutable evidence bundle
    - Require one complete receipt set per planned pair and partition. Bind source and executable identities, controls, coverage, observations, solver exchange and required replays.
    - Verify relative paths, types, lengths, digests and schema versions. Keep the verdict and ledger outside the manifest. Seal the selected manifest digest only after validation.
    - Reject duplicate, missing, escaped or substituted artifacts and unknown required versions. An intact bundle from another run on the identical commit fails.
    - Pass all applicable caps and retain the receipt from `lesscode-core budgets --config native/complexity-budgets.json --root native/src --out /tmp/sg56-budgets.json`.
    - _Boundary: Publication_
    - _Depends: 4.1, 5.2_
    - _Requirements: 3.3, 5.1, 10.4_
  - [ ] 6.2 Append the validated verdict exactly once
    - Read and validate the verdict and its artifacts once against the expected run. Derive the entry and digest from those same bytes. Recheck candidate and predecessor before appending.
    - Refuse stale selections and conflicting entries without writing the ledger. Preserve legacy reads and distinguish an authorized override from solver acceptance.
    - An identical repeat leaves exactly one entry. A changed predecessor, missing receipt or swapped query leaves the ledger absent or unchanged.
    - Pass all applicable caps and retain the receipt from `lesscode-core budgets --config native/complexity-budgets.json --root native/src --out /tmp/sg56-budgets.json`.
    - _Boundary: Publication_
    - _Requirements: 5.1, 10.4_
  - [ ] 6.3 Verify committed evidence without executing project code
    - Validate a single evidence commit immediately after its candidate. Require one matching ledger append and only registered outputs outside execution inputs.
    - Use committed bytes and a separately supplied expected selection. Reject an absent expectation, changed modes, missing objects, merges, other parents and extra changes.
    - Reproduce an accepted guard in a second checkout with project execution disabled. A local readiness result, stale selection or ambiguous required declaration cannot certify publication.
    - Pass all applicable caps and retain the receipt from `lesscode-core budgets --config native/complexity-budgets.json --root native/src --out /tmp/sg56-budgets.json`.
    - _Boundary: Publication_
    - _Requirements: 5.1, 10.4_

- [ ] 7. Qualify the installed Linux x64 workflow
  - [ ] 7.1 Integrate the missed-fault and repair replay
    - Drive the installed step commands on the reviewed history. Confirm the literal fault passes 18 original tests and seven ordinary checks before the required solver criterion refuses it.
    - Reproduce the exit change from 0 to 3 on the one-trial witness. Confirm the first fault also fails mutation. Both faults fail the new regression before solving.
    - Require 19 full tests and 11 fixture tests on the repair. Obtain two independent UNSAT attempts on the same candidate, each with a successful record and committed guard before starting the next.
    - _Boundary: Qualification_
    - _Depends: 1.4, 5.3, 6.3_
    - _Requirements: 2.3, 3.1, 3.2, 5.3, 5.4, 10.3, 10.4_
  - [ ] 7.2 Replay all twenty publication refusals
    - At record and guard exercise missing output, altered output, a substituted query, stale metadata, a fault receipt, changed capture, the prior complete run and an interrupted retry.
    - On each clean run also remove the receipt and substitute the query separately before the first append. Restore clean inputs between probes.
    - Require explicit refusals for all 12 record and eight guard cases. Compare ledger bytes before and after each refusal, including the absent-ledger case.
    - _Boundary: Qualification_
    - _Depends: 6.2, 6.3_
    - _Requirements: 5.1, 5.4, 10.4_
  - [ ] 7.3 Check compatibility and limit the reported capability
    - Exercise legacy declarations, supplied targets, historical ledgers and unrelated branches. Test missing solver and missing project tools independently. Preserve ordinary checks outside the selected obligation.
    - Inspect the installed package and process log for Python dependencies throughout setup, replay, record and guard. Require the complete deterministic path with no Python, model key or model service.
    - Check that the report claims only finite Rust coverage on Linux x64. Reject claims of mutation benefit, LibAFL adoption, mixed-language transfer or full release qualification based on this run.
    - _Boundary: Qualification_
    - _Depends: 1.4, 3.3_
    - _Requirements: 1.4, 4.1, 4.2, 4.3, 5.2, 6.1, 6.2, 6.3, 6.4, 7.1, 7.2, 9.1, 9.2_
  - [ ] 7.4 Integrate the final evidence and cost audit into Linux CI
    - Run the installed checks through the existing Dagger lane. Retain control outcomes, check attempts, package contents, process evidence and all refusal results. A missing result fails the lane.
    - Audit the frozen cost fixture against the complete 20-source model diff including five callers. Reproduce 22 fewer tokens and 17 fewer nodes with the existing metrics and report density as marginal. Keep fixture and native costs separate.
    - Audit the complete shared native change and retained receipts. Record verified evidence in the breadth map. Keep hosted jobs and release decisions separate from Linux evidence.
    - Pass all applicable caps and retain the receipt from `lesscode-core budgets --config native/complexity-budgets.json --root native/src --out /tmp/sg56-budgets.json`.
    - _Boundary: Qualification_
    - _Depends: 1.1, 7.1, 7.2, 7.3_
    - _Requirements: 5.4, 8.1, 8.2, 8.3, 10.4_

## What remains outside the plan

The [traceability table](design.md#requirements-traceability) identifies
partial and deferred criteria. Task 7.3 checks the limits of reported
coverage. It cannot establish comparative input generation or hybrid
feedback (4.1–4.3, 7.1–7.2), cross-language transfer (9.1–9.2), or a
complete release (5.2–5.4, 6.1–6.4). Full skill rollout, endpoint setup,
installer upgrades and the remaining native platforms require separate
evidence. The SG56 plan ends at installed Linux qualification.
