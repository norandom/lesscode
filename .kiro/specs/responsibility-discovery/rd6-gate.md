# RD6 · Can an explicit import explain the six open calls?

2026-12-12, frozen following manual inspection and before running the probe.
[RD4 and RD5](rd4-gate.md) · [index](../../../docs/research/README.md) ·
[R221](../../../docs/research/2026-12-12/04-import-witnesses.md)

Use the R220 source revisions, toolchain, locked library and RD5 rows.
Read only the three supplied trees. Keep the 16 resolved calls intact.
For every unresolved real row, locate the actual call before following
a two-part name through an explicit module import, allowing at most one
explicit re-export. Preserve source, import, export and definition lines.
Never use the expected target as a search filter.

Require the five Click test calls at 104–108 to reach utils.py:404 through
the package export at 69. Require wsgi.py:106 to reach sansio/utils.py:49
through the alias at 10. None of the ten other Werkzeug spellings may
reach that seed. The six wsgi.get_host calls in tests/test_wsgi.py should
reach the distinct wrapper at wsgi.py:86. Check one additional manually
chosen call, Click test_utils.py:16 to utils.py:219 via export 68.
Keep this last check out of the 22-site comparison.

Synthetic cases must admit a plain aliased import and withhold a link for
parameter shadowing, assignment to the alias, competing imports, wildcard
imports, a reassigned export, a missing export, module/package collision,
duplicate input paths after root mapping and a patched attribute. Retain
any failure. One attempt and one replay, 120 seconds each outside setup,
one isolated build cache. No changes to the native library or dependencies.

A pass supports a provisional scope suggestion only. Runtime dispatch,
independent replication, behavior and the [production gate](prototype-gate.md)
remain separate. Any incorrect target or missed required link means revise.

## Amendment after RD6 · 17:43 Europe/Berlin

The RD6 cases matched on replay. Before recommending use, run one separate
synthetic diagnostic on the unchanged link function. A nested import that
replaces an alias, a later function definition replacing a package export,
and an explicit attribute on a parent package competing with a submodule
must all suppress the suggestion. These are ordinary static bindings.
Any wrong link rejects automatic use. No retuning within this attempt.

## RD7 · new hypothesis after the three diagnostic failures

2026-12-12 17:43 Europe/Berlin. RD6 looked for the desired import
and missed competing declarations. Test a conservative veto before
following a link. Withhold on a local import, competing definition or
a parent initializer mentioning the module name. Preserve the frozen
RD6 output byte for byte, require three null diagnostic links, and
add a class replacing the export as a fresh negative. One bounded
variant, same data and limits, one replay. Keep the false links in R221.

## Assessment after execution

[R221](../../../docs/research/2026-12-12/04-import-witnesses.md) records
the six links and three RD6 failures. RD7 passed its bounded checks.
The results support suggestions for review from supplied sites. Overall
status remains **revise** pending discovery without supplied call lines
and the existing production conditions.
