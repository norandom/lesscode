# Task 126 · Native setup and hybrid feedback requirements

2026-12-13, following [125](task_125_handover.md). [R224](../docs/research/2026-12-13/02-native-deployment.md)
reproduced the Python dependency for skills and model setup on Ubuntu.
[Requirements §§6–7](specs/solver-guided-reduction/requirements.md) and
[gate C](specs/solver-guided-reduction/prototype-gate.md) cover native Rust
deployment and a LibAFL comparison. No runtime changes, solver trial or
dependency adoption. Requirements review remains open.

No D: mount, 270 GiB workspace free, 1.1 GiB existing native target retained.
Both disposable containers removed automatically. No new build cache.
