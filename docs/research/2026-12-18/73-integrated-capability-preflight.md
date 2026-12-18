# R404 · Original-target integration stops before native build

- Written and executed: 2026-12-18 UTC, 18:06–18:13
- Status: input preflight completed; integrated candidate not run; feature gate revise
- Spec: [unified-language gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#current-disposition)
- Hypothesis: [frozen combined protocol](uls-capability-gate/protocol.md), following [R403](72-replacement-preflight.md)
- Type: preregistered preflight with no native or project test execution

## Decision

Do not treat the archived R365 Python publication and R393/R377 original
worker results as one candidate. The original source bytes match the
adapted kit's selected source files, but the reviewed test bytes and
observer contracts differ. R365's native validator requires current
selected calls, loaded artifacts and ordered effects on both sides;
R393 has a partial original Python pair without those fields, and R377
has original JavaScript worker effects without an ordinary native
receipt. The archived kit cannot become an original-distribution
check/record/guard result by changing a schema label or replaying old
events. No native build or project test was started.

## Hypothesis and falsification

The combined capability candidate could reuse the retained kit if its
original project tests, reviewed attempt and observer output supplied
the required compact references without inventing calls or effects.
Different test bytes, fixture-specific observer requirements or absent
ordinary producer fields reject direct replay and require a new
generic producer before the bounded trial can execute.

## Frozen inputs and method

The [protocol](uls-capability-gate/protocol.md) froze original Python
more-itertools 10.5.0 and JavaScript yocto-queue 1.1.1 distributions,
the owner-selected compact receipt and partial-publication meaning,
R365's frozen binary and the two-target controls. At 18:07 UTC the
original JavaScript tag archive was downloaded to an owned Linux cache
directory from the [recorded origin](../2026-12-17/uls-unseen/origin.txt)
and matched SHA-256
`99baef8f7a6c64dcf1a6ffcec33a5b1b9b8e57844a2a086cd204d8d98d6dcd7c`.
The retained Python archive matched
`5482bfef7849c25dc3c6dd53a6173ae4795da2a41a80faea6700d9f5846c5da6`.
Both were extracted for read-only inspection. The frozen R365 core
matched `3fa2a4024f6d4e35ab99f2da7bbc43beeb160c6c9f1595a35ec77e4919287bb4`.

## Evidence and results

| Target | Source identity | Test and producer boundary |
| --- | --- | --- |
| Python | R341 adapted declaration and R393 original attempt both identify `more_itertools/more.py` SHA-256 `4933aa2a…` on the clean side. | R341 selected `tests/test_more.py` `b71aaccd…`; R393 original test is `25ff3da2…`. R393 has five clean frames, one fault-prefix frame and 11 open obligations, with no compact call pointers or ordered effect stream. |
| JavaScript | R341 adapted declaration and R377 original trial both identify clean `index.js` SHA-256 `e2b3e45b…`. | R341 selected adapted `test.js` `e24363d7…`; R377's original-plus-regression test is `59a474bb…`. R377 has worker and Inspector evidence, but no native selected attempt, compact receipt, record or guard. |

The archived [invocation producer](uls-invocation/invocation.rs) and
[test preparation](uls-invocation/inprocess.py) require a selected
`derive.json`, `reference.txt`, marker positions and a test ending in
the generated assertion. The validator requires two current calls per
side with identical plan/events and loaded digests. These are
fixture-specific preparation and validation rules. The original
projects' retained receipts do not provide that current complete
shape. A new source-derived selection and worker adapter would be
needed before the combined trial can make the common minimum claim.
R365's six historical reader decisions and R393/R377 positive controls
remain valid for their own exact inputs.

## Limits, cost and next gate

The preflight fetched 4,146 bytes and extracted two small original
distributions. Disposable scratch peaked at 800 KiB. The owned path
under `~/.cache/lesscode` had no observed process using it and was
removed after checking its absolute location, ownership and mount.
There were zero native builds, focused native
tests, project test commands or apparatus corrections. This does not
prove that a generic original-target producer cannot be built. It
does show the archived evidence cannot be promoted into one ordinary
attempt. The combined protocol did not reach its execution phase and
cannot return `proceed`. Keep the feature gate `revise`, design approval
pending and `tasks.md` absent. The next feasible route is a bounded
generic selection/observer implementation in scratch followed by the
same two-target integrated controls, with a new frozen candidate and
budget; do not extend or reset this protocol's execution budget.

## COBESY check

The non-result is explicit. Exact source and test identities expose why
the inputs cannot be spliced; no test, build or ordinary publication is
claimed. Earlier positive evidence and its limits are preserved.
