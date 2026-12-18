# R415 · Group A preserves production reader behavior on 30 research histories

- Written 2026-12-18 at 21:56 CET. Executed 21:55:27–21:55:55 CET.
- Preregistered [H-ULS-344](uls-group-a-readers/protocol.md) follows [R400](69-wide-compact-reader-replay.md).
- [D.2](../../../.kiro/specs/unified-language-support/prototype-gate.md#production-group-gates) criteria 8.3–8.4 and 9.4. Production parity passed. Research policy compatibility failed.

## Decision and hypothesis

Production exits and text should be identical before and after the
structural changes. Also compare with the historical prototype policy.
Any disagreement defeats the affected claim. No ordinary support for
the archived research format can be claimed.

## Inputs and method

[Run script](uls-group-a-readers/run.sh) and [comparison](uls-group-a-readers/compare.py)
use the seven SHA-verified archives and pinned offline R342 container.
From the checkout root set W to a new scratch path under ~/.cache/lesscode,
BASE and AFTER to the two absolute binary paths in the protocol, then
run the script under a 300-second timeout. The pre-A and 4f8f4934 Linux
debug builds used Rust 1.98.1. Preserve every original ledger, checkout
check and operation. Compare observed exits and messages separately
against each other and R400's R341 reference after collecting all rows.

## Results and limits

[All 624 commands](uls-group-a-readers/results.tar.xz) returned 3 on
the unsupported observation_v1 declaration. Both production versions
agreed in all 312 pairs. All ledger bytes and clean checkouts survived.
R341 had 60 successful operations and 252 policy refusals. The first
difference was R331's Python fresh guard. R341 reported a missing
selected observation while production rejected the declaration before
looking for one. The earlier prototypes remain valid evidence about
their own readers. Treating bad input as enforcement of their policy
would misstate every case.

One invocation, 129,888 KiB scratch removed, 67 new lines and 2,829
bytes of support, 3,852 bytes archived. No build, solver, project
test or apparatus correction. Use the same matrix on a candidate
that implements the approved publication contract. No production
parser or policy was altered to make this comparison pass.
