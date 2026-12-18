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

## Wire-shape follow-up · 2026-12-18

[R386](../../../docs/research/2026-12-18/55-shared-receipt-contract-audit.md)
found six archived `uls-shared-v2` objects with incompatible shapes. Only
R365's compact object was exercised through ordinary `step record` and
`guard` with four altered-record refusals and six unchanged v3 decisions.
R385's original-distribution process-bound object has a different,
single-attempt shape; it cannot be called the same reader version. This
does not undo the owner's choice of a versioned shared receipt, but the
wire layout must be selected before the next integration prototype.

| Choice | Next bounded prototype | Cost and evidence |
| --- | --- | --- |
| **A · Compact invocation shape** | Keep R365's `shared` object nested in the existing invocation receipt. Treat R385 as a separately named input witness. Adapt an actual current attempt into R365's base/step comparison and test partial obligations before publication. | Preserves the one ordinary reader, record/guard path and v3 controls already exercised. Requires a single-attempt to checked-side adapter and a defined canonical digest encoding. R365 is still 2,596 evidence bytes above v3 and added 50 Rust lines. |
| **B · Attempt-first envelope** | Promote R385's `attempt_id`, native scope and executed calls into a new shared receipt version. Rewrite the ordinary reader to compare attempts and migrate earlier v3/v4 histories. | Represents current capture directly, but no ordinary reader has consumed this shape. It requires new migration and publication controls, plus a larger whole-replacement cost check. |

**Recommendation:** A for the next feasibility prototype. Keep all
historical artifacts unchanged and label the other v2-shaped research
records as non-interoperable evidence models. This choice is not design,
task or production approval; the feature gate remains **revise**.

## Owner wire-shape and release-scope decision · 2026-12-18

The owner accepted both recommendations. Use **A · Compact invocation
shape** for the next bounded feasibility prototype: R365's nested
`shared` object is the canonical reader candidate, and R385's
single-attempt record is a separately named input witness. Preserve
explicit partial obligations and the existing v3 reader decisions.
Keep the approved **five-language** scope for the next major release;
do not treat a one-language prototype as release qualification. These
choices do not approve the provisional design, production tasks or
implementation. The prototype gate remains **revise**.
