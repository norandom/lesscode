# R225 · The historical edit misses the whole-scope size threshold

- Written 2026-12-13. Executed 09:51:41–09:52:11 CET.
- SG1 decision **revise**, following [R224](02-native-deployment.md).
  [Frozen protocol](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md)
  at c25a930. No production authorization.

## Decision

The known rewrite is useful as a differential control. It cannot establish
the requested compression at this scope. Stop SG1 before behavioral work.

## Hypothesis and falsification

Removing the shared cell should save at least five production tokens and
1% across the complete four-file boundary. The second prediction failed.

## Frozen inputs and method

Use [frozen inputs](../../../.kiro/specs/solver-guided-reduction/sg1-inputs.txt)
in two git archives. In network-disabled Ubuntu 24.04 x64 run the released
Rust measure-scope on repair, check, measure and the guide adapter together
in each tree. It supplies edges but no tokens. For density concatenate those
files in that order, omitting only the adapter's trailing cfg(test) module
from both token counts. Use the same binary and Rust pack. The concatenation
is for syntax size only. Ignore the density command's separate default limits
for the SG1 decision. Do not sum per-file scores.

## Evidence and results

[Before](sg1/214c2a1.json) and [after](sg1/48010b5.json) each reported
30 functions, 43 edges and 10 module hops. Call occurrences fell from 55 to
54. [Density](sg1/density.json) counted 5,467 and 5,426 production tokens,
41 removed (0.74995%). The 1% minimum required 55. The cell and handoff
disappeared. The test module was present in the raw call inventories.

## Limits and interpretation

No behavioral, solver, Kiro complexity or generator verdict. No local edit
was made to the historical specimen. This is a feasibility rejection only.

## Tool/spec consequence and next gate

Keep the original joint criterion. Assess source lowering independently
under [SG2](../../../.kiro/specs/solver-guided-reduction/sg2.md). A qualifying
whole-responsibility trial is still required.

## COBESY check

One historical pair, frozen before measurement, one failed size prediction.
