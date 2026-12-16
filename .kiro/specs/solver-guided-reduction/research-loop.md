# From an ordinary edit to a qualified release

**Scheduling amendment, 2026-12-16.** The owner deferred this experiment
stream until [unified language support](../unified-language-support/brief.md)
is aligned and qualified. The QR follow-up in
[R297](../../../docs/research/2026-12-16/08-qr-ordered-pairs.md) stays
open. When the stream resumes, use the selection rule below. C and C++
follow separately under the [roadmap](../../steering/roadmap.md).

## Proposed operating loop · 2026-12-15

**Start each batch by naming the decision that the next result can change.**
The goal is an agent making a smaller, clearer edit through the
[ordinary commands](../../../docs/steps.md). Lesscode discovers the required
check, finds a bug that the tests missed, gives the agent a reproducible
input, and verifies the repair through committed guard. The user supplies
no formula, target JSON or custom script. Rust owns the tool. A target
project supplies its own build and test environment.

The [review](../../../docs/research/2026-12-15/01-spec-wide-loop.md)
maps today's evidence to that goal. This proposal preserves the
[approved design](design.md), [acceptance rules](acceptance.md) and
[phase state](spec.json). The two earlier batches are recorded below.

### Select the next experiment

Keep one row per **claim × responsibility × target or crossing × platform**
in the dated research entry. Record the requirement, frozen base and
candidate, plan and attempt IDs, commands, controls, budget, outcome,
evidence links, remaining uncertainty and next decision. Use passed,
failed, inconclusive, unsupported or unrun for each check. Date changes
and recheck affected rows when inputs, tools or assumptions change.

Read this table from the top after every result. Apply it separately to
independent claims. Keep every failure visible even when one decides the edit.

| First applicable condition | Action and exit |
| --- | --- |
| A checker accepts a known wrong edit or invalid bundle | Stop expansion of that mechanism. Keep the reproducer, fix the missed boundary in an isolated prototype, and rerun the original positive and negative controls. |
| A required check cannot run or its evidence is invalid | Mark the affected claim open. Identify the missing input, observation or tool. Retry only with a specific change that could resolve it. Keep independent checks available. |
| A real responsibility has no worthwhile remaining reduction | Retain it and report exhausted headroom. Choose another evidenced opportunity for a reduction trial. Keep useful verification results. |
| A required part of the ordinary edit is still manual, bypassed or untested | Select the earliest missing step on the same responsibility. Isolate one falsifiable change and freeze its controls. After a local pass, return to that edit and retest the connected steps. |
| The whole edit passes under one frozen plan and has no review decision yet | Review the applicable prototype conditions for that subset. Open separate rows for transfer, search strategy, dependencies and packaging. |
| A proposed claim extends beyond its evidence | Exercise that exact target, boundary or platform under the same contract with its own oracle. Limit the claim if the evidence is absent. |

Before any retry, check the frozen time, query, repair and storage limits.
On exhaustion, repeated unexplained failure or no changed hypothesis,
stop that investigation and report the blocker. A missing prerequisite
before execution is `not-run`. A testable revision is `revise`. Use
`stop` for a rejected approach. Only the review below can yield `proceed`.
The earlier two-experiment cap applied to its batch. Freeze each new
budget in advance and retain any stricter applicable gate.

At the end of a batch, name the manual step removed, failure reproduced,
claim closed or approach ruled out. If none changed, stop and explain
what new evidence could change the decision. Repeating the same inputs
checks reproducibility. It adds no new target coverage.

### Run one real edit

Follow discovery → `step plan` → `step protect` where needed → edit →
`step check`. A confirmed difference takes the agent back to protection
and repair. Only a qualifying edit advances to `step record` → evidence
commit → `step guard`. This is the intended behavior of the ordinary
commands. The released commands still have the gaps described in R276.

