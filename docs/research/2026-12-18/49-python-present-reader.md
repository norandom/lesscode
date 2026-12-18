# R380 · Python present-tree partial receipt reader

- Written and executed: 2026-12-18 UTC
- Status: bounded reader check supported; feature gate revise
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#python-present-tree-reader)
- Hypothesis: [frozen protocol](uls-python-present-reader/protocol.md)
- Type: preregistered

## Decision

A standalone read command matched the original full more-itertools source tree, R370 native scope and R372 worker witness, then emitted a versioned **partial** record with five static proposals and five executed frames. It refused five changed or overstated inputs. This checks present file bytes against an archived worker; it is not evidence that the worker ran in this newly extracted tree. The installed `step check`, `record` and `guard` paths and the feature gate remain open.

## Hypothesis and falsification

R373's validator used only fixed archived artifacts. The changed hypothesis required a command to accept a present root and compare every native-inventoried file, loaded source and test hashes, selected receiver and test result before publishing a partial record. A changed source, changed test, substituted worker hash, false completion or erased open obligation had to be refused.

## Frozen inputs and method

The verified R347 [archive and artifact hashes](uls-python-present-reader/inputs.json) supplied more-itertools 10.5.0, the original R370 native JSON, R372 xdist worker JSON and passing test log. The 3,291-byte [reader](uls-python-present-reader/read.py) accepts `--root`, `--native`, `--worker`, `--test-log` and optional `--expect-record`. It derives source and test from the native seed and worker root-relative paths, checks every inventoried file in the extracted tree, matches selected code locations and receiver types, and derives the record. The original source was extracted once; one clean and five adverse read commands were run. The [record](uls-python-present-reader/record.json) and [control decisions](uls-python-present-reader/controls.json) preserve the outputs.

## Evidence and results

The clean command returned `uls-shared-v2`, `status=partial`, five static proposals, five executed calls and `test_result=passed`. It retained `native-incomplete`, `observer-scope-incomplete` and `execution-not-current`. Changing `more_itertools/more.py` or `tests/test_more.py` in separate disposable trees was refused as a present-file mismatch. Replacing the worker source hash was refused as a worker mismatch. A falsely complete record and a record with `execution-not-current` removed were each refused by `--expect-record` against freshly derived evidence. All five adverse commands returned 3 with the reasons in the control file.

## Limits and cost

The worker and test log are archived observations. Exact source and test bytes alone cannot prove that the worker executed in this present tree or that dependencies and runtime environment match. The script is research apparatus, not a native reader or publication integration; it hard-codes this trial's five expected proposals and frames. It adds 3,291 bytes plus record and control artifacts and removes no product code, prior reader or manual review. There are no changed product callers. Scratch peaked at 2,196 KiB and was removed. No dependency install, build, production edit or push occurred.

## Tool/spec consequence and next gate

The versioned partial-record direction can refuse stale present files and status substitution for this one Python path. The next reader trial must bind actual current execution and native scope in one attempt through ordinary commands, then carry the same refusals through record and guard. The feature gate remains **revise**.

## COBESY check

The clean result and each adverse refusal are recorded with exact inputs and a replayable command. `execution-not-current` prevents the passing read from being misreported as current runtime coverage.
