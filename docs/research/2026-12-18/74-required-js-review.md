# R405 · Mandatory JavaScript review catches missing edges but exceeds two budgets

- Written 2026-12-18 CET, execution began at 19:26:53. The focused run finished at 19:30:06
- Status is revise for [Group A](../../../.kiro/specs/unified-language-support/prototype-gate.md#production-group-gates)
- Preregistered [H-ULS-333](uls-reviewed-scope/protocol.md) and [migration check](uls-reviewed-scope/migration.md) follow [R320](../2026-12-17/12-shared-review.md)

## Decision

Require an explicit reviewed root and snapshot before JavaScript
analysis, measurement or mutation. The candidate kept the original
four paths stable and located a missing dependency beside executable
code. Reject this implementation for adoption. The Linux suite found
two oversized functions. Preserve these results when comparing the
[revised selector](76-selection-budgets.md).

## Hypothesis and inputs

R320 permitted omission of both review arguments. Require refusal
on omission, stale configuration, an out-of-root source, a parent
package hidden by narrowing, or an ambiguous portable path. Require
distinct JS and TS pack identities on identical bytes, real JS pack
admission and refusal of a weakened pack. Any unexpected acceptance,
legacy difference or failed required check blocks A.

The native tree at 85261a25 matches R318's 9130349 export. The
[replay](uls-reviewed-scope/README.md) uses that clean tree, the R318
grammar SHA and MIT terms, R319 and R320 input archives, their upstream
licenses and exact original comparison outputs. Exclude unrelated
working files. Use the same offline Rust 1.98.1 image and nextest
0.9.152 locally, with the repository's pinned Dagger tools in CI.
The case-manifest check initially requested two missing historical
files. Checking the frozen binary and original script corrected setup
before executing any cases. The revised binary has a separate digest.

## Results

The [archived logs](uls-reviewed-scope/evidence.tar.xz) preserve 60
CLI calls with project tools unavailable. All 16 earlier Python,
TypeScript, Java and Rust statuses and both output streams matched,
including Python discovery v1 and the existing unsupported outcomes.
The independent JS grammar admitted the UUID controls and rejected
the weakened and wrong-language packs. The real source launcher
and emitted bin located the same emitted handler. Both parent and
nested CommonJS conflicts survived narrowing. Removing validate.js
invalidated the snapshot. Fresh review located the missing dependency
on line one. Restoration reproduced the prior analysis. No refused
mutation wrote output.

The first focused batch passed 31 and failed four because it omitted
the toy_check example. Building that example and rerunning unchanged
checks passed all 35. Dagger's full native suite passed 736 of 740
with 31 skipped. The four failures were the frozen ceiling test,
both clean pre-push paths and SG56 source registration. The whole-file
receipt gives inspect 848 syntax leaves and detail 862 against 560.
Neither file was unlisted. There is no budget exception.

The [Linux lane](uls-reviewed-scope/dagger.txt.xz) reached its
15-minute limit at 19:45:06 CET, exit 124. SG56's installed suites
and first fault passed. The literal and two repairs test was still
running after 600 seconds. There was no completed export or enforcement
run. Keep the four failures and the incomplete SG56 result distinct.

## Cost, limits and COBESY check

The experimental delta over R320 added 19 Rust lines and removed one.
The formatted CI candidate including inherited support changes nine
files by +474 and −3 lines. It includes a 35-line pack derived from TS,
a pinned optional grammar with no other lock version change, one test
adjustment and two registrations. The probe and batch add 180 lines.
The dev executable grew from 38,382,928 to 38,388,928 bytes, about
0.016%. The CLI and focused evidence archive is 62,812 bytes.
These are additive costs. The selection rule uses trial environment
inputs and an explicit root. It does not derive a trusted plan, verify
runtime dispatch, establish universal portability or qualify an
installed release.
