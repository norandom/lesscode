# Unified language support requirements

**Approved by the owner on 2026-12-16.** The system under test is the target project.
Lesscode checks a change to one observable responsibility. The five
targets are Python, TypeScript, JavaScript, Java and Rust. Apply each
requirement independently to each target unless a narrower case is
specified. See the [baseline](alignment.md) and [gate](prototype-gate.md).

## Requirement 1 — Identify the component and the available checks
_Terms: responsibility_

1.1 When a repository is selected, Lesscode shall inventory source, build
targets, entry points, generated files, tests, tooling and nested packages
before selecting a responsibility, without a default language.

1.2 For each component, Lesscode shall report the language, dialect, module
and build context, evidence for the selection and unresolved alternatives.

1.3 For each operation, Lesscode shall distinguish supported, partial,
unsupported and unverified coverage, with the reason, affected files,
applicable versions, missing prerequisites and available fallback checks.

1.4 If the requested language or dialect conflicts with project evidence,
Lesscode shall report the conflict and withhold affected results until
the choice is resolved. A successful parse alone cannot resolve it.

## Requirement 2 — Align the structural driver
_Terms: measurement, test-execution, mutation-testing_

2.1 The native driver shall use ast-grep and Tree-sitter with an admitted
language pack for each of the five targets, preserving the shared site,
measurement, mutation and test execution rules.

2.2 When JavaScript is requested, Lesscode shall select an independently
qualified JavaScript grammar and pack and retain a distinct identity
from TypeScript even for identical source text.

2.3 For each target, the ordinary commands shall locate functions, branches,
writes, failures, ordering decisions and call arguments, report known gaps,
measure complete scopes and produce traceable, parseable source mutations.

2.4 If a required grammar, pack or dialect is unavailable or a file fails
to parse, the driver shall identify the missing coverage and prevent
empty results from being treated as a successful analysis.

2.5 When a mutation is evaluated, the driver shall distinguish detected,
survived, invalid, timed out and unexecuted changes and retain the source
location, operator, changed source digest and project test evidence.

## Requirement 3 — Discover a responsibility without executing the project
_Terms: measurement, responsibility_

3.1 Given a source location and function, Lesscode shall discover potential
callers, callees, exports, state reads and writes, direct tests and indirect
test leads for every target without running project code or build scripts.

3.2 When declarations compete, Lesscode shall preserve the alternatives,
source spans and import or receiver evidence and require disambiguation of
an ambiguous starting declaration.

3.3 When discovery stops, Lesscode shall report the snapshot, roots,
visited files, exclusions, traversal limits and unresolved edges in stable
order. A truncated search cannot establish a complete responsibility.

3.4 When a scope is reviewed, planning and measurement shall use the same
snapshot and related files together per language, with tests and supporting
inputs identified separately. Changes to required inputs invalidate the plan.

## Requirement 4 — Resolve symbols and preserve language semantics
_Terms: source-code_

4.1 When an adapter resolves a reference, it shall retain the declaration,
use site, resolution basis and relevant configuration, distinguishing
name matches, statically resolved bindings and observed runtime calls.

4.2 If a binding depends on dispatch, aliases, a missing dependency or
configuration that cannot be established, the adapter shall retain the
uncertainty and identify the observations that it can affect.

4.3 For Python, the adapter shall account for imports, rebinding, truth
testing, mutable aliases, dynamic attributes and exceptional exits or
report the precise unsupported operation.

4.4 For TypeScript, the adapter shall distinguish type-only declarations
from executable code and account for module resolution, compiler options,
erasure and emitted behaviour or report the affected gap.

4.5 For JavaScript, the adapter shall account for module format, coercion,
property presence, undefined, null, receiver binding and asynchronous
ordering or report the affected gap. TypeScript evidence earns no credit
on this row.

4.6 For Java, the adapter shall distinguish overload selection from runtime
dispatch and account for exceptions, aliasing and visible object updates
or report the affected gap.

4.7 For Rust, the adapter shall account for module and trait resolution,
build features, mutation through references, integer bounds, early returns
and panics or report the affected gap.

## Requirement 5 — Describe observable behaviour in a shared representation
_Terms: observable-behaviour, baseline, candidate_

5.1 For a reviewed operation, each native adapter shall derive source-linked
records of inputs, initial state, selected bindings, guards, calls, state
changes, externally visible effects, returns, errors and termination.

