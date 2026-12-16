# Current capabilities and proposed alignment

This gap analysis accompanies the [approved requirements](requirements.md).
The [inventory](../../../docs/research/2026-12-16/09-language-support-inventory.md)
records the source revision, CLI probes and evidence limits. There is
no approval yet for the [provisional design](design.md) or new dependencies.

## Starting point

| Target | Current ordinary driver | Reviewable discovery from a function | First alignment concern |
| --- | --- | --- | --- |
| Python | Built-in pack | Available, bounded to 100 Python files | Retain import evidence and uncertainty around dynamic binding and mutable state |
| TypeScript | Built-in pack | Manual tracing | Distinguish types, emitted code, module resolution and actual runtime calls |
| JavaScript | No admitted pack or dedicated grammar enabled | Manual tracing | Admit independently, exercise module formats and check observable value distinctions |
| Java | Built-in pack | Manual tracing | Preserve overload and dispatch distinctions, exceptions and state |
| Rust | Built-in pack | Manual tracing | Preserve build configuration, trait calls and the bounded SG56 obligation |

The four packs provide structural analysis, name-based scope measurement,
mutation and execution of configured project tests. The table makes no
claim of full semantic binding. The installed SG56 solver comparison
covers one bounded Rust workflow. A supplied `bound-check` expression
does not establish automatic extraction for another operation.

### Dialect and runtime checks

Start with ordinary Python source, TypeScript, JavaScript, Java and
Rust. Include positive and negative selection examples for `.pyi`,
`.mts`, `.cts`, `.tsx`, `.mjs`, `.cjs` and `.jsx`. Check module context
for `.js` and mixed TypeScript projects that admit JavaScript. Keep the
language of authored source distinct from generated output. Bind both
when execution depends on the transformation. A declaration file alone
cannot establish runtime behaviour. Report unsupported dialects
individually. Neither JSX nor TSX inherits support from a file suffix.

A representative JavaScript check should distinguish an absent property
from an own property containing `undefined` even when JSON drops both.
A TypeScript check should distinguish an erased type import from a
runtime import with side effects. Run the corresponding emitted code
under the project's declared runtime. For Python, change which of two
same-named helpers an import resolves to. For Java and Rust, exercise
two receiver types with different visible effects. Record any cases
the adapter cannot resolve.

## Proposed separation of responsibilities

| Layer | Reuse or extend | Evidence passed on |
| --- | --- | --- |
| Inventory and selection | Extend the existing repository survey and snapshot rules | Component, role, dialect, entry point, source roots, build and test inputs |
| Structural analysis | Retain [Tree-sitter through ast-grep](../../../native/src/adapters/driver/tree.rs), [packs](../../../native/packs) and the [shared driver](../../../native/src/adapters/driver) | Located declarations, sites, candidate calls, mutations and syntax gaps |
| Resolution | Keep target rules in native language adapters, outside the shared driver and step logic | Definition and use locations, binding basis, possible alternatives and configuration |
| Behaviour | Translate each qualified subset into shared records with source links | Initial state, values, conditions, ordered effects, exceptional paths and unresolved observations |
| Execution and checking | Reuse isolated project commands, test and mutation results, reviewed observers and applicable bounded checks | Executed observations, concrete differences, proof scope and outstanding obligations |
| Repair and evidence | Reuse [checked steps](../../../docs/steps.md) and the current ledger | Reproducible failure, protected repair, attempt identity and guard outcome |

Keep the existing call counts reproducible. A name match is useful for
discovery. Import evidence can narrow it, and an executed observation
can confirm a particular path. Preserve these as separate facts. Where
information is lost between layers, record why and which decision it
blocks. Do not copy compiler semantics into packs or introduce a second
driver. Assess existing compiler or runtime facilities before building
new resolvers. Justify and review any additional dependency separately.

### Example of the shared evidence

Consider a caller that retries after a failed debit. The baseline writes
the attempt count before throwing. The candidate throws first. Both
return the same error to the caller, but the next call observes a
different count. Retain the binding of the debit helper, the initial
count, the write and the exceptional exit in order. Preserve the
source span for each event on each revision. Replay the two calls
without resetting state between them. A report that compares only
the final error would falsely accept this change.

## Contradictions and disposition

| Authority and evidence | Resolution proposed for review | Affected consumers |
| --- | --- | --- |
| [Driver requirements](../agnostic-annotation-driver/requirements.md) and [driver architecture](../../../docs/multi-language-deconvolution.md) describe four packs. The [CLI](../../../native/src/cli_deconvolute.rs) also names supported languages. | Reconcile the grammar, admission, registry, CLI names, discovery and step configuration together. Exercise failures on an unregistered language. Keep structural rules in packs. | CLI, packs, tests and guidance |
| The original admission spec states 40 lines and 2,500 characters. The [current rules](../../../docs/driver.md#language-packs) and [checker](../../../native/src/adapters/driver/admission.rs) use 50 and 3,200. | Preserve the current enforced limits and admission controls. Reconcile the historical wording at design review before adding a pack. | Pack authors and admission tests |
| [Python-first discovery](../responsibility-discovery/requirements.md) is shipped. Other language traces and the older [TypeScript adapter](../typescript-deconvolution-adapter/spec.json) have different status. | Preserve Python's snapshot and review semantics. Require ordinary command evidence for each target. Keep the old adapter audit visible. | Discovery, skills and scope plans |
| [Comparison metrics](../../../native/src/lib.rs) recognize TSX. Separate [Kiro code rules](../../../docs/agents.md) cover JavaScript. | Report capability per operation and dialect. Neither path proves mutation, project discovery or execution in the driver. | Metrics, agent reports and onboarding |
| [Solver requirements 9 and 10](../solver-guided-reduction/requirements.md#9-qualify-each-target-independently) apply across targets. [SG56](../solver-guided-reduction/tasks.md#what-remains-outside-the-plan) qualified a narrower workflow. | Keep SG56 protections. Carry unresolved effects and required obligations forward. Defer new solver and search investigations. | Planning, replay, recording and guard |
| [Product scope](../../steering/product.md) includes seven targets. [Technical steering](../../steering/tech.md) also preserves earlier runtime descriptions. | Align five first. Keep target runtimes separate from the Rust engine. Preserve C and C++ evidence for the later extension. | Release claims, setup and dependency review |

Review this table against the final design and real-code evidence.
An unresolved conflict affecting a public contract blocks approval of
that design. A missing empirical result keeps the relevant gate open.
