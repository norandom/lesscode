# Task 171 · Compiler-bound stream reader

[R264](../docs/research/2026-12-14/23-compiler-bound-stream-reader.md) uses compiler MIR to recover the candidate reader's tuple fields and originating map. Clean and renamed readers matched all 169 original outputs. Swapped, duplicated, trimmed and separate-map readers were refused and each changed public outputs. Three eligible builds passed 5/5 existing tests. The audit repeated classifications after removing debug names and renumbering locals.

The [spec gate](specs/solver-guided-reduction/prototype-gate.md) stays **revise**. Next, trace the writer receivers, event key and payload, and destination slot from compiler bindings and join them to the qualified reader. The original vector reader and installed planner remain open. This task ran locally on Linux and is committed on local main.

The [archive](../docs/research/2026-12-14/sg32/receipts.tar.xz) adds 4,900 bytes of evidence. Its SHA-256 is `bccd4300ec7517da5e92b1099526facbd80f5c357a86b1c225206b8b4f0f6dde`. The 201 MiB task-owned work directory was disposable. The existing lesscode cache and native Cargo target retain their previous uses.