Use the same original reference, observation contract and bounds through
repair. Every candidate and retry gets a new attempt. Preserve the chain
from the rejected edit to the accepted repair. Follow the
[plan and receipt contract](design-proposal.md#what-travels-with-an-accepted-step).

| Stage | Required work | Decision |
| --- | --- | --- |
| Discover and plan · §§1, 8, 9 | Trace callers, helpers, writes, tests and crossings read-only. Freeze the removable burden, replacement cost, target and whole-scope objective. Classify each component and observation from a committed snapshot including test and build inputs. | Schedule required SMT before solver preflight. An unavailable solver blocks that obligation. Unsupported code retains ordinary checks. Replan on drift. |
| Protect · §§2, 3, 5 | Run the baseline twice. Freeze clean, equivalent, planted and shared-wrong-model controls. Separate valid and invalid inputs. Use the protection skill for uncovered behavior. | Require stable public records, multiple paths and a control that can expose a real difference. Keep the distinguishing case. |
| Propose and explore · §§3, 4, 7 | The appropriate editing or state skill proposes an authorized edit. Run unchanged tests and source faults on both sides. Enumerate small domains. For larger domains use typed inputs, observed transitions and solver-directed gaps. Archive full inputs and consumed prefixes. | Replay confirmed witnesses and add them to the repair corpus. A coverage query closes only its named gap. Sampling cannot establish equivalence. |
| Validate and solve · §§2, 3, 10 | Independently derive both models from source in Rust. Map effects through helpers and callers to termination. Compare each prediction to its own executable and replay full ordered public observations on both sides. | Withhold the difference query for any unexplained effect. Preserve concrete differences even then. For covered pairs retain the executed query, bounds, solver identity, answer and assignment. |
| Repair or decide · §§3, 8, 10 | Replay SAT on fresh copies. Report the first divergent event, original and minimized case. Refuse on confirmed divergence, pin it, repair within budget and repeat from protection. | A nonreproducing witness reopens fidelity. Timeout, unknown or skipped work remains open. Bounded UNSAT closes only that required comparison. Apply the reduction rule below. |
| Record and guard · §5 | The native checker owns the verdict. Verify the selected plan, attempt and exact artifact inventory at both boundaries. Derive one append from the validated snapshot. Check the sole evidence commit from Git objects without project execution. | An identical repeat leaves the ledger unchanged. Reject substitution, omissions, conflicting history and superseded attempts without writing. Retain legacy and override semantics separately. |

For exploration, keep the full input, consumed prefix, seed, parent,
operator, arguments and observation for each case. Admit new transitions
to the corpus. Ask SMT for an uncovered reachable case. Replay SAT in
the program and return confirmed examples as mutation parents. If the
encoder cannot express the case, reopen the input contract. On UNSAT,
no useful novelty or exhausted search budget, report remaining gaps and
return to validation. A search timeout cannot waive a required proof.

**Accept an edit** only when there is no confirmed regression, the ordinary
tests, fault checks and policies pass, every required comparison has valid
coverage, replay and bounded UNSAT for this attempt, and the declared
benefit holds. Compare absolute and relative cost across all moved code,
helpers, tables, wrappers and callers. Keep structural improvement separate
from net reduction. Starting a retry invalidates the previous selection
even if this retry fails or is interrupted. A failed record or guard
blocks promotion of the edit.

If Lesscode itself invokes a model, apply the
[model-seam endpoint checks](../model-seam/requirements.md) before and
after the run. Preserve the endpoint verdict and invalidate dependent
results on a breach or missing reference. Deterministic runs need no key.

### Decide what can advance

| Decision | Evidence needed | If it falls short |
| --- | --- | --- |
| Prototype to production planning | One representative real responsibility completes the entire loop on a frozen baseline and linked attempts. Exercise a green-suite defect, replay, repair, useful net reduction, missing solver, stale evidence and the [effect transfer controls](prototype-gate.md#effect-coverage-transfer-test). Identify manual steps and remaining implementation costs. | Keep `revise` or narrow the proposed scope for review. Evidence from different specimens cannot be added together to satisfy this decision. |
| Input search and LibAFL · §§4, 7 | Apply [B and C](prototype-gate.md#b-does-mutating-inputs-help) with equal budgets, separate calibration, training and hidden scoring sets, exact replay and a no-crate control. Track reach, state change and public consequence. Compare confirmed faults, misses, cost, uncertainty and replication against the frozen criteria. | Retain the simpler guided control when the strategy misses its bar. Decide crate adoption separately. A negative result leaves valid solver evidence intact. |
| Target support · §9 | For C, C++, Java, JavaScript, Python, Rust and TypeScript track inventory, discovery, instrumentation, extraction, execution and replay [individually](targets.md). Confirm shared behavior on a second target. Exercise the actual call, effects and errors for a mixed responsibility. | Publish only demonstrated operations and gaps. Separate C from C++ and JavaScript from TypeScript. |
| Installed release · §§5, 6 | On each [release target](../../../.github/workflows/release.yml), verify packaged fresh install, repeat, local changes, v2.5.1 upgrade, all five skills, mock endpoint, native solver validation and opt-out. Exercise ordinary refusal, repair, replay, missing tools and stale evidence. Retain subprocess and artifact evidence. | Leave the affected platform unqualified. An installed tool must work without Python, pip, Cargo or an AFL installation. Test project prerequisites separately. |

At prototype review reconcile [cross-spec decisions](design-proposal.md#contradictions-and-disposition),
the [native unlock](../deconvolution-native-core/prototype-gate.md) and
[independent review](prototype-gate.md#decision). Record the scope and
evidence for the gate outcome. After `proceed`, reconcile the demonstrated
subset with the approved design and obtain required human review before
generating production tasks. Implementation requires approved tasks.
Retest through the normal workflow after implementation. Use Linux Dagger
and hosted native checks, then verify the packages on Linux x64 and ARM64,
macOS Intel and ARM64, and Windows x64. Report each separately.

Keep the three [research streams](brief.md#open-work-streams--owner-direction-2026-12-14)
visible at each review. A scheduler comparison cannot certify the edit.
An accepted edit cannot settle the scheduler comparison. C and C++
require their own language checks and a real linked crossing. Test on
different real code before widening a claim beyond the original specimen.

### Next decision after SG43

1. **SG44 proposal.** Can the plan supply paths and required evidence to one
   Rust record and guard verifier for both the reply and Java cases? Keep
   all SG41–43 controls. Swap a plan between targets, omit or replace each
   required artifact, and test the clean append, repeat and committed guard.
   Record Java fixture evidence explicitly. A false acceptance returns to
   the failing boundary.
2. **If that passes**, return to the ordinary workflow on one real
   responsibility. Start with the protected reply repair and test which
   planning, lowering, replay and decision steps still need the research
   harness. Replace the first unsupported manual step in a bounded Rust
   prototype. Rerun the same fault and repair through the ordinary entry
   points. Repeat until the full chain is evidenced or a stop rule applies.
3. **If a reusable check passes**, challenge it on the independent target
   before claiming transfer. Keep the [R268 prohibition](acceptance.md#adoption-decision--2026-12-14)
   and all adverse controls. A second fixture pass alone cannot close the
   ordinary workflow or the product gate.

## Earlier batch protocol · 2026-12-14

Use [the gate](prototype-gate.md#effect-coverage-transfer-test) and
[§§5, 6, 8 and 10](requirements.md) for Task 180 and follow-ups.
The loop is a research protocol. It grants no phase approvals.

1. Freeze one unresolved claim, real pair, cost boundary, independent
   oracle, controls and time limit before each run. Keep counterexamples.
2. Run the existing tests and fault checks when checking the edit. Validate
   effects on each side before solving. Replay both programs and preserve
   confirmed differences even if coverage fails. A withheld or inconclusive
   query leaves the obligation open.
3. Challenge the lifecycle separately. Require one clean append, unchanged
   repeat, committed guard acceptance and every applicable refusal without
   a write. Starting a retry invalidates any earlier success.
4. Save the outcome, failures, costs and next decision in the dated index,
   gate and handover. Commit each completed task separately.

| Condition, in priority order | Action |
| --- | --- |
| Missing prerequisite prevents execution | Record not-run for that check. Resolve the prerequisite within budget or stop. |
| False acceptance or confirmed disagreement | Stop expansion. Preserve the smallest reproducer. Revise only with a changed, falsifiable hypothesis on the same boundary. |
| Incomplete evidence or rejected clean control | Revise only if the missing observation can be tested within budget. |
| Repeated unexplained failure, exhausted budget or no worthwhile next claim | End this batch and identify the remaining obligation or exhausted headroom. |
| SG40 passes all controls | Test Rust record and committed guard on the same evidence, including the failed retry. |
| Rust decisions match across the matrix | Review the remaining gap to ordinary native execution and the full transfer gate. Do not count repeat runs as new specimens. |
| All applicable prototype conditions met | Record proceed for the demonstrated scope and seek required human review before production task generation or execution. |

This batch permits two experiments, each at most two hours and two harness
repairs. Reassess at the second result. Keep the approved design, prototype
status, production task approval and release decision separate. A local
Linux result cannot establish an installed cross-platform workflow.

## Second batch review · 2026-12-14

[R274](../../../docs/research/2026-12-14/33-invoker-publication.md)
tested interrupted and superseded attempts on the original pair.
[R275](../../../docs/research/2026-12-14/34-java-invoker-transfer.md)
then exercised the same binary on the existing Java target. Both
iterations met their narrow conditions. Keep [the gate](prototype-gate.md#java-publication-result--2026-12-14)
at revise.

For each shared mechanism, track the implementation language and the
target language separately. Freeze one known regression on the original
target. When it passes, exercise a second target with its own concrete
oracle before claiming transfer. When it fails, retain the failed case
and repair on that boundary first. Use the [target inventory](targets.md)
to choose the next unresolved behavior. Never infer support for a third
language, mixed execution or an installed workflow from those two results.

## Next decision after SG46

[SG44](../../../docs/research/2026-12-15/02-plan-driven-verification.md)
and [SG45](../../../docs/research/2026-12-15/03-isolated-calendar.md)
qualified the shared verifier on two fixture layouts. Returning to the
[ordinary edit](../../../docs/research/2026-12-15/04-discovery-to-repair.md)
removed one manual input. The first remaining gap is classifying the
obligation before the agent writes a criterion.

For SG47 freeze the same reply baseline, observation contract, fault
and repair. Test whether a Rust planning prototype can derive and retain
the required comparison from the committed scope, callers, effects and
test and build inputs. Require specific evidence for each observation.
Keep the supplied observer explicit. A recognized function name alone
cannot establish support.

* If the solver is absent or mismatched, require the same planned
  obligation and a blocked preflight before editing.
* If tests, build inputs or source drift, invalidate the old plan and
  reclassify. Keep ordinary checks available on unsupported code.
* If an essential effect is unknown, withhold the equivalence claim.
  A silent downgrade or false acceptance stops expansion.
* If the controls pass, replay the fault and repair through the ordinary
  path and identify what is still supplied. Challenge any reusable
  scheduling claim on the CSV observer before claiming transfer.

Freeze budgets before execution. Preserve the separate decisions on
source-derived modeling, input exploration, adoption, net reduction,
other target languages and installation. This is a research proposal.

## Next decision after SG47

[R280](../../../docs/research/2026-12-15/05-obligation-planning.md)
matched the reviewed reply evidence and required comparison before
preflight. For SG48 keep the exact scheduler binary. Supply a separate
CSV observer contract. Require stale and incomplete inputs to block,
keep absent and wrong solvers separate, then recheck the original JVM
witness and clean control. Measure Java and Rust separately. The SG43
model remains supplied. A pass cannot qualify ordinary Java steps.

## Next decision after SG48

[R281](../../../docs/research/2026-12-15/06-csv-obligation.md)
transferred preflight to the CSV fixture. Both trials still need an
external harness to connect the selected adapter to execution.

For SG49 return to the reply edit. Freeze the same comparison, observer,
controls and budget before execution. Test whether the selected plan
can supply the actual criterion to the ordinary check without borrowing
the historical declaration. Keep the existing Python model explicit.
Use the old declaration as an independent comparison only. Reproduce
the original edits by content if a new declaration changes commit IDs.

Require an omitted, substituted or stale criterion to block before it
can authorize an edit. Keep the required obligation on tool failure.
Recheck test drift at protection and link attempts to the unchanged
reference. If those controls pass, repeat the missed fault, pin, repair
and ordinary lifecycle. Identify which plan and query artifacts the
native guard actually verifies. Do not infer this from a clean append.
Stop on false acceptance. Keep the R268 prohibition, the separate
source-model gate and the remaining release and benefit decisions.

## Next decision after SG49

[R282](../../../docs/research/2026-12-15/07-generated-criterion.md)
reached the ordinary checker from a generated criterion. Guard accepted
ed517e1 after only the query changed. Stop expansion. For SG50 test
whether the existing Rust evidence verifier can bind the actual selected
plan, attempt, queries and answers from this execution at record and
guard. Freeze the integration boundary and budget first. Keep 5447a31,
the same original source and test trees, the SG49 command evidence,
the clean c310f2c and both changed commits as independent controls.

Require a clean append, identical repeat, clean committed acceptance
and refusal of the exact R282 substitution without a write. Also test
missing and changed plan and answer, stale declaration and superseded
attempt. Use the actual executed artifacts. A list of hashes regenerated
from the challenged commit alone cannot establish what ran. If the
inputs needed to establish that link are absent, identify the earliest
missing observation and revise there. Keep fixture and native enforcement
separate. No production authorization or change to the R268 prohibition.

## Next decision after SG50

[R283](../../../docs/research/2026-12-15/08-reply-evidence.md) closed the
archived query challenge in a fixture. For SG51 test whether a bounded
Rust prototype can supply that evidence during the ordinary reply edit.
Freeze the boundary and budget first. Keep 5447a31 as the reference,
the SG49 source and test trees, supplied model, solver and known outcomes.
Capture the actual input and output for each solver invocation before
another call can overwrite either. Distinguish the first SAT result,
witness request and replay, the pinned test failure without solving
and the repair's single UNSAT result.

Bind the active attempt before the check. Test a new incomplete attempt
against a previous success on the same plan. Require missing, swapped
and stale captures to block before publication. Keep the SG50 controls
at record and guard, including the original changed query and its direct
child control. Compare fresh commits by content when the adapter changes
their identities. Stop on false acceptance or an unobservable link.
Report fixture and native behavior separately. Keep the R268 prohibition,
source-model, usefulness, target and installation decisions open.

## Next decision after SG51

[R284](../../../docs/research/2026-12-15/09-live-reply.md) captured each
solver call and blocked an interrupted successor. A Python driver still
checks the expected inventory and provides the publication contract after
the clean commit exists. For SG52 freeze one question before running.
Can the Rust adapter decide completeness from the selected obligation
and actual execution before the fixture creates any publication commit?

Keep the reference, original source and test trees, supplied semantics,
solver and attempt chain. Require an initial call, a witness request and
matching replay on SAT, no solver on the pinned test refusal and exactly
one UNSAT call on the repair. Bind the input and result at each call.
Omit or replace a required pair before completion, including the first
SAT pair. Challenge a missing replay and a changed result with the
original native verdict still present. An incomplete attempt must block
publication even if a prior attempt succeeded.

Keep Python as an independent scorer. Require a clean append before the
evidence commit, identical repeat, clean committed guard and the SG51
controls including both R282 query parent shapes. Stop at a missing link
or false acceptance. Keep native behavior, R268, source-model coverage,
usefulness, other targets and installation separate. No phase change.

## Next decision after SG52

[R285](../../../docs/research/2026-12-15/10-reply-completion.md) removed
the fixture's dependency on a future clean commit. The serial adapter
binds the query bytes at invocation. For SG53 freeze whether Rust can
check the relation before the first Z3 call on the same reply edit.
Keep the original reference, source and test trees, supplied lowering,
399 histories, public record order and solver settings. Compare each
prediction stream to its own executable's observations. Require the
query to represent the complete difference relation on that domain.

Challenge a changed prediction, a missing or permuted history, a changed
mapping of a public result and the repair's clean query on the missed
fault. Change inputs before the adapter hashes them. Require mismatches
to withhold the query and block publication. Preserve concrete differences
and report the earliest unsupported link. Keep the known SAT witness,
pinned refusal, UNSAT repair and SG52 controls. Stop on false acceptance.

This tests the supplied model's encoding on one finite domain. Independent
source lowering, usefulness, target transfer, native enforcement and
installation remain separate. Keep R268 and the phase state unchanged.

## Next decision after SG53

[R286](../../../docs/research/2026-12-15/11-reply-relation.md) checked
the finite query against fresh execution of the two supplied binaries.
For SG54 freeze whether Rust can own their construction from the selected
Git inputs during the ordinary check. Keep 5447a31, the three original
source and test pairs, observer, lock, supplied lowering, 399 histories
and solver settings. Review the [earlier replay](../../../docs/research/2026-12-14/32-rust-reply-lifecycle.md)
before deciding what build support to reuse.

Require each arm to correspond to the intended source, driver and build
inputs. Challenge a stale worker, changed driver or lock and the clean
binary substituted on the missed fault before observation. Include a
case where supplying the same executable twice could hide the difference.
Withhold the affected call and publication on an unresolved identity.
Preserve the 77 differences, replay, pinned refusal, UNSAT repair and
SG53 controls. Stop on a missing link or false acceptance.

Building a selected observer cannot validate its supplied event meanings
or establish independent source lowering. Keep R268, usefulness, native
enforcement, transfer, installation and the phase state separate.

## Next decision after SG54

[R287](../../../docs/research/2026-12-15/12-reply-builds.md) moved
both builds into the adapter. Within this group, freeze whether Rust
can own the remaining reply criterion on this exact edit. Keep the
reference, edits, 399 histories, test and solver settings and all SG54
controls. Keep Python outside the criterion as a test driver and oracle.
Require per-arm predictions before solving, a changed source condition
outside the original pair and refusal of unsupported effects. Compare
the full records, solver pairs and publication against R287. Label
supplied semantics and any restrictions on accepted source syntax.
Stop at a missing link or false acceptance. Review the group against
the prototype gate and all three research streams. No phase change.

## Group review after SG55

**Revise.** [R287](../../../docs/research/2026-12-15/12-reply-builds.md)
moved both observer builds into Rust. [R288](../../../docs/research/2026-12-15/13-rust-reply-criterion.md)
moved the bounded criterion there too. This closes two manual steps in
one Linux research fixture. The review was inline. The production gate
still requires independent review and a qualifying edit.

| Stage | What the group establishes | What remains open |
| --- | --- | --- |
| Discover and plan · §§1, 8, 9 | The reviewed profile scheduled a required comparison. Missing or wrong Z3 blocked before editing. The new test forced a fresh plan. | Automatic discovery of the observation contract and a justified reduction objective. |
| Protect and explore · §§2–5, 7 | Repeated baseline, planted fault, equivalent change and a supplied regression exercised the native check. | The trial reused known edits and the test. No hidden scoring or automatic generation of a regression. |
| Validate and solve · §§2, 3, 10 | Both arms matched their own executions. The second request distinguished the fault even when final replies agreed. | Only a narrow guard and reason access came from each source. The helper, loop and event meanings are supplied. Full effect and span coverage remain open. |
| Repair and decide · §§3, 8, 10 | The pinned test refused the fault. The known repair passed 399 histories. | The small inline change has no new demonstrated benefit. Retain the specimen as a control. |
| Record and guard · §§5, 6 | The research verifier refused substituted evidence and an interrupted retry. Clean publication matched native output. | R282 remains open in the installed guard. The separate verifier trusts a serial writer. No packaged install, upgrade or cross-platform qualification. |

Keep the [three streams](brief.md#open-work-streams--owner-direction-2026-12-14)
separate. C and C++ gained no source-derived operation or crossing
evidence. The AFL and SMT search comparison gained no matched-budget
or held-out result. Retain the simpler control and defer LibAFL
adoption. The different-code stream still needs one independent real
responsibility with its own oracle. The other target rows stay unchanged.

### Next decision after SG55

Stop expanding the fixed reply example. Start the next research group
with read-only discovery for a real reduction opportunity with different
observable effects. Before choosing a target, check the whole caller,
helper, state, build and test path and account for replacement cost.
If no useful opportunity has sufficient coverage, report that finding.
Otherwise freeze the [effect transfer test](prototype-gate.md#effect-coverage-transfer-test)
before execution. Keep R268 and R269 as separate regression controls.
Require a reusable source-derived model, independent observations and
held-out changes. An unexplained effect must withhold the query. A false
acceptance stops expansion. Do not combine passes across specimens or
infer production approval.

## Group review after SG56

**Proceed for the demonstrated subset.** The [decision](prototype-gate.md#sg56-decision--2026-12-15)
and [R289](../../../docs/research/2026-12-15/14-threshold-transfer.md)
cover the complete checked edit on one baseline. The first independent
review required fresh treatment of stderr and the native test plan.
The repeat captured the diagnostic alone, pinned the output, reran
planning on the new tests and verified all ordinary outcomes through
committed guard. The independent reviewer confirmed both changes,
the 4,109-input partitions, 20,545 independently checked public
records, the net cost and all 20 publication refusals.

### Contradictions and disposition

| Authority and evidence | Disposition | Affected work |
| --- | --- | --- |
| [Prototype policy](../../steering/prototype-first.md) and [decision rule](prototype-gate.md#decision) | The SG1 result stands. Its historical numeric floor applied to that trial. SG56 exercised the workflow conditions afresh under the later target-relative rule. No historical pass supplies a missing link in SG56. | Design review for this subset |
| [Native unlock](../deconvolution-native-core/prototype-gate.md), [recorded status and audit](../deconvolution-native-core/spec.json) and [R31](../../../docs/research/2026-11-07/05-descoped-stratum-rerun.md) | The original plan header says not-run. The later [attempt 2 review](../../../docs/experiments/deconvolution/native-prototype/results/s10-evidence-review-2.json) records U1–U7 for E3/E4 with inline review, reused U6 evidence and 1,193 charged lines against 1,400. The November audit records retired recording paths. Keep that unlock historical to its native scope. SG56 changes none of that shared core or wiring. Revalidate affected contracts before any production change. | Native production eligibility and future implementation effort |
| [Acceptance](acceptance.md#target-relative-usefulness) and density | One duplicated calculation disappeared and the whole replacement shrank. The independent density policy still returns marginal. Do not extrapolate a product-wide compression rate. | Checked edit and reports |
| [Observable effects](requirements.md#10-validate-the-observable-effect-boundary) and [R282](../../../docs/research/2026-12-15/07-generated-criterion.md) | The research adapter ties native checks to one set of results and an active attempt. The installed guard still lacks this binding. The grouping-only stream criterion remains barred. | Step, record, guard and legacy compatibility |
| [Integration proposal](design-proposal.md#contradictions-and-disposition) and [design](design.md) | Preserve read-only discovery, distinguish replay from solver execution and retain mandatory evidence on incomplete runs. No new shipped solver dependency, generic port, model service contact or implicit support for a new target. | Skills, command surface and deployment |

Keep the three research streams distinct. The different-code stream
now has a useful checked reduction on another real responsibility.
C and C++ gained no new verified operation or crossing. Input search
gained no comparative result. Keep the simpler control and defer any
crate choice. The gate does not qualify packaged installation, Windows,
macOS or Linux ARM64. No native CI or release claim follows.

### Next decision after SG56

Stop this experiment. Review the [bounded design reconciliation](design.md#sg56-scope-for-review)
with the owner before production task generation. Keep the existing
phase approvals intact. Implementation still requires approved tasks.

### Owner review after SG56

On 2026-12-15 the owner approved the [revised design](design.md) for
bounded task generation. Rust owns the installed Linux x64 workflow,
including local Z3 verification, observation checks, replay and publication.
The agent selects a reviewed observer. One trusted writer binds evidence
to the requested attempt. Python stays outside the package and runtime.
The [task plan](tasks.md) ends with the installed fault, repair and
20 refusal checks. The owner subsequently approved these tasks on 2026-12-15.
