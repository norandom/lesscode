# R348 · Direct bindings and effects on full distributions

**Revise.** The native read-only lead command found one candidate
and one test lead for Python, JavaScript and Rust on full pinned
source distributions. Each result had `complete=false`. The
reported spans expose state operations, but the command does not
establish every binding, ordered runtime effect or relevant file
role. TypeScript's two dequeue declarations and Java's missing
build root remain separate gaps from R347.

H-ULS-266 · [Frozen B-group protocol](uls-binding-full/protocol.md).
Written and executed 2026-12-18 UTC. The [R347 distributions](uls-inventory/dist/SHA256SUMS)
were verified and extracted again. The frozen R346 native binary
ran offline with an absent PATH and no project execution.

## Results and controls

| Target | Declaration and test lead | Source-linked effects | Open interpretation |
| --- | --- | --- | --- |
| Python · relative_seek | more_itertools/more.py 2941, tests/test_more.py | Sets `_index` and calls `self.seek` after a lower-bound calculation | The lead does not prove which `seek` binding executes or resolve aliases and imported helpers. The scope also includes docs/conf.py and setup.py. |
| JavaScript · enqueue | index.js 24, test.js | Writes private head, tail, next and size fields | The ESM test imports index.js directly. The lead does not establish a loaded module digest or distinguish an empty value from an absent node at runtime. |
| Rust · try_push_str | src/array_string.rs 284, tests/tests.rs | Error before writes, then pointer copy and set_len on success | The lead reports a macro-token gap at tests/tests.rs 540. It lists benches in source scope and src/char.rs only as a test despite its product code. Unsafe pointer and feature semantics need observed evidence. |

The [three raw results](uls-binding-full/README.md) include all
snapshot hashes, candidate spans, tests, imports, effects and gaps.
The [six controls](uls-binding-full/controls.json) changed a Python
and Rust test, changed the JavaScript test import and copied each
operation file. All three changed snapshots were rejected as stale.
All three copies produced two candidates and an ambiguous status.
None of these results should be relabeled as a resolved binding.

## Decision and cost

The three lead commands took 0.817, 0.015 and 0.206 seconds. The
trial used 37 new Python lines and a 49,960 KiB disposable copy,
including the retained frozen tool. No new dependency or build.
The whole-tree snapshot catches selected input changes, while
file-role and binding evidence remain incomplete. Continue with
reviewed TypeScript and Java alternatives without treating a
single name match as a binding. The feature gate remains **revise**.
