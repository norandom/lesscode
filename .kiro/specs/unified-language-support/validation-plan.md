# Group A · Existing command paths and gaps

**Executed 2026-12-16.** This is the first feasibility group in the
[gate](prototype-gate.md#sequence-for-review). The question is whether
the installed commands already expose consistent language selection,
scope and evidence for the proposed [design](design.md). Establish the
smallest missing integration before choosing a dependency or building a
resolver. This inventory cannot qualify bindings, effects or production
delivery.

## Freeze before selecting changes

Start from one identified main revision in a disposable copy. Verify
the build from the locked native crate, binary hash, grammar features,
pack identities, environment, toolchain and fixture licences. Record
the file inventory and expected outcomes before invoking the probes.
The [earlier CLI check](../../../docs/research/2026-12-16/09-language-support-inventory.md)
did not establish a build revision. Do not use its binary as the
reference for this group.

Proposed limits for this inventory are one Linux x64 build reused
throughout, 45 minutes total, 10 minutes for the build, 30 seconds per
read-only probe and 4 GiB additional scratch. Keep the existing
[storage rules](../../../AGENTS.md). Use at most 100 source and test
files per target and 150 command invocations. These are engineering
limits for the inventory only. Reconcile them with the actual selected
inputs before freezing the run. Do not increase limits after seeing
outcomes.

## Work through the checks together

| Check | Evidence to collect | What changes the decision |
| --- | --- | --- |
| A1. Inventory | Trace grammar features, registry, CLI aliases, discovery entry points, run configuration, checked-step selection and report labels for all five targets. Preserve source locations. | Identify every place that can disagree about a language. Distinguish stale documentation and unreachable adapters from executed paths. |
| A2. Existing positives | Select one real multi-file responsibility per language with an entry point, helper, visible result and relevant test. Freeze source and test populations separately. Exercise available analysis, scope measurement and discovery from a function. | A known supported path that fails needs a reproducible explanation before migration. Unavailable capabilities remain explicit gaps. |
| A3. Ambiguity and dialects | Challenge aliases, one unsupported language, identical JavaScript and TypeScript source, JSX and TSX, declaration files, nested package modes, competing names and a stale snapshot. Include a truncated population and a file that cannot parse. | A silent fallback, omitted required file or stale success blocks the affected selection path. Keep the reproducer. |
| A4. Reconciliation | Compare the output matrix, prior fixtures, public documentation and installed guidance. Repeat the clean controls and compare semantic fields with stable identities. | Name the smallest change that removes a duplicate or conflicting decision. If no such change is needed, retain the current path. |

Select real code for A2 from reviewed local sources or licensed pinned
archives. A small syntax control in A3 can isolate a parser difference.
It cannot replace A2. If a target is missing, publish the available
rows and keep the missing row open. Do not run project commands as a
side effect of discovery. Inspect configuration and build metadata as
data. Keep mutation or project execution evidence from other runs
explicitly separate.

## Review at the group boundary

Record one row for each component, dialect and operation. Include the
binary, pack and file digests, expected and actual selection, exit
status, diagnostics, omitted population, evidence path and disposition.
A documented refusal is a valid negative control. It does not count
as support for the refused operation.

**Exit to the next feasibility group** when the current matrix is
reproducible, each mismatch has a bounded disposition, and the next
binding and effect question has a concrete real-code path. Record
remaining gaps, expected removed work, added dependencies and costs.
A false acceptance requires isolation and a changed hypothesis before
retesting. On exhaustion, retain the failed or unrun rows. Write a
dated research entry, link the evidence back to the gate and update
the research index. Review the group as a whole before handing over.

The subsequent groups require their own frozen cases, numeric limits
and cost targets. In particular, group B must demonstrate the minimum
cross-file binding and pre-error state change in requirements 9.6–9.7.
A successful inventory alone cannot pass the feasibility gate.

## Group review · 2026-12-16

The [frozen protocol](../../../docs/research/2026-12-16/uls-a/protocol.md)
kept the proposed limits. A1 traced dispatch and help. A2 attempted
scope measurement on five real slices. A3 challenged selection, ambiguity, narrowed roots and
stale inputs. A4 repeated all 20 real commands and checked the evidence
against the earlier fixtures, documentation and installed guidance.
See the [85 observations](../../../docs/research/2026-12-16/uls-a/matrix.tsv)
and [R299](../../../docs/research/2026-12-16/10-language-alignment-inventory.md)
for the exact mismatches, costs, replay and remaining gaps. The original
predictions are preserved, including the incorrect discovery error code.

Close A1–A4 as inventory work. The next hypothesis concerns separate
binding and effect evidence. Freeze a new bounded protocol before B.
Keep the TypeScript export refusal and the two mixed candidates as
regressions to check before migration.
