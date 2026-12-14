# R263 · Deriving the bounded stream fold from Rust updates

The extractor read each supported edit and generated a distinguishing input for all three behavior-changing updates. Each input changed the compiled monitor's public JSON response. A follow-up panel matched every generated model to its compiled program on 1,600 single-sink history pairs per program. Applying the clean model to the right-prepend binary produced 480 mismatches.

Completed on Linux on 2026-12-14, 17:24–17:32 UTC. This bounded prototype follows [R260](19-different-code-stream-reduction.md) and its [hosted replication](21-native-platform-verification.md). The [protocol](sg31/protocol.md) records the initial falsification criteria and identifies the later fidelity panel separately.

## Scope and method

The [Rust monitor](../../../native/src/stream_monitor.rs) groups incoming events by sink and passes accumulated text to the divergence reporter. The [JSON caller](sg22/main.rs) serializes the full ordered findings. The earlier criterion chose between two supplied formulas using the candidate's digest. Here the [extractor](sg31/derive.py) reads two update loops, recognizes the input collection, map or tuple slot, and payload operation, then emits their projected behavior. Two hash-pinned reference modules supply the enclosing layouts. A change to a declaration, final reader or helper causes refusal. The hashes authenticate the references. The edited loop operands determine the emitted formula.

The solver compares one projected sink, independent key presence and arbitrary strings in up to three event positions per input. The public witness query restricts payloads to a and b. The original, clean and three edited programs were compiled with the locked SG28 specimen in Rust 1.98.1. Z3 4.8.12 supplied the witnesses. The five existing integration tests passed on both original and clean. The public caller and Rust library scope are unchanged from R260. Python and the shell wrapper are research apparatus. This trial measures extraction fidelity and claims no further code reduction.

## Outcomes

| Program or control | Extraction and solver outcome | Public execution |
|---|---|---|
| Original and clean replacement | Both comparisons UNSAT within the bound | Both matched all 1,600 predictions |
| Prepend on baseline side | SAT, baseline payloads b, a, a | Changed expected text from baa to aab |
| Prepend on candidate side | SAT, candidate payloads b, a, a | Changed actual text from baa to aab |
| Write candidate text to baseline slot | SAT, one candidate event carrying b | Output changed from content mismatch to missing |
| Insert at byte index one | Refused unsupported operation | No solver verdict |
| Reverse comparison in the reporting helper | Refused changed enclosing source | No solver verdict |

All three supported adverse models also matched their own binaries on every panel input. The [panel](sg31/panel.py) evaluates the generated terms in Z3, passes the predicted text through the original public reporter, and compares its full output with the actual binary. Its finite alphabet includes an empty payload. The presence term is also checked directly against the input history. The wrong-model control checks that the public comparisons can detect a misderived update. The [receipts](sg31/receipts.tar.xz) include the SMT queries, answers, exact public witnesses, test logs and panel counts. A second execution reproduced the queries, answers and panel counts byte for byte.

## Reproduction and limits

From the repository root, set TRIAL to a fresh absolute directory under the lesscode cache and run `bash docs/research/2026-12-14/sg31/run.sh`. The [driver](sg31/trial.py) uses the frozen R260 original and clean source hashes. Its preparatory steps reuse the SG28 package and container checks.

The model assumes the semantics of vector push followed by concatenation, string append and prepend, and the two audited enclosing layouts. A text recognizer handles precisely those loops. It does not derive Rust types, library semantics, general map iteration, or the unchanged reporter. The public panel exercises one ordered sink; earlier multi-sink replay remains separate evidence. The [spec gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md) stays at **revise**. The next question is whether a Rust syntax or compiler representation can establish the enclosing bindings and reject changed readers without relying on whole-layout identity.
