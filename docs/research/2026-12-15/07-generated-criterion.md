# R282 · The selected comparison ran, but guard accepted a different query

**Stop at committed evidence.** The Rust prototype generated the
criterion from the selected reply plan. The native checker executed it
and reproduced the fault and repair. Then the guard accepted the
fault's SAT query beside the repair's UNSAT answer. The source and
tests still matched the repair. This is a false acceptance of evidence.
The [gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#generated-reply-criterion--2026-12-15)
remains at **revise**.

Completed exploratory SG49 after [R281](06-csv-obligation.md) for
[§§1, 3 and 5](../../../.kiro/specs/solver-guided-reduction/requirements.md).
Execution 2026-12-15 08:38:58–08:43:52 UTC. Written at 08:45 UTC.
The [protocol](sg49/protocol.md) froze the controls before setup.
All defects were known controls. One of two harness repairs used.

## Hypothesis and falsification

A fresh comparison against a reviewed profile can generate the
executable criterion, block stale or omitted commands and keep the
same behavioral reference through protection. A different declaration
reaching the native check, a changed fault or repair outcome or an
invalid evidence commit passing guard defeats the respective claim.
The last condition occurred. No expansion followed.

## Frozen inputs and method

Linux at fe7c040, the MIT Lesscode reply specimen from e9ae411 and the
same unrelated working changes as [R280](05-obligation-planning.md).
The tracked diff and untracked checksum list matched its digests. The
[setup](sg49/setup.sh) prepared the verified SG38 archive outside the
execution mount. The mounted repository began with only 5447a31.
It received the source and test snapshots and their expected tree IDs.
The historical declaration stayed outside this mount.

[Bind](sg49/bind.rs) runs SG47 scheduling on a separate clean checkout,
compares it with the selected plan, checks test identity and rebuilds
the ordinary settings with SG46 discovery. It maps the one reviewed
adapter to a Rust command carrying SHA-256 digests of the plan,
[adapter inputs](sg49/adapter.sha256) and executable. It checks the
committed declaration before invoking the ordinary checker. The checker
runs that command in the step copy. The command repeats validation
before calling the unchanged SG38 Python criterion. The model checks
the ordered requests, judgments, attempts, terminal outcome and payload
against the two concrete executions. The observer remains supplied.

Run from the root with a fresh TRIAL. The expected last guard challenge
exits 1 because the native guard returned 0. Check guard.log for the
actual stage and result. Keep the failed evidence.

```bash
export TRIAL="$HOME/.cache/lesscode/sg49-replay"
s=docs/research/2026-12-15/sg49
for stage in setup build prepare replay; do
    bash "$s/$stage.sh" || exit 1
done
w="$TRIAL/sg46"
cp "$s/guard.sh" "$w/"
rc=0
TRIAL="$w" bash docs/research/2026-12-14/sg20/container.sh bash guard.sh > "$w/results/guard.log" 2>&1 || rc=$?
cat "$w/results/guard.log"
bash "$s/collect.sh"
echo "guard challenge status $rc"
```

## Evidence and results

[Receipts](sg49/receipts.tar.xz) SHA-256
`0e1004e3641dc00ed4a9c6af5947bef16c931b314f5f053d37dcb195a6e486b0`.
Extract and run `sha256sum -c SUMS` in results. The historical comparison
files were added at collection. See scheduled.json, regression.json,
generated.json, protected.json, the per-attempt links and command
receipts, raw solver and test outputs, first/, probes.bundle and
history.bundle. Each attempt names the preceding attempted revision.

The first changed-model control blocked, but the diagnostic lost the
filename. Retaining checksum stdout alongside stderr fixed attribution.
All seven [refusal cases](sg49/probe.py) then blocked before a check
directory or verdict appeared. These covered omission, a substituted
command, wrong plan digest, stale selection, changed lowering, changed
tests and the old command after replanning. The repeated SG47 controls
also blocked absent and wrong solvers while retaining the same plan.
Ordinary tests passed on the unsupported extra write.

The [independent comparison](sg49/compare.py) matched the original
declaration except scope order and command. All seven native rows
matched. Ten faults were noticed in with_repairs and one missed.
The [replay](sg49/replay.py) required exact original source and test
tree identities. The pinned test changed the selected plan while the
comparison reference stayed at 5447a31.

| Original → fresh revision | Selected plan prefix | Result |
| --- | --- | --- |
| db09747 → 3edc331 | f99ac37ccd93 | Tests and faults passed. Criterion refused 77 differences in 399 histories. SAT witness [2,6,2] and shortest [6,0] replayed. |
| f043691 → 0b35904 | d50584138d81 | Only the unrecognized-stop regression failed among 13 tests. No comparison ran. |
| 0b4af29 → 3dc8a5c | d50584138d81 | Tests and faults passed. Zero differences in 399 histories, bounded UNSAT. |

Both executed comparisons had zero prediction errors on both sides.
At [record and guard](sg49/guard.sh) there was one append and a
byte-identical repeat. The clean evidence commit c310f2c passed.
Replacing the declaration with the old one in 49b1c6b failed as
required. Substituting only query.smt2 in ed517e1 passed incorrectly.
The independent archive check confirmed the exact two query files
and unchanged answer and selection. Inspect from extracted results.

```bash
git clone -q -b step/replies history.bundle replay
git -C replay diff --name-only step/replies origin/changed-query
git -C replay show origin/changed-query:.kiro/specs/replies/query.smt2 | cmp - missed/query.smt2
git -C replay show origin/changed-query:.kiro/specs/replies/solver.out | cmp - repair/solver.out
cat clean.guard declaration.guard query.guard
```

## Limits, costs and next decision

[Native execution](../../../native/src/step/check_runs.rs) records
the criterion command and status. [Guard](../../../native/src/step/guard.rs)
checks the accepted verdict, base and [hashes](../../../native/src/step/context.rs)
of scoped sources, tests and declaration. The plan digest is in that
declaration. The guard does not compare the committed selected.json,
query or answer with the executed artifacts. Only the query substitution
was challenged separately here. The external adapter cannot enforce
entry through itself in an installed CLI.

The unchanged repair removes one source line, six of 2,001 tokens and
three of 1,591 nodes. No helper or caller moved. The six-file graph
grew from 22 to 23 calls with six edges. The pin adds 15 lines.
Research adds 158 Rust, 206 Python and 139 shell lines plus eleven
digest entries. Kiro measured four files, 156 additional statements,
zero errors and four warnings on repeated probe path definitions.
Shell is outside that measurement. The full baseline already had 631
errors and four parse failures. No useful net reduction, installation,
other language, general model inference or production adoption follows.

The [next experiment](../../../.kiro/specs/solver-guided-reduction/research-loop.md#next-decision-after-sg49)
must first reject the same changed query at the evidence boundary.
