# Release review · Lesscode 3.0.0 · 2026-12-19

**Published** — The owner approved [v3.0.0](https://github.com/norandom/lesscode/releases/tag/v3.0.0) at
[827a1b28](https://github.com/norandom/lesscode/commit/827a1b289da6689e3ac4d10afdf2c53a2de7d696)
after the [qualification review](https://github.com/norandom/lesscode/commit/3e92cea044c5673633140de327dd1d978994e856).
The [signed publication](https://github.com/norandom/lesscode/actions/runs/50545670489)
and [download checks](../../../../task_368_handover.md) passed. All 15 tasks
and [44 criteria](../../release-closure.md#complete-criteria-coverage) are covered.
These results apply to the tagged commit.

## Five original projects

One offline Linux installation from the locked native manifest, built
with Rust 1.98.1 in the release profile, supplied the ordinary CLI.
The executable identified itself as lesscode-core 3.0.0. Its SHA-256
is `10d05edf8a6d59d7b357c83a3ce10a4df407796d73651ea6149cddcb73e24523`.
[Installed histories](history.json.xz) include the worker identities,
independent evidence, timings, mutations and publication summaries.
Use the [original project procedure](../original/README.md) with
phase `history` and [audit](../original/audit.py) to reproduce them.

| Reviewed responsibility | Sources | Tests | Independent evidence |
| --- | ---: | ---: | --- |
| Python · more-itertools relative_seek | 3 | 1 | Original pytest case, captured calls and cursor state |
| JavaScript · yocto-queue enqueue | 1 | 1 | AVA entry and queue occupancy including undefined |
| TypeScript · typescript-collections Queue.dequeue | 17 | 1 | Compiler resolution, loaded emit and Mocha test identity |
| Java · Commons Collections CircularFifoQueue.add | 2 | 5 | JUnit entry, selected class and size across the null error |
| Rust · arrayvec ArrayString.try_push_str | 7 | 1 | Feature selection, compiled integration test and pre-error state |

Counts describe the reviewed source and test sets. The build inputs
are additional. Each responsibility spans multiple files. For every
project the inventory matched its frozen distribution. The original
test call selected the same sources for joint measurement and planning
on both Git trees. The worker verified the provider, test and artifact.
Each unchanged and equivalent edit passed. The original tests missed
the injected fault. A distinguishing input exposed it and a new
regression failed before the repair. Complete repairs passed check,
record, duplicate record and committed guard with one ledger row.
Fresh clones refused inherited authority and partial publication,
then replayed the negative controls and repair.

The checks challenged stale manifests, omissions, competing providers,
the wrong test, substituted artifacts, reordered and incomplete evidence.
The [40 binding controls](../qualification/bindings.json) matched exactly.
All 14 focused nextest checks passed, including captured effects and
dispatch. [Additional histories](histories.json) cover five small
projects and both earlier Python and JavaScript reviews, including
fresh and stale cases. The six [unprotected suite outcomes](../qualification/upstream.json)
matched exactly. During fixture staging the original JavaScript launcher
was missing. The first setup stopped before invoking the candidate.
The runner retained the log, copied the verified launcher and ran from
an empty fixture directory.

### Limits

The supported path starts at a reviewed call with a pinned snapshot.
[Inventory results](distributions.json) and [structural diagnostics](operations.json)
also retain the wider searches. Those searches did not establish the
receivers. Python and TypeScript were truncated. The Java root hit the
file cap and the queue subset remained incomplete. Python and Rust
analysis returned 1. JavaScript and Rust returned measurable scopes.
TypeScript resolved the relative namespace import and emitted ten mutation
files where the earlier attempt refused. Neither available mutation files
nor a broad graph establishes a protected history. Dynamic targets,
unknown dialects, unsupported features and missing observations stay
outside the demonstrated cases. An invalid mutant never counts as a kill.

## Integration, migration and compatibility

- [Ten integrated histories](crossing.json.xz) and [operator log](crossing.log)
  repeat the [reviewed import](../crossing/README.md). Three accepted.
  The caller fault and the compensating edit changed all four requests.
  Missing or stale endpoints left five histories incomplete. All seven
  refused record. Four uncommitted substitutions refused planning. The
  claim covers the deployed pair under the pinned review.
- [Migration and isolation](migration.json) matched the 16
  [legacy command results](../legacy-comparison.json) and all 312
  pre-A decisions. The retired experimental R341 format still loses
  60 acceptances and gains none. The 30 intact and masked checks
  matched the previously archived matrix. Removing Node affected both
  JavaScript and TypeScript. Other removals affected one language each.
  All 25 structural operations worked with an empty search path.
- Follow the [qualification procedure](../qualification/README.md)
  including [isolation](../migration/README.md). Use the prior 4.2
  matrix for the comparison and a new final directory for execution.
  Place the [launcher](../observed/original.py) at /trial/original.py.
  Read the [upgrade notes](../../../../../docs/releases/3.0.0.md),
  [driver](../../../../../docs/driver.md#start-from-a-reviewed-test-call)
  and [review contract](../../../../../docs/steps.md#reviewed-observations)
  alongside the [capability matrix](../../../../../README.md#what-you-can-do-with-it-today).
  Existing Python discovery and legacy receipts retain their own rules.

## Platform verification

[Native core correctness](https://github.com/norandom/lesscode/actions/runs/50534175405)
passed all six jobs on the candidate. The Linux Dagger artifact matched
the revision, all 26 exit records were zero, and the SG56 checksums and
12 record plus eight guard refusals verified. Linux ran 790 tests with
31 skipped. The local offline build separately passed formatting,
strict Clippy, 790 nextest cases with 31 skipped and a doctest command
with zero cases. [Budgets](4.3-budgets.json.xz) covered 181 files,
174 within limits and seven existing dispositions, with no breaches,
omissions or extra files.

[Unsigned packaging](https://github.com/norandom/lesscode/actions/runs/50534232015)
passed all five targets. [Job results and archive digests](platforms.json)
show signing and publication skipped. The real-project rehearsal ran on
Linux. The hosted jobs establish native platform and packaging coverage.
[Group R](https://github.com/norandom/lesscode/actions/runs/50533827762)
also passed all six jobs on 9a7b148a.

## Shared code and whole cost

[Git object comparison](cost.json) includes the release baseline, plan
and candidate. Physical lines include inline tests and comments. The
plan delta counts every caller and helper in its owning file, with
renames disabled. Earlier changes since v2.5.1 include unrelated work.

| Engine lines | v2.5.1 | Plan 85261a25 | Candidate 827a1b28 | Added | Removed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Language adapters | 171 | 2,324 | 2,517 | 193 | 0 |
| Common adapters | 6,537 | 6,638 | 8,100 | 1,477 | 15 |
| Scope | 824 | 824 | 2,968 | 2,144 | 0 |
| Step | 8,296 | 12,055 | 13,985 | 1,977 | 47 |
| Other engine | 20,370 | 20,364 | 20,458 | 153 | 59 |
| Total | 36,198 | 42,205 | 48,028 | 5,944 | 121 |

| Tracked bytes | v2.5.1 | Plan 85261a25 | Candidate 827a1b28 | Change from plan |
| --- | ---: | ---: | ---: | ---: |
| Cargo manifests and locks | 564,555 | 591,812 | 592,693 | 881 |
| Common adapters | 233,981 | 237,976 | 287,333 | 49,357 |
| Distributed skills | 102,419 | 103,168 | 104,262 | 1,094 |
| Language adapters | 5,046 | 75,829 | 83,030 | 7,201 |
| Other Kiro | 3,231,861 | 4,382,514 | 4,511,306 | 128,792 |
| Other documentation | 80,613,654 | 80,640,684 | 80,655,710 | 15,026 |
| Other engine | 742,246 | 741,801 | 744,960 | 3,159 |
| Other native files and configuration | 1,666,553 | 1,675,286 | 1,685,847 | 10,561 |
| Other tracked files | 29,805,735 | 29,812,323 | 29,813,520 | 1,197 |
| Published qualification | 0 | 0 | 494,793 | 494,793 |
| Research and archives | 2,036,655 | 29,151,933 | 33,571,743 | 4,419,810 |
| Scope | 28,246 | 28,246 | 101,616 | 73,370 |
| Step | 313,292 | 447,754 | 517,850 | 70,096 |
| Tests and fixtures | 1,330,624 | 2,180,638 | 2,383,507 | 202,869 |
| Tooling and CI | 702,041 | 708,090 | 708,090 | 0 |
| Total | 121,376,908 | 150,778,054 | 156,256,260 | 5,478,206 |

Inline review traced the common path through inventory, receiver
selection, revision checks, observation plans, selected attempts and
the existing publication readers. The shared adapters, scope and step
account for 5,536 net lines since plan approval. Language rules remain
in adapters and provider selection. The engine delta covers 32 new and
23 modified files. It adds 5,823 net lines. This is an additive change.

The single new MIT JavaScript grammar is pinned in three lockfiles.
Project runtimes, the trusted worker, test entry, providers, independent
oracle, build inputs and review pin still need operator attention.
Manual hours were not measured. The rehearsal covered five project
histories, five small controls, two prior protection histories, five
tool substitutions and a separately reviewed crossing. Tracked byte
totals exclude this subsequent report and its new receipts.

The five original histories ran 211 commands. The longest command took
713.592 seconds. All selections and ordinary counts matched
[Group R](../group-r.md). The retained local archive contains 5,798
files, 112,083,263 bytes before compression and 9,444,752 bytes after.
The 65,745 bytes of new published receipts exclude this review.
The installed executable, five Git bundles and hosted evidence are
retained separately. See [checkpoint 367](../../../../task_367_handover.md).
