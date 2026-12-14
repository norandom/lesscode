# Task 173 · Two-sided compiler comparison of stream grouping

[R266](../docs/research/2026-12-14/25-two-sided-stream-grouping.md) filled the baseline gap for the frozen vector implementation. Original and candidate agreed on 441 complete groupings and public outputs. Z3 found no difference through three optional events per side. Three supported edits produced SAT and compiled counterexamples. A changed default and changed closure were refused. Six supported programs reproduced 2,646 public outputs. Three eligible builds passed 5/5 existing tests.

The [spec gate](specs/solver-guided-reduction/prototype-gate.md) remains **revise**. Next, exercise the two-sided compiler criterion through the released step lifecycle, binding the proof to both compiled sources and checking refusal on unsupported and stale inputs. The checker still assumes the frozen compiler structure and recognized library semantics. This task ran on Linux and is committed on local main.

The [receipts](../docs/research/2026-12-14/sg34/receipts.tar.xz) add 6,200 bytes. SHA-256 is `d4d4aa5f3031b476e96a0541b677c06b37fb4a1f99d9968952fdaeea1c1ec105`. Removed the task-owned 204 MiB scratch directory after verifying the archive. Existing lesscode caches and the native target retain their previous uses.
