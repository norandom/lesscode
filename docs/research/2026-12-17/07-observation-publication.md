# R315 · Record and guard rejected evidence from another attempt

- Report written 2026-12-17 at 15:08 UTC.
- Execution on 2026-12-17, UTC. Build 15:03:25–15:04:29,
  live commands 15:04:57–15:07:18, offline audits through 15:07:30.
- Completed · **revise** · group 233, ordinary changes (C).
- [Requirements](../../../.kiro/specs/unified-language-support/requirements.md)
  6.2–6.3, 8.2–8.3, 9.2 and 9.5.
- H-ULS-O · preregistered [protocol](uls-receipt/protocol.md).
  Follows [R314](06-ordinary-criterion.md).

## Decision

The disposable native build rejected all 11 changes to the committed
repair at both publication commands. The same build preserved all
five legacy decisions, including R314's acceptance of the valid repair
with unrelated provisional evidence. Keep the shared validation of
versioned evidence in the provisional design. **The observation still
comes from a manually supplied program.** The experiment does not
establish which build or invocation produced that program's report.
Requirement 8.2 remains open.

## Hypothesis and falsification

R314 needed an external audit to find the disagreement. Can the two
ordinary publication commands check the same observation inside
Lesscode, while looking at different sources of evidence? A false
acceptance, lost mutation, changed legacy answer or confusion between
disk and commit would refute this design for the tested cases. Merely
checking the digest would fail the three controls that updated it.

## Frozen inputs and method

02577ff fixed the protocol and [inputs](uls-receipt/inputs.sha256)
at 15:02:19 UTC. Exported native and .kiro/vocabulary.toml from
98fac0c2d85ae6c9b3525c5a92816e5b6998cf48. The 42 unrelated working
paths stayed outside the export. Their porcelain listing hashed to
`8df2521e8f13e4bdc1f3121c6be24d7f63f3826fd5e0ae065713c71c43b17895`.
ad54ae1 froze the [programs](uls-receipt/freeze.hash),
[binary and sources](uls-receipt/frozen.sha256) and [fixture revisions](uls-receipt/heads.txt)
at 15:04:56 UTC. Reapplying the [patch](uls-receipt/native.patch)
to a clean export reproduced the step sources used for compilation.

- Use the [same scope and controls](uls-criterion/protocol.md) as R314.
  itsdangerous 2.2.0 at 096c8d42545d3b68ea21a4f890fb2b2d8979c0bd
  ([BSD-3-Clause](uls-planning/itsdangerous-LICENSE.txt)), all eight
  source files, pyproject.toml and test_serializer.py. Only the
  protected fault and repair add test_cursor.py. Other suites,
  packaging and documentation excluded. Focus on Serializer.load.
- [Cases](uls-receipt/cases.py) reconstruct the five R314 commits.
  Each adds one declaration commit naming a test reference and
  cursor.json under the versioned observation_v1 field. The sixth
  uses the unchanged original and replaces the command with
  `python3 -I -B -c pass`. The [observer](../2026-12-16/uls-b/observe.py),
  [comparison](uls-criterion/cursor.py), original reference, runner,
  two workers and mutation policy stay fixed. No solver or sampling.
- [Build log](uls-receipt/build.txt) and [script](uls-receipt/build.sh)
  cover the locked offline Cargo build with Rust 1.98.1. The image
  lacked rustfmt. No formatter ran or tool was installed. Used
  [Linux Docker](uls-receivers/run.sh) with two CPUs, 2 GiB and no
  network, Git 2.39.5, Python 3.11.2, [pytest 9.1.1 and xdist 3.8.0](uls-receivers/packages.sh).
  Driver 2.5.1 and the Python pack digest matched R314. No grammar
  or dependency change.
- The [controller](uls-receipt/run.py) verifies the same checked
  functions, size, source and test identities, mutation sites,
  mutated digests, classes and plain observations against R314.
  The new check reads a fresh local report up to 65,536 bytes and
  the committed reference. It embeds the actual and expected text
  in the evidence and hashes the serialized evidence into the verdict.
  Record and guard reuse the same checks for the digest, revision,
  base, inputs, criterion, exit and agreement with the reference.
  Only the declaration opts in. Existing receipts keep their meaning.

## Evidence and results

