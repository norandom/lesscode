# R400 · Compact reader preserved 30 earlier publications

- Written and executed: 2026-12-18 UTC, around 17:03–17:04
- Status: bounded D.2 compatibility replay passed
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#wide-compact-reader-replay)
- Hypothesis: [frozen protocol](uls-wide-reader-replay/protocol.md), following [R342](11-replay-readers.md) and [R365](34-compact-shared-receipt.md)
- Type: preregistered compatibility replay

## Decision

The frozen R397 compact reader preserved R342's record and committed guard decisions for all 30 archived publications under active policy. Its 312 paired commands agreed with the R341 reader on exit code **and output text**: 60 acceptances and 252 refusals. Ledger bytes stayed unchanged and each disposable checkout stayed clean. This extends the compatibility control from R365's six v3 cases to R342's wider history matrix. It does not show migration of every new shared receipt, an original-distribution current attempt or five-language qualification. The feature gate remains **revise**.

## Hypothesis and falsification

The compact receipt overlay could have changed how the ordinary reader handles earlier published histories. Any previously refused condition accepting, accepted condition refusing, ledger change, missing input, changed output or budget exhaustion would defeat the declared compatibility result. None occurred in the bounded replay.

## Frozen inputs and method

The [protocol](uls-wide-reader-replay/protocol.md) froze R342's seven SHA-pinned archives, prior matrix, pinned offline container, two historical binaries and R397 binary SHA-256 `76e89badce3cfa7f25a251a21db476f2ff7ee58fa971af5e112401448dbd5cba`. The [runner](uls-wide-reader-replay/run.sh) verified input digests and reconstructed the disposable histories. A [20-line adapter](uls-wide-reader-replay/prepare.py) added a third reader to R342's unmodified controls in scratch; the [comparison](uls-wide-reader-replay/compare.py) matched each R397 row to the R341 row. No target project test, native build or product edit ran.

## Evidence and limits

The [full matrix](uls-wide-reader-replay/matrix.json), [progress record](uls-wide-reader-replay/progress.json), [decisions](uls-wide-reader-replay/decisions.json), [run log](uls-wide-reader-replay/run.log) and [manifest](uls-wide-reader-replay/manifest.json) retain the 936 total reader results and four output digests. The original R342 old/new assertions also passed. R397 agreed with R341 in all 312 pairs, with zero output differences; 252 R397 cases refused and 60 accepted. The binary pair and archived cases include missing selection, missing or changed counterexample, alternate selection, stale branch and restored publication controls. The 80 lines of replay support remove no maintained product code; whole replacement cost remains unmeasured. The result is a replay of archived receipts under active policy, not a fresh project check or new shared-receipt migration proof.

Scratch peaked at 186,860 KiB below the 450 MiB cap. After manifest capture and owner, path, mount and inactive-process checks, the disposable directory was removed. Home had about 232 GiB free; the lesscode cache returned to 1,655,136 KiB including retained earlier evidence; shared `native/target` stayed 11,485,932 KiB. No push.

## Gate consequence and COBESY check

D.2 historical reader compatibility advances for these 30 histories; D.2 remains open for new compact partial/complete migration, installed guidance and platform checks. No independent language qualification or accepted repair follows from reader compatibility alone. Positive and missing outcomes stay separate.
