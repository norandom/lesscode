# Current capabilities and proposed alignment

[R379](../../../docs/research/2026-12-18/48-typescript-inspector.md) binds one clean emitted TypeScript Queue test path; the five-language gate remains revise.
[R380](../../../docs/research/2026-12-18/49-python-present-reader.md) checks present Python files against archived receipts and keeps current execution open.
[R381](../../../docs/research/2026-12-18/50-python-current-run.md) captures fresh native and worker receipts on one tree, while reader process identity stays open.
[R382](../../../docs/research/2026-12-18/51-typescript-ordered-effects-stop.md) stopped TypeScript state observation after an Inspector frame URL mismatch.
[R383](../../../docs/research/2026-12-18/52-typescript-scriptid-effects.md) recovered one emitted Queue/LinkedList ordered effect path by script ID.
[R384](../../../docs/research/2026-12-18/53-typescript-removal-fault.md) found the project test rejects one absent Queue removal effect.
[R385](../../../docs/research/2026-12-18/54-python-attempt-reader.md) verified one process-bound Python partial receipt with five refusals; integration cost and publication remain open.
[R386](../../../docs/research/2026-12-18/55-shared-receipt-contract-audit.md) found incompatible records under one shared schema marker; the canonical wire shape is open.
[R387](../../../docs/research/2026-12-18/56-java-add-fault.md) found one Java public queue-state difference in the original selected test.
[R388](../../../docs/research/2026-12-18/57-rust-preerror-fault.md) found one same-error Rust public state difference in the original selected test.
[R389](../../../docs/research/2026-12-18/58-five-language-gate-review.md) keeps the five-language feature gate at revise after a combined review.

