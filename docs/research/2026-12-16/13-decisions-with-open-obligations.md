# R302 · A demonstrated difference can survive an open obligation

**Keep the refusal when a fixed input shows a difference. Leave
the unresolved choice open in the same report.** Lesscode's reviewed
step combiner already applies that precedence. A simpler sequence
of verdict updates preserved the individual refusal but lost the
overall refusal in 30 cases. This result supports reuse of the
decision rule. The [feasibility gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#decision-study--2026-12-16)
remains at **revise**.

- Written 2026-12-16 at 18:58 UTC. Setup began at 18:52:29 UTC.
  Build 18:55:08–18:55:51, fresh project observations 18:55:15–18:56:17,
  decisions 18:56:42–18:56:44, archive audit at 18:57 UTC.
- H-ULS-B3 follows [R301](12-native-observation-consumers.md).
  Completed the [frozen protocol](uls-decision/protocol.md) at the
  scope declared in 9781f7e. The audit was committed before decisions.
- [Requirements 4, 5, 6.3, 8.2 and 9.6–9.7](../../../.kiro/specs/unified-language-support/requirements.md)
  inform the controls. Only requirements are approved.

## What could disprove the rule

An equal sample cannot cover a choice of provider. Conversely, observing
a difference with the same fixed provider on both sides disproves
preservation for that invocation, even if other providers remain open.
Reject the proposed rule if it accepts an unresolved sample, drops
the gap, downgrades that demonstrated difference or reports a concrete
change from a disqualified run.

## Evidence boundary

The [replay kit](uls-decision/README.md) records source identity, control
code, build and launch commands, raw results, substitutions and checks.
Start from 399695f, native tree 97c161ad77262cb09706a75a78ae4da4fd484e49.
The same 42 unrelated paths as [R300](11-bindings-and-effects.md) were
excluded and retained their hashes. Reuse [its five pinned slices](uls-b/protocol.md),
licences, toolchains, dependency locks and exclusions. All 717 input
hashes matched before and after the launches.

The [21 fresh observations](uls-decision/fresh.md) reproduced archived
stdout in isolated processes. Each used a distinct scheduled ID.
The controller separately checked the actual source tree against arm
hashes, the host receipt against the schedule, and output against
both its digest and the earlier frozen expectation. The authority
for provider, site and consequence was the prior reviewed list.
This detects substitutions against those references. It does not
establish an exhaustive provider inventory or authenticate the host.

For each of six omissions, compare the state read after the same
error with the same provider. Examples include the Rust QR encoder
leaving one bit versus zero after DataTooLong and the public Commons
CSV line changing from 1 to 0 after strict EOF. For uuid the failing
path used supplied bytes and bypassed the optional generator. Retain
[R300's divergent choices](uls-b/effects.md) as separate open questions.
This study did not repeat the alternate providers.

## Results

The [140 rows](uls-decision/matrix.tsv) are controls derived from 16
project comparisons. The repeated answer stream matched byte for byte.
Each row kept the reviewed location, providers and consequence in
the incomplete check detail. Damaging a submitted gap did not remove
the trusted obligation.

| Concrete evidence | Cases | Simple aggregate | Reviewed aggregate |
| --- | ---: | --- | --- |
| Equal sample, intact gap | 10 | Not judged | Not judged |
| Equal sample, damaged gap | 40 | Not judged | Not judged |
| Different state, intact gap | 6 | Not judged | Refused |
| Different state, damaged gap | 24 | Not judged | Refused |
| Substituted run, source, output, status or body | 60 | Not judged | Not judged |

The 60 invalid submissions include five baseline substitutions with
identical source and output. Only the scheduled run differed. No
invalid arm supplied a concrete finding. No row was accepted. An
offline replay reproduced the matrix, and the independent audit
rejected a copy with the reviewed refusals changed to not judged.

[Verdict::not_judged](../../../native/src/step/verdict.rs) sets the
aggregate even after settle recorded a refusal. The [reviewed finish
function](../../../native/src/step/reviewed_check.rs) restores refusal
when a concrete first difference exists. The experiment made its
module and function public only in a disposable export. The example
passed a synthetic unavailable obligation to that solver-specific
function. The legacy detail calls it a solver check. No solver ran.
The application would need an accurate label and structured gap data.
The controller performed identity and metadata checks outside Lesscode.
No ordinary command accepted these new records, and the study exercised
neither the on-disk step lifecycle nor a positive acceptance path.

## Cost and next boundary

The spike used 284 physical lines against 310 allowed. This includes
47 for launch, schedule and build preparation, 95 for evidence handling,
52 for the Rust example and 90 for independent checks. R300's 149 lines
of observer and callback code and R301's 53 lines of site data remain.
One precedence rule served five languages without a language branch
in the native combiner. No prior implementation disappeared, a 0%
reduction. Production code, callers, tests and dependencies did not
change. There is no compression, solver, release or platform claim.

Close this bounded decision question. The native workflow still lacks
the independently derived binding, ordered history and dependent gap
needed to qualify any language. Keep 9.6–9.7 open. The next useful
feasibility study is Group C on the existing ordinary commands. Freeze
the available paths and the first missing prerequisite per target.
Do not feed these synthetic verdicts into protection, recording or
publication. A blocked path stays blocked. No production task generation
or resumption of the separate experiments follows.
