# R357 · JavaScript original queue test

- Written and executed: 2026-12-18 UTC
- Status: bounded ESM effect control passed
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#javascript-original-queue)
- Hypothesis: [frozen protocol](uls-js-original/protocol.md), following [R348](17-full-distribution-bindings.md)
- Type: preregistered with one apparatus correction

## Decision

The pinned yocto-queue 1.1.1 source distribution's actual AVA test suite passed six cases. Changing only the empty-queue branch's head assignment made five named cases fail, including `.enqueue()`, `.dequeue()`, `.peek()`, `.size` and iteration. An ESM loader recorded the original and changed `index.js` hashes inside the AVA worker. This supports one JavaScript source-to-test effect path. The full feature gate remains **revise**.

## Hypothesis and falsification

The actual test should load this source distribution's ESM `index.js` and reject a missing head write. A different loaded URL, baseline failure, unchanged source hash or passing mutant would reject the claim.

## Frozen inputs and method

The complete SHA-verified R347 yocto-queue source tarball was extracted into a disposable root. The container was `node@sha256:503446c15c6236291222f8192513c2eb56a02a8949cbadf4fe78cce19815c734` with Node 16.20.2. The package's declared AVA dependencies were installed once. Its `.npmrc` disabled lockfile writing, so an offline package-lock-only command generated the [resolved lock](uls-js-original/evidence/package-lock.json) after the baseline run. This was the one apparatus correction and did not install another package. The [ESM loader](uls-js-original/evidence/loader.mjs) recorded the target URL and SHA-256 inside the worker. The only source mutation was `this.#head = node` to `this.#head = undefined` in the empty branch.

## Evidence and results

The [baseline AVA log](uls-js-original/evidence/base-test.log) reports six passes. The [control log](uls-js-original/evidence/control-test.log) reports one pass and five failures; `.enqueue()` returns `undefined` where the test expects the first queued value. The [loader events](uls-js-original/evidence/loader-events.jsonl) record `file:///trial/source/index.js` at SHA-256 `e2b3e45bb9a4bd84915e5e784ba0e24fdc22c2a8ca9c921318e657749adb91f1` for the baseline and `d72204b624ba67a472a5d5373295d356ba7871464602c70e5da6de575c13a116` for the control. The test and package manifest hashes remained unchanged. The lockfile and [correction receipt](uls-js-original/evidence/lock-correction.txt) preserve the resolved dependency set and its creation point.

## Limits and next gate

The install and two AVA runs completed within the six-minute budget. Scratch reached 432,164 KiB before cleanup. The pulled Node image is 282,297,005 bytes and has a recorded digest. This trial checks one head-write fault; it does not resolve absent versus explicit `undefined`, coercion, async order or all receiver bindings. R348's native lead remains incomplete. The generated lock did not exist in the upstream source archive and should not be treated as an upstream dependency guarantee. No project dependency or production file changed, and no push occurred.

## COBESY check

The real AVA cases, loader URL, both source hashes, mutant and observable failures are retained. The dependency-lock correction is visible. A passing mutant or loaded module outside the pinned root would have rejected the claim.
