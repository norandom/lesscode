# R269 · A proposed repair for the stream criterion

**Require the model to account for the complete edited function before its grouping proof can support acceptance.** Also compare the full ordered findings returned by the compiled programs. A confirmed public divergence rejects the edit. An unexplained change leaves the proof obligation open even when every sampled output agrees.

[R268](27-stream-criterion-adoption-decision.md) showed why binding a query to the correct revision is insufficient. The compiler tracer followed the calls it recognized. It could overlook a map mutation between the writes and the read or a modification of the findings after the report call. Both changes generated the clean query.

## Proposed acceptance rule

1. **Fix the observation boundary in the plan.** For this monitor it includes the complete ordered vector of findings returned to the caller, including sink, kind, witness and expected and actual text. Freeze the caller, shared helpers, types, dependencies, compiler and baseline. Changes to these inputs require requalification.
2. **Check the model against the code.** For an admitted transformation, reconstruct the candidate using the extracted operations and an independently reviewed implementation of the surrounding behavior. Compile that reconstruction with the same toolchain. Require agreement with the actual candidate on instructions, types, calls, branch and cleanup edges, and returns. Ignore debug names only. Any unexplained difference withholds solver coverage. Allow ordinary diagnostics to continue.
3. **Run an independent public comparison.** Record the original twice, run the real candidate, compare all observations and replay a differing input in fresh processes. Preserve the smallest observed counterexample for the next repair. Treat a disagreement as a refusal regardless of solver status. A passing finite panel leaves unseen inputs open.
4. **Solve the remaining bounded question.** Only after establishing coverage, compare key presence and both per-sink texts for up to three events per side. The original reporter and ordering call must see equivalent arguments in the same order and the findings must reach the return intact. A solver difference requires investigation and replay. Missing evidence, unknown or timeout cannot satisfy the obligation.
5. **Bind the decision to the attempt.** A production implementation should retain the two revisions, compiler and build inputs, extracted operands, reconstructed compiler output, comparison result, replay corpus and outputs, and solver evidence. Recheck their identity at record and guard. Keep ordinary tests, mutation checks and the whole-replacement size requirement.

## Bounded prototype

The [protocol](sg37/protocol.md) froze the controls. The [research criterion](sg37/criterion.py) uses the exact original Rust specimen and a reviewed paired-map implementation from the R268 archive. It rebuilds the two writer loops from their extracted input, key, payload and destination operands in execution order. It compares the complete Rust MIR function bodies after stripping local debug labels. Reconstructing from the recovered loop order lets a different valid program qualify. The [driver](sg37/trial.py) pins the template, scripts and reference artifacts in the step declaration.

The 441 original pairs cover histories through length two on ordered sinks x and y with empty or a payload. One additional pair uses three candidate events on x. The model check and concrete comparisons run independently so a counterexample remains visible even when the proof is withheld.

## Results and decision

Executed 2026-12-14, 19:02–19:06 UTC, Linux x86-64, Rust 1.98.1, Z3 4.8.12 and lesscode-core 2.5.1. The released CLI refused the previously accepted findings deletion at its eighth check. Only the declaration changed from the archived failing experiment. The base, scoped source files and tests matched the original false acceptance. The clean repair passed all eight checks, record and guard with 1,222 to 1,109 scoped tokens. The added regression pin from R268 was deliberately excluded from this comparison so it could not mask an ineffective criterion. Keep that pin in subsequent protection work.

| Program | Differences on 441 pairs | Extra pair differs | Reconstruction | Grouping query |
|---|---:|---|---|---|
| Clean reduction | 0 | No | Match | UNSAT |
| Local rename | 0 | No | Match | UNSAT |
| Reverse independent writer loops | 0 | No | Match | UNSAT |
| Drop candidate-only key | 56 | No | Refused | Withheld |
| Clear findings after reporting | 314 | No | Refused | Withheld |
| Clear findings at three candidate events | 0 | Yes | Refused | Withheld |
| Append to wrong slot | 294 | Yes | Match | SAT |

Only the clean and previously falsely accepted programs went through the full released workflow. The other five ran the declared command directly. The third-event control exposes a gap in the original panel. The wrong-slot control demonstrates why matching the reconstruction alone cannot qualify an edit. It means the extracted operations describe the program, including a possible defect.

**Proposed scope.** Continue with a narrowly qualified transformation whose surrounding effects can be independently established. Keep the R267-only checker excluded from unattended acceptance. This experiment uses a reviewed paired-map template, a fixed baseline, textual MIR on one compiler and a Python research harness. The comparison covers the target function with frozen shared helpers and build inputs. It cannot certify arbitrary source files, other compiler lowerings, or all public inputs. The CLI currently records command success. Binding detailed proof artifacts at record and guard remains proposed work.

The generalization test should use another responsibility with different effects and an independently defined observation boundary. Freeze unseen edits before selecting the adapter. Require it to reject any uncovered write, call, branch or early return, while admitting at least one valid structural change. Building another per-candidate template would leave general selection unqualified. The [prototype gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md) stays **revise**.

## Reproduction

From the repository root, set TRIAL to a fresh absolute scratch path under the lesscode cache and run `bash docs/research/2026-12-14/sg37/run.sh`. The [archive](sg37/receipts.tar.xz) retains the Git bundle, seven compiler comparisons, available queries, witnesses and CLI verdicts. Extract it and run [audit.py](sg37/audit.py) with the extracted sg37 directory as its argument to compare the archived revisions and test hashes with R268.
