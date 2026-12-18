# R370 · Corrected native Python receiver edge

- Written and executed: 2026-12-18 UTC
- Status: baseline and adverse controls passed; focused test gate stopped
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#corrected-native-python-edge)
- Hypothesis: [frozen protocol](uls-native-python-edge-2/protocol.md)
- Type: preregistered

## Decision

The corrected native overlay proposed exactly five `test_relative_seek` receiver calls in the pinned full more-itertools distribution. Four adverse copies proposed none, changed source and pyproject snapshots were refused, and all prior baseline discovery fields matched R367. Focused nextest did **not** run: its build lacked two compile-time project files in the disposable source tree, and the compatible target grew beyond the trial's 2 GiB growth cap. This is partial native proposal evidence, not a fully verified integration. The feature gate remains **revise**.

## Hypothesis and falsification

Correcting R369's seed-owner assumption should recover five proposals while preserving legacy and stale behavior. The four R368 adverse variants must remove every proposal. A false proposal, missed site, changed legacy field or stale acceptance would stop the binding claim; focused tests and budget were separate required checks.

## Frozen inputs and method

The [overlay](uls-native-python-edge-2/overlay.diff.gz) changes the owner extraction in R369's scratch native code to use `seed.owner` as the class name. It was built from the current committed native source with the vocabulary include present from the start. The SHA-pinned more-itertools 10.5.0 archive supplied original source and tests. The [control driver](uls-native-python-edge-2/controls.py) made four independent edits, then tested two old-snapshot refusals. The [baseline](uls-native-python-edge-2/baseline.json), [control summary](uls-native-python-edge-2/controls.json) and four raw adverse outputs preserve the decisions. The frozen debug binary is `~/.cache/lesscode/uls-native-python-edge-288-evidence/core`, SHA-256 `ae3718fb6e56f4121ca848eb4e13f1bfe4f9acb9d1c6d6c4a8b1a4c55b54c5a8`.

## Evidence and results

The native baseline reported proposals at `tests/test_more.py` lines 3370, 3372, 3374, 3378 and 3380. `complete=false` and `review_required=true` remained. Each adverse variant—other constructor, receiver reassignment, import alias shadowing and missing star export—returned zero proposals and stayed incomplete. Both stale controls exited 3 with `stale discovery snapshot`. The unchanged baseline's snapshot, all preexisting fields and preexisting lead fields matched R367 exactly.

The focused `cargo nextest run --offline -p lesscode-core -E 'test(discovery)'` build stopped before executing tests because the scratch tree lacked `.kiro/complexity-budgets.json` and `docs/research/2026-12-15/sg56/domain.rs`, which unrelated test targets include at compile time. No correction was made: the compatible target had already grown by 2,330,344 KiB from 2,475,636 to 4,805,980 KiB, exceeding the frozen 2 GiB growth cap. The test gate is unverified, not passed.

## Limits and cost

The overlay adds 51 Rust lines and removes no old code. It uses text checks within parsed syntax nodes and treats a straight-line receiver assignment as a proposal; it does not prove runtime identity or model branching, dynamic rebinding, alias escapes or arbitrary exports. The scratch tree peaked at 169,660 KiB, including its 156 MiB debug binary. The binary was retained separately; the checkout binary was restored by building unchanged checkout source. Compatible target output remains shared and is retained; no active Cargo process was present at the storage check. The new code has not been installed or fully tested, no production dependency changed and no push occurred.

## COBESY check

The five positive proposals, four negative variants, stale and legacy controls and explicit nextest and budget failure are preserved. A new bounded test must supply the compile-time files without resetting this trial's budget, then challenge dynamic and alias cases before a native binding claim can advance.
