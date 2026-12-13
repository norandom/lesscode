# Task 134 · Java transfer and C/C++ feasibility

2026-12-13 after [133](task_133_handover.md). [SG8](specs/solver-guided-reduction/sg8.md)
frozen at 1de64ad. [R233](../docs/research/2026-12-13/11-java-iterator-transfer.md)
records 363 matching JVM histories, compiler controls and two failed raw
syntax probes. [Target scope](specs/solver-guided-reduction/targets.md)
now includes C and C++. No shipped pack changes. Review inline.
Overall revise. Next evaluate compiler-backed binding and source mapping,
including the rejected GoogleTest declaration and a mixed C API boundary.
Ordinary step integration, Windows and mutation evaluation remain open.

Linux, no D: mount. Started with 267 GiB free and 1.1 GiB existing
native/target retained for reuse. Removed the isolated 1.5 GiB
/tmp/lc133j.uCzP5q and lc134 container. Retained shared Docker images
and 72 KiB sg8 research artifacts for reproducibility. Local commits only.
