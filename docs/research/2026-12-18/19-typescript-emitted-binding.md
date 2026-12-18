# R350 · TypeScript emitted binding

- Written and executed: 2026-12-18 UTC
- Status: baseline verified, control inconclusive
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#typescript-emitted-binding)
- Hypothesis: [frozen protocol](uls-ts-runtime/protocol.md), following [R349](18-full-root-alternatives.md)
- Type: preregistered

## Decision

**Revise.** The pinned TypeScript project compiled and its actual Queue test passed six cases. The loaded CommonJS barrel assigned `Queue` from the emitted Queue module. A changed barrel was emitted and four tests failed, but the control compile exited nonzero after treating prior `dist` declarations as input. That control cannot establish a clean changed-build result. Keep runtime binding provisional.

## Hypothesis and falsification

The original two `dequeue` declarations should remain visible. A clean emitted build should map the actual queue test to Queue, and swapping the barrel to PriorityQueue should change the loaded constructor or observed behavior. An unchanged load or an unsuccessful build invalidates the control claim.

## Frozen inputs and method

The full R347 TypeScript source tarball was extracted into a disposable copy. Its package lock installed 445 packages with `npm ci --ignore-scripts --legacy-peer-deps`; no lockfile or source distribution changed. Node was v26.13.1 and npm v11.20.0. The project's pinned TypeScript compiler ran through `npm run tsc`. The exact Queue test ran through the locked Mocha. A read-only require hook logged loaded module paths and SHA-256 values. The control changed only the source barrel export of Queue to PriorityQueue. [Commands and outputs](uls-ts-runtime/evidence/) are retained. The dirty main checkout was not used as a target.

## Results

The baseline compile exited zero. The actual emitted test imports `../lib/index` and constructs `collections.Queue`. The emitted barrel requires `./Queue` and assigns its default constructor to `exports.Queue`; it separately exports PriorityQueue. The [baseline test log](uls-ts-runtime/evidence/baseline-test.log) records both modules loaded, since the barrel imports both, and six passing Queue cases. The [hash list](uls-ts-runtime/evidence/hashes.txt) binds the emitted files. Loading both modules alone would not prove constructor identity; the emitted assignment supplies the static link.

The second compile exited 1 with `TS5055` errors because prior `dist/*.d.ts` files were included as inputs. TypeScript still emitted a changed barrel. The control hook logged `EXPORT_BINDING queue=false priority=true`, and the test had two passes and four failures, including a changed dequeue order. This is diagnostic evidence only. The failed compile means the changed output cannot count as a clean built control. The hook gained a constructor identity log for the control after the baseline run; this is the one apparatus correction. No further build was run under the frozen two-build budget.

## Limits and next gate

The install and two builds took under the eight-minute budget. Scratch reached 144,912 KiB. No target project dependency was added. A new bounded control must clean `dist` before each compile, retain compiler exit zero and compare emitted identities and test behavior. Java full-root selection and the five-language feature gate remain open. No production task is authorized by this result.

## COBESY check

Both the six passing baseline cases and the failed control compile are visible in raw logs. The test failures are explicitly separated from a qualified control. A clean control can confirm or disprove the proposed binding.
