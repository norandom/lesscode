# R319 · A narrower measurement hid the package conflict

**Reject per-command package lookup as the source of a coverage
decision.** The same ES export was refused from its CommonJS package
and accepted from a child directory. A default import on its own
also passed empty. The trial caught both original R318 failures.
Keep its evidence for the [provisional design](../../../.kiro/specs/unified-language-support/design.md#selection-and-compatibility).
The [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#entry-selection)
remains at **revise**.

- Written 2026-12-17 at 19:07 UTC. The Linux build ran
  19:03:23–19:04:23 UTC, the initial commands 19:04:33–19:04:51,
  nextest from 19:04:53, challenges at 19:05:32 and final audit by
  19:06:23 on the same day.
- H-ULS-237 follows [R318](10-independent-javascript.md) on
  [requirements](../../../.kiro/specs/unified-language-support/requirements.md)
  1.2–1.4, 2.4, 3.3 and 7.3. Preregistered [protocol](uls-entry/protocol.md)
  at 1833d80, candidate at 801796f and controls at 90b1545.
  [Additional challenges](uls-entry/challenge.md) were exploratory,
  fixed at 8869a37 before execution. No production authorization.

## Hypothesis and falsification

A single check before dispatch should prevent unsupported analysis,
measurement and mutation from disagreeing over a reviewed file. Use
syntax nodes for module statements, the nearest package for mode and
declared bin paths for possible copies. A conflicting answer across
roots, an empty passing import analysis or changed previous command
outcome defeats the corresponding claim.

## Frozen inputs and method

Start at 8d7b8af. R318's export at 9130349 has identical native and
vocabulary inputs. The 42 unrelated paths retained porcelain digest
8df2521e8f13e4bdc1f3121c6be24d7f63f3826fd5e0ae065713c71c43b17895.
Use the [replay guide](uls-entry/README.md), [build inputs](uls-entry/build-inputs.sha256)
and [selection hashes](uls-entry/cases.sha256). The previous grammar,
pack, locked dependencies and R299 source slices remain unchanged.
The MIT uuid v11.0.5 source and emitted files came from the
[R304 builds](../2026-12-16/uls-d/results.tar.xz). The controller
checked both full build manifests and the handler hash recorded in
[R317](09-binding-the-command.md). No project code ran. The
[CLI check](uls-entry/entry.rs) used the JS syntax tree only in the
disposable build. Previous runtime traces supplied reference evidence.
They did not run as part of this selection.

## Evidence and results

The [archived outputs](uls-entry/results.tar.xz) include 97 CLI
calls. All 20 R318 comparisons matched in exit, stdout and stderr,
including the JS version operation and rejected TS barrel. All 36
new controls reproduced. Each pass produced 26 partial decisions,
five structural successes and five bad-input refusals.

- Analysis, scope and mutation reported the static import at line 2
  of the real extensionless entry. The emitted path matched the bin
  and the source bytes matched its copy. Both the static and awaited
  versions identified the candidate receiver digest starting daa130ca.
  Neither earned a verified crossing. An unclassified copy had no
  bin evidence. Withholding the emit, changing the copy, withholding
  the receiver and restoring the copy yielded distinct evidence.
- The package conflict, explicit JS request over .ts and bare import
  prevented all three operations from returning normal results.
  No blocked mutation wrote files. The ordinary version operation
  still produced three selected mutants. Explicit .mjs inside
  commonjs and a CommonJS assignment passed. An ES export inside
  .cjs did not. A comment and string resembling imports did not
  trigger the check.
- The first malformed example was a .ts file, so the extension
  check ran first. The additional .js copy produced a parse error.
  The [Rust batch](uls-entry/nextest.txt) again passed 12 of 13.
  The unchanged four-pack assertion still saw five shipped packs.

### What defeated the check

Read challenge/under.out, outer.out and inner.out together. The
first two retained the CommonJS manifest. Selecting only the child
directory removed that evidence. The driver reported one function
and exited zero. The same bytes retained the same package owner.
The command boundary changed the answer.

The import challenge copied the first line of the v8 version source,
a default import of validate. It was parsed but yielded no sites,
gaps or violations. The trial recognized a bare import, a dynamic
import and an extensionless file. It excluded imports that introduce
a binding. Stop both affected paths. The [audit](uls-entry/audit.txt)
preserves both misses. A [reader correction](uls-entry/diagnosis.md)
handled a leading dot in a relative path before the two completed
audits agreed. No native case was retried after a failure.

## Cost and limits

The [build](uls-entry/build.txt) took 60 seconds. The candidate grew
from 38,155,800 to 38,260,104 bytes, up 104,304 or 0.27%. The trial
added 217 Rust lines and six caller lines against 240. The affected
CLI module and new file together grew from 293 to 516 lines. New
scripts and replay total 219 plus 30 physical lines against 260.
The existing runner and R318 shell scripts contributed 73 reused
lines. These figures are incremental to the R318 pack and integration.
Scratch measured 824,140 KiB. No maintenance saving was established.

The check rereads files before dispatch. It assumes immutable input,
has no full component inventory and can withhold useful partial
measurement with the affected result. Matching bytes show neither
build origin nor module execution. The computed import, receiver
semantics, installed workflow and platform coverage remain open.

## Decision and COBESY check

Keep the source location, manifest, possible copy and unresolved
crossing as separate evidence. Derive package ownership once within
the reviewed repository and reuse it for each narrower scope. If
that context is missing, report the gap. Track module dependencies
even when an import introduces a name or there are no mutation sites.
The paired failures above must remain reproducible independently of
the positive cases. No dependency adoption, task plan or design
approval follows.
