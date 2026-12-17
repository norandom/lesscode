# R313 · A signer yield identified the fallback after the first call disappeared

**Revise.** When itsdangerous retried a failed load, the same method
handled both attempts. The enclosing BadSignature exposed the missing
first call in [R312](04-python-signer-attempts.md). Once the error
was removed too, that check missed the omission. A separate profile
of the signer generator still located the surviving attempt at the
fallback yield. Retain the source of each choice for this subset.
The study does not establish a complete trace or an ordinary provider.

- Written 2026-12-17 at 14:43 UTC. The live commands ran at
  14:41:29–14:41:32 and 14:42:08–14:42:16 UTC, with an input staging
  interruption. Two archive audits finished by 14:42:33 UTC.
- H-ULS-M, bounded comparison after R312. [Protocol](uls-yields/protocol.md)
  at fdd20df, program freeze at d78dff4 and
  [interventions](uls-yields/continuation.md) at 6e6f59c. Behavioural
  comparison completed. Unattended setup failed.
- [Criteria 4.1–4.3, 5.1–5.4, 6.3, 8.2 and 9.5–9.7](../../../.kiro/specs/unified-language-support/requirements.md)
  inform the [decision](../../../.kiro/specs/unified-language-support/design.md#python-signer-attempts).
  The [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#current-disposition)
  remains at revise.

## Decision and disproof

An enclosing operation that caught BadSignature needs a corresponding
failed call in this path. Prefer that existing record alone if it
catches the same omissions. To justify a separate hook, require an
additional detected omission without losing any intact comparison.
Reject a false exclusion, missing valid history or silent loss of
the test result. The previous false report concerned a successful
fallback labelled unused even though the full verdict stayed open.

## Frozen comparison

See the [replay instructions](uls-yields/README.md), [pinned inputs](uls-yields/inputs.sha256),
[environment](uls-yields/environment.txt) and [program hashes](uls-yields/assembled.sha256).
Start at Lesscode 5b78285. Use R312's licensed itsdangerous 2.2.0
snapshots, eight sources, project configuration, serializer tests,
helper, three external tests and optional regression. Exclude other
suites and builds. Recheck each native discovery inventory and pack.
The previous unresolved edge at serializer.py:341 and four name
matches remain unchanged. No project execution during discovery.

- Keep R312's method observations in CPython 3.11.2 under pytest-xdist
  with two workers. Check the last call exit against the enclosing exit
  and require agreement about a caught BadSignature. Restrict this
  interpretation to the reviewed retry loop.
- The [profile hook](uls-yields/producer.py) records the generator's
  yield instruction and source line separately from method tracing.
  The loop at line 339 obtains the primary from line 297 and the
  fallback from line 309. Verify those lines on every revision.
  Match attempt, worker, test and operation, then compare the yielded
  receiver class, digest setting and derivation with each direct call.
  Keep a separate pytest controller outcome.
- The [Rust check](uls-yields/reconcile.rs) admits one key and at
  most one fallback. The [reader](uls-yields/receiver.rs.patch)
  can identify a skipped fallback only after a primary yield, a
  successful first call and a consistent enclosing return. Withhold
  the claim on a gap. The fixture oracle remains external.
- [Alter copies](uls-yields/verify_flow.py) of the real upstream
  fallback test. In the first four controls, remove the first method
  entry. In the second and later controls number the survivor zero.
  Require the second altered history to equal the observation in
  R312's false report.

## What changed the result

| Loss in the upstream fallback record | Enclosing error check alone | Combined reader |
| --- | --- | --- |
| First method entry, original ordinal retained | Contradiction | Receiver sequence gap |
| First method entry, ordinal reset | Contradiction | Enclosing exit gap |
| First method entry and enclosing error | No contradiction | Two yields for one call |
| First method entry, enclosing error and primary yield | No contradiction | First remaining yield at the fallback site |

The [raw results](uls-yields/records.tar.xz) preserve the independent
passing test on all four rows. None claimed an unused fallback.
The last case distinguishes a source location from an observed
ordinal. The first yield left in the record still came from line
309. Its position in the shortened list could not change that fact.

The other six new cases withheld the producer, substituted an attempt
ID, changed a digest setting, reversed yields, contradicted the normal
return or supplied a second key count. All six produced the expected
gaps. R312's six adverse controls still held. Changes to records
simulate evidence loss. No actual worker interruption or multiple-key
execution was tested.

All 310 pytest outcomes matched R312. The 66 selected loads preserved
all 84 direct calls and decisions, including both serializer fixtures,
the inherited method and test-local override. Of the 84 selected
yields, 66 were primary and 18 fallback. Across the wider traces,
350 primary and 18 fallback yields were recorded. Only the selected
subset received the combined check. Six signed samples supported
early success with the fallback configured. The same invalid input
still distinguished the alternate signer from the default error.
Both faulty copies retained all three cursor refusals. The protected
fault failed its cursor assertion and the repair passed 45 tests.

## Cost and limits

The [failed build](uls-yields/failed-build.txt) used an insertion in
two places. The single setup correction removed the duplicate before
freezing the reader. The [locked build](uls-yields/build.txt) reused
the same Rust 1.98.1 dev target. The [first run](uls-yields/live.txt)
then stopped because a separately pinned prior result was missing in
scratch. Supplying the verified bytes required manual intervention.
The [continuation](uls-yields/continued.txt) preserved all four initial
outputs and executed only pending commands. Two audits of the
restored archive matched the final transcript using the frozen
controller.

The 16 live commands took 11.935 cumulative seconds. Traced suites
used 1.637–1.708 seconds each, below five seconds. Their sum was
9.979 seconds versus 9.321 in R312, up 0.658 seconds or 7.1%.
Single runs cannot isolate the cost of the new hook. There were
27 reader invocations including both audits and no manual pairing.
Scratch measured 69,808 KiB including replay.

Count 46 producer lines, 47 Rust lines, 70 verification lines, 19
setup and continuation lines, all 46 patch lines and 19 documented
replay lines. That is 247 of 320. Charging R312's 404 executable
lines in full, the six-line manifest and ten-line helper gives 667
of 800. The continuation generates a temporary controller copy.
Its only changed condition is in the counted script. The existing
lock adds 105 data lines. No production code or dependency changed.

Both hooks run in the same interpreter. They can share failures.
Matching settings do not prove object identity. These positions
depend on the exact frozen source and CPython behaviour. The check
does not authenticate workers, detect coordinated fabrication,
infer arbitrary receivers or model other retries. Keep unresolved
choices open. No mutation, solver, ordinary publication, crossing,
platform qualification, compression or adoption follows.
