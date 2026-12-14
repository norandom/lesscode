# Task 162 · Independent stream-comparison panel

[R254](../docs/research/2026-12-14/13-stream-panel-qualification.md) qualified
four held-out functional edits in the exported Rust stream monitor at
740311d. Seven compiled variants each passed five ordinary tests. Across
20 uniform batches of 64 comparisons the median yield was two edits.
A deterministic offline repeat reproduced the qualification receipt.

Next group starts from the [frozen protocol](../docs/research/2026-12-14/sg22/protocol.md).
Build a clean-only guided control and a candidate-only-sink training arm.
Pin the target-specific model and scheduling rule before search, isolate
held-out labels from generation, charge every execution, and replay sealed
streams on the full panel. Uniform qualification alone establishes no hybrid
advantage. Design approved, prototype gate revise, production tasks ungenerated.
C/C++ and different-code evaluation remain separate open streams.

Foreground qualification reused a single Cargo target. Removed the task-owned
104 MiB directory at ~/.cache/lesscode/sg22-task162 after verifying receipts
and checking active container mounts. Retained approximately 19 KiB of new
report, protocol, logs and experiment inputs. Existing native/target (1.1 GiB)
and ~/.cache/lesscode (403 MiB) retain their previous uses. Volume free space
247 GiB. One local research commit on main. Hosted CI pending push. Earlier
unrelated edits and untracked handovers remain in place.