This gap analysis accompanies the [approved requirements](requirements.md).
The [inventory](../../../docs/research/2026-12-16/09-language-support-inventory.md)
records the source revision, CLI probes and evidence limits. The owner approved the pinned grammar for
[Group A](verification/group-a.md), now complete on local main.
The table below preserves the pre-implementation baseline. The earlier
[JavaScript evaluation](prototype-gate.md#independent-javascript) was isolated.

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

## Review after the four feasibility groups

The [integration study](../../../docs/research/2026-12-16/15-real-command-boundary.md)
on 2026-12-16 repeated 15 [structural probes](../../../docs/research/2026-12-16/uls-a/matrix.tsv).
All commands, exits and both streams matched. The
[effect and dispatch cases](../../../docs/research/2026-12-16/11-bindings-and-effects.md)
and [ordinary step results](../../../docs/research/2026-12-16/14-ordinary-checked-steps.md)
below are earlier evidence from the same native tree. The specimens
vary across probes. Do not join their partial results into one qualified
responsibility.

| Target and scope | Analysis, discovery and binding | Effect or mutation result | Repair, publication and first gap |
| --- | --- | --- | --- |
| Python source | Analysis and scope available. Bounded discovery still requires review. Dynamic rebinding remains open. | The ordinary edit passed despite cursor loss after BadSignature. One generated fault was caught. | Manual regression, repair and stale source refusal worked. Missing independent cursor comparison. |
| TypeScript Node ESM | Analysis available. Discovery refused. Full scope rejected a type export. A 22-file subset missed the top-level call. | Three faults stayed unnoticed. Old emitted JS reversed a clean acceptance despite matching declared inputs. | Manual repair and stale refusal worked. Bind the real test set and caller-visible bytes. |
| JavaScript ESM and extensionless Node entry | Analysis, scope and discovery refused. No independent pack. | External array and argument observations only. No ordinary mutation plan. | No ordinary repair or guard. Selecting TypeScript cannot establish JavaScript support. |
| Java source | Analysis and scope available. Discovery refused. Named read selection pooled overloads. | Unprotected check exceeded 420 seconds. The protected history reused 111 results. Position changed at strict EOF. | Manual repair and stale refusal worked. Preserve the unjudged edit and dispatch uncertainty. |
| Rust source | Analysis and scope available. Discovery refused. An unrelated method remained a candidate. | A rise in unnoticed mutations triggered refusal without the missing header bit or its input. | Manual repair and stale refusal worked. Missing independent partial-write replay. |

All four ordinary repairs restored original source with a new test.
Only Python cleared the separate protection stage. No row gained
source-derived binding and effect evidence or a complete unresolved
dispatch refusal under 9.6–9.7. The JS launcher and TS command crossed
one actual Node interface. A separate observer identified two changed
outcomes. Native checking and publication of that crossing remain open.

The [published command matrix](https://github.com/norandom/lesscode/blob/76890830abe69f37a96ed3710e2fd0a8f8988c77/README.md#what-you-can-do-with-it-today)
distinguishes Python discovery, four structural choices and name-based
calls. The [step guide](../../../docs/steps.md) describes the four
mutation workflows. The [agent guidance](../../../docs/agents.md#check-a-mixed-project)
requires separate interface checks. Preserve these limits and distinguish
the [external measurement profiles](../../../docs/agents.md) from
driver selection. The full TS refusal limits parser coverage. Neither
the CLI receipts nor a report of unchanged mutation counts establishes
behavioural equivalence. Retain the earlier [guidance and parity review](../../../docs/research/2026-12-16/10-language-alignment-inventory.md#reconciliation-and-cost).
No installed skill, dashboard, release or migration suite was rerun here.

No solver claim transfers to these five cases. Prior SG56 evidence
retains its own Rust scope. New runs used a frozen Linux binary and
disposable Docker workspaces. No row has new installed Linux, macOS
or Windows qualification. No production dependency changed. The
external observer, test fixtures and compiler remain necessary for
this evidence. Costs of native resolution, JS grammar admission,
actual build identity and mixed publication remain unmeasured.
Keep the migration and delivery gates open.

### Follow-up on execution evidence

[R305](../../../docs/research/2026-12-16/16-executed-tests-and-modules.md)
replayed one TypeScript revision with different compiled test files.
Ten and twenty passes produced identical accepted verdict bytes.
An external Node observer distinguished test paths, handler bytes
and loading without evaluation. This leaves ordinary test identity
open for TypeScript and provides no JavaScript pack or native mixed
publication. Preserve the earlier rows and their limits.

[R306](../../../docs/research/2026-12-16/17-test-selection.md)
found that a source-derived list rejected a missing TypeScript test
that a clean build silently omitted. Both direct runners accepted
the wrong contents at a required path. This narrows the evidence to
file selection in one compiler layout. Ordinary execution identity
and all five language qualifications remain open.

[R307](../../../docs/research/2026-12-16/18-build-and-execution.md)
distinguished a fresh compiler output from an old file with identical
contents. Both workers still accepted a changed suite after the last
file comparison. The external audit required the intervention schedule.
No ordinary execution check or shared mechanism is qualified.

[R308](../../../docs/research/2026-12-16/19-reading-execution-evidence.md)
identified contradictions without stage labels and retained the
original native outcomes. The reader needed trusted archive input
and failed its adoption target. Close this comparison. All five
language rows remain open, including the Python cursor observation.

## Language support progress · 2026-12-17

Four targets have a structural pack. Python has bounded discovery.
None of the five has demonstrated the [common minimum](brief.md#what-alignment-means)
through installed commands. The [requirements](requirements.md) are
approved. Design review, production tasks and platform qualification
remain open. The next evidence below identifies gaps to test, without
assigning implementation tasks.

| Target | Demonstrated in the selected projects | Next evidence needed |
| --- | --- | --- |
| Python | Discovery resolved an import and retained an unresolved signer call. An added cursor assertion caught the fault. The reviewed planner classified all eight files as unsupported. | Connect the observed cursor and signer alternatives to the same attempt as the tests. Keep a missing observation open. |
| TypeScript | [R317](../../../docs/research/2026-12-17/09-binding-the-command.md) linked compiler emit to handler bytes and 18 static test calls. A passing check could still run different test bytes. | Establish originating build and execution identity in the ordinary workflow and cover the rejected type export. |
| JavaScript | [R320](../../../docs/research/2026-12-17/12-shared-review.md) retained the parent package and located binding imports in an isolated build. | Require authoritative context, distinguish v4 from rng execution, and preserve the message survivor and original four-pack test failure. |
| Java | A manual regression exposed the changed reader position. The unprotected check exceeded its budget. | Separate overloaded declarations from runtime dispatch and obtain a bounded judgment on the edit. |
| Rust | A mutation warning and a separate regression exposed different aspects of the change. SG56 retains its reviewed scope. | Associate the partial write with its input and error. Verify that shared routing preserves the existing solver obligation. |

**Five-target amendment · 2026-12-17.** [R324](../../../docs/research/2026-12-17/16-static-leads.md)
preserved declaration alternatives in all five slices. Four focused test
files had visible calls. The Rust assertion hid its call.
[R322](../../../docs/research/2026-12-17/14-test-transfer.md)
caught all five faults with focused regressions. Python reached an
earlier initialization call, both UUID regressions bypassed rng,
and Java exercised an alternative overload in a different test.
The [worker trial](prototype-gate.md#worker-evidence)
observed Python's intended call after setup, both UUID bypasses, the
Java overload and the Rust call within the assertion. This closes
only the question of observing those selected executions. The
[shared comparison](prototype-gate.md#unlabeled-comparison)
requires trusted, correctly placed probes. Retain the
[JS dependency finding](prototype-gate.md#probe-positions).

[R328](prototype-gate.md#native-instrumentation) found seven JS
positions without a TypeScript installation and separately handled
emitted JS. Both UUID cases tolerated a local rename. Python failed
at runtime and Java and Rust failed at compile time after the other
three renames. Local publication worked for the original Python
binding only. Keep all installed paths open.

[R329](prototype-gate.md#local-references) recovered all five
renames. The extra helper collision test passed with a qualified
Rust call and triggered refusal in both Node cases. Python and
Java emitted unsafe plans. The controller stopped before application.
The TS evidence concerns compiled output. Auxiliary references still
depend on reviewed bytes.

[R330](prototype-gate.md#observer-references) refused both captured
helper calls and retained the qualified Rust call. All five targets
refused changed or missing helper code before application. The
[reference inventory](../../../docs/research/2026-12-17/uls-helpers/references.md)
identifies the dependencies outside each check. No installed
capability changes on this evidence.

[R331](prototype-gate.md#transfer-without-file-labels) found one
candidate and a lead in Python, JS and Rust. TypeScript required a
narrower Queue scope and Java required a new test convention. Rust
combined source and tests in one file. Entry events on all five
selected baseline suites establish reachability. Independent clients
exposed the missed states. Keep this evidence separate from the
original five dispatch controls, worker identity and installed results.

**Generated checks · 2026-12-18.** [R332](prototype-gate.md#generated-state-checks)
derived a distinguishing observation from each selected Python, JS,
TS and Rust test. The original Rust file was refused for an ordinary
extern crate declaration. The runnable Java slice stopped on the
wrong receiver. Its independent client caught the fault. Only
Python and JS produced templates on unadapted inputs. Keep the
original five dispatch uncertainties and all installed rows open.

**Receiver selection · 2026-12-18.** [R333](prototype-gate.md#receiver-selection)
recovered the Java queue and retained the other four generated
checks. An ordinary Rust import now yields a template. All ten
self-assignment controls were refused. Keep the TS and Java raw
gaps and the unresolved Java timeouts. Neither the repeated entry
events nor the constructor spellings establish general resolution.

**Worker evidence and compatibility · 2026-12-18.** [R335](prototype-gate.md#native-worker-collection)
verified the closing result and a traced replay on each runnable
slice. Four repairs passed both publication commands. Java retained
two timeouts. The integrated worker detected both changed requests.
[R336](prototype-gate.md#native-receipt-compatibility) confirmed that
earlier outcomes survive under their original terms. No installed
row changes.

**Invocation evidence · 2026-12-18.** [R337](prototype-gate.md#ordinary-test-invocation)
matched method hits to the test process on all five runnable slices.
Node compared loader bytes, Python read source files, Java checked
class resources and Rust identified the executable. Four exact
restorations passed locally. Java retained both timeouts. Keep
individual mutation loads, broader dispatch and review authority open.

**Rust dual role · 2026-12-18.** [R361](prototype-gate.md#rust-dual-role)
identified product and test syntax in the same source file, with a
test-attribute control. Native scope selection still lacks this
role-set behavior.

**Five-language record · 2026-12-18.** [R360](prototype-gate.md#five-language-record)
represented five partial results and refused five altered records.
This was a hand-coded schema trial. It does not qualify automatic
extraction, ordinary commands or installed language paths.

**Java AST receiver · 2026-12-18.** [R359](prototype-gate.md#java-ast-receiver)
proposed five direct Java queue test edges using syntax-tree local
type and constructor evidence. A changed-type control removed them.
The ordinary native lead still misses the test; general binding
and installed qualification remain open.

**Rust original ArrayString · 2026-12-18.** [R358](prototype-gate.md#rust-original-arraystring)
passed one actual nextest case and rejected a length-update fault
with a changed executable hash. Error-before-write, macro parsing,
dual-role files and installed qualification remain open.

**JavaScript original queue · 2026-12-18.** [R357](prototype-gate.md#javascript-original-queue)
passed six actual AVA tests and rejected a missing head write in
five cases, with both ESM source hashes recorded by the worker.
Other property and module semantics and installed qualification remain open.

**Python original seek · 2026-12-18.** [R356](prototype-gate.md#python-original-seek)
passed one actual pinned test and rejected a cursor mutation with
loaded module hashes recorded in each xdist worker. Broader
seekable effects and installed qualification remain open.

**Java receiver edge · 2026-12-18.** [R355](prototype-gate.md#java-receiver-edge)
linked one actual test method's five direct target calls to bytecode.
Native analysis exposed the calls but did not produce the test edge.
General Java binding and installed qualification remain open.

**Java normalized build · 2026-12-18.** [R354](prototype-gate.md#java-normalized-build)
ran the 4.4 CircularFifoQueueTest with 52 passes after binding all
543 source and test texts. Class paths identify this build. The
native missed test edge and installed qualification remain open.

**Java release identity · 2026-12-18.** [R353](prototype-gate.md#java-release-identity)
found the 4.4 Maven root and a line-ending-only mapping across
all 543 Java paths. The exact-byte protocol stopped before tests.
Java execution and native binding remain open.

**Java component selection · 2026-12-18.** [R352](prototype-gate.md#java-component-selection)
fit a 114-file queue component under the native limit but missed
the actual CircularFifoQueue test lead. Native ambiguity, signature
gaps and the missing build root still block Java qualification.

**TypeScript clean binding · 2026-12-18.** [R351](prototype-gate.md#typescript-clean-binding)
resolved the Queue versus PriorityQueue declaration for one pinned
CommonJS test path. Both clean builds succeeded and the swapped
export changed loaded identity and four test outcomes. Installed
qualification remains open.

**TypeScript emitted binding · 2026-12-18.** [R350](prototype-gate.md#typescript-emitted-binding)
observed a passing compiled Queue test and emitted Queue export. The
swapped-export control failed compilation before four tests failed.
Runtime binding remains provisional until a clean control passes.

**Full-root alternatives · 2026-12-18.** [R349](prototype-gate.md#full-root-alternatives)
kept both TypeScript declarations, proposed Queue from the test import
and export, and invalidated source and test changes. Java full-root
analysis stopped at 256 files. Installed qualification stays open.

**Full-distribution bindings · 2026-12-18.** [R348](prototype-gate.md#full-distribution-bindings)
found unique Python, JavaScript and Rust candidates and test leads
with incomplete binding and role evidence. Changed inputs became
stale and copied declarations became ambiguous.

**Full-distribution selection · 2026-12-18.** [R347](prototype-gate.md#full-distribution-inventory)
found three unique textual declarations, TypeScript and Java
ambiguity, a missing Java build root and a Rust dual-role file.
The ordinary scope selector remains provisional.

**Generated early observation · 2026-12-18.**
[R346](prototype-gate.md#generated-early-observation) emitted and
bound the Java outcome check. Two exact mutants failed early.
Four other generated plans were unchanged. The bounded A–D study
is complete. Installed adoption and the full feature gate remain open.

**Post-error observation · 2026-12-18.** [R343](prototype-gate.md#post-error-observation)
confirmed an early Java exception in two direct source edits.
The first probe normalized CRLF. [R344](prototype-gate.md#exact-java-mutations)
matched both archived mutant hashes. The [native trial](prototype-gate.md#native-early-observation)
killed both exact Java mutants in a revised fixture and published locally.
The ordinary generator remains open.

**Replay readers · 2026-12-18.** [R342](prototype-gate.md#replay-readers)
preserved all 312 paired decisions with active policy. Both readers
refused publication when policy changed or disappeared. R341 gave
a recovery action for both failures. The changed policy message
still covers revision mismatch too. Keep installed migration open.

**Automatic replay · 2026-12-18.** [R341](prototype-gate.md#automatic-replay)
removed controller-directed checkout changes for the five repairs.
Four published locally. Keep both Java timeouts explicit. The
generated read after an exception may not terminate when a mutation
prevents wraparound. The source analysis does not prove which stack
frame reached the deadline.

**Review at publication · 2026-12-18.** [R340](prototype-gate.md#active-review)
kept 22 earlier histories readable. The four R339 publications
required both records and the active review. No new Java acceptance
or installed qualification.

**Reviewed roots · 2026-12-18.** [R339](prototype-gate.md#reviewed-revision)
reconstructed protected inputs for five fresh clones. Four alternate
repairs passed locally. Java retained both wraparound timeouts.
Rust selected five additional callers and five more mutations survived
on each side. Record effective selections on both revisions.

**Invocation readers · 2026-12-18.** [R338](prototype-gate.md#invocation-compatibility)
retained all earlier outcomes across the five languages. The four
new publications needed the selected attempt and the counterexample
on the new reader. Java had no eligible new publication.

[R309](../../../docs/research/2026-12-17/01-python-cursor.md)
adds Python evidence only. The remaining rows retain the earlier
[delivery review](#review-after-the-four-feasibility-groups) and
[execution findings](#follow-up-on-execution-evidence).

**Planning amendment · 2026-12-17.** [R310](../../../docs/research/2026-12-17/02-reviewed-planning.md)
distinguished missing Python coverage from unavailable Rust tooling
and an unverified crossing before running either project. Seven
omitted files added 206 proposed Python mutations. Three complete
previews missed their time target. These results concern planning
only. They leave the five qualification decisions unchanged.

**Python amendment · 2026-12-17.** [R311](../../../docs/research/2026-12-17/03-python-call-sites.md)
matched runtime calls to source spans and detected lost cursor
movement on the same source copies used by the tests. The research
adapter selected calls by hand. The remaining Python gap includes
receiver reachability, explicit diagnostics for missing evidence
and binding the observations and tests to an ordinary checked attempt.
Other language rows and platform evidence are unchanged.

**Worker evidence · 2026-12-17.** [R312](../../../docs/research/2026-12-17/04-python-signer-attempts.md)
associated Python observations with actual pytest calls. The same
method handled two receiver configurations. A shortened history
defeated the reader's explanation of which succeeded. Receiver
coverage and ordinary integration remain open. No other language
or platform gained evidence.

**Generator evidence · 2026-12-17.** [R313](../../../docs/research/2026-12-17/05-signer-yields.md)
distinguished the primary and fallback yield sites under controlled
trace loss. The Python study covers one reviewed retry loop in
research. Ordinary observation, wider receiver coverage, other
languages and installed qualification remain open.

**Ordinary criterion · 2026-12-17.** [R314](../../../docs/research/2026-12-17/06-ordinary-criterion.md)
exercised the existing command with a hand-written Python comparison.
It refused the unread stream. A changed reference blocked publication,
but another attempt's provisional evidence accompanied an accepted
repair. This leaves 8.2 open. All five language qualifications remain
open, including installed verification, migration and the crossing.

**Publication amendment · 2026-12-17.** [R315](../../../docs/research/2026-12-17/07-observation-publication.md)
rejected a substituted report with an opt-in declaration in a
disposable build. Legacy answers stayed unchanged. Record checked
working evidence and guard checked committed evidence. A stable
revision alone cannot identify the run. The ordinary installed
path and the five qualification rows remain open.

**Repeated checks · 2026-12-17.** [R316](../../../docs/research/2026-12-17/08-selecting-a-check.md)
distinguished two accepted checks of one Python repair and revoked
the second when the next check failed during setup. A clone needed
the selected run supplied manually. This leaves 8.2 open alongside
the identity of the actual code executed by the observer. The five
qualification rows remain unchanged.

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
| [R304](../../../docs/research/2026-12-16/15-real-command-boundary.md) reproduced a real import and top-level call with no corresponding handler edge. | Retain historical counts, record the module entry separately and compare caller intent with received values. Require the actual loaded artifact before accepting a handoff. | Scope, execution, reporting and guard |
| [Driver requirements](../agnostic-annotation-driver/requirements.md) and [driver architecture](../../../docs/multi-language-deconvolution.md) describe four packs. The [CLI](../../../native/src/cli_deconvolute.rs) also names supported languages. | Reconcile the grammar, admission, registry, CLI names, discovery and step configuration together. Exercise failures on an unregistered language. Keep structural rules in packs. | CLI, packs, tests and guidance |
| The original admission spec states 40 lines and 2,500 characters. The [current rules](../../../docs/driver.md#language-packs) and [checker](../../../native/src/adapters/driver/admission.rs) use 50 and 3,200. | Preserve the current enforced limits and admission controls. Reconcile the historical wording at design review before adding a pack. | Pack authors and admission tests |
| [Python-first discovery](../responsibility-discovery/requirements.md) is shipped. Other language traces and the older [TypeScript adapter](../typescript-deconvolution-adapter/spec.json) have different status. | Preserve Python's snapshot and review semantics. Require ordinary command evidence for each target. Keep the old adapter audit visible. | Discovery, skills and scope plans |
| [Comparison metrics](../../../native/src/lib.rs) recognize TSX. Separate [Kiro code rules](../../../docs/agents.md) cover JavaScript. | Report capability per operation and dialect. Neither path proves mutation, project discovery or execution in the driver. | Metrics, agent reports and onboarding |
| [Solver requirements 9 and 10](../solver-guided-reduction/requirements.md#9-qualify-each-target-independently) apply across targets. [SG56](../solver-guided-reduction/tasks.md#what-remains-outside-the-plan) qualified a narrower workflow. | Keep SG56 protections. Carry unresolved effects and required obligations forward. Defer new solver and search investigations. | Planning, replay, recording and guard |
| [Product scope](../../steering/product.md) includes seven targets. [Technical steering](../../steering/tech.md) also preserves earlier runtime descriptions. | Align five first. Keep target runtimes separate from the Rust engine. Preserve C and C++ evidence for the later extension. | Release claims, setup and dependency review |

Review this table against the final design and real-code evidence.
An unresolved conflict affecting a public contract blocks approval of
that design. A missing empirical result keeps the relevant gate open.

[R362](../../../docs/research/2026-12-18/31-javascript-undefined-state.md) bounds the JavaScript `undefined` queue observation: equal return values require retained size and iteration state. The [versioned shared receipt choice](record-contract-decision.md#owner-decision--2026-12-18) directs the next integrated prototype; the gate remains revise.

[R363](../../../docs/research/2026-12-18/32-shared-receipt-integration.md) stopped the versioned shared receipt prototype before ordinary publication. A current complete fixture, ordered effects, loaded artifact identity and v1 migration controls remain required.

[R364](../../../docs/research/2026-12-18/33-python-versioned-receipt.md) passed one adapted Python v4 producer and ordinary publication path with four altered-record refusals and six preserved v3 decisions. Evidence grew by 13,978 bytes; full-distribution and four-language transfer remain open.

[R365](../../../docs/research/2026-12-18/34-compact-shared-receipt.md) reduced the adapted Python shared receipt by 11,382 bytes with four refusals and six v3 reader decisions preserved. It still adds 2,596 bytes and 50 Rust lines without replacing existing code. Original-distribution and four-language transfer remain open.

[R366](../../../docs/research/2026-12-18/35-automatic-partial-scope.md) represented five native lead receipts as partial scope records and retained alternatives and gaps. It did not supply reviewed role, actual test binding or runtime effects, so no support row advances to installed qualification.

[R367](../../../docs/research/2026-12-18/36-installed-python-discovery.md) showed that current installed Python discovery misses the actual test edge on the full pinned distribution despite stale-input protection. Installed selection remains open for all five languages.

[R368](../../../docs/research/2026-12-18/37-python-receiver-chain.md) found the five actual Python test calls through a scratch import/reexport/local receiver rule with four adverse controls. The installed command remains unchanged, so qualification is unchanged.

[R369](../../../docs/research/2026-12-18/38-native-python-edge-attempt.md) stopped a native receiver-edge overlay at a missing baseline due to a seed-owner mismatch. It preserved older discovery fields but qualified no new path.

[R370](../../../docs/research/2026-12-18/39-corrected-native-python-edge.md) proposed the five original Python test calls in a native scratch overlay with four adverse refusals and legacy equality. Focused native tests did not execute after missing compile-time files and budget exhaustion, so installed qualification is unchanged.

[R371](../../../docs/research/2026-12-18/40-python-dynamic-alias.md) found five false native Python proposals under each of two package-member mutation controls. The binding claim is stopped and installed qualification remains open.

[R372](../../../docs/research/2026-12-18/41-python-runtime-witness.md) observed five selected calls in the original Python xdist worker and zero in both rebinding failures, with loaded source and test hashes. Native observer integration and ordinary publication remain open, so installed qualification is unchanged.

[R373](../../../docs/research/2026-12-18/42-python-evidence-join.md) represented those native and worker identities as partial Python records with five altered-copy refusals. No ordinary reader or installed path was exercised, so qualification is unchanged.

[R374](../../../docs/research/2026-12-18/43-javascript-inspector-witness.md) recorded an `enqueue` pause on unchanged original ESM bytes and distinct size/iteration for `undefined` occupancy. The direct script is not an AVA worker or installed adapter, so qualification is unchanged.

[R375](../../../docs/research/2026-12-18/44-javascript-ava-inspector.md) recorded fourteen `enqueue` pauses in the passing original AVA worker with pinned script bytes. Private effects and ordinary native publication remain unverified, so installed qualification is unchanged.

[R376](../../../docs/research/2026-12-18/45-javascript-ordered-effects.md) observed ordered private head/tail states in seven original AVA empty-branch calls. The suite did not exercise `undefined`, and the trace did not enter the native current-attempt workflow, so installed qualification is unchanged.

[R377](../../../docs/research/2026-12-18/46-javascript-undefined-regression.md) observed `undefined` occupancy in an added disposable AVA test and rejected the head-write fault through iteration. The regression and Inspector observer remain outside the installed workflow, so qualification is unchanged.

[R378](../../../docs/research/2026-12-18/47-javascript-evidence-join.md) matched the changed JavaScript test to a fresh native lead and original worker effects, with the mutant kept separate in a partial scratch record. The current installed reader was not exercised; qualification is unchanged.
