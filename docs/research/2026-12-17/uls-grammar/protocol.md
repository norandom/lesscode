# R318 · Independent JavaScript grammar · 2026-12-17 UTC

The owner approved only the isolated [dependency evaluation](../../../../.kiro/specs/unified-language-support/remaining-work.md#javascript-dependency-decision)
after group 235. H-ULS-236 tests 1.2–1.4, 2.1–2.5, 3.1, 8.4
and the structural part of 9.4. No production dependency, pack,
design, implementation or release approval.

## Question and disproof

Can the existing driver use the optional grammar and its own JS pack
without a second structural engine or changing four other paths?
Require an independently identifiable compiled grammar, exact pack
digests, a JS-only syntax distinction from TS, matching canonical and
alias results, and correct real sites, cross-file name edge and
parseable nonempty mutations. Require safe refusal with unavailable
grammar, wrong pack and malformed code. Reject compatibility on any
changed original A2 exit, stdout or stderr for the four supported
targets, including the TS type-star refusal. Compare two clean runs.

Test selection separately. An explicit JS request over a TS path, an
ES export under a nested CommonJS package or an unclassified copy of
the bin without package evidence must not establish component support.
Treat silent syntax success on a conflict, a launcher with no import
coverage, or unavailable discovery as an open obligation. Isolate that
claim immediately. Finish independent controls. No file-extension
heuristic, fallback to TS or project-specific guard in the driver.

## Inputs and limits

Export native and the vocabulary at 9130349. Its native tree is the
one in [R299](../../2026-12-16/uls-a/protocol.md). Exclude the same
42 dirty paths as R317. Use its frozen R299 2.5.1 binary and A2 plan,
revisions, licences, complete selected files, omissions and oracles.
Use [R304](../../2026-12-16/uls-d/protocol.md) for the real v11 bin
and its package mapping. Verify both input manifests. Preserve both
pack hashes even for identical source. Check JS version calling
validate, its guard and throw against the MIT v8 source and run
the upstream version test on the original and generated variants
with pinned Node 24.22.1 and node:test globals. Count only test
assertions as detected, every other execution failure separately.
Do not claim ordinary runtime integration. No solver or new observer.

Use the [offline Linux runner](../uls-receivers/run.sh). Start at
protocol commit, 30 minutes, 3 GiB scratch, two CPUs, 2 GiB RAM.
One locked candidate build within 420 seconds after offline resolution.
One targeted nextest batch within 420 seconds. One diagnosed setup
correction per stage, no retry of adverse results. Freeze changes
and commands before the applicable run. Check at most 100 authored
files per target, 160 CLI calls at 20 seconds each, first 12 mutants
by seeded selection per source (seed 236), 40 Node calls within 15
seconds each, two offline audits. Stop the affected path on timeout,
unexpected dependency changes, failed admission, invalid control
or regression. Keep partial evidence. No budget extensions.

Target one new locked package, zero version changes, at most 50
added native lines including the pack and changed callers, under
10 percent binary growth in the same profile. Cap new research
scripts and replay at 320 physical lines. Report reusable support
separately. Distinct selection should remove the need to manually
route JS to a different engine. A reused rule set can still duplicate
maintenance. No compression or adoption claim from syntax alone.
