# R266 · Two-sided compiler evidence for Rust stream grouping

The original vector-map implementation and the paired-string-map candidate produced the same sink keys and text pairs on all 441 concrete inputs. From independently extracted compiler bindings, Z3 found no difference in key presence or text at any projected sink through three events per side, with arbitrary string keys and payloads. Three supported changes were distinguishable both symbolically and in the compiled public caller.

Executed 2026-12-14, 18:23–18:26 UTC on Linux x86-64. The [experiment protocol](sg34/protocol.md) extends [R265](24-compiler-bound-stream-writers.md) to the original code. The comparison uses the R260 frozen Rust specimen, Rust 1.98.1 compiler and Z3 4.8.12.

## What the baseline extractor established

The [vector-map tracer](sg34/vectors.py) follows each vector push to the map entry, event slice, key field and payload field. It follows the reported sink back through iteration over an ordered set, its initial key collection and its extension from the other map. For each reported text it identifies the map lookup at that sink, the empty-string default and the actual compiler closure bound to the call. It checks that the closure dereferences the incoming vector, concatenates its slice and returns the result. The sink, contract lookup and findings vector are linked to the public reporter. The candidate uses [R265's separate tracer](sg33/writers.py).

The baseline tracer checks normal control-flow edges and residual instructions against the archived original function. It therefore assumes the qualified loop structure and compiler lowering. The contents of the traced definitions, the map identities they connect and the called closure bodies come from the current build. This is a fixed-structure prototype for this Rust responsibility.

## Concrete and symbolic results

The panel crossed all 21 histories on each side using sinks x and y, empty or a payload, and lengths zero through two. Grouping differences count changes to the complete key set or either per-key text. Public differences count changes in the full ordered findings relative to the original.

| Compiled program | Grouping differences / 441 | Public differences / 441 | Solver comparison with candidate |
|---|---:|---:|---|
| Original vectors | 0 | 0 | UNSAT |
| Paired-map candidate | 0 | 0 | Comparison reference |
| Renamed original | 0 | 0 | UNSAT |
| Push sink name as candidate payload | 420 | 420 | SAT |
| Extend key set from baseline map a second time | 188 | 110 | SAT |
| Read candidate text from baseline map | 336 | 336 | SAT |
| Use nonempty missing-key default | Unsupported | 188 | Refused before solving |
| Join values with a separator | Unsupported | 168 | Refused before solving |

All 2,646 predicted public outputs matched the six supported programs. Prediction runs the extracted per-sink texts through the frozen original reporter and retains the ordering finding from the unmodified input. This checks grouping independently of differences the reporter may hide. For example, losing a key with empty text on both sides can leave the public findings unchanged. Original, candidate and renamed builds each passed the five existing stream integration tests.

The [SMT comparison](sg34/compare.py) models the baseline by collecting fragments separately for each map and concatenating on lookup. The candidate incrementally appends to tuple slots. The query compares key presence first and compares both texts on present keys. Each SAT result also survived restriction to an input already observed to change the compiled output. The unrestricted runs and those three concrete-witness queries are recorded separately.

## Reproduction and limits

From the repository root, set TRIAL to a new absolute scratch path under the lesscode cache and run `bash docs/research/2026-12-14/sg34/run.sh`. The [driver](sg34/trial.py) builds all eight variants. The [receipts](sg34/receipts.tar.xz) include function and closure MIR, binding traces, public counterexamples, integration-test logs, SMT queries and answers.

The solver bound is three events per side. The compiler model assumes the frozen event field meanings and the semantics of the recognized map, set, vector and string operations. General control flow, the reporter and ordering implementation, and automatic execution by the installed planner remain outside this result. The [prototype gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md) stays **revise**. The next bounded test can put this two-sided criterion through the released step workflow and check that a changed closure, unsupported lowering or stale source cannot reuse a successful proof.
