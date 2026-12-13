# Plain import comparison

On 2026-12-13 the Linux container compared the [baseline](baseline.md)
at the declared base `df71629` with `45a6b69`. The only production
change replaces the plain import decoder with the existing ordered pairs
from `imported_names` and updates its documentation. Inline review confirmed
that filtering still precedes each marker and alias update. Traversal,
from-import handling and serialization are unchanged. The helper collects
all pairs in a temporary vector per statement, including unscoped names.
Peak memory was not measured.

## Behavior

All 11 [frozen calls](behavior.md) matched status and raw stdout and stderr
at the original paths, including both malformed inputs and both scan roots.
The separate Rust test on the archived commit passed the pre-aggregation
event sequence and final alias assertion. Surface and regenerator passed
91 of 91 with no skips after the locked example build. Rustfmt ran on
surface.rs and Clippy passed with warnings denied for the library and CLI.

## Size

The same six files were measured together. The Rust scope receipt reports
133 functions, 304 call occurrences (up one), 323 possible edges and 16
module hops. The additional call reuses an existing caller and callee pair.
The other five files are byte-identical. No helper, dependency or production
configuration was added.

| Measure | scan_imports | Six production files | Net change across six |
| --- | ---: | ---: | ---: |
| Physical lines | 60 → 47 | 4826 → 4813 | −13 (0.27%) |
| Statements | 27 → 25 | 1117 → 1115 | −2 (0.18%) |
| Decisions | 16 → 11 | 726 → 721 | −5 (0.69%) |
| Tokens | 519 → 404 | 35305 → 35190 | −115 (0.33%) |

The scanner alone lost 22.2% of its tokens. Counts follow the
[baseline definitions](baseline.md). The driver's Rust measure independently
returned the same token counts as the syntax leaves. Group 2 added 77
integration test lines, a separate 16-line Rust assertion, 43 script lines
and 226 lines of frozen fixtures. Group 3 added no tests.

Kiro checked all five selected files against `df71629` and exited zero.
The 21 errors were pre-existing. All nine warnings also appeared in the
pre-edit full check. Scanner cyclomatic complexity fell from 14 to 11,
still above 10. Nesting remains 6 against a limit of 3. The full pre-edit
check measured 630 of 634 files with 580 errors and 895 warnings.

Logs and receipts are under `~/.cache/lesscode/import-reduction/` with
prefix `g3.`. The size comparison meets the zero growth target. Group 4
still needs to check fault detection, record the verdict, run the guard
and run the full Linux suite. Four previous traversal timeouts remain open.
Adoption requires owner review.
