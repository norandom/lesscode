# R371 · Dynamic package alias challenge

- Written and executed: 2026-12-18 UTC
- Status: conservative binding claim stopped
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#dynamic-python-package-alias)
- Hypothesis: [frozen protocol](uls-python-dynamic-alias/protocol.md)
- Type: preregistered

## Decision

The R370 frozen native overlay proposed all five `s.relative_seek` calls after `mi.seekable` was replaced before construction, both by direct assignment and by `setattr`. Both copies should have withheld the receiver binding. The predeclared semantic condition failed; the native proposal cannot be used as evidence of actual test coverage. The feature gate remains **revise**.

## Hypothesis and falsification

A conservative binding rule should mark the calls open when the package member used as constructor changes before the local assignment. Any retained proposal stops the rule's binding claim. The two variants exercise distinct syntax for the same potential runtime change.

## Frozen inputs and method

The SHA-pinned R347 more-itertools 10.5.0 archive supplied the source and tests. The frozen R370 binary, SHA-256 `ae3718fb6e56f4121ca848eb4e13f1bfe4f9acb9d1c6d6c4a8b1a4c55b54c5a8`, ran the same read-only discovery command on two isolated copies. Each inserted one line immediately before `s = mi.seekable(iterable)` in `test_relative_seek`: `mi.seekable = lambda iterable: object()` or `setattr(mi, 'seekable', lambda iterable: object())`. The [summary](uls-python-dynamic-alias/results.json) records changed test hashes and timing; both [raw outputs](uls-python-dynamic-alias/direct_member_rebind.json) and [setattr output](uls-python-dynamic-alias/setattr_member_rebind.json) preserve all proposals and gaps. No target project command ran.

## Evidence and results

Both commands exited zero in under three seconds and returned five `receiver_tests` proposals, `complete=false` and `review_required=true`. The proposal rule did not detect either package-member mutation. The generic incomplete flag does not locate the invalid call edges. Under these controls, a test invocation of `s.relative_seek` would not have the selected `seekable` receiver. Because the first semantic stop condition fired, focused nextest and any build were not run.

## Limits and cost

The trial added no native code or dependency. Two disposable distributions used 2,196 KiB and were removed after copying 15,524 bytes of JSON evidence. The frozen R370 binary remains retained separately. The examples identify a concrete unsound proposal, not the complete set of Python dynamic behaviors. Any revised native rule must attach a located uncertainty to changed package members and indirect mutation before promoting a receiver test edge. No production edit or push.

## COBESY check

The falsifying inputs, exact source hashes, five incorrect proposals in each copy, incomplete status and unrun downstream checks are explicit. The claim is stopped at the semantic boundary instead of weakened to accept a generic review flag.
