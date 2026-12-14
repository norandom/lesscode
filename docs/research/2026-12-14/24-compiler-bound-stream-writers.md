# R265 · Rust compiler bindings from event writers to the stream reader

On the frozen Rust string-pair candidate, the compiler's mid-level intermediate representation (MIR) identified which input slice, event fields and tuple slot each append used. Both writers updated the same map consumed by the reporter. Renaming locals preserved these bindings. Four deliberately changed writers yielded four distinct binding changes.

Executed 2026-12-14, 18:03–18:05 UTC. This Linux x86-64 experiment follows [R264's reader check](23-compiler-bound-stream-reader.md) and its [handover](../../../.kiro/task_171_handover.md). The [protocol](sg33/protocol.md) specifies the controls and identifies the additional public-output prediction check.

## How the check works

The [JSON caller](sg22/main.rs) invokes the [stream monitor](../../../native/src/stream_monitor.rs) and serializes the full ordered findings. The [research checker](sg33/writers.py) takes only the compiler function body. From each string append, it follows the mutable tuple field through the defaulted map entry to the map and its key. It follows the key and appended text to field projections on the same event, then follows that event through the iterator to its input slice. It joins the map identity to R264's reader and checks the normal path from the iterator's successful result through the append and back to the loop head. The first loop's exit identifies the second loop. Field numbers are interpreted against the frozen StreamEvent definition.

The [driver](sg33/trial.py) exercised 21 histories per side, comprising every sequence of zero, one or two events using ordered sinks x and y and payloads empty or a. Each compiled program processed all 441 pairs. A difference counts one input whose full ordered JSON response differs from the original vector implementation.

| Program | Extracted change or refusal | Differing inputs |
|---|---|---:|
| Original vector implementation | Outside paired-map support; public reference | 0 |
| Clean and renamed candidates | Each input keyed by sink, appending its payload to its own slot | 0 each |
| Candidate writer keys by payload | Key field 1 in place of field 0 | 294 |
| Candidate writer appends sink name | Payload field 0 in place of field 1 | 420 |
| Candidate writer updates baseline slot | Tuple field 0 in place of field 1 | 294 |
| Candidate writer consumes baseline input | Both loops consume input 1 | 336 |
| Update only the first candidate event | Refused additional writer statement | 168 |
| Swap reporter arguments | Refused reader slots 1, 0 | 336 |

## Fidelity and scope

For each recognized writer, the driver computed both per-sink texts from the recovered bindings. It ran those texts through the frozen original reporter and used the original ordering finding for the same unmodified input. This tests the compiler-derived writer/reader binding while keeping independent reporting behavior fixed. All 2,646 predictions matched the compiled public responses across six recognized programs. Recompilation produced identical MIR bodies and public difference counts for all nine arms. Neither input-side labels nor per-edit expected values were supplied to the extractor. The original, clean and renamed builds each ran the five existing integration tests.

The [receipts](sg33/receipts.tar.xz) contain the nine emitted function bodies, extracted paths, refusals, test logs and concrete public counterexamples. To reproduce, set TRIAL to a new absolute scratch directory under the lesscode cache and run `bash docs/research/2026-12-14/sg33/run.sh` from the repository root. The build reuses the locked R260 specimen and Rust 1.98.1 container.

The result covers the two append loops and paired-map reader on this compiler version. It supplies no semantic extraction for the original vector accumulation and concatenation. Conditional writes, arbitrary surrounding control flow, and deriving semantics in the installed planner remain open. No new compression or deployment decision follows. The [prototype gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md) stays **revise**.