The [archive](uls-receipt/records.tar.xz) preserves commands, raw
output, receipts, four regression failure logs, working copies and
bundles. Follow the [replay instructions](uls-receipt/README.md)
to reconstruct the [audit](uls-receipt/audit.txt).

| Candidate | Seconds | Decision |
| --- | ---: | --- |
| Original | 22.315 | Accepted |
| Equivalent newline | 22.403 | Accepted |
| Unread stream | 22.280 | Refused by the criterion |
| Same fault with regression | 21.680 | Refused by project tests |
| Restore the read | 23.714 | Accepted |
| Exit zero without a report | 23.370 | Not judged |

Signed 7, BadSignature on the invalid input and alternate 7 remained
unchanged. The missed fault left positions 0, 0, 0 against 29, 3, 3.
All four reported comparisons matched R314. The protected regression
failed before candidate mutation. The nine other sides and both sides
of the sixth check each killed the same argument swap at 349:26.
Both publication commands refused both faults and the incomplete case.
The latter correctly retained exit zero and withheld acceptance, but
also said the command failed. Separate command success from observation
completeness in the user-facing result.

Repair c9280ec produced evidence with SHA-256
`1ac69c84863cd7b5d3b2aa36c94743344f64912350e2f1918c380bc49ec61d31`.
The verdict carried that digest. Recording twice left one identical
entry naming verdict SHA-256
`543956aadc7b7e050a8ee33cb995451048450ca950a4c252e48fc527b65716c1`.
Guard accepted f662ee6. The 13 controls below use separate copies
of 159ef6e before the ledger commit.

| Change relative to the accepted pair | Cases | Record | Committed guard |
| --- | ---: | --- | --- |
| Changed reference, missing evidence or missing verdict | 3 | Refuse | Refuse |
| Failed evidence, other passing evidence or extra newline in evidence | 3 | Refuse | Refuse |
| Missing digest or unknown verdict version | 2 | Refuse | Refuse |
| Recompute digest after changing revision, criterion status or actual observation | 3 | Refuse | Refuse |
| Failed evidence on disk only | 1 | Refuse | Accept |
| Missing committed evidence restored on disk only | 1 | Accept | Refuse |

The last record used the complete working pair. Its new ledger
remained uncommitted. Guard correctly found no committed evidence.
On the five original bundles both commands refused the faults and
stale reference and accepted the repair and legacy substitution.
The [offline reader](uls-receipt/audit.py) reproduced the decisions
twice and rejected separate changes to observation, digest and ledger
linkage. It ran without the native binary.

## Limits and interpretation

The first five checks used 112.392 seconds against 116.865 in R314
and a ceiling of 150. A single comparison cannot establish a speedup.
All checks met 60 seconds. The slowest of 45 publication calls took
0.139 seconds against two. All 51 commands took 139.336 seconds
cumulatively within 480. One build took 63 seconds by Cargo. Scratch
measured 499,912 KiB after replay within 2 GiB. No completed retries
or manual verdict translation.

The native patch added 118 physical lines against 200 and deleted six.
Five existing modules plus the new module grew from 1,134 to 1,246
lines, up 112 or 9.9%. Record uses the existing call into guard.
New research support used 317 script lines, 26 replay lines and
32 added declaration lines across six copies, 375 of 400. Including
118 native additions, 333 reused script lines and the existing 13
criterion and nine reference lines yields 848 of 950. The external
audit remains necessary for research review. No compression or adoption
claim follows.

This prototype compares the report's public text. It cannot establish
that a truthful observer ran against the intended built modules. The
separate audit checks file hashes that native publication does not.
Matching revision fields cannot distinguish two executions of the
same revision. No unique run identity, concurrent change check or
independent trust anchor was demonstrated. The protected fault
stopped before emitting observation evidence. Overrides, independent
automatic derivation, binding ambiguities, reviewed solver paths,
installed migration, other languages and crossings remain outside scope.

## Tool/spec consequence and next gate

Keep the [version and publication checks](../../../.kiro/specs/unified-language-support/design.md#ordinary-criterion)
as a candidate for reuse. Separate command status from the observation
decision. Establish the source of the report and the identity of the
execution before relying on its contents. The [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#observation-publication)
remains at revise. No production change or further study follows
automatically.

## COBESY check

Replay the legacy and opt-in pairs separately. The missing-report
diagnostic and the accepted legacy substitution remain in the
transcript. Inspect the two working copies alongside their commits
when judging the opposing answers.
