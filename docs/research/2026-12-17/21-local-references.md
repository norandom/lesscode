# R329 · Five renames worked but two locals captured observer helpers

**Revise.** The new generator preserved the focused observations on
all five original renames, including the three failures from [R328](20-native-probes.md).
It refused 30 challenged plans. A further five legal renames tested
whether the observer could still address its own helper. Python and
Java returned unsafe plans. Both paths stopped before the edits were
applied. Preserve the plain passes and withhold the observed verdicts.

Written 2026-12-17 at 20:50 UTC. The [build](uls-locals/build.txt)
ran from 20:44:52 to 20:45:52 UTC. Measured commands ran from
20:46:04 to 20:48:48 UTC. H-ULS-247, [group 247](../../../.kiro/task_247_handover.md),
covers B.1–3 and C.1 of the [approved scope](../../../.kiro/specs/unified-language-support/remaining-work.md#probe-generation-decision).
The [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#local-references)
retains the unresolved cases.

## Hypothesis and inputs

If the generator identifies a declaration from the reviewed operation
and checks its uses before insertion, a rename should preserve the
observation. Competing declarations, a wrong receiver or a missing
binding must produce a located gap before application. An accepted
unsafe expression is sufficient to reject the claim. The [protocol](uls-locals/protocol.md)
was frozen at 3bee4958, [resolver](uls-locals/locals.rs) at 48817f1b
and [drivers](uls-locals/drivers.sh) at 7ec7b251. Review of the
expressions motivated an additional [shadow check](uls-locals/capture.md)
at 5c6f8fe6, frozen before its execution within the same limits.

Use the [R328 export](uls-native/README.md) at 9130349 with the
previous isolated grammar and patches. Retain the five licensed
slices, thresholds, plain tests, state oracles and worker tooling.
The [kit](uls-locals/README.md) supplies the digests, pinned tool
chain, commands and exact transformations. No uncommitted repository
source entered the build. Run offline on Linux with two CPUs and
2 GiB memory, at most 2 GiB scratch, 20 minutes, 40 measured commands
and 360 summed seconds per target. Each command has a 45-second
ceiling. No new dependency, random sampling or solver run.

The resolver checks a restricted declaration pattern, the enclosing
scope, byte ranges of the declaration and selected uses and their
ordering. The source digest binds those ranges. The [wiring](uls-locals/place.py)
uses the selected name at generation time, including the Python
caller lookup. Tests and other supporting code use [reviewed digests](uls-locals/freeze.py).
R328 roles and operation-specific templates remain inputs. A changed
auxiliary file can be refused even when the change is harmless.

## Observations

| Target | Declaration selected on rename | Original, prior fault, additional fault |
| --- | --- | --- |
| JavaScript | poolBytes before both writes | At TypeError the supplied array held (64,128), (0,0), (80,128). |
| TypeScript | poolBytes in emitted JS | Same bytes at RangeError. Compiled separately with TypeScript 5.0.4. |
| Python | input_stream in load and the caller lookup from loads | Cursor 3, 0, 1 at BadSignature. The setup call remained distinct. |
| Java | unit from super.read in the zero-argument overload | Position 5, 4, 6 at IOException. The array overload did not execute. |
| Rust | payload used for the header length and chunks | Length 1, 0, 2 at DataTooLong inside the assertion. |

The five originals, five renames, ten faults and two reversed write
orders gave **22 matching plain and observed outcomes**. Both Node
workers bypassed rng. The JS comparison ran before the TS installation.
The [audit](uls-locals/audit.py) reconstructed the transformed bytes,
checked source ranges and compared worker events with R328, using the
original sequence for each rename. This checks the expected failures
as well as the passing cases.

The [six challenges per language](uls-locals/challenge.py) covered
shadowing or rebinding, an unrelated old name, a missing declaration,
a different use, a changed test and stale bytes. All ten plain shadow
and decoy regressions passed. The planner withheld all 30 transforms.
The two TS plain cases used fresh compiler output. Its remaining four
challenges changed emitted artifacts only. Missing and mismatched
references were planning controls only. Conservative checks sometimes
reject the whole scope, even for an unrelated nested declaration.
The original Node missing-tool, stale, ambiguity and omitted-site
checks also retained their expected outcomes.

## Counterexamples from the extra shadow check

All five plain tests passed. JS and TS refused __uls. Rust preserved
its observation when the payload was called witness because the
generated probe calls crate::witness. Two [recorded plans](uls-locals/records.tar.xz)
returned exit zero where refusal was required.

- Python chose the correctly renamed stream parameter `_uls` and
  proposed `_uls('load-call',_uls.tell())`. The parameter also
  occupies the helper's name. Checking for an existing call text
  missed the declaration.
- Java chose the integer local `Witness` and proposed
  `Witness.event("single "+Witness+" "+this.position)`.
  The local also occupies the receiver position of the helper call.

The planner assertions failed. Neither unsafe edit was installed.
No Python runtime error or Java compiler failure is claimed for
these two cases. The archive retains the exact plans, sources,
diagnostics and plain results. A matching local and a clean parse
cannot show that all newly introduced names retain their meaning.

## Cost and decision

Two [audits](uls-locals/audit.txt) agreed. The 149 measured commands
took 65.342 summed seconds, at most 1.879 seconds each. Setup, the
untimed JS compiler absence check and the shared build are separate.
[Focused nextest](uls-locals/nextest.txt) passed 17 with 232 skipped.
The first build succeeded. The dev binary grew by 164,288 bytes
(0.425%) over R328 to 38,859,312 bytes. The resolver adds 142 Rust
lines plus the generated wiring, below 320 even counting all 21
lines of the wiring script. New support including that script totals
300 lines against 450. Count another 427 reused or adapted worker,
runner and test lines, 870 bytes of pins and the previous native
patches and fixtures. No measured reduction or adoption follows.

Keep the narrow declaration evidence. Reject the assumption that
validating only the source variable protects a generated expression.
Account for every helper, qualifier and caller lookup before insertion.
Prefer a verified qualified reference where available. Otherwise
refuse any unresolved collision. A list of just the two failing
spellings would leave other dependencies unexamined. This trial
does not establish general name resolution, dynamic dispatch,
source-to-emit mapping, trusted publication or delivery.
