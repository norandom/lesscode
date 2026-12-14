# R264 · Rust compiler bindings for the stream reader

Rust's mid-level intermediate representation (MIR) identified which map and tuple fields supplied the reporter's expected and actual text. The check succeeded after renaming five locals and introducing explicit string views. It refused four changed readers, each of which changed the compiled caller's public output. This removes the whole-source layout assumption for the candidate's **reader binding check**.

Completed 2026-12-14, 17:59–18:02 UTC, on Linux x86-64. The [bounded protocol](sg32/protocol.md) follows [R263](22-source-derived-stream-fold.md) and the [solver-guided reduction spec](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md).

## Experiment

The [stream monitor](../../../native/src/stream_monitor.rs) reports divergences through a helper. The [public caller](sg22/main.rs) serializes its ordered findings. R263 recognized source text inside two fixed layouts. Here Cargo compiled the same locked specimen with Rust 1.98.1 and emitted MIR for the library. Each arm also built and executed its own caller. The frozen candidate hash identifies the specimen used by the driver. The [reader checker](sg32/inspect_mir.py) takes only the compiler function body.

Starting at the report call, the checker follows each string argument through dereferencing, borrowing and tuple-field projection to the same iterator item. It follows the iterator to the consumed map and compares that map's compiler local with both writer entry receivers. It checks the sink key, the contract lookup, the findings vector returned by the function, and the normal execution path from item destructuring to the report call. The archived paths include the compiler locals and instructions for independent inspection.

| Compiled variant | Binding result | Public outputs differing from original, of 169 |
|---|---|---:|
| Original vector-map implementation | Outside paired-map reader support | 0 |
| Clean candidate | Expected slot 0, actual slot 1 | 0 |
| Renamed locals and explicit string views | Expected slot 0, actual slot 1 | 0 |
| Swap report arguments | Refused slots 1, 0 | 138 |
| Repeat expected text in both arguments | Refused slots 0, 0 | 138 |
| Trim actual text before reporting | Refused the extra string operation | 78 |
| Consume a separate empty map | Refused the different map binding | 138 |

The panel paired all 13 histories of length zero through two on each side for one ordered sink, using empty text, `a` and space-padded `b`. With a single candidate event carrying `a`, the original reported a content mismatch and the swapped reader reported missing output. Original, clean and renamed builds each passed the five existing integration tests. A second compilation reproduced all seven function bodies and public comparison counts. Initially the separate-map control was refused at a direct constructor. Following zero or more map moves produced the more specific identity check on the repeated run.

## Evidence and limits

The [receipts](sg32/receipts.tar.xz) include the seven MIR bodies, source digests, traces, refusal reasons, concrete witnesses and integration test logs. The [audit](sg32/audit.py) reproduced all seven classifications after removing debug names and renumbering temporary locals. For a fresh build, set TRIAL to a new absolute scratch path under the lesscode cache and run `bash docs/research/2026-12-14/sg32/run.sh` from the repository root.

The result qualifies the candidate reader on this compiler version. The experiment checks the map identity at the two writer calls. It does not derive the writes' input event, payload or destination field, prove the report helper itself, or analyze arbitrary control flow surrounding the slice. The vector-map reader remains unsupported. No new solver, compression, installed-planner or cross-platform claim follows. The next bounded experiment can trace the two writer calls from input iterator to map key, payload and tuple slot, then join those bindings to the qualified reader. The production gate stays **revise**.
