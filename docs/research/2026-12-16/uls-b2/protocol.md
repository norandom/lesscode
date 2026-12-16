# Revised B · Can existing consumers retain the evidence?

**Freeze on 2026-12-16 UTC.** Follow [R300](../11-bindings-and-effects.md)
and [the gate](../../../../.kiro/specs/unified-language-support/prototype-gate.md#group-b-disposition--2026-12-16).
Test transport and comparison separately from derivation. An identical
event history must still leave a consequential unresolved call open.
No production edits, step execution, adoption or approval.

## Trace and falsification

At 3f12b505443c7d2ea4e81be8fb522e5e09d8e493 (same native tree as A),
step/declaration.rs:38,101,206 and step/obligation.rs:247–270 admit
a strict declaration and reviewed observer pairs. step/comparison.rs
uses adapters/rust/threshold/effects.rs, whose Record decoder in
record.rs:70 requires trial-counts-v1. No generic ordered history slot
is evident. Probe the public parsers. A valid declaration should parse,
an added bindings field and all five alien records should fail. Parsing
does not check pack availability.

Independently, recording.rs:360 recursively compares JSON arrays and
objects. stream_monitor.rs:137 compares concatenated sink contents and
sink order. state_frame.rs:40 checks permitted changes and failure
invariants on maps, without intermediate event order. CoverageGap in
adapter_traits.rs:53 has a reason and optional location. Probe JSON,
streams and gap round trips through [the public API](consumer.rs)
without editing library sources. Do not equate any library call to a
step verdict. Stop expansion on a false acceptance. Preserve the
counterexample even when the comparison is working as originally intended.

## Frozen inputs and limits

Use [R300 cases and runs](../uls-b/README.md), retaining all five
baselines, tests, licences, six omissions, original restores and
five alternate providers. Verify R300 checksums before unpacking.
Do not rerun or rescore project suites. Use explicit [locations](sites.json)
from the earlier review. Compare each plain stdout as a sequence of
UTF-8 lines with terminators, without parsing project values. Keep
the arm identity outside behavioural equality. The source digest
covers the matching ordered R300 manifest entries including paths.
Preserve separate fresh and replayed evidence. The requests SHA-256 is
`f6a4f4248fcb92938d54a9c2eb49e7d05ab4c547a15cddfa9db159ab30cb122d`.
The [852 entries](frozen.sha256) include the locked core sources,
new example, all variants, receipts, Node and the three npm archives.

One offline Linux x64 build in the R300 Rust image, same Rust 1.98.1,
CPython 3.11.2, Node 24.22.1 and locked TS 5.0.4. No new dependency.
Use [run.sh](run.sh) with prepare, build, compare and variants. Start
18:43:50 UTC, finish before 19:13:50 UTC. At most 2 GiB scratch, 600 s
for the build and 30 s per probe, one setup correction per stage and
no semantic retries. At most 100 project files per language before
copies, one Python hop, 56 messages, one exact replay, 12 variant calls,
no search or solver. Seek one common event comparison instead of the
five manual output interpretations. Require no edit-specific logic,
no lost distinctions, a located gap that preserves providers and affected
outcome and no more than 350 physical lines for the entire spike including
site data, controls and audit. Count retained observers separately.

## Predeclared cases

- [Messages](inputs.py) include 15 equal original, blank-line and
  restored comparisons. Require both comparators to distinguish six
  omitted writes, five appended outcomes, five reversed final pairs
  and five missing tails. Joining two events without changing bytes
  should defeat the stream comparison and change the JSON comparison.
  This synthetic case tests segmentation when boundaries matter.
- Swap each original with an equal-output restore under the original
  identity. Expect only the identity comparison to distinguish the
  runs. Replace each selected declaration or remove a provider with
  outputs held equal. Require a located metadata difference. A generic
  gap round trip losing alternatives or consequences fails retention.
  Identical records with outstanding gaps cannot demonstrate completeness.
  Supplied bindings and expected identities come from this archive,
  without independent trust or automated source derivation.
- [Fresh variants](variants.py) use [these commands](variants.sh).
  Compare Python Serializer.loads on the original import, a local
  spelling convert for the same import and a module rebind to a lambda
  returning one dot. Check the located call, import evidence, review
  status and execution. Expect the alias to preserve the error and
  rebinding to change it. Require uncertainty if the import no longer
  determines the call. Compare uuid v4.ts with its implicit type import
  and explicit import type. Expect the same emitted JS, execution and
  two possible rng edges. Require independent compiler evidence for
  erasure. Never treat a syntax result as the observed binding.
