# Task 172 · Compiler-bound stream writers

[R265](../docs/research/2026-12-14/24-compiler-bound-stream-writers.md) followed each event slice, map key, payload and writer slot to the map consumed by the qualified reader. Four changed bindings produced public differences. Conditional updates and a swapped reader were refused. On six recognized programs the extracted bindings predicted all 2,646 public outputs, with the original reporter and ordering behavior supplied. Original, clean and renamed builds each passed the five stream integration tests.

The [spec gate](specs/solver-guided-reduction/prototype-gate.md) stays **revise**. The next research question is whether compiler output can independently identify the original vector-map writes, key union, missing-key default and concatenating readers. That would supply the missing baseline for a two-sided comparison. The installed planner still has no new capability. This task is local on main and ran on Linux x86-64.

The [receipt archive](../docs/research/2026-12-14/sg33/receipts.tar.xz) retains 5,320 bytes, SHA-256 `6359f232cc368bb43a8889550707bf014e00fe63cd9e42eb963dc0a91699d031`. Removed the task-owned 201 MiB scratch directory after archive verification. The existing lesscode cache and native Cargo target retain their previous uses.
