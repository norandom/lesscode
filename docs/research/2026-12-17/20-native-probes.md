# R328 · Native placement survived two renames and broke three tests

**Revise.** Generating probes from syntax worked on 19 selected
comparisons. Three additional name-only changes exposed an error in
the generator. All three plain tests passed. Python failed with a
NameError and Java and Rust failed to compile after instrumentation.
These are failures of the observer. Withhold the affected verdicts.

Written 2026-12-17 at 20:33 UTC. The [build](uls-native/build.txt)
ran from 20:23:10 to 20:24:15 UTC. Live comparisons ran from
20:24:26 to 20:29:08 UTC that day. [Group 246](../../../.kiro/task_246_handover.md),
H-ULS-246 after [R327](19-static-sites.md), addresses A.3, B.1–3,
C.1–3 and D.1 of the [bundle](../../../.kiro/specs/unified-language-support/remaining-work.md).
See the [gate decision](../../../.kiro/specs/unified-language-support/prototype-gate.md#native-instrumentation).

## Hypothesis and controls

If full syntax nodes provide enough information to generate probes
for reviewed roles, a fixed generator should preserve plain behaviour
on independently edited copies, detect state changes and support local
publication. An unbound name, changed outcome or accepted stale result
rejects the affected claim. The [protocol](uls-native/protocol.md)
preceded execution at 7d3b61bd. The generator was frozen at 4f9a937c.
The Node, other language, crossing and publication drivers preceded
their runs at 88fbff11, 3a711322, 0836180f and 82b8d94d. The
[additional rename controls](uls-native/names.md) at 8f2791f5
were prompted by literal identifiers in the templates. They ran
last, under the same limits.

Use the [R320 export](uls-snapshot/README.md) and [R324 setup](uls-discovery/README.md) of 9130349 with
the previously approved isolated JavaScript grammar, the R315 and
R316 patches and [new wiring](uls-native/wire.sh). The
[R325 inputs](uls-witness/README.md) retain the licensed test slices,
roles, omitted files, project locks and reference assertions. Use
the [R323 crossing](15-compensating-edits.md) and the [R321 clone](uls-recheck/README.md).
The [replay kit](uls-native/README.md) identifies setup and driver hashes.
No working tree edits supplied inputs. Run offline in pinned Linux
containers with two CPUs and 2 GiB RAM. Each target has 20 minutes,
40 measured calls, 45 seconds per call, 360 cumulative seconds and
2 GiB of scratch. No sampling or solver run.

The [Rust generator](uls-native/probe.rs) consumes selected paths,
roles and hashes. It visits at most 100,000 nodes per file, limits
inputs to 32 files of at most 1 MiB each, checks counts, reparses
the transform and records both digests. Source and emitted artifacts
are distinct. The loader or build helper applies the insertions.
The generator receives no expected outcome. Roles, operation-specific
templates, adapters and test selection still require prior knowledge.

## Results

The plain and instrumented regression agreed on every row below,
including failures on both fault variants. The three values in each
state column refer to the original, the prior fault and a new edit.

| Worker | Observed state | Additional controls |
| --- | --- | --- |
| JavaScript | Bytes (64,128), (0,0), (80,128) at TypeError | No TypeScript installation. All seven original offsets matched R325. |
| TypeScript | Same bytes at RangeError | Generated on the JS emitted by TypeScript 5.0.4. No general source map established. |
| Python | Cursor 3, 0, 1 at BadSignature | Distinguished initialization from loads. The new read consumed one byte. |
| Java | Position 5, 4, 6 at IOException | The single read executed. The array overload did not. The new edit counted EOF twice. |
| Rust | Length 1, 0, 2 at DataTooLong | Observed the call from the assertion and the duplicate indicator before overflow. |

Both Node targets also preserved the byte-array rename and exposed
reversed write order despite equal final bytes. Neither called rng.
Missing Node prevented the test. Changed inputs, extra declarations
and a missing write prevented planning. These four extra comparisons
bring the five-target total to 19. The Java and Rust baseline collector
searched for `event.raw*` instead of `events.raw*`. The [correction](uls-native/resume.sh)
at f6550d65 read the saved records before continuing. Neither
baseline was repeated.

The three further plain regressions passed with input_stream, unit
and payload. All three plans reparsed. The Python probe still used
`f.tell()` and its paired lookup also assumes a caller local named f.
The Java probe referenced current and the Rust probe referenced data.
The compiler diagnostics and Python traceback in the [archive](uls-native/records.tar.xz)
stop those paths. No change to a template or further native build followed.

## Integration and local publication

The real JS launcher and emitted TypeScript handler passed 19 upstream
tests on each of four builds. A static import evaluated the handler
before the launcher body. On failure the body never ran. With an
awaited import the prefix ran first. Removing the added exclamation
mark in the handler restored the public UUID while leaving the changed
request visible. A new tilde prefix produced its own UUID. The invalid
namespace preserved the TypeError. A missing handler prevented both
launch and planning. [The driver](uls-native/cross.py) checked successful
outputs against Python uuid5 and kept the direct handler test separate.

In a clone of the repaired serializer, two checks of one candidate
selected distinct attempts. Reusing the first report during a check
gave exit 2, not_judged, with a generic incomplete-observation message.
[Record and guard](uls-native/publish.py) rejected the earlier pair,
the incomplete result and the revoked success after a dirty retry.
Repeating the current record left one ledger entry. Guard accepted
the committed revision. All six mutation receipts reported one kill
each. The [criterion](uls-native/criterion.py) runs a focused test
again inside check. It trusts its adapter. The native reader checks
run identity, events and artifact count. The archive audit additionally
compares the plans. This does not establish independent verification
of arbitrary worker reports or remote publication.

## Cost and disposition

[Two audits](uls-native/audit.txt) agreed, including the extracted
archive and its Git bundle. The 132 logged calls total 134.559 seconds.
The JS startup check for an absent compiler was separate and untimed.
The one shared build took 65 seconds. [Focused nextest](uls-native/nextest.txt)
passed 17 tests with 232 skipped. The new dev binary used 38,695,024
bytes, up 312,096 (0.81%) over R320. This includes the publication
patches. The 137 Rust lines plus even the full 36-line wiring script
fit the 300-line native target. The 611 lines of new support include
that script and the audit, under 650. Separately count 69 adapted
compiled helper lines, 54 runner lines, 12 extracted filter lines and
19 generated recovery lines. Archived patches, toolchains and test
fixtures remain necessary. No compression or adoption claim follows.

The interference stop applies even though the failures were visible.
Reparsing cannot establish that a reference resolves. Require the
declaration and scope of each inserted reference, including caller
lookups, or refuse before modifying a copy. Verify with renames,
shadowing and missing bindings before expanding coverage. Reusing the
three literal names or adding a compiler only to JavaScript would
leave this failure intact. Keep unresolved dispatch, SG56, migration
and installed qualification open. The authorized experiment is closed.
