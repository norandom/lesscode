# R373 · Join native Python scope and executed calls

- Written and executed: 2026-12-18 UTC
- Status: bounded partial evidence join passed; ordinary publication open
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#python-evidence-join)
- Hypothesis: [frozen protocol](uls-python-evidence-join/protocol.md)
- Type: preregistered

## Decision

A scratch producer joined R370/R371 native scope outputs to R372's xdist worker witnesses using source and test bytes. It retained five static proposals in each attempt, five executed calls only in the passing original, and zero executed calls with explicit missing-binding obligations in both failing rebinding attempts. Five altered records were refused. This supports a versioned **partial** evidence relationship for the original Python distribution, not native production, ordinary publication or a complete binding claim. The feature gate remains **revise**.

## Hypothesis and falsification

The native and worker receipts should identify the same source and test bytes for each attempt. A passed test with five selected frames should differ from failed tests with no selected frame even when all have five static proposals. A false complete claim, changed hash, fabricated frame or erased missing-binding obligation must be refused.

## Frozen inputs and method

The [61-line scratch producer](uls-python-evidence-join/trial.py) reads the archived R370 baseline, R371 direct and `setattr` native outputs, and R372's three worker witnesses and logs. Configuration names only those artifact files. It derives source and test paths from the native seed and worker root-relative paths, compares SHA-256 with the native inventory, checks each executed frame's code location and receiver type, and retains native snapshot and proposal sites. The [record](uls-python-evidence-join/record.json) uses `uls-shared-v2` with three partial attempts. The [controls](uls-python-evidence-join/controls.json) compare altered copies against freshly derived pinned inputs. No project command ran in this group.

## Evidence and results

The [run summary](uls-python-evidence-join/run.json) records original static/executed counts 5/5 with a passed test. The direct and `setattr` rows each record 5/0 with a failed test and `binding-not-observed` and `test-failed` obligations. Every row also retains `native-incomplete` and `observer-scope-incomplete`. False completion, changed worker source hash, changed worker test hash, fabricated changed-test call and erased missing-binding obligation were refused.

## Limits and cost

The helper is 4,201 bytes, the JSON record 10,723 bytes, and control/summary outputs 1,078 bytes. It removes no product code, manual review or prior evidence. The validator regenerates from the exact pinned artifacts and is not an ordinary reader; it has no current-attempt integration, mutation/effect completeness or stale-ledger control. The worker observer captures only the selected method frames. Scratch peaked at 32 KiB and was removed after evidence copying. No new dependency, production edit or push.

## COBESY check

The exact native/worker inputs, three partial outcomes, five refusals, cost and publication gap are preserved. A subsequent integration must carry this distinction through an actual check, record and guard without promoting static proposals to executed coverage.
