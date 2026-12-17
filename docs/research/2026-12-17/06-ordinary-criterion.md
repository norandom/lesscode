# R314 · The step caught the cursor fault but accepted evidence from a different run

- Report written 2026-12-17 at 14:57 UTC.
- Execution on 2026-12-17 from 14:51:19 to 14:53:17 UTC. Offline replay through 14:54:48 UTC.
- Completed · **revise** · group 232, ordinary changes (C).
- [Requirements](../../../.kiro/specs/unified-language-support/requirements.md) 5.4, 6.1–6.3, 6.5, 8.1–8.3, 9.1–9.2 and 9.5.
- H-ULS-N · preregistered [protocol](uls-criterion/protocol.md).
  Follows [R313](05-signer-yields.md) and reuses the [R309 comparison](01-python-cursor.md).

## Decision

A declared command made the ordinary step refuse a change that left
the caller's stream unread. Recording the repair still succeeded after
the failed attempt's provisional evidence replaced the repair's copy.
The committed guard accepted it too. **The repair was valid. The
attached evidence described a different revision and a failed check.**
Keep the command as a way to exercise a known observation. Publication
under requirement 8.2 remains open.

## Hypothesis and falsification

R313 studied how to tell which receiver ran. Here the public difference
is already known. Can a developer use the existing step commands to
refuse the change, accept its repair and keep the evidence with the
right attempt? Reject the first claim on any wrong verdict or change
to test or mutation coverage. Reject the second if either publication
command accepts stale inputs or substituted evidence. Run the latter
control last and stop there.

## Frozen inputs and method

At 14:49:23 UTC commit 41ff9d3 fixed the protocol and [inputs](uls-criterion/inputs.sha256).
At 14:51:17 UTC 56b8e46 fixed the [programs](uls-criterion/freeze.hash),
[fixture hashes](uls-criterion/frozen.sha256) and [heads](uls-criterion/heads.txt).
Lesscode started at f1e54ea. The 42 unrelated working paths were
outside the inputs. The porcelain listing hashed to
`8df2521e8f13e4bdc1f3121c6be24d7f63f3826fd5e0ae065713c71c43b17895`.
No dirty source was copied into the histories.

- Use the [Group A binary](../2026-12-16/uls-a/README.md), driver
  2.5.1 and Python pack
  `5875c6ac8a24e219ce7e2a9f0887ac96183da3a7166ca378d140d7fe58116ed7`.
  [Identities](uls-criterion/environment.txt), [pinned packages](uls-receivers/packages.sh)
  and [Docker invocation](uls-receivers/run.sh) cover Linux x86_64,
  two CPUs, 2 GiB, no network, Git 2.39.5, Python 3.11.2, pytest
  9.1.1 and pytest-xdist 3.8.0. Use two step workers and the
  unchanged [runner](../2026-12-16/uls-c/runner.sh).
- Use itsdangerous 2.2.0 at 096c8d42545d3b68ea21a4f890fb2b2d8979c0bd
  ([BSD-3-Clause](uls-planning/itsdangerous-LICENSE.txt)). Keep all
  eight source files, pyproject.toml and test_serializer.py. Focus
  on Serializer.load, selecting no functions in the other seven
  files. Exclude other suites, documentation and packaging. The
  [five histories](uls-criterion/fixtures.py) retain R309's two
  base commits with identical trees. Tests and product edits are
  separate commits. Only the protected fault and repair include
  the earlier test_cursor.py regression.
- Add criterion `stream-position` running `python3 -I -B tests/cursor.py`.
  Commit the [observer](../2026-12-16/uls-b/observe.py) as
  tests/read_stream.py, R309's original plain output as
  tests/reference.txt and the [comparison](uls-criterion/cursor.py)
  under the test root. A direct run on the original reproduced the
  reference. The step runs the command on its candidate copy after
  project tests and mutations. Compare stdout byte for byte. Preserve
  output and source, test and configuration hashes in cursor.json
  separately from the native receipt. The observer and reference
  were supplied manually. No solver, random sampling or new model.

## Evidence and results

The [archive](uls-criterion/records.tar.xz) contains the live transcript,
exact commands and timestamps, declarations, runs, verdicts, observations,
test logs and Git bundles. Use the [replay instructions](uls-criterion/README.md)
and [audit output](uls-criterion/audit.txt) to check these results.

