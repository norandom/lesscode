# RD4 · What can the existing Rust library recover?

2026-12-12, frozen after reading the API and before running the example.
[RD2 and RD3](rd2-gate.md) · [index](../../../docs/research/README.md) ·
[R220](../../../docs/research/2026-12-12/03-native-locations.md)

Reuse the three pinned Git populations and R219 direct callers including
the five re-export calls. Require distinct enclosing functions, call lines
and class owners for all 22 sites (Click 14, ItsDangerous 5, Werkzeug 3).
Require separate locations for the known Click field write and read.
Inspect all ten other Werkzeug spellings. A synthetic module pair tests
a parameter shadow and duplicate imported bindings alongside a direct
import control. No negative may be reported resolved to the seed.

Compare the unchanged measure_call_layers result at each site with
functions_of plus a disposable traversal using the existing tree API.
Supply the seed spelling and field manually. No Python parser, added
dependency, edits to the library or executed specimen code. Check the
R219 locations only after extraction. Distinguish finding a site from
binding it to a target. If any positive lacks a resolved target or any
adverse site is falsely bound, reject a display-only solution.

One locked library build in an isolated Linux container, one run and
one replay, maximum 100 files per tree, 120 seconds per run outside
compilation. Retain exclusions, setup failures and the original thresholds.
No compression trial. [Production constraints](prototype-gate.md) still apply.

## RD5 amendment · after RD4 extraction, before changing paths

RD4 leaves nine positive calls unresolved. The import_paths implementation
starts absolute imports at the supplied root. Test whether removing exactly
the src/ prefix from production descriptors and preserving test paths
resolves ItsDangerous test_encoding.py:21 and 27 and Werkzeug
tests/sansio/test_utils.py:37. Reject collisions, lost prior bindings,
wrong targets or false positives. Expect Click's five calls through a
package attribute and Werkzeug's module alias to stay open. One additional
run on the same inputs, 120 seconds, same compiled dependencies, no
specimen edits. Retain the original paths for comparison and reporting.

## Assessment after execution

[RD4 and RD5](../../../docs/research/2026-12-12/03-native-locations.md)
met the location and control checks. RD5 recovered exactly three additional
targets. Six remained unresolved. Reject display alone and retain **revise**.
