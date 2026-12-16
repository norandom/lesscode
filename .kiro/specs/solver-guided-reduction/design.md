# Solver-guided reduction

## Overview

The first integration lets an agent check a Rust trial-threshold edit through
the ordinary installed Lesscode commands on Linux x64. A concrete failure
remains actionable even when the solver cannot run. A clean solver answer
applies only to the reviewed observations and frozen inputs.

### SG56 scope for review

The owner selected these five decisions on 2026-12-15 after the
[SG56 review](research-loop.md#group-review-after-sg56). This revision
narrows the first delivery of the 2026-12-14 design. The
[prototype decision](prototype-gate.md#sg56-decision--2026-12-15) covers
the experiment. [R290](../../../docs/research/2026-12-16/01-installed-thresholds.md)
records the installed qualification on Linux x64. The partial and deferred
criteria in the traceability table remain open.

| Decision | Consequence for the agent |
| --- | --- |
| Rust trial thresholds on Linux x64 | Select a responsibility with the reviewed effect boundary. Rust enumerates the complete finite domain. |
| Reviewed observer | Select an existing observer during planning. Rust validates each side and schedules the required SMT check automatically. |
| One trusted writer | The ordinary workflow owns the expected attempt through check, record and guard. A retry invalidates its predecessor immediately. |
| Local Z3 | Supply a local executable. Rust checks its version and SHA-256 against the approved pin before editing and again at execution. |
| Installed evidence first | Reproduce the missed wrong exit, protect the repair and reject all 20 publication challenges using the installed CLI without Python. |

## Boundary Commitments

### This Spec Owns

Rust owns solver setup, eligibility, snapshot selection, lowering, observation,
enumeration, solving, replay, diagnostics and evidence publication. The agent
chooses scope and a reviewed observation contract, writes the edit and pins
confirmed failures as regressions. Read-only discovery hands off source
locations and gaps. Execution starts in the existing step workflow. No
user-written formulas, target JSON or invocation scripts are required.

### Out of Boundary

Only the reviewed trial and verdict callers, helpers and fixed surrounding
effects qualify. No automatic observer generation, arbitrary Rust extraction,
concurrent writers, independent registry, bundled solver, search backend,
new language or cross-platform release follows. Keep the candidate and
project-specific observer in test fixtures or the selected project. Do not
ship the sample edit or hard-code a project, branch, revision or witness.
The R268 grouping comparison remains diagnostic.

### Allowed Dependencies

Use the locked native Rust stack including syn, proc-macro2 spans, serde,
serde_json and sha2, the existing solver process adapter, Git and local Z3.
Use no new crate or hosted service. The validation package contains the
native binary and reviewed assets. Exclude Python scripts, interpreters,
bridges and fallbacks from the package and execution path, including setup
and audit. No endpoint, credentials, pip, Cargo or AFL installation is
needed to install Lesscode. The selected Rust project separately needs
its compiler, locked dependencies and cargo-nextest to execute its checks.

### Revalidation Triggers

Recheck both arms after changes to the caller closure, observations, source
semantics, toolchain, build settings, solver pin, domain or budgets. Changing
the adapter, schema, selection store or commit rules reopens the adverse
publication suite and legacy checks. A new effect, platform or target needs
its own evidence before widening eligibility. Use the
[prototype policy](../../steering/prototype-first.md) for material changes.

## Architecture

### Existing architecture and integration

Extend the step lifecycle and reuse the pinned solver process. Keep Rust
syntax in the Rust adapter. The shared driver stays language-neutral.
The standalone supplied-target path keeps its existing encoding. Its
comparison of differences cannot replace per-side model validation.

```mermaid
flowchart LR
    A[Agent and reviewed observer] --> P[Step plan]
    P --> T[Rust threshold adapter]
    P --> Z[Local Z3 preflight]
    P --> K[Step check]
    K --> R[Build and replay both snapshots]
    T --> V[Validate predictions and effects]
    R --> V
    V -->|Complete| Q[Bounded Z3 query]
    V -->|Gap| I[Incomplete evidence]
    Q -->|SAT| W[Replay witness and pin regression]
    W --> P
    Q -->|UNSAT| D[Apply remaining checks]
    D --> E[Record evidence]
    E --> G[Guard committed evidence]
    S[Expected attempt] --> K
    S --> E
    S --> G
```

### Technology stack and contracts

The reviewed baseline is Git `965b155` in the
[R289 archive](../../../docs/research/2026-12-15/14-threshold-transfer.md#replay-review-and-limits).
Use Rust 1.98.1 for reproduction. The Linux x64 solver pin is Z3 4.8.12,
SHA-256 `5def71f04f8df16e633c084f611a7cd9fbe633cd87d5016e980ee18949e769b5`
from the reviewed runtime manifest. Distinguish the approved digest from
the observed digest. A new version or build needs qualification.

## File Structure Plan

Paths are relative to the repository. New files are marked explicitly.
The fixture is a test input. The reviewed observer and projection travel
with that input, outside the installed core.

| Component | File | Responsibility |
| --- | --- | --- |
| Qualification | `native/complexity-budgets.json` | Register affected production files and ceilings |
| Qualification | `.kiro/breadth.toml` | Link capabilities to reviewed evidence |
| Qualification | `.kiro/complexity-budgets.json` | Reconcile scope and exclusions |
| Qualification | `native/tests/threshold_workflow.rs` | New installed workflow and compatibility tests |
| Qualification | `native/tests/step_support/threshold.rs` | New isolated fixture preparation and receipt checks |
| Qualification | `native/tests/step_support/threshold_plan.rs` | Isolated Git fixtures for reviewed planning and refusal tests |
| Qualification | `native/tests/step_support/threshold_decisions.rs` | Compare derived decisions to the independent boundary calculations |
| Qualification | `native/tests/step_support/threshold_effects.rs` | Check effect boundaries and ordered observer records against the archive |
| Qualification | `native/tests/step_support/threshold_preflight.rs` | Compare plans under three local solver configurations |
| Qualification | `native/tests/step_support/threshold_installed.rs` | Replay full and fixture tests and verify installed attempts |
| Qualification | `native/tests/step_support/threshold_publication.rs` | Replay publication against the sealed CLI checkout |
| Qualification | `native/tests/step_support/threshold_matrix.rs` | Verify twenty installed publication refusals against the two saved selections |
| Qualification | `native/tests/step_support/threshold_compat.rs` | Check installed compatibility, unavailable tools and the bounded report |
| Qualification | `native/tests/step_support/threshold_cost.rs` | Measure the complete reviewed replacement and check density |
| Qualification | `native/tests/fixtures/sg56/full.tar.xz` | Frozen project and native path dependency from 5140161 for offline checks |
| Qualification | `tools/check_sg56.sh` | Stage and trace the isolated installation and project tests |
| Qualification | `native/.config/nextest.toml` | Bound the two-check and three-check workflows separately |
| Qualification | `native/tests/fixtures/sg56/ledger.jsonl` | Four historical entries from 5140161 for the compatibility check |
| Qualification | `native/tests/step_support/threshold_build.rs` | Exercise isolated builds, repeated execution and input or binary substitution |
| Qualification | `native/tests/step_support/threshold_capture.rs` | Compare diagnostic bytes and every observed record against the frozen trial |
| Qualification | `native/tests/step_support/threshold_domain.rs` | Check the ordered domain and repeated baseline against the archived inputs and outputs |
| Qualification | `native/tests/step_support/threshold_calibration.rs` | Replay compiled controls and check differences against the archived observations |
| Qualification | `native/tests/run_page_events.rs` | Keep legacy configuration plans covered by event tests |
| Qualification | `native/tests/run_page_options.rs` | Keep legacy configuration plans covered by page option tests |
| Qualification | `native/tests/step_support/mod.rs` | Expose fixture support to tests |
| Qualification | `.dagger/main.go` | Stage Linux test inputs and invoke the Rust tests |
| Qualification | `tools/check_native.sh` | Run the installed check in the existing Linux lane |
| Solver | `native/src/adapters/driver/solver.rs` | Reuse process pinning, enforce version and bounded responses |
| Planning | `native/src/step/declaration.rs` | Versioned observer selection and policy binding |
| Planning | `native/src/step/plan.rs` | Classify the committed scope and preflight local tools |
| Planning | `native/src/step/preflight.rs` | Combine adapter eligibility with local solver verification and setup guidance |
| Planning | `native/src/step/plan_page.rs` | Report pending solver coverage separately from unrun faults |
| Planning | `native/src/step/obligation.rs` | New immutable plan, eligibility and snapshot checks |
| Planning | `native/src/step/mod.rs` | Register the step modules |
| Threshold | `native/src/adapters/mod.rs` | Expose the qualified contract to the shared planner |
| Threshold | `native/src/adapters/rust/mod.rs` | Expose the reviewed Rust capability |
| Threshold | `native/src/adapters/rust/threshold.rs` | New expression lowering and validation |
| Threshold | `native/src/adapters/rust/threshold/expr.rs` | Typed expressions and local bindings within the adapter |
| Threshold | `native/src/adapters/rust/threshold/eval.rs` | Evaluation in Rust execution order within the adapter |
| Threshold | `native/src/adapters/rust/threshold/effects.rs` | New caller invariants and typed observations |
| Threshold | `native/src/adapters/rust/threshold/record.rs` | Typed observer records and ordered events |
| Threshold | `native/src/adapters/rust/threshold/predict.rs` | Predict each reviewed record from the corresponding derived model |
| Comparison | `native/src/adapters/rust/threshold/observer.rs` | Own the compiled observer contract and compare fixed inputs and settings |
| Comparison | `native/src/step/comparison.rs` | New paired execution, finite query and witness replay |
| Comparison | `native/src/adapters/rust/threshold/observer/build.rs` | Bind committed sources, locked dependencies and compiler settings to executable bytes |
| Comparison | `native/src/adapters/rust/threshold/observer/capture.rs` | Run the observer within the arm deadline and retain ordered output and diagnostics |
| Comparison | `native/src/step/comparison_domain.rs` | Validate input bounds and enumerate the reviewed counts and scripted histories |
| Comparison | `native/src/step/comparison_replay.rs` | Check isolated build identities and repeatability while retaining each consumed prefix |
| Comparison | `native/src/step/comparison_calibration.rs` | Check predictions per side and preserve independent execution differences and coverage gaps |
| Comparison | `native/src/step/comparison_solver.rs` | Validate the full record partition, query the pinned solver and replay divergent inputs |
| Comparison | `native/src/step/check.rs` | Schedule comparisons and combine independent checks |
| Comparison | `native/src/step/check_runs.rs` | Run protected tests in a copy of the refused revision |
| Comparison | `native/src/step/faults.rs` | Preserve the digest of the ordinary receipt used to judge faults |
| Planning | `native/src/step/protected_retry.rs` | Bind a tests-only pin and a verified replay to refreshed planning |
| Comparison | `native/src/step/repair_handoff.rs` | Agent-facing witnesses, replay, decision and whole-scope cost |
| Planning | `native/src/step/submitted_plan.rs` | Verify the submitted plan and committed comparison inputs |
| Comparison | `native/src/step/reviewed_check.rs` | Combine ordinary verdict, coverage, controls and bounded solver evidence |
| Comparison | `native/src/step/verdict.rs` | Preserve statuses, reasons, bounded result and digests |
| Publication | `native/src/step/revisions.rs` | Resolve the shared Git directory for linked worktrees |
| Publication | `native/src/step/attempt.rs` | New single-writer selection and receipt validation |
| Publication | `native/src/step/committed.rs` | Check the sole parent, committed outputs and exact ledger extension |
| Publication | `native/src/step/evidence.rs` | Collect generated receipts and enforce plain, disjoint outputs |
| Publication | `native/src/step/manifest.rs` | Bind reviewed pairs and partitions to one immutable artifact set |
| Publication | `native/src/step/record.rs` | Append from the validated snapshot |
| Publication | `native/src/step/ledger.rs` | Idempotent evidence entries and legacy reads |
| Publication | `native/src/step/guard.rs` | Check selected run against committed objects |

## System Flows

1. **Plan before editing.** Resolve one base and the selected closure, including
   helpers, tests, manifests, locks, settings, observer and commands. Compare
   selected working inputs to the base before mutation work. Refuse missing,
   dirty, added or deleted inputs in scope. Allow unrelated edits. Run from
   isolated committed snapshots. Reject ambiguous step mappings.
2. **Protect and check.** Require a stable repeated baseline, an equivalent
   control and a detectable planted difference. Start a fresh attempt before
   any fallible check. Revalidate scope even after an ordinary refusal.
   Preserve test, mutation, size and coverage results independently. If a
   refusal prevents solving, mark the required query pending.
3. **Repair.** Replay a SAT witness on fresh copies. Show the full input,
   consumed prefix, first differing observation and source span. Preserve
   the original and any minimized reproducer with identical initial state
   and scheduled count. A tests-only pin must fail the fault and pass the
   original. Refresh the native plan with protected tests, retaining original
   source, original test identity, accumulated witnesses and full domain.
   Link the repaired attempt to the refusal and run again.
4. **Publish.** Record once from the completed attempt. Commit evidence
   immediately after the checked candidate. Guard reads committed objects
   against the expected run. A local readiness check cannot certify a push.

## Requirements Traceability

All [criteria](requirements.md) retain their original scope. Rows marked
**partial** or **deferred** describe the limits of the first integration.
A regression that prevents an unsupported claim does not qualify that feature.

| Requirement | Responsible components | Contract and check |
| --- | --- | --- |
| 1.1, 1.2, 1.4 | Planning | Read-only inventory, coverage classification and gaps by component |
| 1.3, 5.2 | Planning, Solver | Automatic obligation and local preflight. **Partial** for installer distribution and documentation |
| 2.1, 2.2, 10.1, 10.2 | Threshold | Independent source lowering, Rust ownership and verified invariant boundary |
| 2.3, 3.1, 3.2, 3.3, 10.3 | Comparison | Controls, public replay, query, refusal and repair |
| 4.1, 4.2, 4.3, 7.1, 7.2 | Qualification | **Deferred** matched search evaluation. Verify enumeration stays distinct from mutation and feedback |
| 5.1, 10.4 | Publication | Fresh attempt, complete evidence and committed guard |
| 5.3, 8.1, 8.2, 8.3 | Comparison, Qualification | Agent handoff, protection and whole-scope decision. **Partial** for skill rollout |
| 5.4, 6.1, 6.2, 6.3, 6.4 | Qualification | **Partial** Linux package without Python. Full setup, upgrades, typed mutation and release matrix remain open |
| 9.1, 9.2 | Planning, Qualification | **Partial** per-target status. Other languages and actual crossings require independent oracles |

## Components and Interfaces

### Native workflow

#### Planning

The agent selects a reviewed, versioned observer by identity using the
ordinary step declaration. The optional `observer` field names the reviewed
contract. When policy requires it, omission blocks planning. The corresponding trusted project inputs supply
a Rust observer, an independent projection of the public record, fixed
context and typed domain. Bind their paths and digests before editing.
The projection interprets the extracted decision in its surrounding context.
It cannot supply candidate predicates. A missing contract yields an explicit
gap. The agent never installs a per-edit solver script.

`classify(snapshot, selection) → Supported(plan) | Partial(gaps) | Unsupported(gaps)`.
Each gap carries a component, location, unknown operation and affected
observation. Unsupported code retains ordinary checks. A required claim
stays open on any essential gap. Recompute the obligation from the resolved
base, policy and plan at check, record and guard. A missing declaration
cannot erase it.

#### Solver

`preflight(path, pin) → VerifiedSolver | SetupError`. The native plan accepts
a configured absolute executable path, verifies bytes before invocation,
checks the reported version and prints a corrective plan invocation with
the proposed `step plan --solver-path <absolute-path>` option on failure. Persist the required obligation first.
Respect opt-out for optional setup. Missing, mismatched and unavailable
executables block required work. Recheck the pin at use. Record the exact
query, bounds, executable identity, answer, elapsed time and assignment.

#### Threshold

`derive(snapshot, contract) → Model | Gaps`. Parse each side independently.
Retain typed operands, source spans, constants, local bindings, helper calls,
widened integer products, strict and inclusive comparisons, ordering,
short-circuit evaluation, verdict returns and the loop stop. Check names,
widths, overflow and execution order. Accept an equivalent helper rename
or consolidation only after revalidating its uses. Unresolved arithmetic,
calls or control flow yield a located gap.

### Validate the full effect path

Check the whole reviewed context on both sides. Account for each input,
call, state write, branch, cleanup, return, error and termination path
through the reporter by a modeled operation or a verified invariant.
Freeze unmodeled surrounding source and build inputs against the reviewed
base, including request, billing, judgment, failure and reporting paths.
If any changes, withhold the query until requalified. Reject unexplained
changes even when no sampled output differs. For compiler-derived extensions
retain the [reconstruction obligations](requirements.md#10-validate-the-observable-effect-boundary)
and compare complete ordered bodies under identical settings. A matching
reconstruction alone cannot establish correct caller behavior.

#### Comparison

`compare(plan, base, candidate, attempt) → Observations + Coverage + SolverResult`.
Build independently from committed inputs. Execute all cases on both
programs even if lowering fails when execution remains possible. Preserve
any concrete divergence. Compare each prediction to its own complete
record, including ordered requests and judgments, counts, stop, verdict,
explanation, text, JSON, exit and stderr. Detect the same wrong prediction
on both sides. Withhold SMT on incomplete coverage or a failed control.

For complete coverage, assign identical IDs only to identical full records
across both sides. Validate the predicted partitions against concrete records.
Ask Z3 whether a valid input index has different predicted IDs. Validate
the returned index and replay it independently. Keep enumeration, solver
execution and replay as separate evidence. Require zero concrete differences
and bounded UNSAT in addition to the ordinary checks.

#### Publication

`begin(plan, candidate) → Attempt` invalidates the previous selection before
work. One trusted writer owns the expected plan, step, candidate and fresh
attempt in durable workflow state outside the submitted bundle. Persist an
incomplete marker first. An interrupted or failed write blocks publication.
Only a complete validated result can seal the selection with the manifest
digest. A refusal retains its evidence for repair.

`validate(expected, snapshot) → VerifiedRecord | Refusal` is shared by
record and guard. The workflow supplies the expected selection separately
to a second checkout. Absent selection requires a new check. The checker
does not protect against a producer rewriting both expectation and output.
No second writer or external registry is assumed.

At record, read verdict bytes once, validate all referenced bytes, then
derive the ledger entry and verdict digest from that snapshot. Require the
same candidate C and ledger predecessor at append. An identical retry is
idempotent. Conflicts leave the ledger absent or unchanged. At evidence
commit E require C as sole parent, exactly one matching append and only
declared evidence outputs disjoint from execution inputs. Validate paths,
modes, types and bytes from Git objects alone. Reject other parents, extra
changes, missing objects and stale selections. Never run project code at
guard. Preserve existing behavior for unrelated steps and historical
ledgers. An authorized override remains visibly overridden without SMT credit.

#### Qualification

Stage a local Linux x64 package from the locked native build in the existing
Dagger lane. Use the installed binary outside the source tree. Separate a
clean installation environment from the project execution environment.
Test with Python unavailable in both. The Rust test harness reconstructs
the reviewed Git inputs and controls from retained evidence without using
the research scripts. Compare against independently calculated records
and expected refusals. Keep hosted platform and full release checks separate.

### Dependencies

| Consumer | Direction and priority | Required input |
| --- | --- | --- |
| Planning | Inbound P0 | Reviewed scope, policy and selected observer |
| Threshold | Inbound P0 | Isolated Rust sources and frozen context |
| Comparison | Outbound P0 | Threshold model and verified Solver |
| Solver | External P0 | Pinned local executable |
| Publication | Inbound P0 | Workflow selection, comparison, ordinary verdict and Git objects |
| Qualification | External P0 | Locked project, frozen controls, native package and independent expected outcomes |

## Data Models

| Object | Required content and lifetime |
| --- | --- |
| Plan | Schema and adapter versions, step mapping, base, closure hashes, observer and projection, input classes, states, histories, observables, commands, solver pin, controls and resource limits. Freeze before editing. |
| Attempt | Plan digest, unique run ID, candidate, prior refusal if applicable, status and selected manifest digest. Replace the active selection on retry. |
| Manifest | One complete set per planned pair and partition. Retain relative paths, lengths and SHA-256 for build identities, operations, controls, observations, coverage, query, result and applicable replay. Reject duplicates, omissions and path escapes. |
| Verdict and ledger | Verdict binds the attempt and manifest. Ledger binds the validated verdict. Both stay outside the manifest to avoid cycles. Retain committed artifacts for later guard and replay. |

Version the observer schema independently of the solver sort. Preserve
legacy manually supplied targets and old ledgers without assigning new
coverage to them. Unknown required versions fail closed.

## Error Handling

A confirmed difference refuses the edit even if the model fails. Keep
unknown, timeout, invalid controls, missing inputs, inconsistent witnesses
and incomplete extraction distinct. Report the first divergent event,
affected output and the blocked step with a recovery action. Preserve
independent results. Use the existing step exits for acceptance (0),
refusal (1), incomplete judgment (2) and invalid input or void run (3).
No required omission can lead to acceptance.

## Testing Strategy

1. **Finite contract.** Require exactly 3,962 count tuples for trial counts
   0–6 and 20 in both modes, 20 high-product cases and 127 scripted
   histories through six calls. Check uniqueness and bounds before allocation.
   Zero trials is library-only. Exclude impossible counts, arbitrary transport
   failures and in-call repairs. Stop on overflow or truncation. Reproduce
   the ten-minute per-arm and ten-second solver limits from R289.
2. **Controls.** Repeat the baseline. Accept clean and renamed equivalents.
   Refuse the shared wrong prediction. Withhold queries for an unexplained
   write, output, branch or early return. Preserve the stderr-only replay.
   Exercise missing and wrong Z3, unavailable project tools and invalid replies.
3. **Installed fault and repair.** Use the [reviewed outcomes](../../../docs/research/2026-12-15/14-threshold-transfer.md#evidence-and-results).
   The literal fault passes 18 original tests and seven ordinary checks.
   Reproduce the exit change from 0 to 3 on input `[1,0,0,1,1]`, retaining
   any other valid solver witness. The new tests refuse both faults before
   solving. Require 19 full tests and 11 fixture tests on the repair, two
   fresh UNSAT attempts, exact replay and successful committed guards.
4. **Publication.** At record and guard refuse missing output, changed
   output, substituted query, stale metadata, a fault receipt, changed
   capture, the previous complete attempt and interruption. Before each of the two clean appends, reject a missing receipt
   and a substituted query. These are the four pre-append probes from the [reviewed controls](../../../docs/research/2026-12-15/sg56/publish.py)
   to reproduce in Rust. Require 12 record and eight guard refusals with no ledger damage.
5. **Usefulness.** Report the targeted saving and net change across all 20
   model sources including five callers. Reproduce 22 fewer tokens and
   17 fewer nodes alongside the separate marginal density result. Keep
   tests and tooling costs separate. Retain the original when no worthwhile
   reduction remains. Never waive an explicit project policy.
6. **Compatibility.** Verify ordinary declaration, plan, check, record,
   guard and supplied-target behavior, existing overrides and new evidence
   in a second checkout. Exercise package contents and process logs without
   Python. A standalone bound-check success cannot qualify installation.

## Contradictions and disposition

| Authority and evidence | Resolution | Consumers and limits |
| --- | --- | --- |
| [Prototype review](research-loop.md#contradictions-and-disposition) and [native unlock](../deconvolution-native-core/spec.json) | Revalidate affected native contracts and costs. Historical unlock and SG56 each cover only their own scope. | Shared code, budget checks and regression suite |
| [Requirements 1–3 and 10](requirements.md) and [R289](../../../docs/research/2026-12-15/14-threshold-transfer.md) | The agent selects a reviewed observer. Rust derives expressions independently. A frozen context is a condition of eligibility. | Planning and comparison. Automatic discovery remains open |
| [Attempt contract](design-proposal.md#owner-decision-after-sg13) and existing ledger | Use one trusted writer and a separate expected run. Revalidate at both publication boundaries. | Record and guard. No independent registration requirement |
| [Deployment](requirements.md#6-deploy-without-python) and current Python setup helpers | Stage a Rust-only validation package. Exclude the current helpers. Full skill and endpoint setup, upgrades and packaged distribution need separate evidence. | Linux validation only. Keep the release workflow unqualified |
| [Acceptance](acceptance.md#target-relative-usefulness) and density | Report both decisions without changing the historical criteria. | Agent and reports. No product-wide savings claim |
| [Target matrix](targets.md) and [search evidence](brief.md#disposition-of-the-three-research-streams--2026-12-14) | Enumerate only the demonstrated domain. Preserve independent language, transfer, search and dependency decisions. | No generic port, LibAFL adoption or added platform |

## Exploration and checking

The wider design retains the following research obligations outside the
first integration. Use the same typed inputs, mutation arguments, seed,
parent, consumed prefix and replay bytes for fresh, mutated, solver-guided
and combined search. Compare under matched budgets with a no-new-crate
control. Keep held-out faults outside feedback. Distinguish reachability,
changed state and propagated effects. Measure confirmed detections,
duplicates, missed faults, transition coverage, time and executions to
first witness. A coverage query closes only its named model gap. Retain
the simpler queue until marginal benefit and dependency gates pass.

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

The [design review notes](research.md) cover this integration only.
Full installation still requires Rust skill and endpoint setup, five-skill
installation, repeat and upgrade checks from v2.5.1, a mock endpoint, local
change protection and native platform evidence without Python. Keep
Windows, macOS, Linux ARM64, other languages including separate C and C++
qualification, mixed projects and search behind their own gates. Task
approval, implementation and release remain separate decisions.
