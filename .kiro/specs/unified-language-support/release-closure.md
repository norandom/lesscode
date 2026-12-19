# Unified language support · architecture and release closure

**Architecture and [grouped task plan](tasks.md) approved · 2026-12-18.**
The plan covers the [44 criteria](requirements.md)
and [approved design](design.md). The [feature gate](prototype-gate.md)
remains at `revise`. [Group A](verification/group-a.md) is complete on
main. [Group B](verification/group-b.md) is complete for the reviewed
direct binding and observation controls. Eleven of fifteen child tasks
are complete. [Group C](verification/group-c.md) passed for the reviewed runner and publication contracts. [Group D](verification/group-d.md) verified the reviewed crossing,
migration and toolchain isolation. Five-language release qualification remains open.

**Remaining gate.** D must qualify all five installed paths together.
No installed path has passed the full release minimum.

[Qualification attempt](verification/group-d.md#original-projects) ·
[Approved corrective group](qualification-amendment.md) · 2026-12-19

At 4d475121 all six [hosted jobs](https://github.com/norandom/lesscode/actions/runs/50509594641)
passed. Four original graphs had no resolved calls and one project
refused discovery. The two verified repairs cover selected inputs.
The owner approved R as a single group before the remaining D exit.
[R429](../../../docs/research/2026-12-19/14-original-scope.md) closed the
standalone experiment. [R430](../../../docs/research/2026-12-19/15-integrated-route.md)
matched five original scopes. [R431](../../../docs/research/2026-12-19/16-worker-proof.md)
brings protected prototype replays to four of five. Python, JavaScript,
Rust and TypeScript passed. [R432](../../../docs/research/2026-12-19/17-java-prediction.md)
completed Java under the [approved correction](worker-oracle-decision.md).
[Production R](verification/group-r.md) completed all five protected
histories. Only the exact release qualification in 4.3 remains.

**Earlier evidence.** The Group B tip [passed all six hosted jobs](https://github.com/norandom/lesscode/actions/runs/50470158891).
[R413](../../../docs/research/2026-12-18/82-native-attempts.md) linked
both ordinary mutation runs to fresh worker output.
[R414](../../../docs/research/2026-12-18/83-native-protection.md) verified
the two protected repairs externally. [R420](../../../docs/research/2026-12-19/05-selected-publication.md)
linked both histories inside a disposable native check. Both complete
repairs reached record and guard, but only JavaScript demonstrated
the partial policy. [R421](../../../docs/research/2026-12-19/06-review-version.md) then
verified both partial paths under explicit review versions, matched all
312 legacy outcomes and left the installed solver assessment open.
[R422](../../../docs/research/2026-12-19/07-installed-routing.md) preserved the installed
solver and all 20 refusals. The disposable integration failed six
tests and formatting. It is excluded from production.
[R423](../../../docs/research/2026-12-19/08-runner-adapter.md) restored both architecture checks
and verified the local workflow. Three digests drifted, four budget
tests failed and the installed run was blocked before execution.
[R424](../../../docs/research/2026-12-19/09-artifact-identity.md) verified both projects, exact bytes and all installed Linux
controls on one disposable candidate. This opens C production.
D requires a capable reader,
the integrated crossing and qualification of the exact release.
[R415](../../../docs/research/2026-12-18/84-production-readers.md) found
unchanged production behavior across 312 conditions. Both production
readers rejected the research declaration before policy evaluation.

The [post-approval matrix](prototype-gate.md#evidence-after-plan-approval)
collects the original-project, compatibility and repair checks together.
[R412](../../../docs/research/2026-12-18/81-hosted-locks.md) passed
all six hosted jobs after correcting the two downstream lockfiles
that blocked [R411](../../../docs/research/2026-12-18/80-hosted-selection.md).
The selector now has platform and installed SG56 evidence. The
[production grammar decision](remaining-work.md#javascript-dependency-decision)
was approved by the owner on 2026-12-18. The release still requires all five installed paths,
the integrated crossing, ordinary publication under the new contract,
migration, total cost and fresh CI on the release revision.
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
| Python | Structural pack and bounded discovery | R365 adapted publication, R413 original native mutation and R414 protected attempts | Original multi-file selection, independent ordered effects, protected repair and complete ordinary publication in one current attempt |
| TypeScript | Structural pack | R351 clean emitted Queue binding; R383 emitted ordered-effect path | Source-to-emit and test identity, type/value binding, same complete ordinary path |
| JavaScript | Independent grammar and pack on main | R413 original AVA mutation and R414 undefined occupancy | Verified worker observations and history in the same complete ordinary path |
| Java | Structural pack | R354 normalized build and passing tests; R355 receiver edge; R387 public difference | Native test lead and dispatch, ordered pre-error state, bounded ordinary repair/publication |
| Rust | Structural pack and bounded SG56 provider | R358 original ArrayString fault; R361 dual-role file | Feature/trait binding, pre-error write, same complete ordinary path while SG56 controls remain green |
| JS/TS crossing | Reviewed prebuilt pair checked together | R304 actual boundary fault and R378 partial JS evidence join | Repeat the integrated check on the qualified revision and preserve missing and stale refusals |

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
| 2 · Structural driver (2.1–2.5) | Five independently admitted packs with matching ordinary site, measurement, mutation, test and parse behavior | [A](verification/group-a.md) verified the five structural packs within their supported dialects |
| 3 · Read-only discovery (3.1–3.4) | One snapshot yields source, caller, helper, state and direct/indirect test leads; ambiguity and truncation are explicit | A supplies reviewed discovery. Truncation and unresolved imports still affect original distributions. |
| 4 · Binding (4.1–4.7) | Target-specific import/module/receiver/feature evidence selects correct cross-file definition or retains alternatives | [B](verification/group-b.md) verifies direct syntax. The original targets still require checked call and test identities. |
| 5 · Shared effects (5.1–5.4) | Independent arms preserve state, ordered writes, tagged values, errors, termination and located gaps | B verifies ordered observations and gaps in replay. The full real-project matrix remains open. |
| 6 · Compare and repair (6.1–6.5) | Clean/equivalent/fault/repair controls, required solver routing and bounded claims without a model | [C](verification/group-c.md) verifies reviewed repairs. SG56 remains separate. |
| 7 · Actual crossing (7.1–7.3) | Both JS/TS endpoints and transformations under one review; integrated fault and missing-endpoint refusal | [4.1](verification/group-d.md) passed for the reviewed prebuilt pair including compensation and incomplete endpoints |
| 8 · Ordinary workflow and migration (8.1–8.5) | Per-edit automatic selection, current attempt, check/record/guard, explicit legacy reader dispatch and toolchain isolation | C verifies publication. [4.2](verification/group-d.md) verifies reader parity, guidance and runtime isolation. |
| 9 · Qualification (9.1–9.7) | Common minimum for each target, crossing, legacy parity, whole cost and divergent dispatch refusal | No complete installed new path qualifies; release gate remains open |

## Architecture review package · current decision

The owner approved this package and the design at `6d79c174` with
the following production gates blocked. [R365](../../../docs/research/2026-12-18/34-compact-shared-receipt.md)
is the representative real-code feasibility result for the compact
receipt: an adapted Python responsibility passed ordinary check, record
and committed guard, four tampered records were refused and six legacy
reader decisions agreed. Its observer and selection were supplied,
and [R404](../../../docs/research/2026-12-18/73-integrated-capability-preflight.md)
shows the original Python and JavaScript attempts cannot be spliced
into that result. Approval covers the component, adapter, observation
and versioned receipt boundaries. Original target verification and
release qualification remain open.

| Parent gate after architecture approval | Current evidence | Production task status |
| --- | --- | --- |
| A · Selection | Four installed packs and bounded Python discovery. R405 and R407 exercised independent JS admission, reviewed mixed roots and stale refusal. R412 passed all hosted controls. | **Complete** for the [structural scope](verification/group-a.md). Production is local. R412 covers the isolated dependency candidate. |
| B · Binding and effects | R416 shared native producer, [B direct resolution and observation](verification/group-b.md) and R417 equal-error comparison | **Complete for the demonstrated contracts**. R417's real calls require further binding evidence. |
| C · Ordinary decision | R424 matched 312 legacy decisions, all 44 adverse reader cases and 20 SG56 refusals. | **Complete** within the [verified bounds](verification/group-c.md). |
| D · Integration and release | R427–428, five installed controls, 30 histories, SG56 and hosted checks | 4.1 and 4.2 passed. Repeat qualification after R on the final revision. |

The selected compact shape, complete-only publication and full
five-language scope are prior owner decisions. The JavaScript grammar
dependency is approved for Group A, with its isolated
cost and license recorded in [the dependency review](remaining-work.md#javascript-dependency-decision).
The approved design conditions admission of the pinned JavaScript
grammar on A's platform and legacy pack controls. Keep the compact
receipt with explicit partial obligations and complete-only ledger
entries. C's gate must define and test exact canonical digest
bytes before any production reader executes. The design keeps old
reader meanings and SG56 behavior. Reapproval is
required if an empirical group gate forces a change to the shared
receipt meaning, publication authority, target scope, dependency class
or these architecture boundaries. Ordinary adapter details and
individual evidence fields are internal.

## Gates in dependency order

1. **Representative feasibility already collected.** R365 exercised
   the compact receipt through check, record and committed guard on
   adapted real Python source, with adverse and legacy-reader controls.
   It supports review of the proposed receipt boundary, while its
   supplied observer and R404's original-target input gap remain
   explicit. The remaining parent gates above retain the original
   Python, distinct JavaScript, protected repair, crossing and
   five-language obligations. No partial result is promoted into an
   installed capability or release claim.
2. **Architecture approved.** The [phase record](spec.json) identifies
   the reviewed package and scope. A and B are complete for their tested bounds. [Group C](verification/group-c.md) passed for the reviewed runner and publication contracts. D passed 4.1 and 4.2. The remaining release exit depends on R.
3. **[Complete plan](tasks.md) approved.** Implement each eligible group in the foreground
   when its dependencies and [gate](prototype-gate.md#production-group-gates)
   pass. Review and commit each child and verify the parent as a whole.
4. **Release qualification.** Run the common minimum on all five installed
   paths and the actual crossing. Recheck old CLI/receipt/report/guidance
   behavior and SG56 refusals, unavailable-toolchain isolation, platform
   jobs, installed artifacts and cost. The hosted Native core correctness
   run must be green on the release revision. Record red jobs and
   failing tests in the handover and keep the release open.

## Task-group plan for the complete spec

The [implementation plan](tasks.md) assigns three children to each parent.
The owner reviews the four outcomes together. Child reviews, commits and
group handovers stay internal.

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

On 2026-12-19 the owner chose the [independently pinned Git review](production-review-authority.md)
for all new production observation contracts. Keep private attempt
selection and complete-only publication separate from the operator pin.

| Review point | One package presented | What the owner decides |
| --- | --- | --- |
| Architecture approval, with R365 representative result and A–D parents blocked | This whole-spec view, `design.md`, R365 and R404 dispositions, dependency and compatibility decision, all contradictions and remaining bounded risks | Approve or revise the complete five-language architecture while retaining the empirical group gates |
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
