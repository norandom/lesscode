# Import behavior before the reduction

On 2026-12-13 the Linux container ran the unchanged native implementation
from `df71629`. [Frozen inputs and streams](fixtures.json) contain the exact
argument vectors, UTF-8 input bytes, stdout, stderr and statuses for 11 calls.
From the clean clone, after the declared example setup, run the following
on each revision with the container and mounts from [136](../../task_136_handover.md).
Set `revision` to the checked-out commit. The executable path is relative to
the checkout. The absolute data path stays fixed because it appears in stdout.

```sh
spec=.kiro/specs/surface-import-reduction
docker exec -w "$PWD" lc-import-reduction cargo build --locked --manifest-path native/Cargo.toml --bin lesscode-core
docker exec -w "$PWD" lc-import-reduction python3 "$spec/replay.py"
sh "$spec/event_order.sh" "$revision"
```

All nine derivations exited zero. Both syntax checks exited one with
line-one diagnostics on stdout. All stderr streams were empty. The replay
compares bytes without normalizing order or line endings. Python fixtures
are parser inputs only.

| Group | Baseline observation |
| --- | --- |
| Nested | Both modules have markers. Only beta has an attribute read from clients/use.py. |
| Mixed | Both scoped modules appear. No unrelated module appears. |
| Reuse | Both markers remain. Only beta owns VALUE and the PATCH target. |
| Forms | The client imports exposed as a re-export of origin and decorated as a function. The submodule has a marker, a wildcard with kind missing and a VALUE read. |
| Relative | The package root reports VALUE from use.py. The parent root gives no importer. Each has its own comparison. |
| Recovery | The missing alias drops the alpha marker. The malformed list retains it. Both recover the beta marker and VALUE read. |
| Long | 384 names with 128 repeated triples retain both markers and the final beta read. |

The mixed statement imports beta first. The report lists alpha first
because it groups by scope and merges repeated markers. The separate
[Rust assertion](event_order.rs) passed on the base. It checks the raw
sequence beta, alpha, symbol, nested beta and the final alias binding.
The script appends the test to an archived copy of the private scanner,
runs exactly that test with nextest and removes the copy. Run it explicitly
alongside the two integration suites on the candidate.

## Caller coverage

The [five tests](../../../native/tests/surface_callers/mod.rs) run in the
surface integration binary. The surface and regenerator suites passed 91
of 91. The directory permission case requires Unix and a user unable to
list a mode-zero directory. The nonprivileged container exercised that path.

| Plan | Pin | Source line | Observation |
| ---: | ---: | ---: | --- |
| 6 | 1 | 162 | Decorated definition retains its kind |
| 13 | 8 | 204 | Renamed re-export retains its source module |
| 57 | 27 | 620 | Missing scope source returns its path |
| 61 | 31 | 630 | Directory read failure returns its path |
| 62 | 32 | 633 | Recorder paths are sorted |
| 63 | 33 | 634 | Recorder paths are unique |
| 64 | 34 | 638 | Invalid importer bytes return a UTF-8 error with the path |

The first run was stopped and voided when omitted file selections also
planted unrelated faults in main.rs. Pinning now names both callers and
both decoders, with explicit empty selections for the other five context
files as in the plan. All six files remain in scope. The check adds changed
functions and their callers. No faults were waived.

An initial run classified two 190-second container timeouts as kills.
The command substitutes the 180-second limit plus ten seconds and the
driver waits another five. The declaration now recognizes exit 124.
After an interrupted retry the driver reused 26 matching outcomes and
completed the other 13. The corrected baseline caught 30, missed seven
and timed out twice. The timeouts at lines 301 and 345 match plan faults
25 and 36. The two scan_uses timeouts in the wider plan remain unresolved.

All 39 selected fault identities matched the plan by site, operator and
mutant SHA-256. All seven [pin receipts](pins.json) refer to `eaae8b6`.
The original tests missed these faults. With the new tests, nextest
returned 100 for each mutation and passed on unchanged code. Subsequent
receipt requests reused matching outcomes. No reduction verdict yet.

Kiro measured all four selected changed files with zero errors and three
existing warnings in surface.rs (function count and two duplicate blocks).
The original full check had 580 errors with four unparsed files. Production
is unchanged. The integration suite adds 77 lines, with a separate 16-line
Rust assertion, replay scripts and fixture evidence under this specification.
