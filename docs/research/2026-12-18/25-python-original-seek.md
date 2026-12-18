# R356 · Python original seekable test

- Written and executed: 2026-12-18 UTC
- Status: bounded effect control passed
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#python-original-seek)
- Hypothesis: [frozen protocol](uls-python-original/protocol.md), following [R348](17-full-distribution-bindings.md)
- Type: preregistered

## Decision

The pinned more-itertools 10.5.0 source distribution's actual `SeekableTest.test_relative_seek` passed from the reviewed source. Changing only the lower-bound operation from `max` to `min` made that same test fail on its first visible cursor value, `0` instead of `2`. The xdist worker recorded the loaded module path and source hash in each run. This supports one Python source-to-test effect path and an adverse control. The full feature gate remains **revise**.

## Hypothesis and falsification

The actual test should load the source distribution's `more_itertools/more.py` and catch a lower-bound cursor fault. A different loaded module, baseline failure, unchanged source hash or passing mutant would reject the claim.

## Frozen inputs and method

The complete SHA-verified R347 Python source distribution was extracted into a disposable baseline and control. The pinned container was `python@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016`. The isolated environment installed pytest 8.3.4 and pytest-xdist 3.6.1; the [resolved package list](uls-python-original/evidence/pip-freeze.txt) is retained. The test ran with `-n 2` in each root. A read-only [pytest plugin](uls-python-original/evidence/identity_plugin.py) recorded the module path and SHA-256 inside the worker at test execution. The only source mutation was `self.seek(max(self._index + count, 0))` to `self.seek(min(self._index + count, 0))`. The [input hashes](uls-python-original/evidence/input-hashes.txt) show the test bytes stayed the same.

## Evidence and results

The [baseline log](uls-python-original/evidence/base-test.log) reports one pass. Its [worker identity](uls-python-original/evidence/identity-base.json) names `/trial/base/more_itertools/more.py` at SHA-256 `4933aa2a6d31d4b05739c45388546ac791d39feb5e4b278f4ff128234d03072c`. The [control log](uls-python-original/evidence/control-test.log) reports one failure at the first assertion, with `0` returned where `2` was expected. Its [worker identity](uls-python-original/evidence/identity-control.json) names `/trial/control/more_itertools/more.py` at SHA-256 `dfc2afbd49ab11ebe188087b45fd52c73eeea6da19d7e37fd6eee167a6d75c6e`.

## Limits and next gate

The install and two test commands completed inside the six-minute budget. Scratch reached 21,548 KiB. This test protects the initial positive seek and some later cursor behavior. It does not establish every alias, yield, imported helper or ordering effect of the full class. R348's native lead remains incomplete and its role classification still includes tooling. No installed path or whole-spec completion is claimed. No production edit, new project dependency or push.

## COBESY check

The actual test, worker module identities, mutation and public assertion are retained. The one-fault result is explicitly bounded; a passing mutant or loaded module outside the pinned root would have rejected it.
