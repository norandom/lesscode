# R258 · Line-set admission changed four searches and missed the yield threshold

Written and executed 2026-12-14 UTC. This is the paired evaluation in the
same task group as [R257 qualification](16-line-set-observation-freeze.md).
The [SG25 protocol](sg25/protocol.md) was committed at 97fc76a before the
new seeds were run. The first generation ran from 16:10:32 to 16:10:34 UTC.
The experiment follows the [approved design](../../../.kiro/specs/solver-guided-reduction/design.md).

## Decision

Keep the existing guided hybrid as the control. Across 20 paired seeds and
four fresh edits, control detected 56 of 80 seed–edit combinations (70%)
and the additional observation detected 55 (68.75%). The paired difference
was −1.25 percentage points with a 95% bootstrap interval of [−3.75, 0].
The frozen criterion required a gain of at least ten points and a positive
lower bound. Three seeds per arm found all four edits. The
[prototype gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md)
remains **revise**.

| Fresh edit | Control seeds detecting / 20 | Line-set seeds detecting / 20 |
| --- | ---: | ---: |
| Treat the terminal separator as another line | 10 | 10 |
| Sort the expected text in the mismatch witness | 19 | 19 |
| Classify a matching suffix as a truncated prefix | 16 | 16 |
| Drop empty-payload events from the ordering check | 11 | 10 |

## Where the extra observation mattered

Each arm executed two free starts and 64 charged comparisons at each seed
(1,320 clean monitor calls per arm). The treatment added a corpus parent
only when the combination of the z aggregation cell and the Boolean was
new. Four seeds each admitted one parent on that basis alone. Their first
additional admissions occurred at charges 40, 20, 44 and 20 on seeds
16614, 16616, 16618 and 16619 respectively. Each additional parent was
later selected by the queue. The two arms produced identical inputs in
the other 16 seeds. Only seed 16616 changed which edits were detected.

| Across 20 seeds | Control | With line-set admission |
| --- | ---: | ---: |
| Solver proposals concretely satisfying the requested cell | 40 | 40 |
| Queue selections of previous solver proposals | 25 | 26 |
| Duplicate inputs within a seed | 16 | 15 |
| Median original aggregation cells reached / 192 | 79 | 79.5 |
| Median search elapsed time per seed | 62.37 ms | 62.37 ms |

Elapsed time was recorded from entry to the search loop through the final
response and admission decision. It includes the queue, solver, observation
and transport, and excludes process startup and offline scoring. The median
paired difference was −0.39 ms in this run. [R257](16-line-set-observation-freeze.md)
separately measured the per-call cost. Neither timing establishes a speed
advantage across hosts.

## Replay and evidence

Both arms call the real Rust module at 740311d and use the LibAFL queue and
Z3. Each treatment call emits the qualified clean Boolean from the grouped
texts. A separate replay of the SG23 control at ad77935 on the fresh seeds
matched all 1,320 control decisions and all 80 control query/answer files.
A repeat of both arms reproduced all 2,640 ordered decisions and all 160
query/answer files. The generator received the qualified observation code.
The panel, qualification cases and scores entered the scratch workspace
only after generation and sealing. The foreground researcher knew the edits.

The scorer replayed 1,362 distinct pairs on six uninstrumented binaries.
It checked all clean record hashes, each admission, each treatment Boolean,
the equivalent control, every decoded solver assignment and the reached
grouping cells. Each binary passed the five ordinary nextest tests. The
[receipt archive](sg26/receipts.tar.xz) contains the ordered decisions,
timings, charges to first detection, solver queries and answers, and logs.
The retained archive was extracted and its contents matched the scored
results. The [summary](sg26/summary.json) provides all 20 paired differences.

From the repository root, export TRIAL as a new absolute scratch directory
and run the following scripts with bash in order. Setup fetches locked
dependencies; generation, repeats and scoring run offline.

1. [setup.sh](sg26/setup.sh)
2. [generate.sh](sg26/generate.sh)
3. [repeat.sh](sg26/repeat.sh)
4. [score.sh](sg26/score.sh)

This completes qualification and evaluation of the additional admission
rule on the frozen stream-monitor panel. The interval describes variation
across seeds on that panel. The tested rule adds little beyond the
existing admission signals at this budget. The experiment supplies no
end-to-end code reduction, cross-platform result or different-code verdict.
