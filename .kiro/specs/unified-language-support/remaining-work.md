# Unified language support · Remaining work bundle

**After [R317](../../../docs/research/2026-12-17/09-binding-the-command.md) · 2026-12-17 · Revise.**
The [phase record](spec.json) shows approval for the requirements alone.
The [gate](prototype-gate.md#current-disposition) still has four open
questions. No language has demonstrated the full installed workflow.

**Recommended next decision — A, independent JavaScript admission.**
Can the existing driver select a distinct JavaScript grammar and pack
for real source and an extensionless launcher, while refusing ambiguous
input and preserving TypeScript results? This blocks the JavaScript
row and the mixed launcher check. Start with the [dependency review](design.md#allowed-dependencies)
and [existing inventory](prototype-gate.md#group-a-disposition--2026-12-16).
The other languages can advance independently on their supported scopes.

## One bundle, four decisions

Each [approved criterion](requirements.md) has one primary group below.
The [design](design.md#requirements-traceability) identifies the
responsible components. Carry the same real responsibility, reference
and evidence through the applicable groups for each language.

| Group and outcome | Primary criteria | Depends on | Evidence needed to close the gap |
| --- | --- | --- | --- |
| **A · Select and discover the complete scope** | 1.1, 1.2, 1.3, 1.4, 2.1, 2.2, 2.3, 2.4, 2.5, 3.1, 3.2, 3.3, 3.4 | Existing inventory and dependency review | Reproduce component and dialect selection, discovery, measurement and mutation coverage on one snapshot. Expose ambiguous, incomplete and unsupported cases. |
| **B · Resolve calls and observe effects** | 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 4.7, 5.1, 5.2, 5.3, 5.4, 9.6, 9.7 | A's reviewed scope and test leads | Select the correct cross-file declaration among namesakes, identify its test and distinguish a write before an error from the same error without the write. Keep divergent unresolved dispatch open. |
| **C · Refuse, repair and publish a change** | 6.1, 6.2, 6.3, 6.4, 6.5, 8.1, 8.2 | A's snapshot and B's observations | Reproduce a fault missed by the project suite, protect and repair it against the original reference, and refuse stale or substituted evidence through ordinary commands. |
| **D · Verify integration, migration and delivery** | 7.1, 7.2, 7.3, 8.3, 8.4, 8.5, 9.1, 9.2, 9.3, 9.4, 9.5 | A–C evidence per target and both actual endpoints for the crossing | Demonstrate five independent installed paths, a boundary fault missed by isolated checks, compatible migration and a complete cost and platform report. |

## Remaining evidence

### A · Scope and selection

Reuse the [capability matrix](validation-plan.md#group-review--2026-12-16).
Extend read-only discovery beyond Python. Include nested packages,
build targets, entry points, generated output, tests and tooling.
Report dialect conflicts, omissions, traversal limits and parse failures.
Keep planning and whole-scope measurement on the same reviewed inputs.
Classify each mutation with its source and test evidence. Preserve the
[planning cost finding](validation-plan.md#planning-comparison) when
assessing how early to report missing coverage.

### B · Language evidence

Apply the common controls in B to every row. The [progress table](alignment.md#language-support-progress--2026-12-17)
records the evidence already collected. These are the remaining
language-specific questions.

| Target | What still needs to be established |
| --- | --- |
| Python | Carry the stream position and ordered signer alternatives into the ordinary comparison. Retain uncertainty when a call, yield or error is missing. |
| TypeScript | Resolve the rejected type export and distinguish authored source, compiler output and the modules and tests actually executed. |
| JavaScript | Verify module format, receiver and property semantics, coercion and asynchronous order with independent JavaScript evidence. |
| Java | Separate overload choice from runtime dispatch and obtain a bounded verdict on the reader position after failure. |
| Rust | Relate the partial write to its input and error. Preserve the existing SG56 solver obligation and refusal cases. |

Derive both versions independently. Retain ordered public effects,
source locations and gaps. An unsupported minimum case keeps that
target open. A shared mechanism needs evidence from distinct targets.

### C · Ordinary checks and publication

Use the [R316 controls](prototype-gate.md#repeated-checks) as the
starting evidence. Keep three questions separate.

- **Execution.** Can the check associate the actual loaded code and
  tests with the build inputs, grammar, pack, adapter, observations
  and verdict? Preserve missing or contradictory evidence and enforce
  applicable solver obligations.
- **Selection.** Can a fresh checkout establish the current selection
  independently of submitted results, without manually copying a file?
  Retain the two successful checks of one commit, the interrupted
  retry and the missing, older and mixed evidence controls.
- **Ordinary use.** Can the workflow reproduce the refusal, regression,
  repair, record and committed guard without per-edit translation
  or controller intervention? Verify the corrected uninterrupted
  sequence and account for all support and changed callers.

### D · Qualification and delivery

For each installed language path, verify unchanged and equivalent
cases, a missed fault, a protected repair, ambiguity and stale evidence.
Exercise the [real crossing](prototype-gate.md#transfer-and-integration--2026-12-16)
with both endpoints, transformations, order, state and errors. Keep
partial results when an endpoint is missing.

Recheck legacy receipts, CLI, reports, guidance, the capability matrix
and SG56. Show that structural operations work without project runtimes
and that a missing toolchain blocks only dependent checks. Report whole
replacement cost, dependency changes and regressions separately from
behavioural evidence and [platform verification](design.md#testing-strategy).

## JavaScript dependency decision

**Owner approved an isolated evaluation only on 2026-12-17.** The [manifest](../../../native/Cargo.toml)
pins ast-grep-language 0.51.0 with four grammars. Its published
Cargo manifest offers tree-sitter-javascript 0.25.0 as an optional
dependency. The 2026-12-17 source review checked the [crate](https://static.crates.io/crates/tree-sitter-javascript/tree-sitter-javascript-0.25.0.crate)
against the [registry index](https://index.crates.io/tr/ee/tree-sitter-javascript).
Its SHA-256 is `68204f2abc0627a90bdf06e605f5c470aa26fdcb2081ea553a04bdad756693f5`.
The MIT distribution includes the C parser and scanner. Its Rust
build script uses cc with C11. The normal tree-sitter-language 0.1
and build cc 1.2 requirements admit the [locked](../../../native/Cargo.lock)
0.1.9 and 1.10.0 respectively. The tree-sitter 0.25.8 dependency
is for the grammar's own development. Expect one additional package.
Resolution, compilation, size, grammar identity and behaviour remain
unverified. No feature or lock changed.

The [dependency rule](../../steering/tech.md#language-support--2026-12-16)
requires a decision before enabling the parser. If authorized,
compare a disposable export against the four-pack baseline on the
existing JavaScript package, the extensionless bin and identical
JS and TS text. Include conflicting evidence, unavailable grammar,
unchanged four-language results and the rejected TS export. Review
the actual dependency delta and pack separately before adoption.
Deferral leaves 2.2 and mixed qualification open.

## Bundle disposition

| Decision | Evidence sufficient for design | Why the full gate stays open |
| --- | --- | --- |
| A | The [inventory](prototype-gate.md#group-a-disposition--2026-12-16) separates operation coverage from a recognized language name. | The parser choice is pending. Only Python has bounded discovery. The project compiler cannot stand in for read-only native discovery. |
| B | [R317](../../../docs/research/2026-12-17/09-binding-the-command.md) distinguished a namesake and observed a pre-error argument change. | The observer assumes the exact launcher and emitted statement. Static test leads cannot prove execution. The other targets still need the controls above. |
| C | [R316](prototype-gate.md#repeated-checks) rejected older, interrupted and mismatched local runs. | A fresh checkout needs an independent source of the current attempt. Recommend a new local check when that selection is absent. Accepting a transferred selection requires agreement on who supplies it and how to verify freshness. |
| D | The real crossing exposed a fault despite isolated passes. Historical receipt checks retained seven prior decisions. | The installed paths, execution identity, migration and platform evidence depend on the unresolved A–C contracts. |

Retain the five-language minimum. The external probes inform the
design but cannot support its approval. Repeating the same controls
would leave the open questions unchanged. No production task plan
or change to the approved scope follows from this review.

## How to advance

Work through A–D as one assignment under the [phase rules](agent-routing.md).
Use the dependencies above to select one open decision and its controls
per feasibility milestone. Freeze the changed hypothesis,
scope, oracle, limits, cost target and stop conditions [before execution](prototype-gate.md#evidence-to-freeze-before-execution).
Record the result, gaps and disposition in a handover and continue
to the next eligible milestone. Keep progress updates informational.
When an [owner decision](../../../AGENTS.md#when-to-involve-the-owner)
is needed, summarize the combined evidence and recommend a choice.
Historical studies remain closed.

A successful gate for the proposed scope permits design review.
Reconcile [contradictions](design.md#contradictions-and-disposition)
and obtain owner approval before generating production tasks. Task
approval and readiness precede implementation. Keep the installed
checks in D as delivery conditions. The [deferred research and C/C++
extension](brief.md#order-of-work) stay outside this bundle.
