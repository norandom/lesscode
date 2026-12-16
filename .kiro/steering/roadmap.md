# Roadmap

## Specs (dependency order)

**Owner priority, 2026-12-16.** Align existing language support before
resuming the experiment stream. This order supersedes the older priority
notes below. Existing qualifications retain their original bounds.

1. [Unified language support](../specs/unified-language-support/brief.md)
   comes first. Align Python, TypeScript, JavaScript, Java and Rust on the
   native Tree-sitter driver, source resolution, observable effects and
   checked changes. Require separate JavaScript evidence. The owner
   approved the requirements on 2026-12-16. The
   [design](../specs/unified-language-support/design.md) is provisional.
   Only validation needed to establish alignment is in scope for this stage.
2. Resume the [experiment stream](../specs/solver-guided-reduction/research-loop.md)
   after qualification of that common workflow. Reassess the open
   questions as a group. The proposed QR follow-up in
   [handover 214](../task_214_handover.md) is deferred.
3. Address [C and C++](../specs/solver-guided-reduction/targets.md#c-and-c-qualification)
   afterwards in a separate extension. Preserve earlier evidence and
   qualify the two languages and their crossing independently.

The [SG56 plan](../specs/solver-guided-reduction/tasks.md) finished at
group 7. The new specification has its own approval sequence.

## Solver-guided reduction · updated 2026-12-15

The [SG56 prototype](../specs/solver-guided-reduction/prototype-gate.md#sg56-decision--2026-12-15)
passed for a bounded Rust trial-threshold comparison on Linux x64. The
owner approved the [revised design](../specs/solver-guided-reduction/design.md).
The [implementation plan](../specs/solver-guided-reduction/tasks.md) has
owner approval. The first qualification uses a reviewed observer, a pinned
local Z3 and one trusted writer. The installed workflow must operate entirely
without Python. Release qualification remains open.

The [port decisions](../corrective-tasks.md#L145) and
[research streams](../specs/solver-guided-reduction/brief.md#open-work-streams--owner-direction-2026-12-14)
retain their own scope. Compare search strategies under matched budgets.
Qualify other targets, including C and C++, separately. Earlier exclusions
below describe their original delivery slices.

## Correction, owner, 2026-11-27: drift hardening is not closed; every model integration iterates, guarded against the endpoint

The wording below that drift hardening "stays closed (R104); only the drift of one model over time is
unmeasured" generalised too far. Closed are two things only. The owner closed the work package on the
language pack and the annotation sites a model writes (2026-11-11). Pack authoring is closed too: packs are
published once and not written again (R104). A frontier reached in those cases does not show that other
places where lesscode uses a model need no iterative process.

Owner's direction the same day: every place where lesscode uses a model gets the iterative loop (propose,
judge, repair; an optimiser around the instruction, bounded and verified). A conditional loop checks that
the model endpoint has not lowered the process: it measures against a reference before and after a run and
counts the endpoint's own failures. When the endpoint has lowered the process, the loop reports it beside
the result, so that validity holds. Open, with the owner:
- hardening of the planned step in which a model proposes a simplification;
- the model seam with GLM or another model behind the tool;
- the annotation sites, which stayed below their target (R85);
- drift of one model over time.

Proposal: [R203](../../docs/research/2026-11-27/04-llm-iteration-and-endpoint-guard.md). Decided by the owner the
same day:
- the guard is an amendment to `model-seam`, and each spec that adds a model integration supplies its own
  task set;
- tolerances come from the measured spread of the unchanged endpoint, with a short check before and after
  each run and a full measurement only when it moves;
- on a breach the run goes on, its results are marked as not valid, and it exits with a code of its own;
- report-set comes first, and its reports of model-driven work show the guard's verdict. The guard's
  requirements and prototype gate follow.

## Next spec, owner, 2026-11-26: a report of several reworks from the tool

After the progress report of 26 November ([R199](../../docs/research/2026-11-26/03-progress-report.md)),
which was put together by hand, the owner wants such a report from the tool: one self-contained JSON
file that holds a set of reworks across projects, drawn by the page inside the binary, with an export
to PDF. Decided by the owner the same day: one format for a set of reworks; the command writes the
JSON and the page, and the page also opens a file; a print layout plus a command that drives an
installed browser headless. Brief, not approved: [report-set](../specs/report-set/brief.md). Earlier
wording, superseded on 2026-11-27 by the correction at the top: "Drift hardening, the second work
package of the driver research, stays closed by the owner (R104); only the drift of one model over
time is unmeasured."

## Next spec, owner, 2026-11-17: state consolidation

The owner wants to find hidden state machines that are spread across files and to consolidate them,
building on the solver approach: an SMT solver checks the consolidated machine against the scattered one
within stated bounds. No proof of equivalence is required or claimed. Brief, not approved:
[state-consolidation](../specs/state-consolidation/brief.md).

The spec `model-simplification` of the same day is superseded: it measured where a field is written,
which is not what the owner meant ([R133](../../docs/research/2026-11-17/20-model-simplification-closed.md)).
Releases 1.2.0 and 2.0.0 are published and stay as they are. The onboarding spec follows after this one.
Earlier entries below record past priorities.

## Next spec, owner, 2026-11-12: the model seam

Adopters must be able to run GLM or another model behind the tool; the language packs are published once
and are not regenerated; the core and the driver stay model agnostic with the fence around a model's
output; an existing model library is used; the preferred solution is horizontal compatibility with an
estimated wait time; the internal endpoint on localhost is included. Discovery brief:
`.kiro/specs/model-seam/brief.md` (not approved). Evidence: R102 (the present model path fails on three
vendors), R103 (prototype on an existing library). Order after it: a spec in which a model proposes a
simplification and the step flow judges it, then the onboarding spec (`.kiro/handover.md`). Slice B stays
closed; today's runs on it (R96 to R101) are recorded under `docs/research/2026-11-12/`. (Amended
2026-11-27: closed for pack authoring only; see the correction at the top.)

## Next question, owner, 2026-11-11

"Is the code healthy and working afterwards; can we support a gradual refactoring step by step, minor
release by minor release?" Discovery brief: `.kiro/specs/gradual-refactoring-steps/brief.md` (not approved;
prototype gate named in it). This replaces "how much smaller" as the leading question after R87.

## Work queue, owner order of 2026-11-10 (do not drop the second item)

1. **Agnostic driver** (`agnostic-annotation-driver`): requirements, design and tasks approved 2026-11-10.
   Task groups 1 to 7 done by 2026-11-11: the driver serves `analyze`, `mutate`, `run` and `admit-pack` for four
   languages, the six text-matching adapter files are deleted, and the specimen results are restated
   ([R75](../../docs/research/2026-11-11/01-specimen-controls-rerun-through-driver.md)). No release contains
   it yet; a release is the owner's decision.
2. **Slice B: hardening against LLM inference drift**: **closed by the owner on 2026-11-11** with the summary
   [docs/reports/slice-b-drift-hardening.md](../../docs/reports/slice-b-drift-hardening.md); unmeasured and named there:
   drift of one model over time. (Amended 2026-11-27: the closure covers the language pack and the
   annotation sites; hardening of every other model integration stays open, see the correction at the top
   and R203.) History follows. (`constraint-guided-compression`, requirements
   Amendment 5; blueprint in `.kiro/task_26_handover.md`). The owner's second priority, explicitly not to be
   forgotten. Started 2026-11-10: the pack-authoring baseline ran on the current endpoint
   ([R68](../../docs/research/2026-11-10/14-slice-b-pack-authoring-drift-baseline.md)): admission 20 of 20, but Rust
   packs differ between runs unnoticed. Rerun with stronger controls
   ([R69](../../docs/research/2026-11-10/15-slice-b-baseline-rerun-stronger-admission.md)): Rust 0 of 5 on the first
   reply, repair works twice in five, Java differs in 3 of 5. Optimisation of the guide with a copied GEPA engine
   (R70 to R74): on Opus every first reply is admitted afterwards, Rust still differs from the hand pack in four
   fixed points, not adopted; on Mistral Large 4 the baseline admits 5 of 20 first replies and optimisation
   finds no improvement. Owner decisions of 2026-11-11: none of the four Rust points goes into the shipped
   pack; the node kind list is tried on both models; the stop for model spend is raised to 40 USD and the
   `MIPROv2` comparison is run. Results of 2026-11-11: the node kind list removes invalid kinds but not the
   admission gap on Mistral, and is not adopted
   ([R78](../../docs/research/2026-11-11/04-slice-b-node-kinds-result.md)); a MIPROv2-style search on Opus
   does not fix Rust admission where GEPA did
   ([R79](../../docs/research/2026-11-11/05-slice-b-miprov2-opus.md)). Annotation-layer baseline run on both models
   ([R83](../../docs/research/2026-11-11/09-slice-b-annotation-baseline.md)): Opus runs agree on 0.69 to 0.92 of their
   sites, three of five Mistral calls give no annotations. Two selection rules over three runs tested
   ([R85](../../docs/research/2026-11-11/11-slice-b-annotation-hardening.md)): the majority of three is more stable
   than one run in four of five files but misses the 0.80 target. Recorded spend about 32.9 of 40 USD.
   Status on 2026-11-11: measured for pack authoring and for annotation, between runs and between models, and
   under two optimisers for pack authoring; not measured: one model over time. Dated next step: the owner
   decides by the next session whether annotations get a hardening (sites named by at least two of three
   runs, or the union), whether drift over time is scheduled, or whether Slice B closes with the finding
   "the mechanical barriers decide soundness; a model's choice decides only how much is tried". Earlier dated step (2026-11-10, at the approval of the driver design): the preregistration of a drift baseline for pack authoring is driver task 2.4 and is due with the handover of driver task group 2. Five authoring runs per language for four languages with the frozen pack guide, current endpoint first, Mistral second; measures are admission rate, repair attempts and identity of the mutants. Running it needs the owner's go.
   Preregistered 2026-11-10 as [R66](../../docs/research/2026-11-10/12-slice-b-pack-authoring-drift-preregistration.md); start condition: driver task group 3 done, guide amendment hashed, owner's go.
   It must have a dated next step before `agnostic-annotation-driver` is reported complete
   (that spec's Requirement 9.6). What it inherits from the driver work:
   - The artefacts to harden are now small and checkable: the language pack a model writes once, admitted by
     deterministic checks, and the optional annotation layer.
   - Baseline to beat (R64): two identical annotation runs agree on 0.60 to 0.94 of their sites; annotation
     validity is 81% to 100%; packs were admitted on the first reply for four languages, so the repair path is
     untested.
   - Method named by the owner: an annotation-guidance process with bounded, verified `MIPROv2`, `GEPA` if
     needed. Opus endpoint now, Mistral later; switching models is itself a drift test.
   - Known endpoint behaviour to design for: one request was refused until its purpose was stated (gate
     Amendment 7).
   - Correction to the task 26 blueprint: its static reward gate assumed `deconvolute analyze`, which had no
     Python implementation; it becomes usable for all four languages only with the native driver.
## Current priority: demonstrate the solution first (2026-11-07)
[Slice](../specs/deconvolution-native-core/slice-proposal.md) and
[gate](../specs/deconvolution-native-core/prototype-gate.md) govern next work.
Requirements unapproved; documentation amendment only. Provisional planning and
authorized disposable prototypes precede unlock; production design/tasks/code do
not. Broader native suite deferred. Existing core has recorded Windows/Linux/macOS
GO in spec.json; older pending-platform statements below are superseded.
Constraint-guided compression is historical, not an active prerequisite.

## Proposed follow-up: constraint-guided compression

Owner backend selection, 2026-11-02: use CodeQL for the first graph/query-driven
research prototype on an eligible specimen. Reuse its database and language
libraries; no separate graph database or mandatory Joern comparison initially.
This selects a research backend without approving the remaining spec phases.

Owner direction, 2026-11-01: the next proposed mechanism is an LLM acting as
constraint modeler across connected code scopes, with solvers and executable
checks challenging candidate representations and feeding counterexamples back
into model revision. Discovery alone is insufficient. See the
[follow-up brief](../specs/constraint-guided-compression/brief.md).
This spec is initialized, not approved for implementation. The exclusions below
still apply to the delivered core; this proposal does not silently reactivate
retired solver or MCP layers. Marginal local deletions remain rejected evidence,
not a demonstration of substantial compression.

## Active delivery scope

Owner decision, 2026-11-01: drop layers first; extend only after demonstrated need.
The product path is the existing agent skill plus a narrow native comparison core
and existing project checks. The Rust design and all 22 tasks are approved and
implemented with independent task review. See [requirements](../specs/capability-compression-core/requirements.md)
and the [implementation proposal](../../docs/reports/native-compression-direction.md).

Current outcome: Windows native workflow verified; fresh ATS, NPU and TypeScript
trials accepted under explicit source targets and adverse controls detected.
The supported Python self-trial is reviewed and adopted: 29 statements and 32
physical lines removed, with paired regression evidence. Full cross-platform
readiness remains pending current Linux/macOS CI results; do not declare the
feature complete from local checks. See [readiness](../specs/capability-compression-core/readiness.md).
Use cargo-nextest for Rust and pytest-xdist for Python via `docs/testing.md`.

1. Replay ATS01 and its negative control with a supplied complete capability scope.
2. Challenge accounting and evidence using NPU01 and rejection fixtures: moved
   helpers, fragmented functions, missing checks and changed source identities.
   After this first working slice, run the self-application maturity gate below.
3. Exercise the same workflow on an unseen capability. The skill inventories
   installed capabilities once per repository snapshot, proposes a concrete
   replacement, and records all attempts, including failures.
4. Establish TypeScript evidence separately. Python evidence does not imply parity.

## Self-application maturity gate

Build and verify the first usable workflow, then use it on a complete Lesscode
capability. This is a maturity/release-claim gate, not a prerequisite to bootstrap
or continue development. Freeze the evaluator, source baseline, scope and checks;
work on an isolated candidate. Require unchanged relevant checks and the existing
project regression suite before adoption. Changes to evaluator logic additionally
need independent expected-result fixtures and an adverse case.

Record the trial and its net implementation change, structural tradeoffs and
behavioral evidence. Adopt only a demonstrated safe improvement. A well-supported
rejection may complete the workflow gate, but is not successful self-compression;
missing evidence leaves the gate open. No mandatory deletion percentage, weakened
tests, feature cuts or repeated refactors merely to obtain a green result.

Use a supported Lesscode capability first (the retained Python implementation is
eligible). Do not add Rust source-analysis support just to unblock this gate;
report native-core coverage separately and do not claim it from Python results.
Formal design/tasks must carry this gate into final validation.

Measure the whole replacement, including helpers, tables and changed callers.
Preserve behavior, APIs, useful types, names and safeguards. Count production,
checks, fixtures and research support separately. No byte/gzip benefit scores,
hardware validation or performance benchmarking. Tests are behavioral evidence,
not a default reduction target.

## Historical specification status

The entries below record earlier decisions. Use the current feature
records, including the later [TypeScript](../specs/typescript-deconvolution-adapter/spec.json),
[Java](../specs/java-deconvolution-unification/spec.json) and
[Rust](../specs/rust-deconvolution-unification/spec.json) audits, and
the [current inventory](../specs/unified-language-support/alignment.md)
when deciding which operations are available today.

- `agnostic-annotation-driver`: initialized 2026-11-10 as the owner's top priority (R56); brief and prototype gate written; gate attempt 1 was revise (R61); attempt 2 the same day met every mechanism row for the rules-as-data form on four languages with model-written packs for the held-out ones (R64); the apparatus ceiling is the open row; no requirements, design or tasks yet. R55 narrowed the dogfood claims below: the porcelain mutation operators are specimen-bound and the hook enforces budgets only.
- `dogfood-self-application`: requirements, design, tasks, and full clean-clone dogfooding validation completed with GO decision on 2026-11-09; verified across 352 native tests (100% pass), CRLF byte preservation in `.gitattributes`, deconvolution porcelain CLI, and intelligent Git pre-push hook integration (R54).
- `rust-deconvolution-unification`: requirements, design, tasks, prototype gate (R52), foreground TDD implementation (6 tasks), and validation completed with GO decision on 2026-11-09; adapter verified across 338 native tests (24 Rust adapter tests) and native lifecycle supervisor candidate (−40.32% lines, −15.66% statements, 100% adverse sensitivity).
- `java-deconvolution-unification`: requirements, design, tasks, prototype gate (R51), foreground TDD implementation (6 tasks), and validation completed with GO decision on 2026-11-09; adapter verified across 314 native tests (24 Java adapter tests) and real specimen `apache/commons-csv` `CSVPrinter.java` candidate (−38.46% lines, −27.68% statements, 100% adverse sensitivity).
- `typescript-deconvolution-adapter`: requirements, design, tasks, prototype gate (R50), foreground TDD implementation (6 tasks), and validation completed with GO decision on 2026-11-09; adapter verified across 290 native tests (20 TypeScript adapter tests) and real specimen `OpenUltraCode` degradation candidate (−43.78% lines, −40.38% statements, 100% adverse sensitivity).
- `native-deconvolution-closure`: requirements, design, tasks, prototype gate (R49), foreground TDD implementation (7 tasks), and validation completed with GO decision on 2026-11-09; substrate closure certified across 270 native tests.
- `state-boundary-deconvolution`: requirements, design, tasks, prototype gate, dual-specimen trials (E5, E6), capability adoption, COBESY synthesis report, and integration validation completed with GO decision on 2026-11-09. All 11 tasks implemented and certified.
- `deconvolution-loop`: requirements, design and tasks approved 2026-11-04; research
  tasks executed through E4 (R26); four R26 amendments proposed, NOT adopted (owner
  ratification pending).
- `deconvolution-native-core`: initialized 2026-11-06; on 2026-11-07 the arbitrated
  fusion plan was drafted into [requirements](../specs/deconvolution-native-core/requirements.md)
  (amendment 2026-11-07, generated, NOT approved) with [gates](../specs/deconvolution-native-core/gates.md),
  [verification](../specs/deconvolution-native-core/verification.md),
  [spikes](../specs/deconvolution-native-core/spikes.md) and the scope guard
  [breath.toml](../specs/deconvolution-native-core/breath.toml); project-level
  [breadth.toml](../breadth.toml), [complexity.md](complexity.md) and
  [../complexity-budgets.json](../complexity-budgets.json) added. Plan-only until the
  pre-kiro owner gate passes; no Rust code.
- `capability-compression-core`: requirements, design and [tasks](../specs/capability-compression-core/tasks.md)
  approved through the explicit task-generation `-y` invocation. Independent task
  graph review passed: all 22 executable tasks in 7 groups are implemented and
  independently reviewed; broader platform validation remains outstanding.
  One native library/CLI, not a port of the Python evaluator.
- `deconvolute-skill`: evolve the existing experimental discovery skill alongside
  that core; no dependency on the broad rule engine or integration platform.

## Removed from the delivery scope

The broad agent-quality-rules platform, generic transactional rewrite engine,
MCP/plugin/hook delivery, separate pattern adviser, autonomous synthesis platform,
and multiple specialized rewrite backends are dropped from the active plan.
They are not queued milestones or prerequisites. Z3 remains research evidence;
there is no solver integration task or extension interface in this slice.

Preserved specs are historical records, not instructions to resume. A later
extension requires an observed unmet need and a new scope/design decision; do
not pre-build adapters, registries or abstractions for these removed layers.
Simple scope-level targets and frozen checks stay in the comparison workflow.

## Retained evidence and implementation

The completed efficiency-baseline and existing Python CLI remain the reference.
Agent-quality-rules has 9/25 tasks marked complete; its remaining plan is retired
from this delivery scope. Preserve existing source and uncommitted work. No public
CLI contract is removed by this roadmap change. Frozen ATS01/NPU01 and rejected
trials remain evidence; two manually selected successes do not establish automatic
candidate discovery efficacy or measured maintenance savings.

Facdrone, ATS and NPU are specimens, not upstream deliverables. Use isolated trial
copies and leave source projects unchanged. Lesscode studies less code with the
same behavior; feature deletion and domain redesign cannot manufacture success.
