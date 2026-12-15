# Solver-guided reduction

Rust implements the engine. [Target coverage](targets.md) includes C, C++, Java, JavaScript, Python, Rust and TypeScript, individually and in mixed projects. No language is the default.

The [proposed operating loop](research-loop.md) connects the ten requirement
sections to one checked edit, a prototype review and separate decisions on
search strategy, target coverage and packaged releases. The
[owner review](research-loop.md#owner-review-after-sg56) approved the
[bounded design](design.md) for Linux x64. The owner approved the [tasks](tasks.md)
on 2026-12-15. The immediate goal is a Rust workflow that runs without Python.

## Current acceptance rule · 2026-12-14

For a required equivalence check, validate the complete effect path, compare
the public outputs of both programs independently and solve the bounded
difference query only for a covered model. A reproduced divergence refuses
the edit. Incomplete coverage blocks acceptance even when sampled outputs
agree. [Requirements §10](requirements.md#10-validate-the-observable-effect-boundary)
and [decision rules](acceptance.md#observable-effect-decisions).

[R269](../../../docs/research/2026-12-14/28-stream-proof-repair-proposal.md)
reversed the R268 false acceptance on the same faulty source and tests.
The [next qualification](prototype-gate.md#effect-coverage-transfer-test)
requires an independent responsibility and a reusable adapter. The
grouping-only criterion remains diagnostic.

## Open work streams · owner direction, 2026-12-14

**Research focus on 2026-12-14.** The compiled AFL and SMT trial
demonstrated six repairs, LibAFL-guided coverage, solver-directed inputs and
concrete replay. The guard trial qualified which observations the corpus
must represent. The owner approved the [design](design.md) on 2026-12-14.
[R251](../../../docs/research/2026-12-14/10-hybrid-reply-search.md) and
[R252](../../../docs/research/2026-12-14/11-hybrid-guard-transfer.md).

| Stream | Current evidence | Next outcome |
| --- | --- | --- |
| 1. C and C++ qualification | Partly complete on Linux. Clang resolved a C++ reference, a compiled C++ caller exercised a zlib C API, and a bounded C integer model produced a witness reproduced by the compiled dictionary-ID path. [Binding trial](sg9.md) and [integer trial](sg10.md) | Derive the modeled operation from source and check it against compiled behavior. Track C and C++ coverage and the crossing between them separately. |
| 2. AFL input generation | The matched-budget transition-feedback pilot ran. Guided LibAFL and the hybrid covered all 35 large cells and found the same six faults. The simple queue reproduced the same proposals. [Comparison protocol](prototype-gate.md#c-native-deployment-and-hybrid-feedback-amendment--2026-12-13) | Test surviving-training-mutant guidance and transfer the observation contract to an independent responsibility before adopting a scheduler. |
| 3. Build and test different code | Follow-on work. The current [snapshot trial](../../../docs/research/2026-12-14/09-snapshot-plan.md) establishes input consistency for one Rust accounting specimen. | Apply the available workflow to different real code. Build the baseline and candidate, run their tests, and report which behavior, solver checks and reduction results reproduce on that code. |

SMT verification was prioritized because an agent can describe a problem as
“solved” without invoking a solver. A claim that SMT ran must identify the
actual solver and version, link the executed query and its result to the
checked revision and bounds, and give the concrete replay for a reported
counterexample. Report missing execution evidence as unverified. Distinguish
a declared solver hook, a verified prototype invocation and an installed
workflow that invokes it automatically. The [ordinary step trial](sg11.md)
records what was demonstrated with a declared criterion.

## Original research questions

Complete the connection between the [corrective port](../../task_75_handover.md)
and an ordinary checked edit. An agent should be able to consolidate a scattered
rule, learn exactly which input breaks a faulty attempt, repair the edit and
show what was checked. The user supplies neither SMT-LIB nor a solver harness.

The [requirements](requirements.md) carry forward the existing contracts.
The [design proposal](design-proposal.md) describes where to connect them.
The [prototype gate](prototype-gate.md) separates three decisions.

1. Can Rust extract a faithful bounded model and use Z3 in the reduction loop?
2. Can mutating inputs find more reproducible differences per budget than
   generating fresh inputs or using solver witnesses alone?
3. Does a Rust crate improve on a small, explicit mutation strategy enough
   to justify the dependency?

A negative result on either generation question leaves solver integration viable.
See [R223](../../../docs/research/2026-12-13/01-solver-guided-reduction.md).

The [native deployment amendment](requirements.md#6-deploy-without-python)
covers installation as well as execution. [R224](../../../docs/research/2026-12-13/02-native-deployment.md)
documents the v2.5.1 gap. The gate now evaluates Rust LibAFL feedback with Z3.

[Agent routing and Windows verification](agent-routing.md) proposes model
and reasoning choices per change, escalation criteria and independent review.

See the [independent acceptance decisions](acceptance.md) for the evidence required from each experiment.

[R253](../../../docs/research/2026-12-14/12-training-mutant-feedback.md) tested training feedback within the coupled generator. Both arms covered all 65 measured transitions while the median search reached 51 of 509 executed prefixes. Transfer to a second responsibility remains open.

## Disposition of the three research streams · 2026-12-14

| Stream | Bounded outcome | Remaining evidence |
| --- | --- | --- |
| C and C++ | [R259](../../../docs/research/2026-12-14/18-compiler-derived-byte-order.md) translated both C macro expansions from the compiler AST, built three libraries and replayed the solver witness through the C++ caller. | LP64 expression subset only. Windows LLP64, portable replacement and production pack remain open. |
| AFL and SMT | [R255](../../../docs/research/2026-12-14/14-stream-training-transfer.md) transferred training feedback to the second responsibility. [R258](../../../docs/research/2026-12-14/17-line-set-paired-search.md) closed the fresh-panel comparison at 56/80 versus 55/80. | Retain the guided control. The tested admission changes missed their adoption threshold. Independent platform replication and regime-wide efficacy are unverified. |
| Different code | [R260](../../../docs/research/2026-12-14/19-different-code-stream-reduction.md) built and tested both versions, reached Z3 through a declared criterion, reduced the whole measured scope, and ran ordinary record and guard. | The candidate qualifies in the extracted specimen. The installed planner still needs automatic model derivation and the product deployment gate remains open. |

[R261](../../../docs/research/2026-12-14/20-win64-byte-order.md) subsequently
replayed the compiler-derived 32-bit unsigned-long case on Windows binaries
under Wine. The native-platform qualification remains separate.

### Native hosted replication · 2026-12-14

[R262](../../../docs/research/2026-12-14/21-native-platform-verification.md) records the platform evidence. Both x64 hosts reproduced the compiler-derived byte-order checks, the 2,640 paired decisions and the 26,584 compiled Rust comparisons. Retain the guided control. Production adoption still requires automatic derivation and deployment evidence.

[R263](../../../docs/research/2026-12-14/22-source-derived-stream-fold.md) derived the per-sink fold from two recognized Rust update loops inside pinned layouts. Three adverse solver inputs changed compiled public outputs. The installed planner, general binding extraction and deployment remain open. The gate stays **revise**.

[R264](../../../docs/research/2026-12-14/23-compiler-bound-stream-reader.md) qualifies the string-pair reader bindings on Rust 1.98.1 MIR. Clean and renamed readers agreed with the original on 169 public inputs; four altered readers were refused and changed compiled findings. Writer semantics, the original vector reader and installed integration remain open. The global gate stays **revise**.

[R265](../../../docs/research/2026-12-14/24-compiler-bound-stream-writers.md) joins both append writers to the paired-map reader using compiler bindings. Six extracted programs matched all 441 public predictions each. The original vector path, general control flow and installed derivation remain open. The global gate stays **revise**.

[R266](../../../docs/research/2026-12-14/25-two-sided-stream-grouping.md) extracted the original vector-map writes, key union, missing defaults and concatenating closures. Its comparison with the independently extracted paired-map candidate agreed on 441 complete groupings and was UNSAT through three events per input side. Three altered bindings yielded replayed differences. Installed integration and general lowering remain open. Global gate **revise**.

[R267](../../../docs/research/2026-12-14/26-released-compiler-criterion.md) executed the revision-bound two-sided compiler criterion through the released Linux step lifecycle. All eight clean checks passed, an unsupported reader failed the criterion, and guard refused stale base and candidate inputs. Native provisioning and automatic selection remain open. Global gate **revise**.

### Adoption decision · 2026-12-14

**Stop unattended acceptance and packaging of the R267 stream grouping criterion in its current form.** [R268](../../../docs/research/2026-12-14/27-stream-criterion-adoption-decision.md) reproduced a complete released CLI false acceptance on 314/441 public inputs. Both challenged programs produced the identical clean query. A generated public-output pin made the CLI refuse the identical faulty source and accept the clean repair. Keep the grouping comparison diagnostic; further release consideration requires coverage of observable effects outside its current instruction slice. The overall gate remains **revise**.
