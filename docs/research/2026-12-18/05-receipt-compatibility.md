# R336 · Earlier acceptances kept their meaning in the new reader

**Revise. Upgrade readers before writing worker declarations.**
Both experimental engines gave identical status and text for 112
comparisons across 14 older acceptances. The old engine could
not parse the four new declarations. The new reader accepted them
only with the selected attempt and matching content. Neither reader
accepted a fresh clone on the strength of the committed files alone.

H-ULS-254 · Written and executed 2026-12-18 UTC. [Group 254](../../../.kiro/task_254_handover.md)
reviews C.3 and D.2 in the [assignment](../../../.kiro/specs/unified-language-support/remaining-work.md#follow-up-bundles).
See the [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#native-receipt-compatibility)
and [protocol](uls-compatibility/protocol.md) frozen at a6388682.

## Hypothesis and design

If the [new worker reader](04-worker-collection.md) preserved
the [earlier observation contract](02-receiver-selection.md), it
should accept exactly the same legacy fixtures as its predecessor.
A difference in an earlier decision, acceptance without selection
or a changed ledger on refusal would defeat the claim.

The [matrix](uls-compatibility/matrix.py) cloned the archived Git
histories for each reader. Each run checked record and committed
guard without a local selection, with a different archived attempt,
with a fixture restoring the originally selected state, then after a
source change. The last two controls used the same local selection.
Record was idempotent on an already published pair. Every ledger
remained byte-identical. Only Git was available on the search path.
The setup, Git checkout and observer fixtures were supplied manually.

## Evidence

| Histories | Reader | Commands | Success | Refusal | Parse error |
| --- | --- | ---: | ---: | ---: | ---: |
| R331–333, 14 earlier acceptances | R333 | 112 | 28 | 84 | 0 |
| Same | R335 | 112 | 28 | 84 | 0 |
| R335, four worker acceptances | R333 | 32 | 0 | 0 | 32 |
| Same | R335 | 32 | 8 | 24 | 0 |

The [full results](uls-compatibility/matrix.json) and [totals](uls-compatibility/results.txt)
distinguish refusal from a declaration error. Every success required
the original selection fixture. The R332 Java gap and incomplete
R335 Java check were kept outside the accepted population. R333
Java retains its local outcome under its original contract. That
outcome cannot close either timeout under the stronger rule.

The [initial run](uls-compatibility/initial.json) stopped at command
225. The predicted error named the unknown worker field. The
[harness](uls-compatibility/initial.txt) had confused part of the
parse error with the message for a branch outside the workflow.
The [correction](uls-compatibility/resume.sh) at 14f7fea9 checked
the full bypass message, preserved the expected exit and reason,
and completed the remaining 63 commands. An independent pass
reproduced the 288 outcomes and full JSON byte for byte.

## Limits and cost

The two passes ran between 08:48:47 and 08:49:41 UTC in the
pinned offline image. The 93 new support lines and 204,656 KiB
scratch covered both passes without a build or new dependency.
A matching local fixture establishes reader behaviour only.
It does not authenticate transferred state or demonstrate a safe
upgrade in a mixed installation. Require a fresh local check when
the originating selection is unavailable. A declaration using
the new field requires a capable reader at both publication points.
User-facing migration diagnostics and installed validation remain open.

## Reproduce

From the repository root with the two [frozen tools](../../../.kiro/task_253_handover.md)
and [pinned image](../2026-12-17/uls-receivers/run.sh), run in fresh scratch.

```bash
set -euo pipefail
r=$PWD/docs/research/2026-12-17
y=$PWD/docs/research/2026-12-18
export P=$r/uls-receivers Q=$r/uls-unseen J=$y/uls-generated
export Z=$y/uls-resolution V=$y/uls-collection K=$y/uls-compatibility
(cd "$K"; sha256sum --quiet -c SHA256SUMS)
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-compatibility.XXXXXX")
bash "$K/replay.sh" | diff -u "$K/results.txt" -
cmp "$W/matrix.json" "$K/matrix.json"
```