| Candidate | Seconds | Ordinary decision | Last check |
| --- | ---: | --- | --- |
| Original | 23.671 | Accept | Cursor matched |
| Extra newline | 24.144 | Accept | Cursor matched |
| Replace f.read() with f.getvalue() | 23.703 | Refuse | Only the cursor criterion failed |
| Same fault after adding regression | 22.090 | Refuse | Project test failed |
| Restore f.read() | 23.256 | Accept | Cursor matched |

The signed input returned 7, the invalid input raised BadSignature
and the alternate loader returned 7. The fault changed positions
29, 3, 3 to 0, 0, 0. R309 accepted that fault without the criterion.
All four executed comparisons matched the corresponding R309 plain
outputs and their own committed inputs. The protected fault stopped
before the comparison. All four first-run logs showed
`test_bad_stream_is_consumed` failing with 41 passes. Its candidate
mutation run was void. The nine completed sides each killed one
`arg_swap` at 349:26. Operator, mutated file digest, classification,
focus, size and source identities matched R309 by side. Passing
receipts alone do not enumerate the pytest outcomes.

| Committed control | Record exit | Guard exit | Result |
| --- | ---: | ---: | --- |
| Fault | 1 | 1 | Refused, no ledger |
| Protected fault | 1 | 1 | Refused, no ledger |
| Repair | 0 | 0 | Repeated record left one byte-identical entry |
| Append newline to tests/reference.txt | 1 | 1 | Changed test detected, no ledger |
| Replace only provisional evidence | 0 | 0 | Accepted despite disagreement |

The last two histories branched separately from repair evidence
commit ae800ad before recording. In 88cb885 only
`.kiro/specs/trial/evidence.json` changed. It now named f52036e
and exit 1 instead of 4670f53 and exit 0. The ledger still pointed
to the unchanged repair verdict with SHA-256
`56c52fea04114d650b1bdeac520bd3ce49b1ade3cd63225d5bb4e8134cc9a61b`.
The [controller](uls-criterion/study.py) stopped after this control.
Two [offline audits](uls-criterion/audit.py) matched. A third replay
from the final archive without the native binary matched too. The
research audit rejected altered cursor output, mutation counts and
a mismatched verdict digest in three separate controls.

## Limits and interpretation

The [step contract](../../steps.md) explains the distinction.
[Check runs](../../../native/src/step/check_runs.rs) execute the
criterion. The [provisional receipt](../../../native/src/step/verdict.rs)
records its command, status, revision and input identities. The public
output stayed in the work copy. [Record](../../../native/src/step/record.rs)
ties the ledger to the verdict. [Guard](../../../native/src/step/guard.rs)
checks the decision and declared inputs. Neither command established
that the separate provisional file belonged to that verdict. This
limits reuse for the stronger contract. It does not show acceptance
of faulty source or invalidate the earlier receipt's documented meaning.

All 17 invocations took 117.526 seconds cumulatively within 420.
The five checks used 116.865 seconds against R309's 139.54. Every
check met 60 seconds. Single runs at different times cannot establish
a speedup. Scratch measured 101,688 KiB after replay and 142,236 KiB
after a clean setup check, within 512 MiB. The initial replay notes
omitted the B variable used by the package script. The corrected
instructions reproduced the package digest in a clean shell at
14:57 UTC without repeating the trial. No build,
retry, dependency change or manual verdict translation was needed.
Added support used 316 physical script lines, 23 replay command lines,
13 declaration lines and 9 reference lines, 361 of 400. Including
the reused observer, runner, container and package scripts adds 111,
for 472 of 550. The six existing step modules for check, check_runs,
context, verdict, record and guard total 1,272 unchanged lines.
No compression or adoption claim follows.

## Tool/spec consequence and next gate

The [provisional design](../../../.kiro/specs/unified-language-support/design.md#ordinary-criterion)
must tie any new observation claim to the exact evidence at check,
record and committed guard. Preserve legacy interpretation. The
[gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#ordinary-criterion)
remains at revise. Automatic derivation, protection setup, reviewed
solver paths, installed support, other languages and crossings were
outside this trial. No further trial or implementation is authorized
by this result.

## COBESY check

The failed publication control is part of the replay target. Compare
the two committed histories and the native exits before drawing a
conclusion from the separate audit. The original observation and
its expected output share a manually chosen program.
