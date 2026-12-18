# R368 · Python receiver chain in the original test

- Written and executed: 2026-12-18 UTC
- Status: bounded static rule supported; native integration open
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#python-receiver-chain)
- Hypothesis: [frozen protocol](uls-python-alias/protocol.md)
- Type: preregistered

## Decision

A scratch syntax walk derived the five actual `s.relative_seek` call sites in `test_relative_seek` from the package import, star reexport and local `mi.seekable` constructor. Changing the constructor, reassigning the receiver, shadowing the package alias or removing the reexport left all five sites open with a located gap. This supports a conservative binding rule for this Python case. The current native command still misses the test lead, and the feature gate remains **revise**.

## Hypothesis and falsification

The original test's import, export, constructor and local receiver should determine a static proposal for the selected method. Any of four adverse changes should remove it. A missed baseline site or a bound adverse copy would reject the rule.

## Frozen inputs and method

The SHA-verified R347 more-itertools 10.5.0 archive supplied all source files. The [81-line scratch producer](uls-python-alias/trial.py) used Python's standard `ast`, searching package source modules for a unique class with `relative_seek`, reading the package star export, then scanning test methods for an import alias and straight-line local constructor assignment. Configuration names only the method and source/test roots. Four disposable copies made one isolated change each. The [results](uls-python-alias/results.json) preserve source, export and test hashes, declaration location and every call decision.

## Evidence and results

The baseline identified `seekable.relative_seek` in `more_itertools/more.py` and five calls on lines 3370, 3372, 3374, 3378 and 3380 of `tests/test_more.py`. All five were proposed bound. Each adverse copy retained five calls but proposed zero bound and five `receiver-or-export-unverified` gaps. The reassignment and shadowing copies shifted the call lines by one. This directly addresses the R367 missed test edge as a candidate rule; it is not output from the installed command.

## Limits and cost

The model handles simple top-level imports, star reexports and straight-line assignments in this exact package. It does not prove runtime identity or handle branching, alias escapes, monkeypatching, inherited methods or arbitrary imports. A native implementation must revalidate all sources and actual loaded code and keep uncertain dispatch open. The helper is 4,637 bytes, results 8,672 bytes and scratch peaked at 3,644 KiB. No product code or existing helper was removed; the 81-line adapter would add cost. No new dependency, project command or push.

## COBESY check

The five baseline sites, four adverse variants, exact changed-source identities, open gaps, implementation cost and non-claims are retained. The next step is a bounded native adapter prototype that closes the R367 edge without changing legacy decisions; this scratch rule alone does not close A or B.
