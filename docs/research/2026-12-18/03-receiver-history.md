# R334 · Identical tests can come from different receiver analyses

**Revise. Preserve earlier decisions and require fresh evidence for a
receiver claim.** In four languages two studies had the same source,
tests and observations. Only one documented the constructor and traced
entry inside each generated operation. None of the 14 accepted histories
linked the receiver analysis to the publication attempt.

H-ULS-252 · Written and executed 2026-12-18 UTC. The [protocol](uls-history/protocol.md)
was committed at 0dda4e16 before comparing histories. This is a
read-only review for [C.1, C.3 and D.2](../../../.kiro/specs/unified-language-support/remaining-work.md)
under the [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#receiver-evidence-in-earlier-results).
See [group 252](../../../.kiro/task_252_handover.md).

## Prediction and controls

If equivalent results suffice to identify the analysis, no two
histories matching on all compared fields should disagree on the
presence of receiver evidence. An existing explicit link to the
generation plan would also defeat the proposed example.

The [reader](uls-history/history.py) checked each accepted history
against its own Git bundle. It verified the selected revision and run,
the previous refusal link, scope objects, selected source digests,
committed verdict and provisional evidence, expected observations
and pack identity. For generated cases it also verified the sealed
plan digest, source snapshot and the test addition against the base.
It compared these seven fields across attempts within each language.

- Discovery snapshot, scope objects, selected source digests and pack
- Digests of both declared test inputs, expected and actual observation
  together, and the decision value

The [results](uls-history/results.txt) and [comparison](uls-history/comparison.json)
keep attempt identity separate. All 14 run IDs, 14 bases and 14
candidate revisions were distinct. The complete receipts differ.

## What the archive establishes

| Study | Local repair acceptances | Generated plans on accepted paths | Receiver trace files | Explicit receiver plan links in selection |
| --- | ---: | ---: | ---: | ---: |
| [R331](../2026-12-17/23-unseen-selection.md) | 5 | 0 | 0 | 0 |
| [R332](01-generated-checks.md) | 4 | 4 | 0 | 0 |
| [R333](02-receiver-selection.md) | 5 | 5 | 5 | 0 |

Nine pairs involving supplied R331 checks differed in tests and
observations. The four R332/R333 pairs agreed on all seven fields
in Python, JS, TS and Rust. Each pair had different plan digests.
Only R333 recorded the binding and delimited trace. R332 Java had
no terminal read and no accepted history. The R333 Java acceptance
retains two timeouts. Neither counts as a detected fault.

All 14 selections had a null plan field. The nine generation
digests were absent from the corresponding selections, verdicts,
observation reports and step mutation runs. A simple equality
check therefore found no existing link. In a separate positive
control, supplying a synthetic digest matched only the same plan,
refusing absent, changed and alternative digests. This tested the
reader's comparison only. No native command consumed a substituted
attempt. A plan digest by itself cannot establish what ran.

The archive cannot distinguish worker execution from a separately
supplied observation on the strength of matching output. A stronger
publication claim needs evidence collected during the selected run.
Keep old verdicts readable and require a new check for that claim.
The [architecture choice](../../../.kiro/specs/unified-language-support/remaining-work.md#publication-evidence-decision)
affects the producer and consumers of that evidence.

## Reproduction and limits

Both reads in the pinned offline Linux container produced byte-identical
reports and JSON at 08:18:30–08:18:44 UTC. All 15 cells were classified
with 84 Python and 11 shell lines, using 24,336 KiB scratch including
the repeat. No build, new dependency or runtime change. The review
used archived evidence from known trials. It verifies neither fresh
execution nor general dispatch, migration tooling or installation.

From the repository root with the [existing image](../2026-12-17/uls-receivers/run.sh)
and a fresh directory, use the [replay script](uls-history/replay.sh).

```bash
set -euo pipefail
r=$PWD/docs/research/2026-12-17
y=$PWD/docs/research/2026-12-18
export P=$r/uls-receivers Q=$r/uls-unseen J=$y/uls-generated
export Z=$y/uls-resolution K=$y/uls-history
(cd "$K"; sha256sum --quiet -c SHA256SUMS)
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-history.XXXXXX")
bash "$K/replay.sh" | diff -u "$K/results.txt" -
cmp "$W/comparison.json" "$K/comparison.json"
```
