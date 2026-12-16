# Prototype gate · proceed for bounded Rust trial thresholds

The [SG56 decision](#sg56-decision--2026-12-15) applies to the Linux x64
research workflow and its frozen bounds. Earlier decisions retain their
original scopes. No production task or release approval follows from this gate.

SG1 missed the size threshold. See [R225](../../../docs/research/2026-12-13/03-reply-scope.md) and [SG2](sg2.md).
Proposed protocol for [requirements 1–7](requirements.md). Review and freeze
before execution. [R223](../../../docs/research/2026-12-13/01-solver-guided-reduction.md)
records the initial screen. This gate authorizes no production tasks.

## A. Can an ordinary edit reach the solver?

Use disposable copies of Lesscode at baseline
`214c2a1c79ad4a5eaa3ecd7e1d328c7966982869` and candidate
`48010b5e2b63650c969a17849043e4b5af31e517`. Trace the guide adapter's
reply check through model/src/repair.rs, check.rs and measure.rs. Freeze
the guide adapter, these three files, their tests, manifests, locks and the
[historical harness](../../../docs/experiments/state-consolidation/reply-machine/harness.rs)
by hash. Use the harness only as an independent oracle. Exclude old formula
generators and hand-written solver targets from the input to extraction.
No live endpoint. Keep historical code isolated from the working tree.

Use two retries and all 125 three-event words over complete valid reply,
complete malformed reply, cut-off, refusal and call error. Compare concrete
adapter records and loop outcomes, including attempt order, reasons, reported
usage and early termination. Record any observation outside the model.
Preserve existing tests on each revision. Require two identical baseline
recordings, baseline replay and zero differences for the clean pair.

First freeze a harmless rename, removal of refusal handling, two identically
wrong models, a missing solver and a stale candidate receipt. Run unchanged
tests before examining solver output. If tests already catch the planted edit,
retain the result and register another control before claiming added detection.
Require multiple paths on each side, green equivalent control, rejection of
bad models, missing evidence and stale receipts, and SAT with fresh concrete
replay for the fault. Reproduce the historical 39 divergent records for that
fault using the original control definition. Send a replay to the agent and
require a corrected edit that survives the new case and fresh bounded check.
Stop after two repair attempts. No manual target or operator-issued solver call.

Measure related production files together with measure-scope and count added
helpers, wrappers, changed callers and moved logic. Require removal of the
shared stop cell and its write/read handoff, at least 5 fewer production
tokens and at least 1% fewer across the four files. The expected saving is
the removed cell, closure and inspection logic less the revised callback
and direct reply access. These thresholds are proposals, not observations.
Report test, harness, extraction and dependency costs separately. Preserve
Kiro before/after metrics or record blockers. Cap each query at 10 seconds,
each arm at 10 minutes and the isolated trial at 2 hours including setup.

## B. Does mutating inputs help?

A full census cannot gain coverage through mutation. Withhold the census
from generators and use it for scoring. Before execution freeze a second,
larger real case from the same reply loop using six retries and seven-event
words (78,125 possible words). First verify that the real adapter accepts
the configured retry count. Report distinct executed prefixes separately.
Keep this exploratory until a second independent responsibility replicates it.

Freeze at least six non-equivalent planted source faults per scope across
refusal, cutoff, retry boundary, malformed replies, stale state and error
handling. Keep confirmed clean and equivalent controls. Establish concrete
distinguishing cases independently, hide the fault labels and oracle from
generators, publish excluded or duplicate faults and retain the denominator.
Only the solver arms may inspect candidate constraints. No adaptive tuning
against held-out outcomes.

| Arm | Additional search after identical baseline inputs |
| --- | --- |
| A | Fresh uniform valid histories with replacement |
| B | Seeded Rust edits without a crate, choosing one substitution, swap or prefix splice uniformly |
| C | Structure-aware crate using the same seeds, validity rules and feedback as B |
| D | SMT witnesses with blocking clauses, then fresh generation if time remains |
| E | Same solver allocation as D, then mutation of witnesses and corpus parents using B |
| F | Same as E using C |

Use shared starting histories of all valid replies and all malformed replies.
Reinitialize state per case. Run paired seeds 0 through 19, rotating arm
order. Allow 8 proposals per fault on the small case and 64 on the larger,
including duplicate and invalid proposals. Give each arm 30 seconds per
fault and seed, including generation, solver time and replay. Limit D–F to
two 5-second queries within that allowance. Charge returned witnesses to
the proposal budget. Stop on first confirmed difference per fault. Preserve
timeouts as misses. Cap the campaign at four hours, mark incomplete cells
inconclusive. Keep an unmodified starting corpus and log all descendants.

Primary measure per scope and seed is the fraction of distinct held-out
faults confirmed by fresh replay within budget. Compare B−A, E−D, C−B
and F−E separately. Report paired deltas, per-fault outcomes, 95% paired
bootstrap intervals over seeds, time and executions to first witness with
misses at the cap, new transitions, duplicate and invalid rates, peak memory,
build cost and exact replay on a second machine. Seed variation describes
these specimens only. Report search and shrinking costs separately.

Recommend mutation for the larger scope only if E improves on D by at least
10 percentage points with a positive lower interval bound, no clean false
alarms and reproducible witnesses. Require confirmation on an independent
responsibility before broad adoption. Prefer a crate only if C or F beats
its matched hand-written control by the same bar or matches detection on
every fault with at least 20% lower median capped time. Require license,
locked dependency, toolchain, binary size and platform review before adoption.
Report negative results. Never add mutation work to a complete census by default.

## Decision

Score extraction, fidelity, detection, compression, feedback, mutation and
crate adoption separately. A failure in A blocks a proceed decision on the
workflow. A null result in B drops the unhelpful strategy. Stop on scope
drift, unstable replay, invalid controls or exceeded budgets. Record raw
evidence and failures in a dated amendment. Apply the [native unlock](../deconvolution-native-core/prototype-gate.md)
and [prototype policy](../../steering/prototype-first.md), including independent
review and explicit disposition of inherited gates before production planning.

## C. Native deployment and hybrid feedback amendment · 2026-12-13

[R224](../../../docs/research/2026-12-13/02-native-deployment.md) establishes
the installer baseline. Run the initial Rust spike without Python on PATH,
using a native Z3 executable. Record dependencies, versions, features, child
processes and platform requirements. Block adoption if a Python setup or
runtime dependency is required. The installed workflow in §6.4 is a later
release gate, separate from the disposable spike.

Repeat B on the larger history domain with the same limits and an isolated
Rust LibAFL trial. Hold the typed mutator, starting corpus and scoring fixed.
Compare E with a LibAFL scheduler using the same feedback, then add observed
branch outcomes and finally surviving-mutant objectives. Use a separate,
frozen set of training mutants for guidance. Never expose held-out scoring
faults or their labels to the scheduler. Charge observations, training
executions and queries to the same budget. Deduplicate early termination
prefixes. Replay on uninstrumented binaries. Stop on observer-induced drift.

Apply B's detection and reproducibility thresholds to the full hybrid versus
E. Report the incremental contribution of each change. Keep the four-hour
campaign cap across B and C. Mark unfinished comparisons inconclusive.
A useful scheduler does not establish a benefit from symbolic guidance or
vice versa. Retain the simpler option if the evidence cannot distinguish them.

## SG1 freeze · 2026-12-13

Requirements and routing approved. Run the A feasibility checks in order
of cost. First use the released 2.5.1 Linux x64 measure-scope on both trees,
all four production files together. Use total lexical tokens, including all
unchanged production functions in that boundary. Hold the 5-token and 1%
minimums jointly. If the command lacks that measure, count Rust syntax tokens
with the same tokenizer on both trees and document it. Stop this trial on
failed usefulness before any heavier solver campaign. A smaller file list,
a different candidate or a relaxed target requires a new dated protocol.
No downstream task is unlocked by this check alone.

Use the historical commits above as immutable tree identities. Freeze
their selected subtrees and harness in [SG1 inputs](sg1-inputs.txt).
The adverse edit removes the candidate adapter refusal match arm only.
Rename the local binding judged consistently as the equivalent control.
Use constant success on both sides for the shared-model fault, a nonexistent
executable for the missing solver and the clean receipt against the changed
adapter for stale evidence.

## 2026-12-13 · Independent decisions and blinded scoring

Use the [decision table and isolation protocol](acceptance.md) for subsequent
trials. In B and C, execute one fixed search per arm, seed and scope, with
the same proposal and time caps per search. Replay that stream offline on
each hidden fault. This supersedes online per-fault stopping and prevents
held-out feedback. Keep all original thresholds and the overall time limit.
The [SG3 screen](../../../docs/research/2026-12-13/05-trial-counting-screen.md)
is a feasibility observation only.

## Owner clarification · 2026-12-13 · subsequent trials

The numerical floors in A and SG1 apply to that historical trial alone.
Use [target-relative usefulness](acceptance.md#target-relative-usefulness)
for new trials. Freeze the target, removable burden, expected replacement
cost, observable benefit and stopping condition first. Keep whole-scope
accounting and behavioral checks. An exhausted opportunity ends further
optimization of that target. It supplies no positive compression evidence.
A verification-only trial may proceed independently. See [R228](../../../docs/research/2026-12-13/06-target-relative-usefulness.md).

## SG4 and SG5 · 2026-12-13

[SG4](sg4.md) met its target-relative objective on a real accounting loop.
[SG5](sg5.md) found an untested threshold error using source-derived guards.
Overall decision stays **revise**. Require source-derived state updates,
binding fidelity and an installed step workflow before production planning.

## SG6 and SG7 · 2026-12-13

[SG6](sg6.md) extracted both sets of counter updates and generated targets
for the released bound-check command. It missed a concrete effect.
[SG7](sg7.md) recovered the missing differences using attempted requests.
The case is bounded to a known Rust loop and event contract. The ordinary
step path does not yet invoke the extractor. Retain **revise**.

## Transfer across target languages

Use the [target contract](targets.md) for the next transfer. SG6 and SG7 supply Rust-specific evidence only. Keep the shared decision logic independent of the source grammar.

## SG9 · 2026-12-13

[R234](../../../docs/research/2026-12-13/12-compiler-binding.md) passed
the [compiler and mixed replay checks](sg9.md) for one Linux configuration.
The compiler resolved the GoogleTest declaration that Tree-sitter rejected.
No automatic semantic lowering or reduction was exercised. Retain **revise**.

[SG8](sg8.md) adds one Java guard with manual transitions. Both raw C and C++ probes failed. Apply the [separate qualification gates](targets.md#c-and-c-qualification).

## SG10 · 2026-12-13

[SG10](sg10.md) matched the manual bit-vector model on one Linux C macro.
[R235](../../../docs/research/2026-12-13/13-integer-fidelity.md) reproduces
a narrowing error through inflate. Keep **revise**. Next test whether
compiler-derived conversions and macro provenance recover this model
and reject unsupported cases before considering a general adapter.

## SG11 · 2026-12-13

[SG11](sg11.md) reached Z3 from the installed step check on the SG4
responsibility and passed the repair and rejection controls in
[R236](../../../docs/research/2026-12-13/14-step-smt.md). Retain **revise**
for production. Prioritize a plan-owned SMT obligation over more language
probes. Require the per-arm fidelity check in the native verdict. Bind
receipts to each revision and refuse removal of the obligation at record
and guard. The prototype uses an explicit criterion and external scripts.

## SG12 · 2026-12-13

[SG12](sg12.md) passed for one real Rust responsibility. [R237](../../../docs/research/2026-12-13/15-native-step-smt.md)
demonstrates automatic scheduling, independent native prediction checks,
witness replay, repair and ledger enforcement together. The bounded SMT
workflow is feasible. Retain **revise** for production. The fixed source
hash, trial paths and external build script cannot serve as adapter
discovery, portable evidence storage or deployment. Review the
[design boundary](design-proposal.md#bounded-smt-workflow-after-sg12)
before widening eligibility. No approval change.

## SG13 and owner decision

2026-12-13 · [R240](../../../docs/research/2026-12-13/18-smt-checkout.md)
met all 16 [SG13](sg13.md) controls for the pinned Rust repair.
[R241](../../../docs/research/2026-12-13/19-reduction-decision.md)
supersedes the suggested registration follow-up. Independent registration
is optional for both reduction decisions and design review. No further
registration trial is required.

Apply the [reduction decision](acceptance.md#reduction-decision) directly.
The production gate still concerns the scope of demonstrated support.
Review the [proposal](design-proposal.md#smt-evidence-review) against
the approved requirements, identifying where recognition depends on a
fixed specimen and which installed workflows remain unverified. Keep
phase approvals separate from individual candidate outcomes.

## Bounded design review · 2026-12-14

**Revise.** Inline review of the [proposal](design-proposal.md#smt-evidence-review)
against the [approved requirements](requirements.md) at 024cc59. The patched
Rust workflow can detect and replay a regression on the frozen loop. The
ordinary CLI still lacks evidence that it can recognize the same responsibility
after a harmless source change. Design approval and production tasks remain
pending. This review uses existing results only.

### What the candidate established

The [seven-file scope](../../../docs/research/2026-12-13/sg12/config.json)
covers the measurement command and guard callers. Both reach `measure`,
which invokes `with_repairs`. A failed request affects the stop decision
but supplies no reply to bill. The [shared counter](../../../docs/research/2026-12-13/sg4/candidate.patch)
removes a duplicate outcome match and adds unstarted trials only after
the loop. It introduces a dependency from measurement back to guard.

For requirements 8.1–8.3, [SG4](../../../docs/research/2026-12-13/07-shared-trial-counter.md)
met its scoped objective. [SG12](../../../docs/research/2026-12-13/15-native-step-smt.md)
measured 15,044 to 15,009 tokens across the seven files. Count the same
35-token saving once. Preserve the earlier result and the
[decision rule](acceptance.md#reduction-decision). These replay trials
supply no new paired fault-survivor comparison or adoption decision.

### Which parts of the design have evidence

| Requirements | Demonstrated boundary | What remains open |
| --- | --- | --- |
| 1.1–1.4, 2.1 | In the [SG12 patch](../../../docs/research/2026-12-13/sg12/native.patch), plan checks Rust, scope membership and the working SHA-256 of `model/src/measure.rs`. Check tests a fixed Git blob in the base tree. | The two predicates can disagree on a dirty or excluded file. Neither resolves callers, retry edges or arithmetic from the planned closure. Require the same classification from the pinned base at both stages. |
| 2.2–2.3, 3.1–3.3 | [SG7](sg7.md) supplies the event mapping. SG12 rejected a shared prediction error and found 180 divergent histories despite green tests. All three witnesses replayed after repair and all 1,365 histories agreed. | The [shell criterion](../../../docs/research/2026-12-13/sg11/criterion.sh) installs an observer and builds each arm. Automatic Rust driver generation, source spans and compatibility with other report formats remain open. Keep full trace checks alongside integer predictions. |
| 5.1 | [SG13](../../../docs/research/2026-12-13/18-smt-checkout.md) passed 16 controls, including rejection of A's entire bundle when B was expected for identical source. | The producer supplied the expectation. The invoking step still needs to retain it through record and guard. If B fails, A must stay invalid. A missing expectation blocks acceptance. [Independent registration is optional](../../../docs/research/2026-12-13/19-reduction-decision.md). |
| 5.2–5.4, 6.1–6.4 | [SG11](sg11.md) reached Z3 via an explicit criterion. SG12 replaced the launcher with a patched binary. SG13 exercised Git verification in another checkout. | Verify the packaged installer and ordinary skill handoff on Linux, macOS and Windows without Python or Cargo for the tool. Include all five skills, repeat install, local edits, v2.5.1 upgrade, endpoint setup, opt-out, missing solver, stale evidence and real refusal, repair and replay. Separate specimen build tools from installer dependencies. |
| 4.1–4.3, 7.1–7.2 | Exhaustive replay checks a fixed domain. | It cannot rank mutation strategies or justify LibAFL adoption. Keep matched budgets, per-input observations and held-out comparisons separate from scheduling SMT. |
| 9.1–9.2 | This workflow exercised Rust on Linux. | Preserve the [target assessments](targets.md). No transfer to Java, JavaScript, Python, TypeScript, C, C++ or mixed execution follows from this loop. |

### Next bounded question

Can plan and check recognize the same operation without a specimen hash?
Keep the four events, lengths zero through five and one repair. Compare the
original and a harmless renamed baseline with the same callers. Both should
schedule the obligation before solver preflight. Excluding a required helper
must expose incomplete coverage. An unresolved write introduced after planning
must invalidate the check without dropping the obligation. Reject a design
that silently skips any required check. Freeze these cases before execution.

## Review after the private accounting trial · 2026-12-14

**Revise.** R243 met the candidate decision under R241. The adapted
extractor followed the moved method in this layout. Recognizing the
responsibility through ordinary plan and check is the next prototype
question. Include the private layout, the missing outcome definition and
the unsupported method write. The witness contract now preserves the
scheduled trial count when locating the first divergence. [R244](../../../docs/research/2026-12-14/03-bounded-design-review.md)

## SG14 · Recognition on clean baselines

**Revise.** In the disposable Rust engine, ordinary plan and check
recognized the original, renamed and private layouts. An incomplete scope
failed before solver preflight. The first implementation omitted the
planned SMT result after a mutation refusal. The revised implementation
reports both findings. Next examine the working-directory inputs to plan
against its committed classification when a helper is dirty. [R245](../../../docs/research/2026-12-14/04-accounting-recognition.md)

## Selected test input · 2026-12-14

**Revise.** The source preflight refused a dirty selected helper in
[R247](../../../docs/research/2026-12-14/06-selected-source-preflight.md).
In [R248](../../../docs/research/2026-12-14/07-selected-test-input.md)
the same prototype accepted a dirty selected integration test. Its mutation
receipt used the working test digest. Trial a preflight that checks selected
test membership and bytes against the resolved base. Concurrent edits
remain open.

## Selected test preflight · 2026-12-14

**Revise.** The [R249 prototype](../../../docs/research/2026-12-14/08-selected-test-preflight.md)
refused a selected test edit, addition and deletion before mutation work.
The clean and unrelated controls agreed on the committed test digest and
all 27 mutation outcomes. The next trial should place a repeatable test
change between preflight and the driver’s later read.

## Planning from the classified commit · 2026-12-14

**Revise.** [R250](../../../docs/research/2026-12-14/09-snapshot-plan.md)
closes the selected-test timing question for the private accounting specimen.
All six controls passed. A change to the original checkout after capture
left all 331 captured files and 27 mutation outcomes consistent with the
base. The accounting benefit remains the scoped R243 result. Keep the
product decision tied to its whole-replacement and behavioral evidence;
production approval, external build inputs and the later lifecycle commands
have separate gates.

## AFL diversity and SMT adequacy · 2026-12-14

**Revise.** [R251](../../../docs/research/2026-12-14/10-hybrid-reply-search.md)
closed the real-adapter retry check and exercised the corpus-to-query-to-
replay loop. Larger-scope held-out detection was saturated for guided
mutation, the guided hybrid and uniform input generation. Preserve the
negative marginal result. [R252](../../../docs/research/2026-12-14/11-hybrid-guard-transfer.md)
found two missing guard input classes and seven differences outside the
Boolean output model. Concrete replay validated the refined scope. Retain
that adverse control. The wider B/C campaign, independent replication and
platform checks remain open. See the [generated provisional design](design.md).

## Surviving training fault · 2026-12-14

**Revise.** [R253](../../../docs/research/2026-12-14/12-training-mutant-feedback.md) paired the guided hybrid with the same scheduler plus a verdict-cache objective. Both detected 6/6 held-out edits in every seed. The two charged training executions produced a confirmed training witness and zero additional held-out yield. Retain the intermediate-state and hidden-output controls. Independent transfer, the wider campaign and the end-to-end reduction gate remain open.

### Independent stream comparison panel · 2026-12-14

**Revise.** [R254](../../../docs/research/2026-12-14/13-stream-panel-qualification.md)
qualifies a second Rust responsibility for a future paired trial. Four
observable edits passed the ordinary suite and the median uniform batch
detected two. Paired hybrid transfer and end-to-end reduction remain open.

### Paired stream comparison search · 2026-12-14

**Revise.** [R255](../../../docs/research/2026-12-14/14-stream-training-transfer.md)
replayed all 80 solver assignments and exposed the training edit in all 20
seeds. With room on the four-edit panel, feedback changed held-out yield by
−2.5 points (paired interval −12.5 to +7.5). Keep the guided hybrid as control.

### Line-history diagnosis · 2026-12-14

**Revise.** [R256](../../../docs/research/2026-12-14/15-stream-line-history.md)
found 60 mixed classes even after adding line counts and distinct-line
counts on the exhaustively replayed bounded z sink. The archive alone
showed zero such classes. A search-yield claim requires fresh held-out evidence.

### Line-set observation and fresh evaluation · 2026-12-14

**Revise.** [R257](../../../docs/research/2026-12-14/16-line-set-observation-freeze.md)
qualified the clean line-set bit on 24,336 bounded commutative pairs and
1,284 qualification cases. Four new edits survived the ordinary tests.
Their paired search comparison remains pending.

### Paired line-set admission · 2026-12-14

**Revise.** [R258](../../../docs/research/2026-12-14/17-line-set-paired-search.md)
completed the comparison frozen in R257. Four of 20 seeds admitted one
extra parent each. Control detected 56/80 and treatment 55/80 seed–edit
combinations. Keep the existing guided hybrid.

### Source-derived C integer semantics · 2026-12-14

[R259](../../../docs/research/2026-12-14/18-compiler-derived-byte-order.md)
met the bounded Linux C extraction and C++ public-API replay criteria.
The changed-width control also failed ordinary upstream tests. The global
gate remains **revise**.

### Ordinary checked reduction on different code · 2026-12-14

[R260](../../../docs/research/2026-12-14/19-different-code-stream-reduction.md)
ran the installed plan, check, record and guard on a separate Rust module.
The repaired scope saved 113 of 1,222 tokens with zero differences on 26,584
pairs. The adverse solver witness replayed. The criterion supplied the
source-bound folding model. The successful candidate decision does not
satisfy automatic scheduling, extraction or deployment. **Revise.**

### Windows data-model transfer · 2026-12-14

[R261](../../../docs/research/2026-12-14/20-win64-byte-order.md) reproduced
the source-derived witness with the 32-bit unsigned long of the Windows
GNU target. The PE binaries ran under Wine. Global gate **revise**.

### Native hosted replication · 2026-12-14

[R262](../../../docs/research/2026-12-14/21-native-platform-verification.md) records the platform evidence. The native C/C++ and paired-search checks reproduced the qualified behavior on Windows x64 and Intel macOS. Installed automatic derivation and deployment remain open. Global gate **revise**.

[R263](../../../docs/research/2026-12-14/22-source-derived-stream-fold.md) derived the per-sink fold from two recognized Rust update loops inside pinned layouts. Three adverse solver inputs changed compiled public outputs. The installed planner, general binding extraction and deployment remain open. The gate stays **revise**.

[R264](../../../docs/research/2026-12-14/23-compiler-bound-stream-reader.md) qualifies the string-pair reader bindings on Rust 1.98.1 MIR. Clean and renamed readers agreed with the original on 169 public inputs; four altered readers were refused and changed compiled findings. Writer semantics, the original vector reader and installed integration remain open. The global gate stays **revise**.

[R265](../../../docs/research/2026-12-14/24-compiler-bound-stream-writers.md) joins both append writers to the paired-map reader using compiler bindings. Six extracted programs matched all 441 public predictions each. The original vector path, general control flow and installed derivation remain open. The global gate stays **revise**.

[R266](../../../docs/research/2026-12-14/25-two-sided-stream-grouping.md) extracted the original vector-map writes, key union, missing defaults and concatenating closures. Its comparison with the independently extracted paired-map candidate agreed on 441 complete groupings and was UNSAT through three events per input side. Three altered bindings yielded replayed differences. Installed integration and general lowering remain open. Global gate **revise**.

[R267](../../../docs/research/2026-12-14/26-released-compiler-criterion.md) executed the revision-bound two-sided compiler criterion through the released Linux step lifecycle. All eight clean checks passed, an unsupported reader failed the criterion, and guard refused stale base and candidate inputs. Native provisioning and automatic selection remain open. Global gate **revise**.

### Adoption decision · 2026-12-14

**Stop unattended acceptance and packaging of the R267 stream grouping criterion in its current form.** [R268](../../../docs/research/2026-12-14/27-stream-criterion-adoption-decision.md) reproduced a complete released CLI false acceptance on 314/441 public inputs. Both challenged programs produced the identical clean query. A generated public-output pin made the CLI refuse the identical faulty source and accept the clean repair. Keep the grouping comparison diagnostic; further release consideration requires coverage of observable effects outside its current instruction slice. The overall gate remains **revise**.

### Proposed repair · 2026-12-14

[R269](../../../docs/research/2026-12-14/28-stream-proof-repair-proposal.md) combines compiler reconstruction, independent public replay and bounded comparison. It refused the same faulty source under the previous tests and accepted the clean repair. The reviewed paired-map template limits applicability. The prior stop decision applies to R267 and the general gate remains **revise**.

## Effect coverage transfer test

Amendment of 2026-12-14. Apply the [decision rules](acceptance.md#observable-effect-decisions)
before expanding the adapter beyond the R269 specimen.

1. Retain both R268 regressions and the R269 third-event, wrong-slot, rename
   and loop-reordering controls. Reproduce the original false acceptance
   comparison with identical source and tests. Verify the regression pin
   separately so it cannot hide a missed coverage check.
2. Select another real responsibility with different observable effects.
   Freeze its caller, helpers, observation contract, independent oracle,
   bounds, toolchain, budget, controls and held-out edits before evaluation.
   Derive the models without a template or formula written for the candidate.
3. Exercise an uncovered write, call, branch and early return. Include a
   change invisible to the initial corpus and a modeled defect that survives
   reconstruction. Require the coverage check to withhold the query for
   every unexplained effect. Require the solver to distinguish the modeled
   defect and reproduce its witness in the compiled or interpreted program.
4. Require the ordinary workflow to accept a valid structural change and
   refuse every confirmed regression. Keep the clean control, original
   tests, independent per-side validation and whole-scope benefit checks.
   Recheck after repair. Exercise record and guard with missing, altered and
   different-attempt evidence, including a different run on identical source.

A false acceptance stops expansion. Missing controls, inability to admit a
valid structural change, or reliance on a candidate-specific template leave
transfer unqualified. Passing this test qualifies only the demonstrated
subset. Platform, deployment and production planning decisions retain their
own gates.

### Transfer result · 2026-12-14

**Revise.** [R270](../../../docs/research/2026-12-14/29-reply-loop-transfer.md)
derived both reply-loop models from Rust syntax with fixed callback and helper
semantics. The released workflow refused five divergent edits and accepted
the clean reduction. Four refusals occurred at the size check. The separate
coverage runs withheld those four queries. The modeled guard defect produced
a replayed SAT witness despite agreement on the initial 155 histories.

Record and guard each accepted five invalid evidence sets, including a previous
attempt on identical source. Stop expansion. Use the retained cases to test
[attempt and manifest binding](design-proposal.md#what-travels-with-an-accepted-step)
before considering a broader adapter. Production tasks remain pending.

### Selected attempt result · 2026-12-14

**Revise.** [R271](../../../docs/research/2026-12-14/30-selected-attempt-binding.md)
tested the [receipt contract](design-proposal.md#what-travels-with-an-accepted-step)
on the pinned reply repair. The research invoker selected each check before
launch. Record appended once and guard accepted the clean commit. Both
refused all 15 invalid cases, including the complete previous success after
a failed retry. The released commands remain unchanged.

The wrapper requires reviewed raw outputs from this exact pair. On the same
pair, test whether the declaration and independent replay can replace those
expected output bytes. Keep the existing controls and add an internally
consistent wrong result. Leave adapter expansion and production tasks paused.

### Declared replay result · 2026-12-14

**Revise.** [R272](../../../docs/research/2026-12-14/31-declared-replay.md)
replaced saved positive outputs with a declared inventory, source validation
and Rust replay of both rebuilt programs. The consistent wrong request
failed on [0]. Both clean attempts and all prior controls behaved as required.
Under the [bounded research loop](research-loop.md), test Rust record and
guard on the same attempts. Keep adapter expansion and production tasks paused.

### Rust lifecycle result · 2026-12-14

**Revise.** [R273](../../../docs/research/2026-12-14/32-rust-reply-lifecycle.md)
matched the prior refusals and ledger in Rust. Next-day replay exposed a
false refusal. Checking the stored date on reads fixed it. The corrected
build passed the two matrices. This closes the second
[loop iteration](research-loop.md) on one pair.

| Required evidence | Disposition after SG41 |
| --- | --- |
| §5.1 and §10 on the reply pair | Bounded concrete replay, query reconstruction and selected-bundle decisions exercised. Check ownership and sealing still depend on Python. |
| Ordinary workflow and transfer | Released record and guard still have the R270 failures. The research executable is separate. Keep R268 and R269 regressions and SG38 controls for transfer review. |
| §6 and platforms | The Linux experiment uses Python and Unix utilities. Installed operation without Python remains open. |
| Native unlock and approvals | The [earlier unlock](../deconvolution-native-core/spec.json) records approval for its own attempt. It cannot qualify this workflow. Independent evidence review and production task approval remain open. |

Next, isolate Rust ownership of begin, retry invalidation, validation and
seal on this same pair. Keep the existing interpreter explicitly external
for this question. Require the clean path and all SG40 and SG41 controls,
including next-day idempotence. Interrupt between begin and seal and
attempt to finish an older check after a newer selection. Neither may
publish a success. Disclose every remaining Python dependency. A pass
would justify testing native model validation separately. Any false
acceptance stops expansion. Do not generate production tasks at revise.

### Invoker result · 2026-12-14

**Revise.** [R274](../../../docs/research/2026-12-14/33-invoker-publication.md)
tested Rust ownership of the selection, command sequence and seal.
An interrupted selection remained pending and a validated older check
could not publish. The reply producer and model validation still use Python.
Apply [§9](requirements.md#9-qualify-each-target-independently) to a
separate test of the existing SG8 Java guard through the identical binary.
Keep the JVM oracle independent, the supplied transitions explicit and
the adapter scope unchanged. Production and general transfer remain open.

### Java publication result · 2026-12-14

**Revise.** [R275](../../../docs/research/2026-12-14/34-java-invoker-transfer.md)
transferred SG42's unchanged invoker to Apache Commons CSV. Both clean
publications passed and both faulty submissions and the stale source
failed. The JVM reproduced all eight known differences. Predicates were
supplied. SG41's record and guard still assume a Rust reply directory,
fixed filenames and a particular ledger format.

Next test whether a plan can supply the registered paths and evidence
inventory to a shared Rust verifier on these same two targets. Require
whole clean bundles, the SG41 matrix, Java publication controls, missing
or substituted evidence, a wrong-target plan, one repeatable append and
committed-tree verification without project execution. Keep the two
observer contracts separate. A fixture ledger cannot qualify the ordinary
Java workflow. Keep production tasks and broader adapter adoption paused.

### Whole-spec review · 2026-12-15

**Retain revise.** [R276](../../../docs/research/2026-12-15/01-spec-wide-loop.md)
reviews the existing results against all ten requirement sections. No
new experiment ran. The [proposed loop](research-loop.md) directs a
successful local check back to one ordinary end-to-end edit and keeps
language, scheduler and release decisions separate. The next open
experiment remains the plan-driven verifier on both SG42 and SG43.

### Plan-driven verification · 2026-12-15

**Revise.** [R277](../../../docs/research/2026-12-15/02-plan-driven-verification.md)
matched the paired Rust and Java decisions with a separately trusted
policy. The SG41 matrix passed. The calendar harness invoked the old
binary and exhausted its repair allowance. Retire that harness. Require
an independent check with only the intended executable present before
returning to the ordinary edit. The Java ledger is fixture evidence only.

### Isolated replication · 2026-12-15

**Revise.** [R278](../../../docs/research/2026-12-15/03-isolated-calendar.md)
closed the missing SG44 calendar control with the same executable under
isolation. Return to the ordinary protected reply edit. Test removal of
manual configuration before step plan. Require the missed fault, the
pinned regression and the repaired control on the original histories.

### Ordinary reply edit · 2026-12-15

**Revise.** [R279](../../../docs/research/2026-12-15/04-discovery-to-repair.md)
replaced handwritten run configuration on one Rust package. The ordinary
plan, missed fault, pinned regression, repair and clean native lifecycle
reproduced. The supplied declaration and Python criterion still own the
solver check. The plan and attempt are absent from the evidence commit.
The small source delta does not establish useful net reduction. Follow
the [next decision](research-loop.md#next-decision-after-sg46) before
claiming automatic planning. Production tasks remain unapproved.

### Reply obligation · 2026-12-15

**Revise.** [R280](../../../docs/research/2026-12-15/05-obligation-planning.md)
qualified preflight and drift handling for the frozen reply observer.
The protected edit reproduced, including both refusal stages. This
depends on reviewed source trees, a supplied declaration and Python.
The installed commands lack the selected plan and linked attempts.
Challenge only the common scheduling rule on CSV before claiming transfer.

### CSV obligation · 2026-12-15

**Revise.** [R281](../../../docs/research/2026-12-15/06-csv-obligation.md)
transferred the scheduling decision to one reviewed CSV observer. A
new write left the ordinary trace unchanged and disqualified the source.
The SG43 witness reproduced. The supplied profile and separate selection
and execution plans leave ordinary enforcement open. No task approval.

### Generated reply criterion · 2026-12-15

**Revise. Stop expansion at committed evidence.**
[R282](../../../docs/research/2026-12-15/07-generated-criterion.md)
generated the criterion independently and reproduced the three original
outcomes. Native guard refused a changed declaration but accepted a
substituted SAT query with the original UNSAT answer. Keep the failed
pair and require the [same-boundary challenge](research-loop.md#next-decision-after-sg49)
before any transfer or adoption claim. Production tasks remain unapproved.

### Archived reply evidence · 2026-12-15

**Revise.** [R283](../../../docs/research/2026-12-15/08-reply-evidence.md)
refused the R282 query on its bytes at record and guard and preserved
the clean ledger. The adapted verifier trusted separate execution files
and an external selection. The first SAT call was overwritten during
witness collection. Require [live capture](research-loop.md#next-decision-after-sg50)
on the same edit before widening the claim. Native enforcement remains
open. No production task approval.

### Live reply evidence · 2026-12-15

**Revise.** [R284](../../../docs/research/2026-12-15/09-live-reply.md)
retained all three solver calls and blocked the earlier success when a
fourth check stopped on the same revision and plan. The 29 adverse cases
passed in a serial research fixture. A trusted driver still checks the
call inventory and supplies a contract after the clean evidence commit.
Test [completion of the same check](research-loop.md#next-decision-after-sg51)
before expanding. Native enforcement and production tasks remain open.

### Reply completion before publication · 2026-12-15

**Revise.** [R285](../../../docs/research/2026-12-15/10-reply-completion.md)
blocked 17 changes before completion. Rust issued the contract before
record, the committed tree matched native publication and all 29 earlier
adverse cases passed in the serial fixture. The supplied criterion still
encodes the observations. Test the [first query](research-loop.md#next-decision-after-sg52)
against the complete ordered histories. No production authorization.

### Reply relation before solving · 2026-12-15

**Revise.** [R286](../../../docs/research/2026-12-15/11-reply-relation.md)
reran both supplied executables and checked every public record and
query mapping in the 399-history domain. All 21 changes blocked before
the first invocation. The original clean query on the fault still
left 77 concrete differences visible. Executable selection and source
lowering rely on Python. Test the [build boundary](research-loop.md#next-decision-after-sg53)
on the same edit. Production tasks remain closed.

### Reply observer builds · 2026-12-15

**Revise.** [R287](../../../docs/research/2026-12-15/12-reply-builds.md)
bound both Rust builds to Git and refused the real repair executable
on the fault. All 19 build probes and earlier controls blocked. The
criterion still runs in Python. Test the [bounded Rust criterion](research-loop.md#next-decision-after-sg54)
before reviewing the group. No production authorization.

### Bounded Rust reply criterion · 2026-12-15

**Revise.** [R288](../../../docs/research/2026-12-15/13-rust-reply-criterion.md)
matched the prior predictions, compiled records and all three solver
exchanges. The extra CutOff comparison agreed on 399 histories. Four
unsupported changes were refused. The fixed context still supplies
helper and loop semantics. Production planning lacks a useful qualifying
edit, independent effect transfer and native enforcement of the evidence
contract. Follow the [group review](research-loop.md#group-review-after-sg55).
No phase or adoption change.

### Trial threshold transfer · 2026-12-15

[SG56 protocol](../../../docs/research/2026-12-15/sg56/protocol.md)
freezes the strict and inclusive decisions in model/src/measure.rs,
including the stop in the trial loop and the report and exit observed
by the command. Test consolidation of the duplicate integer comparison,
source-derived coverage and live publication under the existing effect
transfer conditions. Keep the gate at revise pending evidence and review.

### SG56 decision · 2026-12-15

**Proceed for bounded Rust trial thresholds on Linux x64.** Independent
review of [R289](../../../docs/research/2026-12-15/14-threshold-transfer.md)
approved the repeat after the diagnostic stream and protected plan
were checked explicitly. The evidence covers one original Git baseline
965b155, the reviewed trial and verdict callers, two tasks with scripted
calls, 4,109 frozen inputs, the supplied observation contract, Rust
1.98.1, Z3 4.8.12 and a trusted serial publication store.

| Decision | Evidence and scope |
| --- | --- |
| Extraction and fidelity | Rust parsed both sets of threshold helpers and their uses. Each prediction matched the corresponding executable on supported pairs. The shared wrong prediction failed. Four unsupported changes withheld the query. |
| Detection and feedback | The first fault failed both mutation and solver checks. Literal fault 1975c0c passed all prior checks. SAT replayed a wrong exit on one trial. A tests-only pin stopped both faults. |
| Repair and cost | The first repair 09c1960 passed twice. Both fresh comparisons were UNSAT. One widened comparison replaced two, saving 22 tokens and 17 nodes across all callers. The fixed density threshold separately returned marginal. |
| Publication | Two clean evidence commits passed guard through the research adapter. Twelve record and eight guard challenges refused with the ledger absent or unchanged. |
| Transfer | The trial addressed different effects from R269. The reviewed interpreter admits the consolidation and rename without a candidate template. The fixed outer context and manual observation contract bound the claim. |
| Search and dependencies | Enumeration discharged this finite comparison. No benefit or adoption decision for mutation scheduling, hybrid search, LibAFL or another production dependency. |

Apply the [review](research-loop.md#group-review-after-sg56) before
design reconciliation. All other targets, native installation, release
and phase approvals keep their own gates. Production tasks stay closed.

### Design review outcome · 2026-12-15

The [owner review](research-loop.md#owner-review-after-sg56) subsequently
authorized generation of the [bounded tasks](tasks.md). Their execution
requires task approval. The prototype decision and exclusions are unchanged.

### SG57 · Independent Rust palette · 2026-12-16

The [frozen protocol](../../../docs/research/2026-12-16/sg57/protocol.md)
tests whether paired terminal codes and an ordered palette can remove
at least 400 tokens across a complete independent crate. Require the
ordinary tests, fault checks and public observations. The threshold
observer does not model this operation. No SG56 approval transfers.

**Accept the isolated reduction. Keep solver transfer at revise.**
[R291](../../../docs/research/2026-12-16/02-independent-palette.md)
removed 532 of 7,665 production tokens. The ordinary workflow detected
all 15 baseline and 19 candidate faults and passed committed guard.
Two additional manual faults survived until a shared regression test
was added. Direct fallback observations covered all RGB triples. The
test and its registration cost 142 lines against 93 production lines
removed. This evidence supports neither an automatic solver comparison
nor adoption. No phase approval changes.

### SG58 · Terminal colour faults · 2026-12-16

**Revise.** The [protocol](../../../docs/research/2026-12-16/sg58/protocol.md)
required a surviving generated change that reproduced either known
wrong foreground colour in the Rust library `colored`. Neither ordinary
plan exposed one. [R292](../../../docs/research/2026-12-16/03-terminal-colour-faults.md)
replayed both errors after sealing the plans. With the original tests
the ordinary step accepted each faulty refactoring. With the shared
test it refused both and accepted the clean change. Keep the protected
SG57 reduction. The controls were disclosed. No input generation,
solver transfer, production change or phase approval follows.

### SG59 · Returned key codes · 2026-12-16

**Feasible on this method. Revise before production.** The
[protocol](../../../docs/research/2026-12-16/sg59/protocol.md) required
a new source fault that passed the original tests, changed a public
key code and failed a regression test on replay.
[R293](../../../docs/research/2026-12-16/04-returned-key-codes.md)
confirmed 31 such changes in the Rust library `keyboard-types`.
The ordinary planner generated one helper change with no observed
effect. The local rule used 31 changes. Keep the extra work visible.
No blinded comparison, solver result, production operator or approval
change follows. The previous terminal colour controls stayed separate.

### SG60 · Matched date conversions · 2026-12-16

**Proceed with research only.** The [protocol](../../../docs/research/2026-12-16/sg60/protocol.md)
required more distinct confirmed differences at equal counts of source
changes and a unique contribution in at least two formats. In
[R294](../../../docs/research/2026-12-16/05-matched-date-conversions.md),
changing returned integers exposed 11 gaps in the Rust library
`httpdate` across all three formats. The native operators exposed
seven different gaps. Each rule used 15 changes. After inspecting the
survivors, 15 extra tests exposed three more native cases. Keep those
results separate. The outcome supports testing a fixed mix. It confers
no production approval, solver qualification or general ranking.

### SG61 · Mixed QR mutations · 2026-12-16

**Reject the fixed split for this operation.** The
[protocol](../../../docs/research/2026-12-16/sg61/protocol.md)
required more distinct findings overall and no loss in either round.
In [R295](../../../docs/research/2026-12-16/06-mixed-qr-mutations.md),
each strategy used 12 changes to the alphanumeric writer and helpers in
the Rust library `qrcode`. Incrementing returned integers exposed seven
missed punctuation errors, the fixed mix exposed three of those and
native changes alone exposed none. The 12 mixed runs repeated selected
changes. Seven new tests caught all seven errors. Out-of-alphabet
diagnostics earned no credit. Keep the integer rule for research here.
A smaller test covering the entire alphabet could be evaluated against
fresh changes. No general ranking or production approval follows.

### SG62 · QR alphabet test · 2026-12-16

**Proceed with research on pair coverage.** The
[protocol](../../../docs/research/2026-12-16/sg62/protocol.md) required
no lost detections, a new one and fewer bytes and syntax tree leaves
than the seven archived examples. In
[R296](../../../docs/research/2026-12-16/07-qr-alphabet-test.md) the
alphabet test caught all 23 of the 45 fresh swaps that escaped the
original suite. The seven examples and a compact equivalent caught
seven of those 23 each. The new test removed 199 leaves from the
archived file, below the native 400-leaf minimum. It cost 12 more
bytes than the compact loop. Every added suite missed a change limited
to the pair `00`. Keep this as evidence about single-symbol mappings.
No production adoption or solver qualification follows.

### SG63 · QR ordered pairs · 2026-12-16

**Keep both checks for research.** The
[protocol](../../../docs/research/2026-12-16/sg63/protocol.md)
required both positions to yield new detections, no lost earlier
detections and a complete file smaller than the seven SG61 cases.
In [R297](../../../docs/research/2026-12-16/08-qr-ordered-pairs.md),
the pair check exposed 12 missed first-position substitutions and
11 missed second-position substitutions. The two checks retained all
30 earlier findings. The combined file uses 799 bytes and 228 syntax
tree leaves, 78 leaves more than the alphabet test alone. It uses
2,070 calls on clean code. The native reduction verdict remains
marginal. Separate controls required both checks and a longer segment
escaped them. Test longer segments under fresh budgets before drawing
broader conclusions. No production or solver approval follows.
