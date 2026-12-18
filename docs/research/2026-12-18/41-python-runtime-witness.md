# R372 · Python runtime witness on original distribution

- Written and executed: 2026-12-18 UTC
- Status: bounded executed binding witness passed; native integration open
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#python-runtime-witness)
- Hypothesis: [frozen protocol](uls-python-runtime-witness/protocol.md)
- Type: preregistered

## Decision

The original more-itertools `SeekableTest.test_relative_seek` passed in a pinned Python xdist worker and produced five ordered calls to the selected `more_itertools.more.seekable.relative_seek` code. Both R371 package-member rebinding copies failed at the first public test call and produced **zero** selected method frames, despite R370's five static proposals for each. Loaded source and test hashes were recorded inside each worker. This supports an executed witness for this one original-distribution responsibility; it does not repair the static rule or qualify the five-language feature gate. The disposition remains **revise**.

## Hypothesis and falsification

The actual worker should distinguish a loaded original receiver from the two changed tests. Missing worker identity, an original failure, a changed test pass or a selected method frame in either changed copy would reject the claim.

## Frozen inputs and method

Three disposable copies of the SHA-pinned R347 more-itertools 10.5.0 distribution used unchanged source bytes. The [input hashes](uls-python-runtime-witness/inputs.json) show the original test and two exact R371 changes. A pinned Python 3.12 container installed pytest 8.3.4 and pytest-xdist 3.6.1 once into an isolated environment; the [resolved list](uls-python-runtime-witness/pip-freeze.txt) and [install log](uls-python-runtime-witness/install.log) are retained. The read-only [worker plugin](uls-python-runtime-witness/witness_plugin.py) profiled `relative_seek` call and return frames and recorded loaded source/test hashes, code path and line, receiver type, count and entry/return cursor/cache state. Each copy ran only `tests/test_more.py::SeekableTest::test_relative_seek` with `-n 2`.

## Evidence and results

The [original log](uls-python-runtime-witness/base.log) reports one pass. Its [worker witness](uls-python-runtime-witness/witness-base.json) identifies source SHA-256 `4933aa2a…`, test SHA-256 `25ff3da2…`, receiver `more_itertools.more.seekable` and five frames at code line 2941. Counts were 2, -2, -2, -10 and 10; each frame records entry and return index and cache length in order.

The [direct assignment log](uls-python-runtime-witness/direct.log) and [setattr log](uls-python-runtime-witness/setattr.log) each report `AttributeError: 'object' object has no attribute 'relative_seek'` at the first call. Their [direct witness](uls-python-runtime-witness/witness-direct.json) and [setattr witness](uls-python-runtime-witness/witness-setattr.json) record the same loaded source hash, each changed test hash and zero selected method frames. The [run summary](uls-python-runtime-witness/run-results.json) confirms both exit 1 with worker evidence present. R370/R371's static outputs had five proposals for each, so a proposal cannot stand in for observed binding.

## Limits and cost

The worker plugin is 52 lines and 2,026 bytes; it adds observation apparatus without removing any product or prior code. Scratch peaked at 22,912 KiB and was removed after evidence copying. There was one isolated dependency install and three target test commands inside the six-minute budget. The trace filters the named method and does not model every alias, yield, imported helper, exception, thread or process. The changed tests fail before the selected method; that is an observed difference, not proof of broader semantic equivalence. There is no native observer integration, ordinary record/guard for this original distribution, new production dependency or push.

## COBESY check

Exact loaded identities, five ordered original frames, zero changed frames, public failures and missing integration are explicit. The result can guide a versioned receipt for executed calls while preserving the static dynamic-rebinding obligation.
