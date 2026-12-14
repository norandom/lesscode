# R267 · Released step checks a two-sided compiler proof

The released Linux lesscode-core 2.5.1 CLI accepted and recorded the stream reduction from 1,222 to 1,109 scoped tokens using a freshly compiled, two-sided grouping criterion. An equivalent candidate outside the extractor's supported Rust lowering passed the first seven ordinary checks and was refused at the eighth, the declared criterion. In a fresh clone, moving only the baseline ref invalidated the accepted record. Changing only the scoped candidate source also invalidated it.

Executed 2026-12-14, 18:27–18:30 UTC, on Linux x86-64. The [protocol](sg35/protocol.md) applies [R266's two-sided extraction](25-two-sided-stream-grouping.md) in the released [R260 step lifecycle](19-different-code-stream-reduction.md).

## Scope and method

The released Rust CLI runs the declaration's command in a copy of the proposed step. The [research criterion](sg35/criterion.py) resolves the declared base and branch to commit IDs in the disposable specimen repository and checks the worker's declaration and candidate files against the proposed revision. For each revision it materializes Cargo.toml, Cargo.lock, the library entry point, JSON caller and stream module directly from Git. It checks the fixed build inputs and the module prefix containing the shared types and helpers. Rust 1.98.1 emits fresh MIR separately for both trees. The vector and paired-map tracers recover the grouping behavior, then Z3 4.8.12 compares presence and both per-sink texts through three events per side.

The [lifecycle driver](sg35/lifecycle.py) pins the external Python scripts, reference MIR and build-input manifest by SHA-256 in the declaration. Each invocation writes to a new evidence directory. The receipt includes revision IDs, source hashes and hashes of the full MIR, retained MIR slices and query where generated. The experiment used the released planner on the original specimen before declaring the criterion. Selection and provisioning of the research criterion were manual.

## Results

| Entry point | Case | Observed outcome |
|---|---|---|
| Released plan and check | Original vector map against clean paired map | Plan complete. All eight checks passed, including tests, planted faults and the UNSAT criterion. The measured scope went from 1,009 to 906 nodes. |
| Released record and guard | Accepted check | Record succeeded. Guard accepted the committed evidence locally and in a fresh clone. |
| Released check | Equivalent reader uses explicit String::as_str | First seven checks passed. The compiler extractor refused the new call before solving. The released verdict named the failed criterion. |
| Released guard | Candidate source changed after recording | Refused and named the stream module. |
| Released guard | Only the base ref moved in the fresh clone | Refused the new base for the identical recorded step revision. |
| Declared command directly | Candidate writes its text to the baseline tuple field | Both sides compiled. Z3 returned SAT and the criterion exited unsuccessfully. |
| Declared command directly | Committed base closure uses an empty separator join | Refused the changed closure computation before solver invocation. |
| Declared command directly | Uncommitted candidate bytes differ from the selected commit | Refused the worker-to-revision mismatch. |
| Declared command directly | A pinned research input acquired an extra newline | The declaration's digest check exited unsuccessfully before launching the proof. |

The full CLI checks and direct-command controls have different evidence. The [verification script](sg35/verify.py) rebuilt the accepted and adverse queries from retained compiler output, checked their input hashes against Git blobs and reproduced both solver answers. It matched the CLI verdict, criterion evidence and ledger to the same candidate revision and verified the specimen Git bundle.

## Reproduction and limits

From the repository root, set TRIAL to a fresh absolute scratch directory under the lesscode cache and run `bash docs/research/2026-12-14/sg35/run.sh`. The [receipt archive](sg35/receipts.tar.xz) retains the Git history, declaration, plan, test logs, measured scopes, verdicts, ledger, source snapshots, compiler slices, queries, proof receipts and guard logs.

Guard checks recorded revision inputs. The fresh compilation and solver execution happen during check. The CLI records the criterion command and its result; the detailed compiler proof is retained by the research harness. The criterion requires the external Python harness, compiler, solver, pinned fixture, shared repository and frozen compiler structure. This qualification covers Linux x86-64. The earlier hosted runs used the previous supplied-model criterion. The [prototype gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md) stays **revise**. Native provisioning and automatic selection of this compiler-derived criterion remain open.

### Dated amendment · 2026-12-14

[R268](27-stream-criterion-adoption-decision.md) supersedes the proposed move toward automatic selection and provisioning of this checker. The released workflow accepted a different source that dropped public findings on 314 of 441 inputs. Preserve the clean R267 result and restrict this criterion to a grouping diagnostic.