5.2 When recording effects, Lesscode shall preserve their order and
conditions, including changes visible before an error, and retain
language-specific distinctions that a caller can observe.

5.3 When a construct cannot be represented faithfully, Lesscode shall
attach an explicit gap to its source and dependent observations. An
unexplained effect cannot be assigned a default value or silently omitted.

5.4 When producing a comparison, Lesscode shall derive the baseline and
candidate independently and bind each to its own sources, configuration,
tool identities and assumptions under the same observation contract.

## Requirement 6 — Verify behaviour and support repair
_Terms: test-oracle, counterexample_

6.1 When checking an edit, Lesscode shall run the declared project tests
and applicable mutations in isolated copies and compare both versions
against an independent concrete oracle on the same recorded inputs.

6.2 When a public difference is confirmed, Lesscode shall refuse the edit,
retain a reproducible input and ordered observations, and enable a regression
test and a fresh repair attempt against the original reference.

6.3 If a required check is missing, inconclusive or contradicted by execution,
Lesscode shall keep that obligation open, preserve independent results and
withhold acceptance of the affected claim.

6.4 When a solver obligation applies, Lesscode shall enforce the
[existing coverage and replay rules](../solver-guided-reduction/requirements.md#10-validate-the-observable-effect-boundary)
before accepting a bounded result. Concrete replay alone cannot discharge
it. This feature adds no demand for universal solver support.

6.5 When no solver model applies, Lesscode shall state the observation
bounds and remaining gaps and limit its conclusion to the checks performed.

## Requirement 7 — Verify mixed projects at the actual boundary
_Terms: responsibility_

7.1 When a responsibility crosses components, Lesscode shall retain
separate component results and identify the actual interface, caller,
callee, data transformations and direction of each crossing.

7.2 Before claiming mixed coverage, Lesscode shall compare the real
integrated path for request and response values, errors, order and
observable state changes. Independent component passes cannot verify it.

7.3 If an essential component or crossing lacks evidence, Lesscode shall
withhold the end-to-end conclusion and report the useful partial results.

## Requirement 8 — Preserve the ordinary workflow and existing evidence
_Terms: measurement_

8.1 For every target, Lesscode shall expose the verified capabilities
through the ordinary discovery, analysis, measurement, mutation, planning,
protection, checking, recording and guard commands without requiring a
user-authored semantic model or a per-edit translation script.

8.2 When checking or publishing an attempt, Lesscode shall bind the
reviewed scope, pack, grammar, adapter, build inputs, tests, observations
and verdict to that attempt and reject stale or substituted evidence.

8.3 When reading previous configurations and receipts, Lesscode shall
preserve their documented meaning or explain the required migration and
recheck. Historical name-based edges cannot become resolved bindings
through an upgrade.

8.4 The installed Rust engine shall keep structural operations available
without target runtimes or a model service.

8.5 An unavailable target toolchain shall block only its own dependent checks.

## Requirement 9 — Qualify alignment before claiming delivery
_Terms: responsibility, baseline, test-case_

9.1 For each language, qualification shall demonstrate the common minimum
in the [brief](brief.md#what-alignment-means) through the installed
commands on a real multi-file responsibility with its own oracle.

9.2 For each qualified path, qualification shall exercise an unchanged
baseline, an equivalent edit, a missed fault with a distinguishing input,
a protected repair, an ambiguous binding and a stale evidence refusal.

9.3 Before claiming joint support, qualification shall exercise a real
mixed responsibility and detect a boundary fault that isolated component
checks miss.

9.4 Before accepting migration, qualification shall rerun existing
supported paths and verify agreement among CLI behaviour, receipts,
reports, agent guidance and the published capability matrix. Record
regressions and new dependencies for review.

9.5 When reviewing an alignment result, the project shall report the
whole replacement cost including shared code, adapters, changed callers,
tests, tooling and dependencies, separately from behavioural evidence
and platform qualification.

9.6 For each target, the common qualification shall resolve a direct
cross-file call in the presence of a same-named alternative, identify
the relevant test and distinguish a state change before an error from
the same error without that change. An unsupported result on this
minimum case leaves the target open.

9.7 If the same unresolved dispatch can reach two different observable
outcomes, the qualification suite shall verify that Lesscode reports
the alternatives and refuses a complete verdict even when the sampled
execution exercises only one outcome.
