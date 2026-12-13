# Import scanner fault evidence

On 2026-12-13, lesscode-core 2.5.1 checked `df71629` against `05bbc01`
with the unchanged [declaration](step.json) and fresh external copies.
Both `step check` and `step record` exited zero. All four workers passed
their closing baselines on each side. The [verdict](verdict.json) reports
35,305 → 35,190 tokens across six Rust files. The declaration ties no
separate criteria, so the CLI omitted the provisional criteria receipt
`evidence.json`. This report summarizes the two driver receipts.

| Function | Detected before → after | Missed before → after | Timeouts before → after |
| --- | ---: | ---: | ---: |
| top_level_kinds | 6 → 8 | 2 → 0 | 0 → 0 |
| imported_names | 6 → 6 | 0 → 0 | 0 → 0 |
| scan_imports | 10 → 8 | 0 → 0 | 2 → 2 |
| derive_surface | 8 → 13 | 5 → 0 | 0 → 0 |
| Total | 30 → 35 | 7 → 0 | 2 → 2 |

The deleted alias field lookups account for baseline faults 21 and 22.
The other 37 sites match by text, operator and line adjusted for the
13-line deletion. All seven [previous misses](behavior.md) were detected.
Baseline faults 1, 8, 27 and 31–34 correspond to candidate faults 1, 8,
25 and 29–32. No detected fault at a retained site became a miss.

Negating the traversal condition (15 on both sides) and dropping the
level update (26 → 24) timed out with exit 124 after about 190 seconds
on each side. These correspond to wider plan faults 25 and 36. The
same operations in `scan_uses` (plan 37 and 56) timed out in the
[plan](../../task_136_handover.md) and were outside this check. All four
remain unresolved. See the [separate behavior comparison](comparison.md)
for replay coverage and the temporary allocation.

SHA-256 of local receipts in `~/.cache/lesscode/import-reduction/g4-work/`

```text
8a6c5d206d366c077dedcd760c770b5b40676ec4cbee999420b19675c4668968  base-run.json
08cf456948a8c32aef0a55f13b4fd37dfe33f7da5bd7dcacb256b3749508154a  step-run.json
```

## Recheck after the Unix test correction

All-target Clippy rejected the decimal permission mode in the new test.
Commit `b8440a7` spells zero as `0o000`. The guard refused the earlier
verdict as expected after the test changed. The new check reused all 39
matching baseline outcomes and ran all 37 candidate faults afresh.
Both sides passed all four closing baselines. Every site, operator,
mutant SHA-256 and outcome class matched the corresponding first run.
The check and record exited zero again. The ledger retains both entries
for this single change. No override was used.

SHA-256 of the recheck receipts in `~/.cache/lesscode/import-reduction/g4-final/`

```text
670a0342c1dff8a00fe0293d25eb1048352eba11ec69b5ff4ef482f1b8b1485f  base-run.json
eb2645ad1731c4dd521b7d86bf76379d1bcd1916e0f384d977b3975e8a72d24f  step-run.json
```
