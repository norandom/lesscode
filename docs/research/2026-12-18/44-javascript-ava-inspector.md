# R375 · Inspector witness inside the original AVA worker

- Written and executed: 2026-12-18 UTC
- Status: bounded AVA worker binding passed
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#javascript-ava-inspector-witness)
- Hypothesis: [frozen protocol](uls-js-ava-inspector/protocol.md)
- Type: preregistered

## Decision

All six original yocto-queue AVA tests passed while an inherited Node Inspector preload observed fourteen `enqueue` method pauses in the AVA worker. That worker parsed `index.js` with the exact SHA-256 of the pinned source file. The parent process armed the same breakpoint but did not parse the target module. This binds an executed JavaScript method frame to the actual test worker on unchanged source bytes, beyond R374's direct scenario. Ordered private writes, native receipt integration and the five-language feature gate remain open; the disposition is **revise**.

## Hypothesis and falsification

An Inspector breakpoint registered before the worker imports the ESM source should witness actual `enqueue` frames with the target script ID and source digest while the six original tests pass. A missing frame, different script URL or bytes, or failing baseline would reject the claim.

## Frozen inputs and method

The R347 yocto-queue 1.1.1 tarball matched its pinned digest. The generated [R357 lockfile](uls-js-original/evidence/package-lock.json) supplied a repeatable `npm ci --ignore-scripts --no-audit --no-fund` install in the pinned Node 16 container. The external 31-line [CommonJS preload](uls-js-ava-inspector/observer.cjs) was registered through `NODE_OPTIONS=--require=/trial/observer.cjs`. It armed a breakpoint by the exact `file:///trial/yocto-queue-1.1.1/index.js` URL before source import, then wrote process IDs, parsed script source hashes and pause sites to an external event file. The project source and test files remained unchanged. The one project command was `./node_modules/.bin/ava test.js`; [input hashes](uls-js-ava-inspector/input-hashes.txt) identify source, test, manifest and generated lock.

## Evidence and results

The [AVA log](uls-js-ava-inspector/ava.log) reports six passes. The [event log](uls-js-ava-inspector/events.jsonl) has two armed processes; process 18 parsed the target source at SHA-256 `e2b3e45b…` and produced fourteen `enqueue` pauses on zero-based line 24, all tied to that same script ID. The [summary](uls-js-ava-inspector/summary.json) validates every pause against the parsed script and the pinned hash. The [install log](uls-js-ava-inspector/install.log.gz) records the one dependency install. The target module was loaded in the AVA worker, not merely read by the observer.

## Limits and cost

The preload is 1,603 bytes, with 4,524 bytes of event, summary, AVA and install logs. Scratch peaked at 277,856 KiB and was removed after evidence copying. The existing pinned Node image was reused; no production dependency changed. Inspector pauses at one method entry do not identify which AVA assertion caused each call, capture private field writes or show async ordering. The generated lock is a research input, not an upstream lock. No native adapter, current-attempt publication, production edit or push.

## COBESY check

The frozen original source and tests, worker process/script identity, fourteen actual frames, passing suite, cost and unobserved effects are explicit. This is a bounded executed JavaScript binding, not complete language qualification.
