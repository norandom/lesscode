# R320 · A reviewed root preserved the package conflict

**Carry repository context across operations. Keep its origin open.**
The disposable check retained the parent conflict and identified all
four import forms. A caller could still omit the review altogether.
[Group 238](../../../.kiro/specs/unified-language-support/prototype-gate.md#shared-review)
closes at **revise**.

- Written 2026-12-17 at 19:49 UTC. The build finished at 19:46:38,
  CLI cases at 19:47:08 and the two audits by 19:47:56 that day.
  Preregistered H-ULS-238 after [R319](11-entry-selection.md).
  See [protocol](uls-snapshot/protocol.md), dae5558, e65795e and
  05831f8. A.1–A.3, B.1 and D.2 remain partial.
- The [kit](uls-snapshot/README.md) fixes sources, licences, test
  leads, omissions and oracles by reference to R319. Native tree
  97c161ad77262cb09706a75a78ae4da4fd484e49. The excluded worktree
  digest was 8df2521e8f13e4bdc1f3121c6be24d7f63f3826fd5e0ae065713c71c43b17895.
  The [export patch](uls-snapshot/review.diff.xz) adds an experimental
  inventory command. It walks the selected repository, records roles,
  syntax locations, imports, declarations, direct call spellings and
  candidate paths, and hashes the sorted records. The checks use a
  review root and snapshot supplied through the trial environment.

## Disproof and results

A missed conflict or import, accepted stale review or regression on
the five project slices defeats that claim. The [archive](uls-snapshot/results.tar.xz)
covers 115 invocations. All 20 original CLI results matched. All 36
selection decisions repeated. One location changed from relative to
the scope to relative to the repository. The audit checks both paths.
The inner measurement now reported the same parent as the outer one.
The default, bare, namespace and named import cases withheld a verdict.

The [extra cases](uls-snapshot/extra.py) ran with no project tools
on PATH. In the 11-file v8 slice both validate declarations appear.
The relative import points to src/validate.js and the upstream test
points to src/version.js. These are review leads. The 125-file v11
slice separates the generated launcher from its source. Changing a
manifest invalidated analysis, scope and mutation. Adding a nearer
one invalidated scope. Fresh review preserved its new conflict and
restoration recovered the initial answer. Missing one review input
and exceeding 256 files both stopped the command.

The [Rust tests](uls-snapshot/nextest.txt) passed 13 of 13 after
requiring the exact five shipped names and both fixture names in
the export. The earlier red result remains valid for the unchanged
four-pack test. Two [audits](uls-snapshot/audit.txt) agreed.

## Costs, limits and decision

The build took 61 seconds. The dev binary grew by 122,824 bytes,
0.32% over R319. The patch adds 162 lines including test changes and
deletes four. New scripts and replay add 171 lines. Reused R319
case, run, challenge and wiring scripts total 131 lines plus the
73 earlier runner lines. Scratch reached 831,624 KiB at replay.

The check rebuilds the inventory, assumes immutable files and trusts
the supplied boundary. Both review variables absent still permits
legacy syntax from the working directory. Pattern-based file roles,
a pinned grammar label and import candidates cannot establish
complete discovery, runtime binding or a plan bound to this review.
Require the reviewed plan to supply the expected context independently.
Preserve missing and stale controls through publication. No dependency
adoption, installed support, solver or compression claim follows.

## COBESY check

Compare the earlier and current inner measurement, then the changed
manifest and restored scope independently. Keep the optional review
and the legacy test change visible.
