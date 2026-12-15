# R277 · One verifier checked two layouts, with one calendar control open

**Keep the prototype at revise.** A single Rust binary accepted the clean
reply and Commons CSV evidence, then refused every challenged submission
at both boundaries. The [SG44 protocol](sg44/protocol.md) also required
the SG41 calendar probes. They ran against the old binary. Stop this
harness after two repairs. Test executable isolation separately before
returning to the ordinary edit.

Written 2026-12-15 08:04 CET. Execution 07:57:18–08:03:45 CET on
c7ade79. Inconclusive overall. Exploratory, with known controls frozen
before execution under [R276](01-spec-wide-loop.md) and
[the gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#plan-driven-verification--2026-12-15)
for §§5 and 9.

## Hypothesis and falsification

A trusted plan can supply the paths, complete inventory and ledger form
for two different public observations. One false acceptance stops
expansion. An absent control or clean refusal leaves the claim open.
The two-hour budget allowed two harness repairs and 30 seconds per
lifecycle call. Producer settings, source pins, licensing and limits
follow [SG42](../2026-12-14/33-invoker-publication.md) and
[SG43](../2026-12-14/34-java-invoker-transfer.md).

## Frozen inputs and method

[Run](sg44/run.sh) from the root with a fresh absolute TRIAL under
the lesscode cache. The original execution overlapped the offline
[build](sg44/build.sh) with producer reruns. The [fixture driver](sg44/exercise.py)
derives a supplemental policy from the pinned requests and separately
supplies its expected digest. The [verifier](sg44/verify.rs) checks
the original plan and selection, source and declaration, exact files,
manifest, verdict and one ledger line. SG42 and SG43 did not seal the
supplemental policy. The invoker is trusted to supply the right one.

The Rust observer calls with_repairs and inspects requests, replies and
termination. Its native ledger comes from the actual step. Java uses
the supplied SG8 iterator contract, its JVM observer and parser hashes
in a deterministic fixture repository. Its line records evidence only.
No solver model, product path or source reduction changed.

## Evidence and results

[Receipts](sg44/receipts.tar.xz) SHA-256
`3e5b839724c9bad188b7f72b17a9fda610f089709e4472800fc6af9638a78ec1`.
Extract, check SUMS from sg44 and run [audit.py](sg44/audit.py) with
that directory. Each decisions file maps cases to preserved Git objects.
The nested fresh runs contain the source, attempt, plan and query
identities. The archived runs are pinned in harness.sha256.

| Target and inputs | Clean record, repeat next day and guard | Refused by both |
| --- | --- | --- |
| Rust reply, archived | passed | 37/37 |
| Rust reply, fresh | passed | 37/37 |
| Java CSV, archived | passed | 35/35 |
| Java CSV, fresh | passed | 35/35 |

Each run omitted and replaced each of 14 reply or 13 CSV files. Guard
received a clean ledger for missing and changed evidence. The other
probes cover extra output, duplicate history, wrong plan, changed
contract, wrong target, prior success and three incomplete selections
per target. Refusals preserved ledger bytes or absence. Guard read Git
objects despite a changed working answer. The separate SG41 matrix
matched all 16 pairs, one repeat, five additional trees and four probes.

The first substitution changed trials.bundle inside the calendar path.
The fix then reused the occupied matrix directory. The second fix
isolated the matrix. Inspection of calendar44.sh shows that the legacy
executable remained selected. Exclude its three decisions. Both failed
logs and the final wrapper are preserved. No verifier logic changed.

The verifier uses 202 lines and 134 reused SG41 lines. The Python
fixture driver adds 196 lines. See the combined engine and harness
measurements and nested target metrics. Shell orchestration has no
measurement pack. These costs do not establish compression. Limits
include serial Linux execution, empty ledger predecessors, trusted
selection and two fixed targets. No mixed application or installed
workflow ran. The next test must rule out silent binary substitution.
