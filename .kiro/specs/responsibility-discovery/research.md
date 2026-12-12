# What native Lesscode can already supply

Inspection at 9808ce2. Paths below are relative to native/src. The native
tree matches v2.3.0. [R218](../../../docs/research/2026-12-12/01-responsibility-discovery.md)
distinguishes executed commands from source inspection.

| Requirement | Existing path and evidence | Gap for discovery |
|---|---|---|
| 1, 5 | scope.rs inventory, verify_capability_inventory, resolve_scope and account_replacement bind explicit manifests, review unresolved relationships and account for moved support. Unit tests cover stale references, narrowing and fragmented helpers. | The operator supplies ownership and paths. Compare the visited set with a separately frozen inventory before suggesting coverage. |
| 2, 4 | main.rs dispatches measure-scope to adapters/driver/cli.rs run_measure_scope, then calls.rs scope_calls, calls_among and edges_from. Pack parsing uses functions.rs ranges. ../tests/cli_deconvolute.rs checks four languages, bad paths and syntax. | The emitted set drops ranges and class identity, fans out repeated names across files and skips same-name calls. Traversal from a seed is external in RD1. |
| 2, 5 | metrics.rs measure_call_layers already provides located edges, unresolved path and byte IDs, roots and cycles over supplied spans. Tests cover imports, shadowing, dynamic calls and cycles. lib.rs retains the metric and unresolved findings for comparison. | This narrower Python and TypeScript resolver handles simple identifier calls and limited bindings. Its resolved edge list is absent from scope-calls-v2. Method dispatch remains open. |
| 3 | adapters/driver/analysis.rs and cli.rs emit write locations, boundaries and gaps. Python pack assignments and call statements are possible writes. surface.rs derive_surface scans Python importers against supplied modules. | Locations need field identity and later readers. Import matching depends on root layout. Importers require review for public exposure. |
| 3, 5 | step/check.rs checks declared paths. step/check_runs.rs adds callers from base and step via step/functions.rs callers_of. | This operates after scope selection. Direct test calls do not identify indirect fixtures or establish protection. |

## Contradictions and disposition

| Authority | Tension and evidence | Disposition and consumer |
|---|---|---|
| [Capability core](../capability-compression-core/requirements.md) and [agent guide](../../../docs/agents.md) | Supplied, reviewed ownership vs discovery suggestions. RD1 omission succeeds. | Keep review mandatory for comparison and the protection plan. No implicit declaration edits. |
| calls.rs and metrics.rs | Broad spelling matches and conservative located bindings have different meanings. Click loses a caller distinction. | Agents must see provenance and uncertainty. Combining evidence remains unvalidated. |
| surface.rs and package layout | Relative imports disappear with the src root in both probes. | Preserve root and module mapping for reviewers. An empty scan cannot clear a public contract. |
| [Prototype policy](../../steering/prototype-first.md) and [native unlock](../deconvolution-native-core/prototype-gate.md) | Discovery volume says nothing about replacement cost or behavior. | RD1 leaves production blocked. No new dependencies, runtime commitments or phase approvals. |

## Revised question

Can existing function ranges, field references and import evidence explain
each missing obligation without assuming every same-named method is relevant?
Freeze an independent file inventory and hand-labeled source spans before
another bounded experiment. Include an unrelated same-name method and a
nested package with relative imports. Reject silent misses and unsupported
certainty. This question precedes any production design.

## Follow-up evidence

[R219](../../../docs/research/2026-12-12/02-located-discovery.md) tested
the [RD2 and RD3 checks](rd2-gate.md). The same-name wrapper in Werkzeug
demonstrates why filtering native edges alone loses genuine calls. Starting
from package bindings and declaration ranges recovered the wrapper in a
separate Python prototype. One explicit re-export recovered Click's test.
A stored field match is only a possible reader. Reviewers also need the
unresolved alternatives and outgoing contract owners. Native fidelity,
shadowing, alias ambiguity and evidence of useful removal remain open.

## Native boundary

[R220](../../../docs/research/2026-12-12/03-native-locations.md) demonstrates
that the existing parser and ranges can supply the locations. Keep the
physical path for inventory and review. Use a distinct declared import
root for lookup and reject ambiguous mappings. Preserve the existing
conservative metric and the scope-calls-v2 receipt.

The smallest extension worth testing is a reviewable link from a qualified
call to an explicitly imported module, optionally through one explicit
package re-export. Show the import, export and target locations. Leave
shadowed, rebound, wildcard and competing names unresolved. The six open
sites and adverse controls in the [gate](rd4-gate.md) provide a starting
point. This remains a research hypothesis. No generic attribute dispatch,
new parser or automatic ownership is justified.

## Import evidence

[R221](../../../docs/research/2026-12-12/04-import-witnesses.md) recovered
all six missing links from supplied call locations. The provisional
boundary is a reviewable suggestion with import and definition lines,
plus the export when present. Keep the existing resolver verdict intact.
Withhold contested names. Three initial false links show why matching an
import alone is insufficient. The conservative guard may miss valid calls.

The next falsifiable question is whether starting from a fresh seed alone
recovers a separately recorded caller set, including indirect tests and
state readers. Count misses and extraneous suggestions separately. Keep
the source-root mapping, rejected paths and unresolved calls visible.
