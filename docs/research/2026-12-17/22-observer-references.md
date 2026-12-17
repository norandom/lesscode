# R330 · Protect the helper as well as the observed variable

**The planner now refuses both R329 helper collisions.** Python and
Java passed their plain tests and stopped before the unsafe edits.
The two Node targets also refused. Rust retained its observation with
a qualified call. This is evidence for a fixed set of expressions and
providers. Keep the [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#observer-references)
at **revise** for the ordinary workflow.

H-ULS-248, [group 248](../../../.kiro/task_248_handover.md), follows
[R329](21-local-references.md) for B.1–3, C.1–3 and D.1 of the
[bundle](../../../.kiro/specs/unified-language-support/remaining-work.md).
The [protocol](uls-helpers/protocol.md) was frozen at 7b2c3d1a.
The native changes preceded the build at 546230b1, the extra controls
at 3c9ad097 and the coordinated driver at 9b1c5634 preceded live use.

## Hypothesis and inputs

If the observer needs both a known expression and a verified provider
in scope, a variable can retain its value while hiding the observer.
A plan that calls a hidden, missing or substituted helper rejects the
approach. A qualified reference should survive an unrelated local
with the same final name. A changed provider identity should invalidate
the affected publication even when events and attempt ID are current.

The [replay kit](uls-helpers/README.md) uses the isolated R328 export
of 9130349, its publication and selection patches, the previous JS
grammar and the R329 local resolver. Retain the same licensed slices,
focused tests, plain oracles, compiler settings and pinned toolchain.
Use original R329 expressions and the R328 base crossing to build
the [inventory](uls-helpers/contracts.json). Only selected local names
vary within an expression. No candidate label or fault digest chooses
an edit. File roles remain supplied by the research drivers. No
uncommitted source, new package, solver run or random sampling.

The [reference review](uls-helpers/references.md) separates project
locals, inserted names, runtime properties, trusted code and compiler
assumptions. The [planner](uls-helpers/providers.rs) checks the
expression, path, language, role set, selected context and provider
bytes. Alternate read-only mounts omit the real provider or substitute
a copy with an extra comment. Java and Rust share a generator module
with distinct helper bodies. The checks use the same command path
and input digests as the original. No refused plan is installed.

## Worker and crossing results

| Target | Ordinary observations retained | Helper collision |
| --- | --- | --- |
| JavaScript | Supplied bytes (64,128), (0,0), (80,128) at TypeError without a TS installation | Refused __uls |
| TypeScript | Same bytes at RangeError on separately compiled output | Refused __uls |
| Python | Cursor 3, 0, 1 at BadSignature with setup retained | Refused _uls |
| Java | Single read position 5, 4, 6 at IOException without calling the array overload | Refused Witness |
| Rust | Length 1, 0, 2 at DataTooLong | Preserved crate::witness with local witness |

The values are original, prior fault and additional fault. The 22
plain and observed comparisons also include the five ordinary renames
and two reversed write orders. Both Node workers bypassed rng.
Preserve the expected failures on all ten fault cases. Thirty R329
planning challenges withheld edits. Four further controls per target
withheld the plan on a changed source scope, incomplete role set,
missing provider or substituted bytes. The two Node missing-tool,
ambiguity, stale and omitted-site controls were retained separately.

The real JS launcher and emitted TS handler ran on four builds.
All 19 upstream tests per build and direct handler checks passed.
The original static import evaluated the handler before the launcher
body. The awaited import exposed the prefix first. In the compensating
case the handler received !example.com and called v5 with example.com.
The public UUID matched the original despite the changed request.
The tilde prefix remained distinct. Invalid namespace errors matched
and removing the handler blocked launch and planning.

## Local publication and recovery

Two checks of the same repaired Python candidate selected distinct
successful runs. Replaying an older report gave exit 2. A second
negative control retained the current attempt ID and events but changed
one of the three helper digests. The [reader](uls-helpers/worker.rs)
also gave exit 2. Both refusals said the observation was missing or
incomplete. The user cannot determine which identity failed from
that message. All eight base and step mutation receipts reported
one kill each.

The publication driver omitted the label linking the substituted
branch to its report. It raised KeyError after the first eight
publication commands. The [recovery](uls-helpers/resume.py) at
85061ec1 checked the command log, candidate and saved branch contents.
It resumed at record-substituted without repeating a completed result.
The [archive](uls-helpers/records.tar.xz) retains both output streams.
Record and guard rejected earlier, incomplete, substituted and revoked
results. Repeating the current record left one entry. Guard accepted
the committed revision. A dirty retry revoked that success.

## Execution and cost

Written 2026-12-17 at 21:02 UTC. The [build](uls-helpers/build.txt)
ran from 20:55:09 through 20:56:11 UTC. Measured calls ran from
20:56:23 through 21:01:15 UTC that day. Both [audits](uls-helpers/audit.txt)
agreed, including the extracted Git bundle and ledger. The 215 logged
calls took 171.915 seconds summed, each below 25 seconds. The
largest count was 54 calls and the greatest cumulative time was
111.884 seconds on a single target. Limits were 64 calls, 45 seconds
each, 360 cumulative seconds and 20 minutes per target. The runner
used two CPUs, 2 GiB RAM and less than 2 GiB of scratch. Separate
costs include setup, the untimed JS tool absence check, the first
and only shared build and [focused nextest](uls-helpers/nextest.txt)
with 17 passes and 232 skipped.

The dev binary grew by 103,296 bytes (0.266%) over R329 to 38,962,608.
The two Rust files add 119 lines. Even charging the entire 50-line
wiring script fits the 350 native line limit. New support including
wiring, recovery and the adapted audit totals 354 lines against 500.
The contract uses 3,321 bytes. Count another 698 lines of reused or
adapted worker and test drivers, the previous patches and licensed
inputs. No whole replacement saving or installation claim follows.

## Decision for the bundle

Retain the provider checks as regression controls. They answered the
specific helper question on all reviewed inputs. The expression set
contains 13 roles tied to 16 paths. A moved file with unchanged
behaviour would fail the path lookup. An equivalent test rewrite can
fail a pin. This follows from inspecting the reader and the changed
test controls. It does not show the new file or test is wrong.

The next design boundary is how to obtain the roles independently.
[R324](16-static-leads.md) left the Rust macro call invisible and the
two Node tests did not call the candidate rng provider. A static
name match cannot fill that gap. The Python criterion still reruns a
selected regression through a trusted adapter. The other four targets
have no corresponding native publication result here. Keep the
five divergent dispatch cases, general source-to-emit mapping, SG56,
migration and installed qualification open. No further variant of
the same fixed inventory would establish independent selection.
