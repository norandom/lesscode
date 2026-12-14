# Task 170 · Source-derived Rust stream updates

[R263](../docs/research/2026-12-14/22-source-derived-stream-fold.md) records the foreground Linux prototype. Five recognized variants matched their generated models on 1,600 public comparisons each. Three solver counterexamples replayed, two unsupported edits were refused, and a deliberately wrong model missed 480 outputs. Original and clean passed all five existing stream tests. Two executions agreed on all queries, answers and panel results.

The [prototype gate](specs/solver-guided-reduction/prototype-gate.md) remains **revise**. The two enclosing source layouts are pinned. The next research question is whether syntax or compiler binding evidence can replace that assumption while retaining fail-closed handling of an altered reader. The installed planner and release have no new capability from this research commit.

The retained [receipt archive](../docs/research/2026-12-14/sg31/receipts.tar.xz) is 1,920 bytes, SHA-256 `9c29b3f24798cbb83170ac464cfacc1c23c4e3aed1c9937a14b4ef5b24fee60b`. The task-owned 204 MiB sg31-task170 directory was disposable. The prior 403 MiB cache and 1.1 GiB native target retain their existing uses. This group is local on main; the hosted green result on the task 169 verification branch applies to that earlier revision.
