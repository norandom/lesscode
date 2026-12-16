# SG57 · Can a smaller palette preserve terminal output?

Frozen 2026-12-16 before editing the specimen. This is a disposable
[§8 reduction trial](../../../../.kiro/specs/solver-guided-reduction/acceptance.md)
after [R290](../01-installed-thresholds.md). Review inline. No production,
release, dependency or upstream change. The installed SG56 observer models
trial thresholds only. It cannot cover strings, environment reads or
palette selection. Withhold SMT and any solver qualification claim.

## Scope and objective

Use the published MPL-2.0 colored 3.1.1 crate at 5204a26619e10fda0adc77f07588811d6102a40d,
archive SHA-256 faf9468729b8cbcea668e36183cb69d317348c2e08e994829fb56ebfdfbaac34.
One Cargo library, six linked Rust modules. No nested builds. Use the
default Linux x64 build. Include control, custom colors, errors, style,
color and lib together. The unreferenced formatters.rs, six examples,
embedded tests, snapshots and integration tests are separate. Windows
console setup and downstream applications are outside this run.

Follow Color through to_fg_str and to_bg_str, COLORTERM, nearest-color
ties, compute_style, embedded reset handling and Display. Keep the public
enum, API, names, order, string ownership and output. Replace the duplicated
foreground/background dispatch with paired codes, and the allocated list,
second RGB match and distance pipeline with one ordered palette and
minimum by squared distance. Retain the private closest-color entry for
existing tests. Avoid new dependencies and other product changes.

The rendering prefix through the end of impl Color costs 1,372 tokens
including imports and the public enum. Estimate 400–650 removable after
paying for the palette, selector and wrappers. Require both duplicate
decisions gone, at least 400 tokens saved (29.2% of this upper bound),
and fewer nodes and lines across all six production modules. This also
targets a density pass on production color.rs (1,936 tokens). Report
the original mixed file separately. Count every helper and caller,
including anything newly added. Keep the tests unchanged in both arms
and account for additional protection separately.

## Checks and stops

- Freeze Rust 1.98.1, nextest 0.9.143, the crate lock, Linux x64, offline
  execution and one native evaluator. Plan all six files together with
  mutation focus on rendering, including added or deleted helpers.
  Run original tests and doctests, twice on the original. Check the
  protected pair through the ordinary step commands. Inspect survivors.
- Independently check both strings and their Cow variants for every RGB
  triple with COLORTERM absent, every named and indexed color, and a
  fixed sample for truecolor, 24bit and unrecognized values. Check styled
  output with nested resets, overrides on and off. Repeat the baseline.
  No sampling credit for the exhaustive fallback check.
- Challenge both sides with the same semantic changes to a code, a palette
  channel and a distance term. Check the original tests first. Add one
  common tests-only pin before the repair. Require all three faults caught
  after protection. Exercise an equivalent source edit and a shared wrong
  expectation. Preserve a surviving example and its public output.
- One candidate, at most one corrective edit. Budget 35 minutes from first
  plan, 180 seconds per direct suite or observer, 600 per native command,
  5 GiB scratch. No random search. Stop on drift, unstable output, missed
  required fault, new unexplained survivor, invalid evidence or budget
  exhaustion. Refuse on confirmed differences. Only a passing ordinary
  step may reach record and committed guard. No relaxed checks on retry.
