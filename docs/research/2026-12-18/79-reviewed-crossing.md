# R410 · Changed requests detected, missing-handler diagnostic changed

- Written 2026-12-18 at 19:52 CET, executed 19:50:44–19:51:33
- Status is revise for [D.1](../../../.kiro/specs/unified-language-support/prototype-gate.md#production-group-gates)
- Preregistered [H-ULS-338](uls-reviewed-crossing/protocol.md) follows [R407](76-selection-budgets.md) and [R323](../2026-12-17/15-compensating-edits.md)

## Decision

The R407 selector preserved detection of a changed request hidden
behind equal answers. All six analyses from inside the emitted bin
directory refused a missing review. The unchanged historical audit
failed on the missing receiver's reason. Keep the integrated release
claim open.

## Hypothesis and inputs

Require R323's full comparisons under the new mandatory review
mechanism and refusal when narrowing omits that review. Retain the
MIT uuid 11.0.5 sources and the R323 pinned Node, compiler, compiler
settings, test inputs, transformation, observer and UUID oracle.
Use 85261a25 plus the [R407 delta](uls-scope-limits/revised.diff.xz),
excluding working edits. A changed answer, wrong load, successful
unreviewed analysis or unavailable adverse control defeats parity.

## Evidence and disproof

The [results](uls-reviewed-crossing/results.tar.xz) include all
94 original calls, six extra negative commands and both audits.
The original audit verified the five executable arms, including the
restored build and stale emit. The independent [comparison](uls-reviewed-crossing/narrow.py)
verified that the source launcher, emitted launcher, TypeScript handler
and emitted handler all changed. On all four requests the loaded
handler matched the manifest, the received name differed and the
downstream call, result and exit agreed. Reviewing the six bins
without a snapshot returned exit 3 before output.

The original audit then rejected the sixth arm's reason at line 34.
It expected `unverified module crossing`. The current analysis
returned `missing reviewed dependency` for `../uuid-bin.js` with
target `missing` and exit 1. The raw missing-arm logs show 19 isolated
suite passes and a real ERR_MODULE_NOT_FOUND on invocation. The
audit stopped before the subsequent assertions for that arm. Keep
the failure visible. No oracle edit or second trial was performed.

## Replay and cost

At the checkout root set V to a fresh absolute lesscode-owned directory.
Use the [R323 runner](../2026-12-17/uls-crossing/README.md) with its
SHA-pinned image. The [setup](uls-reviewed-crossing/setup.sh) requires
the retained R407 binary. Run the independent comparison even when
the historical audit returns 1 for the recorded reason.

```bash
export V
X=$PWD/docs/research/2026-12-18/uls-reviewed-crossing
P=$PWD/docs/research/2026-12-17/uls-receivers
bash "$X/setup.sh"
cp "$X/narrow.py" "$V/kit/"
trial(){ W="$V" K="$V/kit" bash "$P/run.sh" "$@"; }
trial timeout 330 python3 -Bu /kit/cross.py
trial python3 -Bu /kit/audit.py
trial python3 -Bu /kit/narrow.py
```

The two new scripts add 46 lines. The inherited controller, audit
and probe total 207 lines, plus the frozen dependency setup. Raw
records occupy 1,546,086 bytes. The archive adds 23,624 bytes.
The 223,928 KiB scratch tree was removed. No product dependency changed.

## Limits and COBESY check

This is a reviewed research crossing. The observer remains external
to native check and publication. Preserve the refusal and the missing
target's location when specifying reason compatibility. The earlier
reason belongs to a provisional JS candidate. The four installed
language paths have separate compatibility evidence.
