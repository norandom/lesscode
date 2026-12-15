# Independent decisions for solver-guided reduction

Owner direction accepted 2026-12-13. This refines the
[requirements](requirements.md) and [prototype policy](../../steering/prototype-first.md).
The [SG56 prototype](prototype-gate.md#sg56-decision--2026-12-15) reached
**proceed** for the reviewed Rust trial thresholds on Linux x64.
Broader capabilities remain unqualified. Direction approval does not certify
a design, authorize production tasks or establish platform support.

## Reduction decision

Owner amendment · 2026-12-13. Apply this decision to one complete
responsibility within the authorized scope.

1. Establish a reproducible baseline. Name the behavior, scope, intended
   simplification and [size objective](#target-relative-usefulness) before editing.
2. Run the existing tests and fault injection on both versions. Compare
   detected and surviving faults to check test sensitivity. Investigate
   new survivors and replay differences. Keep applicable solver checks,
   concrete observations and required controls.
3. Reject a confirmed regression. Repair and rerun against the original
   baseline or discard the change. Withhold acceptance when a required
   check is missing, invalid or inconclusive. Report the limits of coverage.
4. When the checks pass with no observed regression, show the net saving
   across the whole replacement and explain what became simpler, such as a
   duplicated decision removed. Count moved code, new helpers and changed
   callers. If both benefits meet the objective, accept the reduction and
   proceed. Otherwise keep the baseline or report a separately justified
   structural improvement.

[Requirement 5.1](requirements.md#5-enforce-and-ship) still requires matching evidence
for the actual run. Independent registration is optional. Do not start a
separate registration experiment as a condition of accepting a reduction.
Design approval and release qualification are separate decisions.

## Observable effect decisions

Apply [§10](requirements.md#10-validate-the-observable-effect-boundary)
to each required pair. Report coverage, concrete replay and the solver
outcome separately. A confirmed public divergence takes precedence over
missing evidence. Retain every independent failure and the original witness.

| Evidence | Decision |
| --- | --- |
| A public difference reproduces on fresh copies | Refuse the edit. Pin the counterexample and repeat the full check after repair. |
| A write, call, branch, error or return remains unexplained | Withhold the equivalence query and report incomplete coverage. Block acceptance when the claim is required. |
| A baseline is unstable, replay is inconsistent or the model disagrees with its own implementation | Invalidate the affected evidence. Preserve any independently confirmed divergence. |
| The difference query returns SAT | Replay the assignment on both revisions. A mismatch between prediction and replay reopens model validation. |
| A required check is pending, missing, stale, timed out or unknown | Keep the obligation open. Record and guard must refuse acceptance. |
| Coverage and replay pass and the bounded comparison returns UNSAT | Close only the named obligation within its bounds. Require the remaining tests, fault checks and whole-scope benefit before accepting the reduction. |

When another independent check has already refused the edit, preserve its
reason and identify any skipped solver work as pending. The diagnostic
grouping result from R267 cannot close the stream obligation.

## What each result means

| Decision | Required observation | Current evidence |
| --- | --- | --- |
| Extraction and fidelity | Independently lower both versions, retain source links and compare each prediction with fresh execution. Fail the shared-wrong-model control. | [SG6](sg6.md) extracts counter updates in the frozen Rust subset. [SG7](sg7.md) checks attempted calls with a supplied event contract. |
| Solver | A clean control agrees inside recorded bounds. A planted change yields a distinguishing input and the real code reproduces it. Report unknown and timeout separately. | [SG7](sg7.md) used the released command and replayed both faults. See the bounded workflow below. |
| Source mutation | An unchanged baseline passes, a meaningful change survives, a new input reaches it, and an assertion observes its effect. Preserve unbuildable and timed-out cases separately. | [SG5](sg5.md) adds a distinguishing test manually. Integrated protection is open. |
| Input generation | Measure new held-out faults found per matched budget, with reproducible replay, separately from the value of a crate. | [R251](../../../docs/research/2026-12-14/10-hybrid-reply-search.md) ran the typed reply-loop and FIFO/transition controls. The guided hybrid met its coverage target but added no larger-scope detections over guided mutation. The full training-mutant and replication comparisons in [B and C](prototype-gate.md) remain open. |
| Reduction | Preserve behavior and judge the predeclared [target-relative objective](#target-relative-usefulness). Report the entire replacement cost and allow a justified stop. | [SG4](sg4.md) consolidated one rule and removed 35 tokens. Review the new dependency. |
| Deployment | Install and exercise skills, setup, solver and replay without Python on each supported platform. Report every platform individually. | [R224](../../../docs/research/2026-12-13/02-native-deployment.md) identified missing Unix setup features. |

Keep a result for each axis with scope, inputs, revisions, command versions,
evidence and limitations. Distinguish passed, failed, inconclusive, unsupported
and unrun. No weighted score. A confirmed divergence always refuses the edit.
A passing solver check cannot compensate for a smaller-than-required saving.
A missed size target cannot invalidate a reproduced witness. It also cannot
excuse skipping independent generator research.

A production planning decision still requires one end-to-end real responsibility
that passes the applicable [prototype gate](prototype-gate.md). Results from
different specimens cannot be assembled into one passing workflow. A negative
generator comparison excludes the unhelpful strategy. It leaves the bounded
solver result intact. Deployment claims require packaged evidence.

## Shared Rust representation

The adapter supplies typed inputs, observation points, source locations,
initial state, guarded transitions, effects and unsupported constructs. Bind
each side to its own source digest. Retain the operation sequence and concrete
values independently of the model so replay can challenge the extractor.

The solver reads the constraints. The observer records the executed path.
The input scheduler consumes replayable cases, transition feedback and
surviving training mutants. A separate scorer checks held-out faults. The
agent receives a minimized witness plus its original input and revises the
candidate. The native checker owns the verdict. Changing the generator must
leave stored cases replayable.

## Experiment isolation

Freeze three disjoint sets before the first run. Use clean and equivalent
controls for calibration, training mutants for search, and hidden faults
for scoring. Group equivalent fault variants by behavior before splitting.
Hash the sets and keep the scoring manifest outside the generator's working
directory. Every arm receives the same original program, initial corpus,
public input contract and budget. Solver arms may inspect training pairs only.

Save generated inputs before scoring. Replay their ordered prefixes against
held-out variants offline. Never return scoring coverage, mutant locations,
first-hit times or pass/fail results to the scheduler. Derive time to first
detection from generation timestamps and replay outcomes. A budget-expired
search counts as a miss. An infrastructure failure invalidates the affected
pair. Report scoring cost separately. This clarifies B and C for blinded
evaluation. Stop on first hit only during offline scoring of each fault.

## Implementation ownership after the gate

The lead freezes the representation and checks the end-to-end workflow.
Delegate semantic extraction, hybrid verification, workflow integration
and native deployment according to [agent routing](agent-routing.md).
Keep the scoring oracle with an independent reviewer. Assign one owner per
writable path and run concurrent work only after interfaces are agreed.

## Target-relative usefulness

Before editing, identify one observable responsibility and record two boundaries.

- **Target.** Name the specific duplication, handoff, branch family or state
  representation that could disappear. Count its existing cost and name
  what must replace it. Estimate achievable savings as a range if possible.
  The gross size of the old code is only an upper bound.
- **Whole replacement.** Freeze all affected production paths, including
  callers, shared helpers, data tables and adapters. Compare the same
  responsibility before and after, adding every new cost. Report tests,
  tooling, dependencies and unknown coverage separately.

Choose a useful outcome before seeing the candidate result. For example,
replace two independently maintained decisions with one rule while preserving
the public interface and avoiding new indirection. For a size objective state
the expected absolute saving and its share of the replaceable target, with
the reason that saving matters here. Use a numeric minimum only when justified
for this target. Report the absolute and relative whole-scope change alongside
it. Leave percentages undefined for a zero denominator. Do not divide by a
speculative maximum and call the result efficiency.

A smaller whole replacement can support a compression claim after required
checks pass. A simpler state model with flat or increased implementation
size can support a separately declared structural improvement. Disclose the
size cost. Never count that result as a net size saving.

At each iteration compare the next plausible benefit with its added cost,
risk and complexity. When no worthwhile change remains in the reviewed
boundary, keep the current version and report **headroom exhausted for this
target** with the alternatives considered. This is a valid stopping decision.
It proves neither optimality nor successful compression. Missing evidence is
inconclusive. A behavioral regression still rejects the candidate.

The historical five-token and 1% conditions belong to SG1. Preserve original
verdicts. [R228](../../../docs/research/2026-12-13/06-target-relative-usefulness.md)
clarifies which conclusions from SG1 and SG3 carry forward. The native
density command reports its own fixed policy separately. No instruction here
overrides an explicit repository policy or changes a CLI exit code.

[SG8](sg8.md) demonstrates JVM replay on one supplied iterator model. A compiler-valid C++ control failed parsing. Require the [target checks](targets.md) before attributing any operation to a new language.

## SMT workflow update · 2026-12-13

[SG11](sg11.md) closes the explicit step criterion experiment on SG7's
Rust responsibility. [R236](../../../docs/research/2026-12-13/14-step-smt.md)
shows why checking each model separately must accompany pair comparison.
[SG12](sg12.md) demonstrated native scheduling for a fixed Rust case.
[SG13](sg13.md) exercised committed evidence in a second checkout. Neither
trial establishes general adapter support or an installed release.

[R253](../../../docs/research/2026-12-14/12-training-mutant-feedback.md) separates reaching the verdict assignment, changing its cached state and propagating that change to the public adapter record. Keep all three checks when scoring future training objectives. The saturated six-edit panel supplies no positive marginal yield evidence.

[R259](../../../docs/research/2026-12-14/18-compiler-derived-byte-order.md)
adds compiler-derived Linux C semantics with a real C++ replay. [R260](../../../docs/research/2026-12-14/19-different-code-stream-reduction.md)
adds a distinct accepted Rust candidate through a supplied solver criterion.
[R258](../../../docs/research/2026-12-14/17-line-set-paired-search.md)
did not meet the scheduler adoption threshold. These decisions are independent.

### Adoption decision · 2026-12-14

**Stop unattended acceptance and packaging of the R267 stream grouping criterion in its current form.** [R268](../../../docs/research/2026-12-14/27-stream-criterion-adoption-decision.md) reproduced a complete released CLI false acceptance on 314/441 public inputs. Both challenged programs produced the identical clean query. A generated public-output pin made the CLI refuse the identical faulty source and accept the clean repair. Keep the grouping comparison diagnostic; further release consideration requires coverage of observable effects outside its current instruction slice. The overall gate remains **revise**.
