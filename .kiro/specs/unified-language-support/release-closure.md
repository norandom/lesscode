# Unified language support · architecture and release closure

**Provisional whole-spec view, 2026-12-18.** This is the single review
surface for the approved [44 criteria](requirements.md), the
[architecture](design.md), the [feasibility gate](prototype-gate.md)
and the release checks. It is not a production task plan or a claim that
the next major release is ready. Requirements are approved; the design
is provisional; tasks are absent; the feature gate is `revise`.
Under the [owner review rule](../../../AGENTS.md#when-to-involve-the-owner),
individual research results and task children are internal. The owner
reviews the whole architecture, then the whole grouped task plan.

## Product boundary and existing baseline

Lesscode already ships admitted structural packs for **Python,
TypeScript, Java and Rust**. The ordinary driver can analyze syntax,
measure named scopes, mutate source and execute configured project tests
for those four. Python has bounded read-only discovery. Keep these paths
working and preserve their receipt meanings. This spec adds an
**independent JavaScript** pack and grammar and aligns the five targets
under one reviewed responsibility workflow. Structural support in the
four existing languages is real; it is not evidence that the new shared
binding, ordered effects and publication contract is installed.

The common minimum is an actual cross-file call with a same-named
alternative and relevant test, a visible state change before an error,
an ambiguous dispatch that withholds a complete verdict, a missed fault,
a protected repair and a fresh ordinary publication. A real JavaScript
and TypeScript crossing must catch a boundary fault missed by separate
component checks. Optional dialects and semantic operations may report
explicit gaps; this common minimum may not.

## One architecture for all five

```mermaid
flowchart LR
  I[Reviewed component inventory] --> S[Capability registry and pack]
  S --> D[Structural sites and scope]
  D --> B[Language adapter: bindings and alternatives]
  B --> O[Executed worker: ordered public effects]
  O --> R[Versioned shared receipt]
  R --> C[Ordinary step plan, protect and check]
  C --> P[Complete record and committed guard]
  I --> X[Actual mixed component interface]
  X --> O
```

| Layer | One invariant across targets | Target-owned detail and current owner |
| --- | --- | --- |
| Selection | One reviewed root snapshot, component and dialect identity, capability and missing-prerequisite report | Existing `native/src/adapters/driver/registry.rs`, `native/src/cli_deconvolute.rs`, Python `native/src/scope/discovery.rs`; add independent JS admission and component inventory |
| Structure | Parse, measurement and mutation use the same selected files and sites; unavailable grammar or parse failure cannot pass empty | Existing ast-grep/Tree-sitter driver and four packs; new JS pack remains independent of TS |
| Binding | Use span, possible definitions, reasons for a choice and unresolved alternatives remain separate from runtime calls | Python imports/rebinding; TS type/value and emitted modules; JS module/receiver; Java overload/dispatch; Rust module/feature/trait rules |
| Observation | Both arms report actual loaded source/test/build identities, input, prior state, ordered values/writes/errors and missing effects | Target worker and adapter translate semantics; shared comparison judges only declared observable records |
| Attempt and receipt | One selected attempt ties plan, revisions, checks, observations and open obligations to exact bytes | Owner-selected versioned compact invocation shape; checked partial evidence remains inspectable; only complete evidence may enter record and guard |
| Decision | A validated public difference refuses the edit; a missing required observation withholds acceptance; stale or mixed evidence never publishes | Existing `step` check, attempt, manifest, record and guard retain legacy and SG56 behavior through version dispatch |
| Crossing | Both actual endpoints, transformation and ordered boundary effects belong to one reviewed responsibility | Separate JS and TS components plus integrated execution; isolated success cannot satisfy the crossing |

No language adapter may turn a name match into a resolved call, a loaded
module into an executed one, or a passing test into a complete effects
claim. A partial receipt records exactly which obligations remain open.
The existing four paths continue under their current contracts until a
versioned reader proves migration. The selected compact shape is the
feasibility candidate; canonical encoding and its integrated producer
and reader remain unverified.

## One release acceptance matrix

Each target uses the **same required cases and ordinary commands**;
its adapter supplies language-specific evidence. `Open` means the
installed path has not met the complete new minimum. Prior trials are
inputs to qualification and cannot be spliced across attempt IDs.

| Target | Existing baseline | Most relevant retained evidence | Release gap |
| --- | --- | --- | --- |
| Python | Structural pack and bounded discovery | R365 adapted check/record/guard; R393 original-distribution partial pair | Original multi-file selection, independent ordered effects, protected repair and complete ordinary publication in one current attempt |
| TypeScript | Structural pack | R351 clean emitted Queue binding; R383 emitted ordered-effect path | Source-to-emit and test identity, type/value binding, same complete ordinary path |
| JavaScript | No admitted independent pack | R357 original AVA fault; R377 `undefined` state regression and Inspector effects | Independent pack and grammar, actual worker-to-native receipt, same complete ordinary path |
| Java | Structural pack | R354 normalized build and passing tests; R355 receiver edge; R387 public difference | Native test lead and dispatch, ordered pre-error state, bounded ordinary repair/publication |
| Rust | Structural pack and bounded SG56 provider | R358 original ArrayString fault; R361 dual-role file | Feature/trait binding, pre-error write, same complete ordinary path while SG56 controls remain green |
| JS/TS crossing | Separate component checks only | R304 actual boundary fault and R378 partial JS evidence join | One installed integrated check with both endpoints, transformations and refusal for missing or stale endpoint |

For **every language**, the release fixture must pass an unchanged
baseline and equivalent edit, identify the correct cross-file call and
test among namesakes, reject a fault missed by the original suite,
protect and repair it against an independent reference, refuse an
unresolved divergent dispatch, and refuse stale or substituted evidence.
The check, record and committed guard must consume the same complete
attempt. Record coverage and limitations per operation; one passed
structural command cannot fill another operation's gap.

## Complete criteria coverage

The table gives every approved requirement one release exit. It is an
acceptance map, not a claim that the current code passes it.

| Approved requirement | Required release evidence | Current disposition |
| --- | --- | --- |
| 1 · Component and available checks (1.1–1.4) | Inventory nested build/source/test/tool roles, dialect and conflicts before selecting; report capability per operation | Existing packs and Python discovery provide a base; mixed component and dialect selection remain open |
| 2 · Structural driver (2.1–2.5) | Five independently admitted packs with matching ordinary site, measurement, mutation, test and parse behavior | Four installed packs pass their existing scope; independent JS is open |
| 3 · Read-only discovery (3.1–3.4) | One snapshot yields source, caller, helper, state and direct/indirect test leads; ambiguity and truncation are explicit | Python bounded discovery exists; common five-target scope selection is open |
| 4 · Binding (4.1–4.7) | Target-specific import/module/receiver/feature evidence selects correct cross-file definition or retains alternatives | Isolated binding trials exist; no five-target ordinary path is qualified |
| 5 · Shared effects (5.1–5.4) | Independent arms preserve state, ordered writes, tagged values, errors, termination and located gaps | Worker and Inspector trials are partial; current ordinary receipts do not qualify all effects |
| 6 · Compare and repair (6.1–6.5) | Clean/equivalent/fault/repair controls, required solver routing and bounded claims without a model | Existing SG56 must remain; new common repair path is open |
| 7 · Actual crossing (7.1–7.3) | Both JS/TS endpoints and transformations under one review; integrated fault and missing-endpoint refusal | Isolated boundary witness exists; installed integrated verdict is open |
| 8 · Ordinary workflow and migration (8.1–8.5) | Per-edit automatic selection, current attempt, check/record/guard, explicit legacy reader dispatch and toolchain isolation | Adapted compact Python publication exists; original complete and five-target migration are open |
| 9 · Qualification (9.1–9.7) | Common minimum for each target, crossing, legacy parity, whole cost and divergent dispatch refusal | No complete installed new path qualifies; release gate remains open |

## Gates in dependency order

1. **Feasibility of the shared contract.** Freeze one original-distribution
   Python responsibility and a distinct original JavaScript responsibility,
   their callers, independent references, clean/fault/repair inputs and
   adverse controls. Prove an actual selected producer, ordered effects,
   partial refusal, complete `step check`/`record`/committed `guard`,
   legacy-reader agreement and reuse of the same receipt mechanism on
   both. Include the real JS/TS boundary when claiming crossing support.
   Report all new code, helpers, callers, tooling, dependencies, manual
   steps and evidence bytes against the four-language baseline. The
   usefulness target is **new qualified capability with no regression**,
   not deletion of a working pack. If a mandatory case fails, retain
   `revise` or `stop` for the candidate. R403 stopped only the previous
   whole-replacement candidate before execution.
2. **Design approval.** Reconcile the demonstrated subset, unsupported
   semantics, canonical receipt encoding, reader versions, dependency
   pins, authority boundaries and contradictions in `design.md`. Obtain
   owner approval of that full design. A feasibility result alone cannot
   approve it.
3. **Task approval and implementation.** Generate one criterion-traceable
   `tasks.md` grouped by A selection, B binding/effects, C ordinary
   checks/publication and D integration/qualification. Obtain owner
   task-plan approval. Implement explicit child tasks in the foreground,
   one commit per completed task, with group review and handover.
4. **Release qualification.** Run the common minimum on all five installed
   paths and the actual crossing. Recheck old CLI/receipt/report/guidance
   behavior and SG56 refusals, unavailable-toolchain isolation, platform
   jobs, installed artifacts and cost. The hosted Native core correctness
   run on the last pushed commit must be green on every job, or its red
   jobs and tests must be named. Only then may the release gate close.

## Task-group plan for the complete spec

The following are **outcome-level groups**, not executable `tasks.md`.
After the feasibility gate and design approval, generate child tasks
under these four parents in one plan. The owner reviews that plan once;
implementation, reviews, commits and handovers then proceed internally
by eligible parent, without per-child prompts.

| Group | Approved criteria | Group exit, including compatibility |
| --- | --- | --- |
| A · Select the complete reviewed scope | 1.1–1.4, 2.1–2.5, 3.1–3.4 | Five admitted structural paths, independent JS, nested component/dialect inventory and deterministic discovery; old four pack results and Python discovery remain valid |
| B · Resolve calls and observe effects | 4.1–4.7, 5.1–5.4, 9.6–9.7 | Each target resolves the right same-name call and relevant test, preserves divergent alternatives, and records the pre-error write and later state in independent arms |
| C · Refuse, repair and publish | 6.1–6.5, 8.1–8.2 | Each target's missed fault, protected repair, current selected attempt, inspectable partial refusal and complete ordinary check/record/committed guard work together; SG56 remains required |
| D · Integrate, migrate and qualify | 7.1–7.3, 8.3–8.5, 9.1–9.5 | Actual JS/TS boundary fault, all five installed end-to-end paths, legacy receipt and command parity, guidance/report alignment, whole cost and hosted platform evidence |

The group exits are collective. A passed child or language leaves its
parent open until all mapped criteria and applicable controls pass.
Dependency order is A → B → C; D's migration controls can run alongside
those groups, while final D qualification follows them.

## Owner review contract

| Review point | One package presented | What the owner decides |
| --- | --- | --- |
| Architecture approval, after feasibility `proceed` | This whole-spec view, revised `design.md`, combined prototype disposition, dependency and compatibility decision, all contradictions and remaining bounded risks | Approve or revise the complete five-language design, including the selected compact receipt and partial-publication meaning |
| Task-plan approval | One `tasks.md` with A–D parents, every child, dependencies, criterion traceability and group verification | Approve or revise the complete implementation plan |
| Release decision | Installed five-language and crossing matrix, migration and SG56 parity, whole cost, platform runs and any red jobs | Accept or defer the next major release |

The approved requirements and the owner's prior compact-receipt and
partial-publication choices are carried forward. Routine schema fields,
fixtures, apparatus corrections, individual tests and task checkboxes
are resolved within the authorized phase and reported in the combined
package. A new material dependency, scope change or contradictory
contract is batched into the next architecture review unless it blocks
all independent work. No process rule turns `proceed` into phase
approval or waives a failed prototype gate.

## Release claim rule

The release is **open** while any row of the acceptance matrix lacks its
ordinary installed result, the integrated crossing is absent, migration
changes an old decision, a required effect is unobserved, an applicable
solver obligation is bypassed, or platform evidence is red or missing.
The report must distinguish a bounded supported operation from an
unsupported dialect. Explicit gaps are honest output but do not close
the common minimum in requirements 9.1–9.7. Count maintenance and
evidence cost in full; requirement 9.5 asks for reporting that cost,
not an invented deletion of the four existing language paths.
