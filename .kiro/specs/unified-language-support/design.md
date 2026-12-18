# Unified language support design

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

**Architecture approved · 2026-12-18.** The owner approved the architecture
at `6d79c174` with [all four production gates blocked](prototype-gate.md#production-group-gates).
The [44 acceptance criteria](requirements.md) apply across the full release.
The [feasibility gate](prototype-gate.md) requires revision after
[Group A](../../../docs/research/2026-12-16/10-language-alignment-inventory.md),
[Group B](../../../docs/research/2026-12-16/11-bindings-and-effects.md),
the [consumer study](../../../docs/research/2026-12-16/12-native-observation-consumers.md),
the [decision study](../../../docs/research/2026-12-16/13-decisions-with-open-obligations.md),
[Group C](../../../docs/research/2026-12-16/14-ordinary-checked-steps.md),
[Group D](../../../docs/research/2026-12-16/15-real-command-boundary.md),
the [execution study](../../../docs/research/2026-12-16/16-executed-tests-and-modules.md),
the [selection study](../../../docs/research/2026-12-16/17-test-selection.md),
the [compiler study](../../../docs/research/2026-12-16/18-build-and-execution.md),
the [offline reader](../../../docs/research/2026-12-16/19-reading-execution-evidence.md)
and the [Python cursor study](../../../docs/research/2026-12-17/01-python-cursor.md).
The [five-target review](alignment.md#review-after-the-four-feasibility-groups)
keeps every qualification open. The [grouped plan](tasks.md) awaits
owner approval. Production adoption and release remain pending.

The [current comparison](remaining-work.md#bundle-disposition)
retains five incomplete paths. Both grammar and worker evaluations
were isolated. [Native instrumentation](prototype-gate.md#native-instrumentation)
also ran in isolation. [Local binding checks](prototype-gate.md#local-references)
recovered the three failures but exposed two unsafe helper calls.
[Observer checks](prototype-gate.md#observer-references) refused both
for the reviewed inputs. [New inputs](prototype-gate.md#transfer-without-file-labels)
exposed an ambiguous declaration and an unrecognized test convention.
[Receiver selection](prototype-gate.md#receiver-selection) recovered
five generated cases. [Ordinary invocation](prototype-gate.md#ordinary-test-invocation)
verified observed tests and explicit repairs on known inputs. Keep
the [selection and coverage limits](remaining-work.md#ordinary-test-observation).

## Overview

The [whole-spec architecture and release matrix](release-closure.md)
are the current review surface. The four installed structural packs
remain part of the baseline. The approved architecture describes the
shared additions needed to qualify one consistent five-language
workflow; it does not reclassify the four existing paths as unsupported.

Keep one Rust workflow for a developer who wants to change an observable
operation. For example, a failed debit can still update the attempt count.
The developer needs to know which helper the caller reaches, whether a
write occurs before the error and which test would detect a change.
The same questions apply in all five languages. The evidence needed to
answer them depends on the target.

The main design choice is to **share the reviewed scope and evidence
contract while resolving names and effects in the target language**.
Keep the structural driver and its existing measurements. Extend the
ordinary commands at the points where they select a component, review
a scope, execute a comparison and verify its evidence. A project that
uses several languages gets one decision for the reviewed responsibility
with separate results for each component and crossing.

## Boundary Commitments

### This Spec Owns

- Selection by component, dialect and operation for Python, TypeScript,
  JavaScript, Java and Rust, including independent JavaScript admission.
- Read-only discovery, binding evidence, ordered observable effects,
  concrete comparison and handling of unresolved observations.
- Integration with ordinary protection, repair, publication and guard.
  Migration includes the CLI, reports, installed guidance and receipts.

### Out of Boundary

Keep C and C++ for the subsequent extension. Defer the experiment stream,
including longer QR cases, search strategies and new solver models.
Preserve existing bounded solver obligations. No general equivalence,
complete dynamic dispatch inference or qualification of all dialects and
platforms is implied. See the [priority decision](brief.md#order-of-work).

### Allowed Dependencies

Use the existing Rust binary, ast-grep, Tree-sitter, admitted JSON packs,
serde, existing hashes and isolated project runner. The [isolated evaluation](prototype-gate.md#independent-javascript)
resolved tree-sitter-javascript 0.25.0 through ast-grep-language
0.51.0. Production use requires a separate dependency decision.
Verify the resolved grammar and version in each built executable. A name recognized by ast-grep can still lack a
compiled grammar. No new resolver library, runtime bridge, hosted service
or compiler invocation during discovery is approved.

A target project supplies its own build, runtime, tests and reviewed
observations. Missing project tools affect their dependent checks.
Installation and structural inspection stay independent of these tools.

### Revalidation Triggers

Recheck affected results when a grammar, pack, adapter, file role, source,
generated output, compiler option, build feature, dependency, test, observer
or runtime changes. A different component graph or essential crossing
requires a new review. Changes to selection or publication reopen the
existing stale-attempt and interrupted-retry controls.

## Architecture

```mermaid
flowchart TD
    I[Read-only component inventory] --> S[Select language and dialect]
    S --> T[Tree-sitter and admitted pack]
    T --> D[Structural sites and candidate calls]
    D --> R[Target-specific bindings and effects]
    R --> P[Reviewed responsibility and check plan]
    P --> C[Isolated component runs]
    P --> X[Integrated crossing runs]
    C --> V[Compare ordered observations and required checks]
    X --> V
    V -->|Difference| F[Protect and repair]
    F -->|New attempt| P
    V -->|Missing evidence| G[Keep claim open]
    V -->|All required checks pass| L[Record and guard]
```

Read-only discovery ends at a reviewable suggestion. Planning verifies a
committed snapshot and starts execution only through the existing commands
that run project code. An incomplete suggestion can still help the reviewer.
It cannot authorize a change.

### Selection and compatibility

Use one inventory of registered capabilities to drive CLI validation,
selection diagnostics and the support matrix. Each entry identifies the
canonical language, accepted aliases, source forms, compatible grammar,
pack identity and available operations. Check the registry against the
compiled grammars and pack admission controls. Expose a missing entry as
unsupported. Keep the driver free of project identifiers and target rules.

- Preserve current canonical names and CLI aliases. Propose `javascript`
  and `js` for independent admission. Never redirect a JavaScript request
  to TypeScript. Retain the current unsupported-language failure until
  the new path qualifies.
- Read root and nested manifests, lock references, entry points, build
  targets and source roles as data. Use explicit language selection with
  the nearest applicable configuration. Surface contradictory evidence
  with file locations. A successful parse cannot break a tie.
- Derive package ownership within the reviewed repository once.
  A narrower file list or measurement root must retain the applicable
  ancestor manifest. Bind its path, content and nested overrides to
  the reviewed snapshot. If that context is unavailable, report the
  affected files and withhold the dependent result. Do not search
  beyond the authorized repository to fill the gap.
- For `.js`, consider package boundaries and module mode. Keep `.mjs`,
  `.cjs`, `.jsx`, `.mts`, `.cts`, `.tsx` and `.pyi` distinct in the
  matrix. Link authored and emitted files by verified build evidence.
  Record transformations once and exclude duplicate generated copies
  from source measurements. Retain existing TSX comparison support.
- For an extensionless entry, retain the bin mapping, source copy
  or transformation, interpreter and nearest package scope. A shebang
  alone cannot establish module mode. An import-only entry needs a
  resolved crossing or an explicit gap even when it has zero mutation
  sites. Keep syntax results available separately. Refuse component
  coverage when evidence conflicts or an essential edge is missing.
- Track side-effect, default, namespace and named imports as module
  dependencies. Record their locations and unresolved targets even
  when no function calls or mutation sites exist. Keep a computed
  target open. Matching bin bytes alone do not prove execution.
- Preserve the existing Python discovery form, its 100-file bound,
  deterministic ordering, ambiguity handling and stale snapshot check.
  In the extended form report the roots, per-component and total limits,
  omissions and stopping reasons. Exhaustion leaves completeness open.

### From syntax to binding

Keep [the structural driver](../../../native/src/adapters/driver) responsible
for syntax sites, measurement, operator selection and parse checks.
A language adapter consumes its selected component, syntax trees and
read-only module index. Resolve a use only if the applicable scope,
visibility, import or receiver rules and configuration justify the target.
Preserve competing declarations and explain their exclusion. For ambiguous
seeds request a source position. An unresolved downstream edge instead
becomes a gap attached to affected observations.

| Target | Minimum direct binding to demonstrate | Counterexample to handle conservatively |
| --- | --- | --- |
| Python | An explicit import with an alias and a same-named helper in another module | A subsequent rebind or dynamic attribute lookup changes the receiver |
| TypeScript | A value import resolved under the project's compiler options | A type-only import disappears or the emitted target differs |
| JavaScript | A static module import with an explicit export | Conditional exports, computed properties or receiver-dependent calls |
| Java | A uniquely identified call under the project class path and signature | An overloaded or virtual call has multiple possible implementations |
| Rust | A module-qualified item in the selected feature configuration | A different configuration or trait implementation selects another item |

Use binding evidence separately from runtime observations. Seeing one
receiver at runtime is compatible with several possible targets. Keep
both the static alternatives and the observed call. Preserve historical
name-based call counts even when the new resolver finds a unique target.

### Evidence from the selected worker

[R325](../../../docs/research/2026-12-17/17-worker-evidence.md)
distinguished collection from actual test entry, a loaded module
from a call, and a class or executable from its source. Preserve
each distinction. Keep observed transforms separate from the
unaltered artifacts. Refuse mismatched paths or attempts even when
the tests pass. [R326](../../../docs/research/2026-12-17/18-unlabeled-comparison.md)
compared exact event sequences independently of test status. Withhold
a complete claim when event structure changes. Preserve any concrete
failure separately. Neither study established automated selection
or publication from the ordinary workflow.

[R328](../../../docs/research/2026-12-17/20-native-probes.md)
demonstrated local publication for a trusted Python rerun. Require
each generated reference to identify its declaration and its scope
at the insertion site. Check caller lookups separately. Reject a
missing, shadowed or ambiguous reference before application and
preserve the plain test result. Include the unresolved name and
location in the gap. A parse and a matching site count cannot
establish binding. Keep a generated test failure separate from a
failure of the unmodified candidate.

[R329](../../../docs/research/2026-12-17/21-local-references.md)
shows why the observer itself needs a binding check. Include every
helper and qualifier the generated expression adds. Identify its
expected provider and verify visibility at the insertion site.
If a local captures a helper, withhold the plan before changing
any bytes. Record the collision and affected site. A qualified
path needs evidence that its provider is present. Checking the
observed variable alone leaves the helper call unresolved.

[R330](../../../docs/research/2026-12-17/22-observer-references.md)
refused both conflicting plans with a closed set of expressions.
Keep that set as a regression oracle. It depends on project paths,
reviewed auxiliary bytes and a trusted adapter. Deriving an expression
for a new component requires evidence of the provider, free names,
enclosing scope, generated locals and relevant runtime assumptions.
Check the whole set before installing any edits. If a selected helper
is missing or its identity changes, withhold the plan for the affected
operation. Preserve plain test results and unrelated components.
A byte match does not establish dispatch or rule out runtime rebinding.

[R331](../../../docs/research/2026-12-17/23-unseen-selection.md)
separates three claims. A name match locates a possible call. A
marker at method entry shows that the suite reached the declaration.
A state assertion establishes a property of that client on those
inputs. Preserve each claim with its own evidence. Do not infer the
caller's identity from an entry event or a state contract from a
matching return. Preserve co-located tests and source as overlapping
roles. If the selected declaration needs disambiguation, keep the
other candidates and the basis for narrowing the scope. A changed
test framework or narrowed import closure is a new selection.

[R332](../../../docs/research/2026-12-18/01-generated-checks.md)
shows why generation must start with the use site and receiver.
In one real test three calls built a list and a fourth used a queue.
The method names matched. Keep all four locations and distinguish
the receiver created by each constructor from the variable's declared
interface. Follow the receiver into the assertion. Reject an
unresolved choice that can change what the client observes. Choosing
the last match instead would only reverse the ordering assumption.

Keep the reference test, extracted setup and assertion, input
variations, measured values and emitted check separately identifiable.
Require repeated stable reference values before fixing the assertion.
Preserve the observation order and isolate terminal reads that mutate
the receiver. Colliding names require binding evidence. Missing or
unsupported state is a gap even if the remaining comparisons pass.
The retained traces are examples for regression. A test-derived
assertion does not establish a general effect model.

[R333](../../../docs/research/2026-12-18/02-receiver-selection.md)
recovered the Java operation in both call orders. Retain the source
and span of the enclosing declaration, the tested constructor,
the receiver writes up to the observation and the competing uses.
Give the proposal, actual entry and verified binding separate
statuses. Recheck a change of receiver between the operation and
its assertion. Isolate fixture activity from the observed interval.
A changed spelling or a matching constructor alone cannot certify
dispatch. Include the generation plan and the origin of the trace
when deciding what a published result can support.

### Shared observations

Use source-linked records for the supported subset. Adapters preserve
target semantics in their translation. The common comparison code checks
the order, values and completeness of the selected observations. It
does not interpret source syntax. Keep missing, undefined, null, ordinary
values and exceptions distinct. A serialization that loses a required
distinction is an observation gap.

- Represent aliasing by stable logical object identities within a run.
  Compare public relationships across runs, never memory addresses.
  Include before and after values for relevant writes.
- Retain per-operation sequence, initiating call and outcome. Where
  asynchronous execution matters, record required ordering constraints
  and validate them against events. Do not invent a total order from
  timestamps. Withhold an order-sensitive conclusion if order is unknown.
- Represent prior state explicitly. Reset between independent cases and
  preserve state within a history. Retain observable partial writes on
  an error. A timeout is incomplete unless the reviewed contract defines
  that result and supplies a way to distinguish it from runner failure.
- Preserve target-specific truth testing, coercion, erasure, exception
  propagation and arithmetic. Translate only operations with an established
  meaning. Every unsupported operation identifies the observations at risk.

For a failed debit starting at zero attempts, one execution can emit
`write(attempts, 0, 1)` followed by `error(denied)`. An edit that emits
only `error(denied)` leaves the next read at zero. Capture the write,
the error and the next read on the same instance. A difference at any
required observation refuses the edit, even if a separate check is missing.

## Components and Interfaces

The following operations describe proposed Rust responsibilities. They
are internal contracts. The ordinary CLI remains the user interface.

| Component | Input | Output and invariant |
| --- | --- | --- |
| Selection | Reviewed roots, manifest references and requested target | A selected component or located conflict, with the operations actually available |
| Discovery | Selected components, source location, budgets and previous snapshot if supplied | Deterministic scope suggestion with independent source, test, generated and tooling populations |
| Resolution | File index, selected use, language configuration and syntax evidence | Located alternatives with reasons, proven binding if available, affected observations and gaps |
| Observation | Per-revision bindings, reviewed public contract, inputs and execution evidence | Independent expected and actual records with visible state, order, errors and termination |
| Workflow | Reviewed component sets, crossing declarations, obligations and current attempt | Per-check results, the first confirmed difference and the aggregate decision |
| Publication | Selected completed attempt and committed evidence | Verified record and guard result bound to the exact candidate |
| Qualification | Fixtures, prior receipts and installed commands | Per-language and crossing matrix, migration results and whole-change costs |

### Existing commands and new information

1. **Discover.** Extend `deconvolute discover` to select registered
   targets while retaining the legacy Python response. Separate file
   candidates, direct edges, export evidence, test leads and unknowns.
   Return unambiguous spans for review. Never run package hooks or
   execute an import to decide what it means.
2. **Measure and plan.** Use `analyze` and `measure-scope` on the same
   reviewed source population as `step plan`. Partition by component
   and language. Include all related files for each analysis. Keep
   tests and supporting inputs separate. Recheck snapshot identity
   before executing any configured project command. Apply the
   [reviewed planning decision](#reviewed-planning-decision).
3. **Protect and check.** Use `step protect` or `step pin` on the
   original reference. Preserve confirmed failures and perform a fresh
   plan when tests change. In `step check` start a new attempt before
   any fallible action. Run the existing tests, mutations and required
   observations in separate copies of the baseline and candidate.
   Keep invalid changes, missing commands and timeouts visible.
4. **Repair.** Replay a confirmed difference on clean copies and retain
   the input, prior state, first differing observation and supporting
   locations. Require the added test to pass the baseline and fail
   the faulty revision. Link the repair to the refusal. Recheck the
   same input contract, including earlier regressions.
5. **Publish.** Use `step record` and `step guard` under the existing
   trusted selection and commit rules. Verify current evidence before
   appending. Repeating the same successful record is idempotent.
   Guard reads committed objects without invoking the project.

### Reviewed planning decision

**Provisional revision · 2026-12-17.** [R310](../../../docs/research/2026-12-17/02-reviewed-planning.md)
exercised the [selection controls](validation-plan.md#planning-comparison).
Report the coverage decision when the reviewed inputs establish it.
Do not wait for an entire mutation inventory to communicate a gap.
The probe computed eligibility early but held its output until the
full preview finished. Three previews missed their cost target.

Keep provider eligibility distinct from tool availability. The
legacy obligation can require a solver without a qualifying model.
Where an independent check will run, derive its selection once on
the reviewed snapshot and use that same selection for execution.
Preserve the distinction between an early configuration difference
and a verified difference in sites or jobs. Early reporting and
reuse during execution remain unverified.

For requirements 1.3, 3.4, 4.2, 6.3–6.5 and 8.1–8.5, the workflow
must answer two questions before dispatching project commands.

1. **Which observations can be checked?** Derive required observations
   from the trusted review and snapshot. For each component, location
   and crossing, match the language, dialect, observation and applicable
   bounds to an eligible provider. Retain the provider identity and
   prerequisites or the exact missing capability and affected observations.
   A structural pack, requested observer name or available solver cannot
   establish eligibility. Keep an existing solver obligation required
   even when its model, executable or coverage is unavailable.
2. **Which sites will be tested?** Compare planning and checking on
   the same reviewed files. Derive and report the effective selection
   for each file before comparing costs or results. The
   [current selector](../../../native/src/adapters/driver/functions.rs)
   keeps every site of an omitted file and none for an explicit empty
   list. Preserve those meanings. Explain any intentional expansion
   and withhold a claim of equal scope if the selections differ.

If a required observation lacks support, expose that gap before
spending the mutation budget. Keep independent checks available and
retain their outcomes. Never substitute another language's provider,
publish an incomplete attempt or erase a confirmed difference. Keep
legacy receipt semantics and the [SG56 controls](#compatibility).
Recheck applicability when the reviewed inputs change.

### Mixed components

The present [step declaration](../../../native/src/step/declaration.rs)
and [run configuration](../../../native/src/adapters/driver/config.rs)
each name one language. Keep a single-language run as the execution
unit. Propose a versioned declaration for the extended workflow with
one reviewed root snapshot, identified components and explicit crossings.
Dispatch it before strict legacy deserialization. Reject unknown versions,
duplicate identifiers, orphan crossings and conflicting source ownership.
Each component supplies its own existing input configuration. Resolve its
files relative to the reviewed root. A mixed plan still selects one
candidate, one attempt and one publication decision.

For example, a TypeScript client sends an update to a Python service.
Run each component's tests in its own copy. Then run the real client and
service from the same revision together in a fresh integrated copy.
Compare the caller's intent, serialized request, receiver's decoded value,
visible write and response under the same input. A missing field and a
field sent as null can change whether existing state is retained. A mock
at one end cannot verify this crossing. Unobserved essential crossings
block the overall result while valid component evidence remains available.

Include calls at module evaluation. In the uuid case the JavaScript
entry imports a compiled TypeScript module. Arguments travel through
process state and the response uses stdout and exit. Record caller
intent before any normalization and the received values before handler
conversion. Associate the source with the executable bytes and record
any observer changes separately. Check the uninstrumented outcome too.
[R317](../../../docs/research/2026-12-17/09-binding-the-command.md) linked
the command's call to its authored implementation and test leads
using the project compiler at test time. Preserve three distinct
facts. A test refers to the same body, the runner loaded particular
bytes, and a call actually occurred. Rebinding can invalidate the
first, and an output-preserving substitution can invalidate the
second. Compare the received arguments even when exceptions match.
The research hook needed known source text. The structural driver
still needs its own answer for the type-only export.

### Executed files

Keep the declared inventory, the emitted files, the files selected for
testing and the evidence of execution separate. Two different test paths
can contain identical bytes. A loader can supply a module that never
evaluates. A digest change can preserve the public response. Compare
relative paths and digests within one invocation, including the side,
worker and status. Retain the native refusal on a failing baseline
even if the receipt contains previously classified mutations. An
earlier outcome needs its own execution evidence before it can support
the stronger claim. Preserve a gap when the originating attempt cannot
be identified. The Node observations are external feasibility evidence.
No production instrumentation or new receipt format is selected.
[R322](../../../docs/research/2026-12-17/14-test-transfer.md) exposed
different calls in the observer, suite and focused regression.
[R323](../../../docs/research/2026-12-17/15-compensating-edits.md)
showed the same response can conceal a changed handoff. Preserve
each event at its own boundary and qualify only the participating
test and call. A name match or suite failure cannot establish either.

Derive the expected tests independently of the files left in a worker.
If a required output is absent, stop before invoking the test command
and name the missing file. Preserve this distinction from an assertion
failure. A matching name can still refer to a different suite. Keep
the contents and execution claims open when only names were checked.
The [selection comparison](prototype-gate.md#test-selection--2026-12-16)
covers a single TypeScript output layout.

Bind any compiler record to its originating invocation before using
it to distinguish newly emitted tests from existing files. A comparison
before launch can expire before loading. Preserve a mismatch between
the expected and executed bytes alongside the original test outcome.
If execution evidence is absent or contradictory, withhold the
affected claim. The [compiler comparison](prototype-gate.md#build-and-execution--2026-12-16)
used an external audit that knew the planned interventions.

The [offline comparison](prototype-gate.md#reading-execution-evidence--2026-12-16)
found positive contradictions even when other evidence was missing.
Retain both findings. Keep a failed assertion visible when the
expected files ran. A process ID and path can recur across attempts.
Require evidence of the originating invocation before using a load
record for replay. The archived checksum depended on trusted extraction.
The reader missed its adoption target.

The [native worker study](prototype-gate.md#native-worker-collection)
compared each successful closing test with a separately instrumented
execution in the same worker. Preserve those invocation identities
separately. Verify the reviewed plan, observer and actual execution
inputs against an independent reference. The latest refusal may
concern a different crossing or fault. Attach a protected repair to
its specific counterexample and original observations.

### Python caller state

[R311](../../../docs/research/2026-12-17/03-python-call-sites.md)
distinguished the stream access from its enclosing call on the same
line. For CPython 3.11 retain the caller's file and full instruction
span within the reviewed snapshot. Match it to exactly one use and
record the observed declaration separately. If positions are absent,
ambiguous or incompatible, keep the affected observation open.
A different runtime target can produce an identical public result.
Report that conflict separately from a concrete behaviour difference.

Keep name matches distinct from viable receiver choices. A definition
inside a test can appear in the inventory even if a different test is
the relevant caller. Retain the evidence for including or excluding
each choice. If reachability remains uncertain, identify the affected
outcomes and withhold a complete verdict. Preserve independent results
when a trace is missing or malformed.

Link the cursor read to the caller's stream, the selected signer
and the observed return or exception. Preserve an unresolved receiver
and the observations it can affect even if one concrete call succeeded.
Keep the test result and any missing observation separately visible.
A passing state frame with no declared frame carries no comparison.

The [reviewed planning experiment](prototype-gate.md#python-caller-state--2026-12-17)
reached the Rust threshold adapter with a Python request. Check
provider applicability before treating a requested observation as
covered. Show the effective mutation selection for each reviewed
file. An absent function entry and an empty list have different
meanings in the current driver. Preserve those distinctions when
comparing the work performed by planning and checking.

### Python signer attempts

[R312](../../../docs/research/2026-12-17/04-python-signer-attempts.md)
found two instances of the same class calling the same declaration
with different settings and outcomes. Keep the receiver class,
logical instance, relevant settings and exit of each invocation
in order. Associate each with its use, enclosing operation and test.
An exception caught before a retry remains observable evidence even
when the enclosing operation succeeds.

Distinguish configured choices, observed attempts and justified
exclusions. An ordinal assigned during capture can identify the
first object observed without establishing which object ran first.
Before reporting that a fallback was unused, check the selection
and stopping condition against independent evidence. Reconcile
errors in the enclosing operation with the proposed history.
When a missing attempt could change the explanation, retain the
observed calls, mark the affected receiver choice unverified and
keep the independent test result.

[R313](../../../docs/research/2026-12-17/05-signer-yields.md)
identified two different yields in the reviewed retry loop. Check
the enclosing error against observed failed attempts first. When
an exclusion depends on which attempt ran, retain the source of
the selected receiver as well as the method it entered. For this
one-key case, match the producer's yield site and receiver settings
to the observed call and check the enclosing return. Only a
demonstrated early success justifies excluding the fallback.
Bind the positions and retry conditions to the reviewed version.
If the evidence is absent, inconsistent or outside those conditions,
keep the choice open and retain the independent test result.

### Ordinary criterion

[R314](../../../docs/research/2026-12-17/06-ordinary-criterion.md)
shows that a developer can supply a comparison through the ordinary
criterion command. Preserve that option and label who supplied the
observer and reference. An exit code alone cannot establish what the
caller observed. The [existing contract](../../../docs/steps.md)
keeps the criterion receipt provisional.

For a new version claiming observation coverage, check must identify
the attempt, its inputs under 8.2, the expected and actual public
observations and the outcome. Include a digest of the exact evidence
in the verdict. At record and committed guard, verify the required
artifacts, their digests, attempt identities and agreement with the
decision without rerunning the candidate. Keep the ledger tied to
that verdict. Refuse missing, changed or contradictory evidence even
when the declared tests are unchanged. Retain historical meaning
under 8.3 and require a new check for stronger claims.

[R315](../../../docs/research/2026-12-17/07-observation-publication.md)
demonstrated a shared check for one declared text comparison in a
disposable native build. Preserve the difference between checking the
working pair at record and checking only the named commit at guard.
Never fill gaps in committed evidence from disk. Check the criterion
identity, result and observations even when the digest matches.
Report command exit separately from the availability and outcome
of the observation. Exit zero with no required report leaves that
obligation open.

The prototype compares revision fields and trusts the supplied
report. Repeated checks of one revision can produce different
observations. Establish which invocation produced each result and
connect it to the actual build, tool and test identities before
claiming coverage of 8.2. The trial format remains provisional.

### Selecting a repeated check

[R316](../../../docs/research/2026-12-17/08-selecting-a-check.md)
used the existing [attempt writer](../../../native/src/step/attempt.rs)
in a separate directory for an opt-in ordinary comparison. Keep a
selection independent of submitted outputs. Invalidate the previous
selection at the start of a retry, including one stopped at setup.
Require the selected run, candidate, step and exact accepted verdict
to agree at record and guard. Keep the reviewed solver manifest and
its acceptance conditions separate.

[R321](../../../docs/research/2026-12-17/13-local-recheck.md)
established a local selection in a fresh clone without copying a file.
When no trusted selection is available, check the exact candidate
again and require the newly selected result. Refuse publication if
the check cannot run. A local recheck cannot authenticate a previous
remote result. Concurrent publication and observation origin remain open.

## Data Models

| Record | Required identity and payload |
| --- | --- |
| Component | Repository-relative roots, role, language, dialect, module context, manifests, build target, generated-source links and selected capability versions |
| Snapshot | Ordered paths and content digests for source, tests, configuration and supporting inputs, tool identities, traversal limits and exclusions |
| Binding | Use span, possible definitions, chosen declaration if justified, evidence for selection or uncertainty, dependent effects |
| Observation | Operation and case, ordered events, tagged values, initial and final public state, termination, source references and any missing evidence |
| Crossing | Source and destination components, interface, transformations, actual invocation and related events on each end |
| Attempt | Plan and parent identities, both revision identities, expected obligations, selected tools, input corpus, per-check results and observation digests |

Use stable ordering and unambiguous encoding for identity inputs. Keep
source locations revision-specific. Normalize paths under the reviewed
root and reject escapes and inconsistent spelling with existing path
rules. Compare observable values by the reviewed contract. Source spans,
diagnostic timestamps and transient process identifiers do not become
behavioural differences unless the operation exposes them to its caller.

### Compatibility

[R334](../../../docs/research/2026-12-18/03-receiver-history.md)
found four pairs with identical tested content and observations
from different plans. Preserve the earlier assertion and the
originating attempt. A later plan cannot supply missing constructor
or dispatch evidence. For an upgraded claim require a new check
that binds the plan to worker execution. Report incomplete mutation
evidence separately from the outcome of the assertion.

Keep the existing `responsibility-discovery-v1` response and legacy
declarations readable under their current semantics. Provide the richer
evidence under a distinct version, with an explicit request for migration
when a legacy receipt lacks required fields. Do not silently populate new
claims with values from an older receipt. Reconstruct obligations from the
reviewed reference and active policy even when a submitted plan omits them.
A legacy declaration cannot bypass a required comparison.

[SG56 planning](../../../native/src/step/plan.rs) and
[obligation checks](../../../native/src/step/obligation.rs) currently
invoke the Rust threshold adapter directly. Preserve its identity,
observer checks, tool pin, comparison domain and refusal behaviour.
Keep it as a bounded provider. Route new target resolution outside the
shared driver. Enabling a structural pack never selects this provider.
Changing this existing integration requires its full installed regression
suite, including all 20 publication refusals.

## Error Handling

Classify coverage for each operation before execution. **Supported**
means qualified within stated bounds. **Partial** identifies the subset
and omissions. **Unsupported** names the missing capability.
**Unverified** identifies a proposed or unavailable check with no valid
result. Store execution outcomes separately from these classifications.

| Condition | Decision and retained evidence |
| --- | --- |
| Conflicting selection, ambiguous seed or invalid snapshot | Stop the affected operation before execution. Return locations, alternatives and the needed correction. |
| Unresolved binding, order, effect or crossing | Mark the dependent claim incomplete. Retain independent structural and concrete checks. |
| Confirmed difference alongside missing evidence | Reject the edit and preserve the witness as well as every outstanding obligation. |
| Tool unavailable, invalid mutation, interrupted run or timeout | Keep the exact failed stage. Never count an invalid mutation as a surviving or detected fault. |
| Required solver comparison | Validate each model against its own execution, require complete effects and replay, then require bounded UNSAT. Replay a SAT witness concretely. Unknown or conflicting evidence keeps the obligation open. |
| No applicable solver model | Limit the conclusion to the executed checks and declared bounds. Retain any independent reduction conditions. |
| Stale or substituted evidence | Reject publication before any ledger change. A new attempt supersedes an interrupted selection. |

A behavioural success cannot, by itself, establish release
qualification or general language support. Report the full cost of an
additive capability against the installed baseline; a code-deletion
target belongs only to a candidate that actually proposes to replace
existing implementation.

## File Structure Plan

The table identifies likely ownership and integration points for
feasibility review. Proposed files are subject to evidence that existing
code cannot carry the responsibility. No file is authorized for
implementation by this table.

| Component | File | Responsibility |
| --- | --- | --- |
| Selection | `native/Cargo.toml` | Grammar feature selection under dependency review |
| Selection | `native/packs/javascript.json` | Proposed independent structural rules and operators |
| Selection | `native/src/adapters/driver/registry.rs` | Registered pack identities and admission consistency |
| Selection | `native/src/cli_deconvolute.rs` | Canonical language names, aliases and discover dispatch |
| Selection | `native/src/adapters/capabilities.rs` | Proposed shared capability description for CLI and reports |
| Discovery | `native/src/scope/discovery.rs` | Root checks, snapshot and component inventory |
| Discovery | `native/src/scope/discovery/index.rs` | Declaration index and seed disambiguation |
| Discovery | `native/src/scope/discovery/edges.rs` | Incoming and outgoing leads with alternatives |
| Discovery | `native/src/scope/discovery/review.rs` | Stable review output and explicit omissions |
| Resolution | `native/src/scope/discovery/imports.rs` | Retain existing Python import evidence |
| Resolution | `native/src/adapters/binding.rs` | Proposed shared binding records and adapter dispatch |
| Resolution | `native/src/adapters/python/binding.rs` | Proposed import, scope and rebinding rules |
| Resolution | `native/src/adapters/typescript/binding.rs` | Proposed type and value space resolution |
| Resolution | `native/src/adapters/javascript/binding.rs` | Proposed runtime module and receiver resolution |
| Resolution | `native/src/adapters/java/binding.rs` | Proposed signature and dispatch evidence |
| Resolution | `native/src/adapters/rust/binding.rs` | Proposed item and feature resolution |
| Observation | `native/src/adapters/effects.rs` | Proposed source-linked values, event order and gaps |
| Observation | `native/src/step/comparison_replay.rs` | Independent arm observations and replay checks |
| Workflow | `native/src/step/declaration.rs` | Legacy compatibility and version selection |
| Workflow | `native/src/step/components.rs` | Proposed partitioning and integrated crossing execution |
| Workflow | `native/src/step/plan.rs` | Bind the scope and required checks |
| Workflow | `native/src/step/obligation.rs` | Recompute required checks and preserve SG56 |
| Workflow | `native/src/step/check.rs` | Combine ordinary and integrated checks |
| Workflow | `native/src/step/repair_handoff.rs` | First difference, protection and repair history |
| Publication | `native/src/step/manifest.rs` | Bind complete component and crossing evidence |
| Publication | `native/src/step/attempt.rs` | Keep selected attempt and failure semantics |
| Publication | `native/src/step/record.rs` | Require current evidence before append |
| Publication | `native/src/step/guard.rs` | Verify committed evidence and legacy paths |
| Qualification | `native/tests/driver_parity.rs` | Admission controls and shared-engine independence |
| Qualification | `native/tests/discovery.rs` | Legacy discovery and new selection controls |
| Qualification | `native/tests/language_alignment.rs` | Proposed installed target and crossing checks |
| Qualification | `native/tests/threshold_workflow.rs` | Preserve the installed bounded Rust workflow |
| Qualification | `docs/agents.md` | Per-operation guidance and review limits |
| Qualification | `docs/driver.md` | Pack support, gaps and evidence versions |
| Qualification | `docs/steps.md` | Mixed plans, protection, repair and migration |

Reconcile the final file inventory with the Rust module declarations,
pack controls, lockfile, agent skills, report consumers and existing
Dagger configuration before task generation. Keep project fixtures out
of production logic. Check complete touched files under
[complexity steering](../../steering/complexity.md). In particular,
`attempt.rs` already has 390 physical lines against the 400-line cap.
Keep new evidence validation in its owning module and avoid expanding
the selection state machine unless the gate demonstrates a need.

## Requirements Traceability

| Requirement | Responsible components | Contract and check |
| --- | --- | --- |
| 1.1, 1.2, 1.3, 1.4 | Selection, Discovery | Mixed roots, conflicting dialect and unavailable grammar |
| 2.1, 2.2, 2.3, 2.4, 2.5 | Selection, Workflow | Independent JavaScript pack, ordinary command parity, parse failures and classified mutations |
| 3.1, 3.2, 3.3, 3.4 | Discovery, Workflow | Read-only deterministic seed review, truncation and stale plan refusal |
| 4.1, 4.2 | Resolution | Located alternatives and static versus observed calls |
| 4.3, 4.4, 4.5, 4.6, 4.7 | Resolution, Observation | Target-specific positive and adverse cases in the binding table |
| 5.1, 5.2, 5.3, 5.4 | Observation | Ordered effects, distinct values, unknown effects and independent arms |
| 6.1, 6.2, 6.3, 6.4, 6.5 | Workflow, Observation | Missed fault, concrete witness, protected repair and solver obligations |
| 7.1, 7.2, 7.3 | Workflow, Observation | Actual crossing fault and a missing endpoint |
| 8.1, 8.2, 8.3, 8.4, 8.5 | Workflow, Publication, Selection | Legacy input, substituted evidence and unavailable project runtime |
| 9.1, 9.2, 9.3 | Qualification | Independent real cases and one integrated path |
| 9.4, 9.5 | Qualification | Migration, guidance, scope and cost audit |
| 9.6, 9.7 | Resolution, Observation, Qualification | Correct same-name choice, pre-error write and unresolved dispatch refusal |

## Testing Strategy

Use the [current gate disposition](prototype-gate.md#current-disposition)
to select the bounded check. The [original groups](prototype-gate.md#sequence-for-review)
describe the evidence needed for the design. Keep the
[inventory](validation-plan.md#group-review--2026-12-16) separate
from evidence of the proposed mechanism.
The release matrix requires installed binaries. Test-only adapters or
manual annotations must be reported and cannot satisfy an ordinary
command requirement.

For each qualified target include real multi-file code, an independent
oracle, repeatable clean results, the adverse binding and state controls,
an equivalent edit, a fault missed by the original suite and a protected
repair. Check stale configuration, reordered observations, swapped
component results and an interrupted attempt. Verify legacy outcomes
and the existing installed SG56 refusal matrix. Run Rust tests with
cargo-nextest and doctests separately. Run Python tests with pytest-xdist.
Use the repository Dagger lane and distinguish hosted platforms and
release evidence from local container results.

## Contradictions and disposition

Retain the [prior reconciliation](alignment.md#contradictions-and-disposition).
The following design-specific questions remain subject to the gate.

| Authority and evidence | Disposition | Affected consumers |
| --- | --- | --- |
| [R378](../../../docs/research/2026-12-18/47-javascript-evidence-join.md) refused a stale JavaScript native snapshot after the added test and joined fresh source/test hashes to original and mutant Inspector effects in a partial scratch record; final console output failed after artifact validation. | Use the changed test snapshot in planning, keep mutant native scope and current-attempt publication open, and validate through an ordinary reader before a coverage claim. | Discovery, JavaScript adapter, evidence contract, workflow |
| [R377](../../../docs/research/2026-12-18/46-javascript-undefined-regression.md) added a disposable AVA `undefined` occupancy test that passed on original source and failed the head-write mutant, with different Inspector head/tail states and loaded hashes. | Preserve tagged occupancy and public iteration in the common observation contract; install a regression and bind its effects to an ordinary attempt only after the gate and phase approvals. | JavaScript adapter, observation, tests, publication |
| [R376](../../../docs/research/2026-12-18/45-javascript-ordered-effects.md) captured 56 private-state samples and seven ordered empty-branch head/tail sequences in the original passing AVA worker, but no `undefined` input or post-increment sample. | Carry ordered pre-statement effects with explicit unobserved transitions; test `undefined` in an actual worker and join the trace to a current attempt before a JavaScript verdict. | JavaScript adapter, observation, evidence contract, workflow |
| [R375](../../../docs/research/2026-12-18/44-javascript-ava-inspector.md) bound fourteen `enqueue` entry pauses to the original passing AVA worker and pinned ESM script bytes, but did not trace private writes or join a native attempt. | Retain worker process and script identities in an executed receipt, then collect ordered state effects and current-attempt binding before approving JavaScript coverage. | JavaScript adapter, observation, evidence contract, workflow |
| [R374](../../../docs/research/2026-12-18/43-javascript-inspector-witness.md) witnessed one `enqueue` entry on unchanged ESM bytes and differentiated an empty queue from one containing `undefined` through size and iteration, while `peek` agreed. | Preserve tagged values and public collection effects in an executed receipt; bind an actual test worker and checked attempt before claiming JavaScript coverage. | JavaScript adapter, observation, evidence contract |
| [R373](../../../docs/research/2026-12-18/42-python-evidence-join.md) joined original-distribution native and worker hashes into three partial Python records, retaining five static proposals in each but executed calls only for the passing original; five altered copies were refused. | Carry the distinction through a current-attempt ordinary reader and measure replacement cost before approving the shared contract. Partial scratch records alone cannot publish coverage. | Evidence contract, reader, Python adapter, cost |
| [R372](../../../docs/research/2026-12-18/41-python-runtime-witness.md) observed five selected Python method frames in the passing original test and zero in two rebinding failures, with worker-loaded source/test hashes; R370 static proposals stayed five in all three. | Bind executed calls to their loaded artifacts in the versioned receipt, keep static alternatives and gaps separate, and do not infer unexecuted coverage from a proposal. | Observation, Python adapter, evidence contract, publication |
| [R371](../../../docs/research/2026-12-18/40-python-dynamic-alias.md) kept five native Python receiver-test proposals after direct or indirect reassignment of the package member used as constructor. | Withhold receiver binding when package-member mutation can change the constructor; locate the gap on affected calls. The R370 proposal cannot authorize a plan even with generic `complete=false`. | Python adapter, discovery, planning, effects |
| [R370](../../../docs/research/2026-12-18/39-corrected-native-python-edge.md) recovered five actual Python test proposals in a native scratch overlay, excluded all four adverse variants and preserved stale and legacy controls, but focused nextest did not execute after missing compile-time files and target-growth exhaustion. | Retain the proposal as partial evidence. Recheck in a complete bounded source copy and challenge dynamic alias cases before using the edge in a plan or cost claim. | Discovery, Python adapter, testing, cost |
| [R369](../../../docs/research/2026-12-18/38-native-python-edge-attempt.md) compiled a native receiver-test overlay and preserved legacy Python discovery fields, but found zero required calls because it expected the wrong seed-owner form; adverse controls were not run. | Correct the owner representation in a newly bounded trial and preserve the failed attempt. No native binding or replacement benefit follows from this build. | Discovery, Python adapter, cost |
| [R368](../../../docs/research/2026-12-18/37-python-receiver-chain.md) recovered five actual Python test calls through a package import, star reexport and local constructor, with four adverse variants losing the binding; the rule was an 81-line scratch model. | Prototype the conservative chain in native discovery, retaining legacy decisions and dynamic rebinding gaps, before approving a Python binding claim or replacement cost. | Discovery, Python adapter, cost |
| [R367](../../../docs/research/2026-12-18/36-installed-python-discovery.md) inventoried the original full Python distribution and refused changed snapshots, but the installed `discover` path found no lead from the actual `test_relative_seek` call and emitted no located missing-test obligation. | Add a receiver-aware Python test edge and a specific absent-test gap to a bounded native prototype; preserve legacy discovery compatibility before proposing completion. | Discovery, binding, planning |
| [R366](../../../docs/research/2026-12-18/35-automatic-partial-scope.md) derived five partial scope records from native receipts without hard-coded source or test paths and refused five alterations, but the Java input was only a selected component and no actual bindings or effects were verified. | Carry the alternatives and gaps into native scope reconstruction, then verify actual test edges and runtime observations before treating a partial record as a usable plan. | Inventory, discovery, evidence contract |
| [R365](../../../docs/research/2026-12-18/34-compact-shared-receipt.md) reduced the Python shared record to pointer and digest references, preserving four refusals, six v3 decisions and ordinary publication, but still added 2,596 evidence bytes and 50 Rust lines without removed code. | Specify canonical JSON bytes for future readers, then measure the whole replacement on original full-distribution scopes before approving the shared contract. | Evidence contract, reader, cost |
| [R364](../../../docs/research/2026-12-18/33-python-versioned-receipt.md) passed one adapted Python v4 producer, ordinary record and guard, four rebased altered controls and six v3 reader decisions, but duplicated 13,978 bytes of evidence. | Use the versioned shared receipt direction for the demonstrated subset while redesigning event references to avoid duplication; require original-distribution selection and four-language transfer before production approval. | Producer, reader, observation, migration, cost |
| [R363](../../../docs/research/2026-12-18/32-shared-receipt-integration.md) compiled a v2 scratch overlay but reached no ordinary publication: the Python archive uses an earlier selection format, the current publication fixture is unavailable, and the overlay carried gaps rather than ordered effects. | Require a current complete fixture and derive effects plus loaded identities from real execution before proposing v2 for production. Preserve v1 decisions through explicit version dispatch. | Producer, reader, observation, migration |
| [R362](../../../docs/research/2026-12-18/31-javascript-undefined-state.md) found equal `peek` values for empty and `undefined`-occupied queues, while size and iteration differed; a dropped enqueue erased the difference. | Keep tagged values, collection size and iteration effects together in the shared receipt. Require a native producer and ordinary comparison before claiming support. | Observation, checking, publication |
| [R361](../../../docs/research/2026-12-18/30-rust-dual-role.md) identified product and embedded-test syntax in one Rust source file and removed only the test role with an attribute control. | Represent file roles as sets derived from syntax and build context; invalidate both roles when the file changes. | Inventory, discovery, test selection |
| [R360](../../../docs/research/2026-12-18/29-five-language-record.md) represented five partial results and refused five adverse records, but used hand-coded paths and removed no old code. | Prototype an automatic producer and ordinary consumer with stale and contradictory input controls; measure the entire replacement before approving the common record format. | Evidence contract, workflow, cost |
| [R359](../../../docs/research/2026-12-18/28-java-ast-receiver.md) used pinned ast-grep/Tree-sitter to propose five typed local Java target edges and withhold them after a type change. | Integrate receiver, finality, reassignment and test role evidence into the native graph before claiming a resolved edge. Preserve interface and overload uncertainty. | Discovery, binding, test selection |
| [R358](../../../docs/research/2026-12-18/27-rust-original-arraystring.md) ran the pinned Rust integration test and rejected a post-copy length fault with a changed executable hash. | Preserve source, feature, build and test identity. Model the capacity guard, copy, length update and error branch in order, and keep macro gaps explicit. | Binding, effect, test execution |
| [R357](../../../docs/research/2026-12-18/26-javascript-original-queue.md) ran six actual AVA cases on the pinned ESM source and rejected a missing head write in five, with in-worker loader hashes. | Preserve source URL and emitted module identity for each claim; model missing head, explicit undefined and ordered property effects separately. | Binding, effect, test execution |
| [R356](../../../docs/research/2026-12-18/25-python-original-seek.md) ran the pinned Python relative-seek test with in-worker source hashes and rejected a lower-bound fault on a visible cursor value. | Bind actual test loads and ordered state observations to the reviewed scope; keep aliases and helper edges explicit. | Binding, effect, test execution |
| [R355](../../../docs/research/2026-12-18/24-java-receiver-edge.md) matched five direct target calls in one Java test method to bytecode, while native analysis exposed but did not bind the calls. | Resolve typed receiver assignment and test role in the native graph. Preserve separate List and interface dispatch edges. | Binding, discovery, test selection |
| [R354](../../../docs/research/2026-12-18/23-java-normalized-build.md) mapped all 543 Java texts by a recorded line-ending transform and ran 52 passing target tests from the reviewed build. The native test lead remains missed. | Bind build and execution identities to reviewed source. Keep native receiver-aware selection and mutation evidence as separate obligations. | Inventory, build, binding, test selection |
| [R353](../../../docs/research/2026-12-18/22-java-release-identity.md) found the 4.4 Maven build root and all 543 Java paths, but raw jar and tag bytes differ by line endings. | Bind both original identities and an explicit CRLF-to-LF source transform before any execution claim. | Inventory, build, source identity |
| [R352](../../../docs/research/2026-12-18/21-java-component-selection.md) fit a reviewed 114-file Java queue component under the native cap but reported an unrelated test lead while the actual test had direct calls. | Preserve full inventory and exclusions. Resolve receiver-aware test selection and build-root identity before treating component leads as coverage. | Inventory, binding, test selection |
| [R351](../../../docs/research/2026-12-18/20-typescript-clean-binding.md) resolved the Queue versus PriorityQueue export for one pinned CommonJS test path with two clean builds and a changed-export control. | Bind each claimed TypeScript edge to the actual emitted module and test, retaining alternatives for other paths and static or dynamic uncertainty. | Build, binding, test selection |
| [R350](../../../docs/research/2026-12-18/19-typescript-emitted-binding.md) compiled the TypeScript Queue test and exposed a failed changed-barrel build despite observed test differences. | Require successful clean source-to-emit builds and exact loaded module identity before using test behavior as binding evidence. | Build, binding, test selection |
| [R349](../../../docs/research/2026-12-18/18-full-root-alternatives.md) retained both TypeScript declarations, found a static Queue test and export path, and stopped Java full-root analysis at the native 256-file limit. | Preserve TypeScript alternatives until module and runtime binding are observed. Plan a full Java inventory strategy with explicit build-root absence before claiming coverage. | Inventory, binding, test selection |
| [R348](../../../docs/research/2026-12-18/17-full-distribution-bindings.md) found one source-linked lead and test for each of Python, JavaScript and Rust on full distributions. The results remained incomplete and misclassified tooling, benches or dual roles. | Resolve module and receiver bindings from reviewed evidence, preserve runtime uncertainty, and keep product, test and tooling roles independent. | Discovery, binding, scope |
| [R347](../../../docs/research/2026-12-18/16-full-distribution-inventory.md) inventoried six complete distributions. Three requested methods had unique textual declarations. TypeScript and Java remained ambiguous, while Java lacked a build root and Rust had a dual-role source file. | Select components from manifests and build context first. Preserve declaration alternatives, dual roles and missing build evidence. Bind the reviewed snapshot to relevant tests before planning. | Inventory, discovery, planning |
| [R346](../../../docs/research/2026-12-18/15-generated-early-observation.md) emitted Java outcome markers, filled them from the independent reference, and bound the exact generated test to a native check. Four other language plans stayed byte-identical. | Preserve ordered outcome checks before state reads for generated Java tests. Keep expected-error state obligations and explicit incomplete observations. Review all generated inputs before publication. | Generator, observer, native check, record, guard |
| [R345](../../../docs/research/2026-12-18/14-native-early-observation.md) bound an early Java assertion to a revised plan and policy. A native check killed the two exact archived mutants and accepted a local repair. | Generate the early assertion from a reviewed plan, then require a fresh native check. Keep state after expected errors and withhold when an observation remains incomplete. | Generation, observer, native check |
| [R344](../../../docs/research/2026-12-18/13-exact-java-mutations.md) corrected CRLF normalization and reproduced both archived mutation hashes. The direct outcome still differed before state read. | Preserve source bytes when binding a mutation to a receipt. Require a newly reviewed native observer before changing a timeout classification. | Generation, mutation, review |
| [R343](../../../docs/research/2026-12-18/12-post-error-observation.md) compared a Java exception before a potentially stalled state read. The first probe normalized CRLF. R344 corrected the bytes to match both archived mutant receipts. | Under 5.2 and 6.1–3 preserve a confirmed outcome difference as an ordered prefix while retaining required state checks and open obligations. Bind any new observer to exact mutant bytes and review policy. | Generation, comparison, publication |
| [R342](../../../docs/research/2026-12-18/11-replay-readers.md) preserved decisions on 30 histories and refused all 64 policy controls per pass. | Under 8.2–3 preserve receipt meaning. Identify missing active review, explain restoration and require a fresh check for a new claim. | Record, guard, migration |
| [R341](../../../docs/research/2026-12-18/10-automatic-replay.md) reproduced five local refusals without moving the checkout. Two Java mutations timed out during tests with an unbounded post-error read. | Under 5.2, 6.2–3 and 8.1 keep replay private until explicit publication. Preserve failed attempts. Distinguish an observed exception from an unfinished state read. | Test generation, check, record, guard |
| [R340](../../../docs/research/2026-12-18/09-active-review.md) preserved earlier decisions and refused changed or absent review. The file error gave no recovery guidance. | For 8.2–3 distinguish an unsupported reader, missing policy and changed review. Identify the affected claim and the necessary recheck. | CLI, record, guard, guidance |
| [R339](../../../docs/research/2026-12-18/08-reviewed-revision.md) reconstructed protected inputs and replayed the immediate parent locally. Edits expanded mutation scope. | Under 3.4, 6.2 and 8.2 record the selected root, effective functions on each side and local counterexample. Preserve ambiguity and require fresh evidence when inputs change. | Review, planning, check, publication |
| [R338](../../../docs/research/2026-12-18/07-invocation-compatibility.md) preserved both earlier formats. Only the matched local pair supported a new publication. | Under 8.2–3 check reader support before writing, explain migration and recheck in a fresh checkout. A prior publication cannot supply a missing refusal. | CLI, check, record, guard, installed guidance |
| [R337](../../../docs/research/2026-12-18/06-ordinary-invocations.md) linked the fault across intervening refusals. Compact evidence increased combined storage. | Under 6.1–5 and 8.2 separate chronology from the selected counterexample, scope load claims to observed commands and count raw receipts. | Worker, review, record, guard |
| [R336](../../../docs/research/2026-12-18/05-receipt-compatibility.md) preserved earlier decisions but older readers rejected the worker field. | Under 8.3 verify consumer capability first. Require a new check when selection is missing. Never infer new runtime evidence for a legacy acceptance. | CLI, reports, installed guidance, guard |
| [R335](../../../docs/research/2026-12-18/04-worker-collection.md) linked each worker but the replay had its own loads. The same candidate followed two different refusals. | For 6.1–3 and 8.2 preserve the exact invocation and identified counterexample. An open mutation blocks the affected acceptance. | Worker, check, record, guard |
| [R334](../../../docs/research/2026-12-18/03-receiver-history.md) found four matching test and observation pairs with different plans. | Under 8.2–3 keep the 14 local acceptances distinct. Require a new attempt for any missing receiver evidence. Choose the producer before evaluating the new contract. | Worker, check, record, guard, migration |
| [R333](../../../docs/research/2026-12-18/02-receiver-selection.md) reached five methods but the Java step accepted two unresolved timeouts as other. | Keep 4.1 bounded to observed executions. Preserve the local verdict and withhold the stronger claim under 6.3. Never infer a resolved binding from a legacy receipt under 8.3. | Discovery, checking, evidence consumers |
| [R332](../../../docs/research/2026-12-18/01-generated-checks.md) derived four useful checks but selected the Java fixture list and rejected an ordinary Rust import. | Keep 4.1 and 8.1 open. Establish the receiver and observation together, preserve competing calls and recheck helper scope. | Discovery, resolution, generation, publication |
| [R331](../../../docs/research/2026-12-17/23-unseen-selection.md) reached five methods after narrowing or adapting inputs. Each state check required an extra client. | Preserve leads and actual calls separately under 3.1–4.2. A manually selected assertion cannot close 8.1. Bind the input snapshot to execution under 8.2. | Inventory, discovery, worker, publication |
| [R330](../../../docs/research/2026-12-17/22-observer-references.md) refused captured helpers but used fixed file roles and expression templates. | Retain the controls for 4.1 and 8.2. Require independent role selection and transfer before claiming 8.1. | Discovery, planning, worker, publication |
| [R329](../../../docs/research/2026-12-17/21-local-references.md) recovered the original renames but two new locals hid observer helpers. | Extend the 4.1 binding check to injected references. Keep 5.3 and 8.1 open. | Generator, worker and evidence consumers |
| [R328](../../../docs/research/2026-12-17/20-native-probes.md) recovered JS sites without TypeScript. Three other targets broke on valid renames. | Keep 8.1 open. Resolve each reference or refuse before modifying a copy. Preserve the stale-report refusal separately. | Planner, observer, comparison and publication |
| [R327](../../../docs/research/2026-12-17/19-static-sites.md) found the Node hook depended on TypeScript absent from the JS project. Only one insertion coincided with a reported boundary. | Keep 2.2 and 8.4 independent of that experiment. Resolve probe ownership before introducing a runtime requirement. | Discovery, build, worker and installation |
| R325 used manual probes. Requirement 8.1 rules out per-edit translation. | Retain fixtures as controls only. Evaluate generation and prevent changes to the reviewed source. | Observation, comparison and publication |
| [Group A](validation-plan.md) found the four names repeated in CLI dispatch, a narrower discovery choice and exact stored pack names. | Derive the CLI name list and diagnostic from the registry. Keep aliases at the CLI boundary. Check operation eligibility separately and preserve stored identities. | CLI, configuration, steps, help and diagnostics |
| [R319](../../../docs/research/2026-12-17/11-entry-selection.md) lost a parent manifest when the scope narrowed. A default import passed empty. | Carry reviewed package context into every command. Derive module edges separately from site counts. | Selection, inventory and integration |
| [R318](../../../docs/research/2026-12-17/10-independent-javascript.md) passed an empty launcher analysis and incompatible module context. The four-pack assertion failed. | Require entry and package evidence independently of syntax. Test the exact approved pack set and model fixtures when migrating. Preserve the error-message control. | Selection, integration and migration |
| [R299](../../../docs/research/2026-12-16/10-language-alignment-inventory.md) found a rejected TypeScript export and competing targets for a single mixed import. | Retain the full failing scope as a grammar control. Require module-aware binding evidence separate from name edges. Withhold JavaScript and dialect qualification. | Selection, adapters, review and reports |
| [R300](../../../docs/research/2026-12-16/11-bindings-and-effects.md) reproduced six equal errors with different state. A single observed dispatch missed an alternative in each language. | Keep direct bindings, observed providers and unresolved choices separate. Require the caller-visible state after an error and evidence of the preceding write. Manual probes leave 9.6 and 9.7 open. | Resolution, observation, qualification |
| [R301](../../../docs/research/2026-12-16/12-native-observation-consumers.md) distinguished ordered arrays but lost provider and consequence fields in a legacy gap. | Reuse structural comparison on supplied histories. Check the dependent gap and the expected run separately. Keep the existing declaration and threshold decoder strict. | Observation, workflow, qualification |
| [R302](../../../docs/research/2026-12-16/13-decisions-with-open-obligations.md) kept a concrete refusal alongside an unavailable obligation only with explicit precedence. | Preserve separate check outcomes and refuse on a validated difference. Withhold a concrete finding when its own input or run is invalid. The research controller and solver label cannot supply the production contract. | Workflow, observation, qualification |
| [R303](../../../docs/research/2026-12-16/14-ordinary-checked-steps.md) found equal unnoticed counts despite cursor and alias changes. An old emitted test reversed one verdict with matching declared inputs. | Preserve mutation checks and require independent observations. Verify which tests actually executed against a clean build. Keep the affected claim open if the executed set cannot be established. | Execution, checking and publication |
| [R304](../../../docs/research/2026-12-16/15-real-command-boundary.md) showed two changed command outcomes despite passing isolated controls. A missing handler still allowed the library suite to pass. | Retain per-language evidence. Require the actual integrated path with both endpoints, transformations and ordered observations before a joint decision. | Planning, checking and reporting |
| [R305](../../../docs/research/2026-12-16/16-executed-tests-and-modules.md) found identical accepted verdicts for different tests and a loaded launcher with no evaluation. | Preserve declared input identities and require distinct evidence for actual execution. Reused classifications may coexist with a void run. | Execution, reuse, replay and guard |
| [R306](../../../docs/research/2026-12-16/17-test-selection.md) found that a clean glob silently omitted a test. Both direct runners passed substituted bytes. | Check required outputs against an independent expectation. Separate missing outputs, content mismatches and failed assertions. | Test selection and execution |
| [R307](../../../docs/research/2026-12-16/18-build-and-execution.md) found an accepted revision with different test bytes at preflight and execution. | Limit comparisons to their invocation and time. Preserve execution gaps and contradictions independently of the test result. | Build, execution and replay |
| [R308](../../../docs/research/2026-12-16/19-reading-execution-evidence.md) found the same worker, process ID and test path with different loaded bytes. | Preserve invocation identity and retain independent gaps alongside contradictions. Do not adopt the offline reader. | Replay and review |
| [R309](../../../docs/research/2026-12-17/01-python-cursor.md) found unsupported Python effects and different mutation workloads for the same focus request. | Verify provider applicability and compare effective per-file selections. Preserve both the independent test result and missing effects. | Discovery, planning and checking |
| [R310](../../../docs/research/2026-12-17/02-reviewed-planning.md) preserved the solver obligation but three complete previews missed the time target. | Release coverage independently. Require exact job identities before claiming equal scope. | Planning and checking |
| [R311](../../../docs/research/2026-12-17/03-python-call-sites.md) observed a different helper with equal public results and four signer definitions with one sampled receiver. | Keep the exact use, static target, observed target and unresolved receiver choices separate. Require a diagnostic on incomplete evidence. | Resolution, observation and checking |
| [R312](../../../docs/research/2026-12-17/04-python-signer-attempts.md) lost a failed call and misidentified the successful fallback. | Retain ordered exits and settings. Withhold an exclusion based solely on the observed count. | Observation, checking and reporting |
| [R313](../../../docs/research/2026-12-17/05-signer-yields.md) identified a surviving fallback yield after the caller lost both a call and its error. | Check the origin of the receiver and the stopping condition within the reviewed loop. Preserve shared worker limitations. | Observation and checking |
| [R314](../../../docs/research/2026-12-17/06-ordinary-criterion.md) paired a valid repair verdict with another attempt's failed provisional evidence. | Bind the exact observation evidence to any new claim and verify it at both publication commands. | Checking, recording and guard |
| [R315](../../../docs/research/2026-12-17/07-observation-publication.md) rejected substituted reports but described a missing observation as command failure after exit zero. | Retain separate process and observation outcomes. Tie the report to the actual invocation. | Checking, publication and reporting |
| [R316](../../../docs/research/2026-12-17/08-selecting-a-check.md) distinguished two local runs but the clone lacked the selection. | Withhold acceptance without a current independent selection. Verify delivery and the origin of observations separately. | Attempt selection, recording and guard |
| Current step declarations reject unknown fields. Requirements 8.2–8.3 need additional identities without reinterpreting older decisions. | Dispatch explicit versions before decoding. Verify rejection of unknown versions and retention of historical semantics. | CLI, recording and guard |
| The shared driver enforces language independence. Requirement 4 needs target-specific resolution. | Keep site rules in admitted packs and binding logic in target adapters. Extend parity checks to any new shared code. | Driver, discovery and step checks |
| SG56 uses direct Rust-specific hooks. Requirement 6.4 preserves required solver checks. | Prove provider routing against existing positive and negative outcomes before replacing any hook. Keep the existing path if behaviour differs. | Solver planning and publication |
| A collection of single-language checks cannot prove a crossing. A real project might lack independent observability. | Require an actual witness across both endpoints. Keep the crossing open when either side is missing. | Qualification and release claims |
| [R403](../../../docs/research/2026-12-18/72-replacement-preflight.md) stopped a compact-receipt whole-replacement candidate because it removed no old code. The approved feature extends four existing language paths with independent JavaScript and a common workflow. | Keep the R403 stop for that candidate. Assess the extension by new qualified capability, legacy parity and full reported cost under 9.5; do not require deletion of a working pack to describe support. The [release matrix](release-closure.md) governs the whole-spec claim. | Feasibility gate, design review, task plan and release qualification |
| [R404](../../../docs/research/2026-12-18/73-integrated-capability-preflight.md) found that original Python and JavaScript source bytes match the adapted kit but selected test and observer bytes differ; no current complete two-target receipt was produced. | Keep A–D production parents blocked under the [whole-spec architecture](release-closure.md#architecture-review-package--current-decision). R365 supports the compact receipt boundary only on its demonstrated adapted Python path. Require a new generic producer and original-target controls before group execution and release credit. | Selection, worker, publication, group gates and owner architecture review |

## Readiness and outstanding decisions

See the [dependency review](remaining-work.md#javascript-dependency-decision)
and [combined disposition](remaining-work.md#bundle-disposition).
Use the [whole-spec release closure](release-closure.md) for the
architecture, all nine requirements and the five-language exit rule.

The owner selected a [versioned shared receipt with explicit partial obligations](record-contract-decision.md#owner-decision--2026-12-18) for the next bounded prototype. The common record's verified implementation, component selection, observers and full
replacement cost remain open. The isolated dependency delta is known.
Record exact evidence and revise this design after feasibility work.
An unresolved public contract, unverified minimum or failed gate blocks
the affected production parent. The [whole-spec review](release-closure.md#architecture-review-package--current-decision)
records the approved boundaries, R365's demonstrated scope and A–D
group gates. The [task plan](tasks.md) is ready for one review.
A material change to the approved boundaries returns as one
whole-architecture revision.
