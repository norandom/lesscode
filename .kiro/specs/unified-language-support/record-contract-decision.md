# Shared evidence contract decision · 2026-12-18

## Decision needed

The approved five-language requirements need an ordinary command to bind a reviewed scope, language-specific observations and publication evidence to one attempt. The [provisional design](design.md#readiness-and-outstanding-decisions) leaves the common record format open. The repository [owner rule](../../../AGENTS.md#when-to-involve-the-owner) asks for owner input on a material architecture decision. This decision selects the next feasibility prototype. The [prototype gate](prototype-gate.md#current-disposition) remains revise and production tasks remain unavailable.

## Evidence

[R347–R349](../../../docs/research/README.md) preserved full inventories and declaration alternatives. [R351](../../../docs/research/2026-12-18/20-typescript-clean-binding.md) resolved one TypeScript test path. [R354](../../../docs/research/2026-12-18/23-java-normalized-build.md) and [R355](../../../docs/research/2026-12-18/24-java-receiver-edge.md) tied a Java test and five direct calls to a reviewed build; the native lead still missed that test. [R356–R358](../../../docs/research/README.md) tested original Python, JavaScript and Rust distributions with changed behavior controls. [R359](../../../docs/research/2026-12-18/28-java-ast-receiver.md) demonstrated one AST receiver rule in isolation. [R360](../../../docs/research/2026-12-18/29-five-language-record.md) represented five partial results and refused five altered records, but its source paths and gaps were hand-coded. It added 113 Python lines and removed no existing code. [R342](../../../docs/research/2026-12-18/11-replay-readers.md) preserved 30 earlier publication decisions with explicit reader versions.

## Options

| Choice | Next prototype | Benefits and costs |
| --- | --- | --- |
| **A · Versioned shared receipt** | Extend an isolated native producer and ordinary consumer with a per-component source snapshot, candidate bindings, observed effects and explicit open obligations. Add a new reader version; retain old reader behavior. | One place to check stale or mixed evidence and to withhold dependent claims. Requires a public record version, migration tests and measured added Rust code, adapters and caller changes. R360 supports representation only. |
| **B · Existing receipt with language sidecars** | Keep the current step receipt and attach separately versioned binding and effect sidecars per language, then have the ordinary commands reconcile them. | Smaller initial change to the main receipt. Requires cross-file provenance and consistency checks at every consumer. Earlier [R314–R316](../../../docs/research/README.md) found mixed-attempt and missing-observation failures, so this path needs equally strong stale and substitution controls. |

## Recommendation

Choose **A** for the next bounded prototype. Its explicit partial status fits the approved rule to preserve useful results while withholding unsupported conclusions. Require one real responsibility to pass through the native producer, ordinary check, record and guard, with changed-source, missing-effect and mixed-attempt refusals. Compare all added code, dependencies, artifacts and changed callers with the current path. A successful prototype permits a gate review for its demonstrated subset, followed by separate owner design and task approvals. The approved five-language delivery scope stays in force.

## Owner decision · 2026-12-18

The owner selected **A · Versioned shared receipt with explicit partial obligations** for the next bounded prototype. This is architecture direction for feasibility, not design approval or permission to create production tasks. Freeze an integrated producer and consumer protocol before execution. Preserve earlier reader decisions and require changed-source, missing-effect and mixed-attempt controls. The prototype gate remains **revise**.
