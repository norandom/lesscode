# Task 132 · Rust transition extraction and native bounded replay

2026-12-13 after [131](task_131_handover.md). [R231](../docs/research/2026-12-13/09-source-transitions.md)
used source-derived counter updates and automatic targets with v2.5.1.
Counters missed 45 real differences. [R232](../docs/research/2026-12-13/10-attempted-requests.md)
added attempted requests and matched all 6,825 arm results and all divergent
sets. The supplied event semantics and specimen-specific harness remain.
Review was inline. The overall prototype is still revise. Next demonstrate
receipt enforcement in the ordinary checked step and test transfer. Production
code, Windows qualification and LibAFL evaluation remain untouched.

Linux workspace had 268 GiB free before setup. No D: mount. Retained existing
1.1 GiB native target. Reused the isolated /tmp/lc132.wCAuZu/target for the
two Rust trials. Removed the container and 1.2 GiB disposable directory after
verification. Kept around 120 KiB of compact evidence and source in sg6 and
sg7 under the research date. No live model calls.
