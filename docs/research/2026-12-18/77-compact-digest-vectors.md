# R408 · Canonical byte checks agree on 89 vectors

- Written 2026-12-18 at 19:39 CET, executed 19:37:21–19:37:26 CET
- Status is bounded encoding agreement for [C.3](../../../.kiro/specs/unified-language-support/prototype-gate.md#production-group-gates)
- Preregistered [H-ULS-336](uls-digest-vectors/protocol.md) follows [R365](34-compact-shared-receipt.md) and [R406](75-original-worker-selection.md)

## Decision

Use the tested byte rule for the compact invocation's referenced JSON
values in the next integrated candidate. C remains blocked. Canonical
bytes alone cannot establish that an observation came from the selected
attempt or that its obligations are complete.

## Hypothesis, inputs and falsification

The [protocol](uls-digest-vectors/protocol.md) fixes scope, limits,
ordering, scalar domain and escaping. Test R365's original compact
invocation pointers and R406's current worker observations separately.
A disagreement, old digest change, unchanged reversed effect hash
or accepted invalid vector rejects the encoding. The [replay](uls-digest-vectors/README.md)
uses 85261a25's native dependencies with the R407 disposable candidate
and a single additional example. The example uses the core's existing
SHA-256 helper and locked serde_json. Python uses hashlib and json.
Only the [hashed inputs](uls-digest-vectors/vectors.sha256) were supplied.

## Evidence and cost

Both readers agreed on the [vectors](uls-digest-vectors/vectors.json).
All eight R365 digests matched. The eight load observations and 28
ordered calls from R406 also matched, and reversing each call's ordered
states changed all 28 hashes. Two edge cases cover escaping, Unicode
key order and signed integer bounds. Both readers refused all 15
noncanonical or invalid inputs. [Execution log](uls-digest-vectors/vectors.txt)
records a single build. The two comparison programs add 98 lines and
the vector file adds 29,306 bytes. No new dependency, production code
change, test rerun of upstream projects or publication was required.

## Limits and COBESY check

This tests the byte encoding of selected values only. Keep the existing
version dispatch and exact envelope digests. The original-worker pairs
are partial and have different call counts. The prototype cannot turn
them into R365's complete two-call comparison by truncating or copying
events. The next valid C check needs actual selected partial and complete
attempts with protected repair, stale and mixed challenges, ordinary
record and committed guard.
