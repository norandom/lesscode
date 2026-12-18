# R381 · Fresh Python native and worker receipts

- Written and executed: 2026-12-18 UTC
- Status: bounded current-run capture supported; reader still partial
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#python-current-run)
- Hypothesis: [frozen protocol](uls-python-current-run/protocol.md)
- Type: preregistered

## Decision

A newly extracted more-itertools 10.5.0 distribution produced fresh native discovery and a fresh pytest-xdist worker witness. The R380 reader accepted both with the present source tree and emitted five static proposals and five executed frames. The test passed. The reader still carries `execution-not-current`: it checks bytes but cannot itself verify the external Docker run, mount and process as part of one attempt. This supports data capture and exposes the remaining ordinary-reader requirement; it does not qualify `step check`, `record` or `guard`.

## Hypothesis and falsification

R380 had accepted archived worker evidence. This trial required one fresh native result and one worker test on the same mounted extracted tree, with matching source and test bytes, five selected frames, passing test and partial reader record. A missing witness, hash mismatch, failed test or reader refusal would stop the claim.

## Frozen inputs and method

The verified R347 archive SHA-256 was `5482bfef…`; the frozen R370 discovery binary SHA-256 was `ae3718fb…`. The original source was extracted once. The native command ran once on the extracted root. The R372 [read-only worker plugin](uls-python-runtime-witness/witness_plugin.py) was mounted beside that root in pinned `python:3.12-slim` image `sha256:5b5fe805…`, with 2 CPUs and 1 GiB memory. One `pip` command installed pytest 8.3.4 and pytest-xdist 3.6.1 into disposable scratch, then one `-n 2` selected test ran. The R380 reader ran once on the fresh native, worker and log paths. The exact [run manifest](uls-python-current-run/run.json), [native result](uls-python-current-run/native.json), [worker witness](uls-python-current-run/worker.json), [install/test log](uls-python-current-run/install-test.log.gz) and [reader record](uls-python-current-run/record.json) are retained.

## Evidence and results

The native snapshot was `dc78c4c6…` with five receiver proposals and `complete=false`. The worker saw the original source hash `4933aa2a…`, test hash `25ff3da2…`, and five `more_itertools.more.seekable.relative_seek` frames with counts 2, −2, −2, −10 and 10. Its selected pytest test passed. The reader returned `uls-shared-v2`, `status=partial`, five static and five executed calls, and open `native-incomplete`, `observer-scope-incomplete` and `execution-not-current`. Native and reader stderr were empty.

## Limits and cost

The run manifest shows one source mount and the command sequence, but the current reader does not consume or verify that process identity. Thus its `execution-not-current` obligation is correct despite this trial's external run evidence. The frozen native binary is scratch research apparatus whose focused nextest gate stopped in R370. The reader and worker plugin remain separate research helpers. No source/test code or production caller changed; no whole replacement cost was measured. Scratch peaked at 7,036 KiB, including pip packages, then was removed; retained research files were about 32 KiB before log compression. No production edit or push.

## Tool/spec consequence and next gate

An ordinary current-attempt reader must verify the test process and mount, bind each loaded source/test hash to the native scope and carry that proof through check, record and guard. The feature gate remains **revise**.

## COBESY check

The same-tree capture and exact matching bytes are visible. The unverified handoff between external process evidence and the reader is explicitly open, so the partial result is not promoted to complete execution coverage.
