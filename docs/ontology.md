# What Lesscode measures

Lesscode evaluates a **refactoring** of a **system under test**. Describe
the operation that callers rely on, the implementation that changed and
the evidence for preserving behaviour. Name the system before using
its own terminology.

For example, the Rust library `colored` converts a requested colour to
one of 16 terminal colours when full colour is unavailable. That
conversion belongs to the library. Lesscode compared two implementations
of it. The [trial](research/2026-12-16/02-independent-palette.md) removed
532 **syntax tree leaves** across six production modules. The trial
measured source size. **Tokens** describe AI model usage in Lesscode.

## Reference ontology

Lesscode uses a small selection of concepts from NEMO's
[Software Engineering Ontology Network (SEON)](https://dev.nemo.inf.ufes.br/seon/SEON.html).
The table gives conceptual correspondences. The [project vocabulary](../.kiro/vocabulary.toml)
defines local terms, accepted aliases and report identifiers. The rules
for accepting a change are specific to Lesscode.

| Reference | Concepts used in Lesscode | How they relate |
| --- | --- | --- |
| [Software Process Ontology](https://dev.nemo.inf.ufes.br/seon/SPO.html) and [Software Ontology](https://dev.nemo.inf.ufes.br/seon/SwO.html) | Software artifact, source code, run | An activity uses or produces artifacts. Source code is one kind of artifact. A run can read code and produce a report. |
| [Configuration Management Process Ontology](https://dev.nemo.inf.ufes.br/seon/CMPO.html) | Revision, baseline, candidate | A baseline fixes the versions used for comparison. The candidate supplies the proposed change. A report's before and after labels identify their roles. Record the actual versions separately. |
| [Core Ontology on Measurement](https://dev.nemo.inf.ufes.br/seon/COM.html) and [Reference Software Measurement Ontology](https://dev.nemo.inf.ufes.br/seon/RSMO.html) | Metric, measurement, measured value | A metric specifies a rule. A measurement applies that rule to an entity in context. The resulting value has a unit or scale. |
| [Reference Ontology on Software Testing](https://dev.nemo.inf.ufes.br/seon/ROoST.html) | Test case, test execution, expected and actual results | A test case specifies conditions and expectations. An execution produces observations. Comparing them gives evidence about that case. |

## Relationships in a refactoring

| Subject | Relationship | Object or constraint |
| --- | --- | --- |
| System under test | provides | A responsibility, described as an operation for a caller. |
| Responsibility | has | Observable behaviour for given inputs and initial state. Include results, errors, ordered side effects and termination where relevant. |
| Scope | covers | The implementation of that responsibility, including callers, helpers, tables, adapters and configuration affected by the change. |
| Refactoring | compares | A baseline and a candidate under the same observation contract. Include new and moved code in the candidate. |
| Measurement | applies | One metric to one defined population at one revision. Record the language, tool, version, settings and exclusions. |
| Test oracle | supplies | Expected observations independently of the candidate. A test execution supplies actual observations. |
| Mutation testing | challenges | The tests with deliberately changed versions called mutants. Count detected, surviving and unjudged mutants separately. |
| Counterexample | refutes | A preservation claim when replay confirms a difference under its stated conditions. State the bounds of any solver result. |
| Verdict | records | The decision of a particular check. A report set groups refactorings and their evidence. |
| Code reduction | requires | A smaller, simpler whole replacement and valid evidence for the required checks. Adoption and release are separate decisions. |

An accepted step can allow some growth under a declared budget. A state
refactoring can therefore pass while increasing source size. Report
such a change as a structural improvement and show its size cost.
A missing measurement stays unknown. A surviving mutant means the
tests passed on that variant. It may have the same observable behaviour
as the original.

## Source size and AI usage

The native [size counter](../native/src/adapters/driver/measure.rs)
parses each file with its language grammar. It skips comments and their
descendants. For example, Rust `fn f() {}` has six leaves, one each for
`fn`, `f`, `(`, `)`, `{` and `}`. It has five named syntax nodes. Moving
the closing brace to a second line changes the line count from one to
two and leaves both syntax counts unchanged.

| Preferred wording | Counting rule | Existing identifiers |
| --- | --- | --- |
| Syntax tree leaves | Count nonempty nodes with no children. Names, operators and punctuation can all contribute. | `token-count`, `tokens`, `production_tokens`, `tokens_removed`, `token_reduction_pct` |
| Named syntax nodes | Count every node the grammar marks as named. A named leaf contributes to both counts. Never add the two measures. | `ast-node-count`, `nodes` |
| Lines in a density report | Count distinct lines where a counted leaf starts. State physical lines separately for a source diff. | `lines` |
| Logical units in Rust budgets | Count the item declarations and statements selected by the [Rust budget counter](../native/src/budgets.rs) outside tests. | `logical_units`, `max_logical_units` |
| Source size limit | Bound the number of leaves per file or function, or the increase across the scope. Logical units have a separate limit. | `max_tokens` and `max_fn_tokens` in code budgets, `max_token_growth` in steps |
| AI tokens | Count model input, output or reasoning according to the provider or tokenizer. Identify estimates and the model. | `input_tokens`, `output_tokens`, `reasoning_tokens`, `max_tokens` in a model request |

Field names belong to their formats. Keep them intact in commands,
configuration, data and quotations. Earlier reports used “Tokens” for
source size. Their metric ID still resolves to syntax tree leaves.
Other analyzers can count different things. For example, describe jscpd
results as **lexical units counted by jscpd**. There is no general
conversion from source size to AI usage, cost or maintenance effort.

## Reading a result

Lead with the system and the engineering change. Then give the population,
unit, before and after values, checks and limits. Keep application details
inside the example. In the colour conversion trial, “RGB fallback” was
the library's behaviour when a terminal had limited colour support.

| Question | Answer for the trial |
| --- | --- |
| What changed? | Two mappings for foreground and background codes became one. An ordered palette replaced repeated colour lookup logic. |
| What got smaller? | Production code across six modules went from 7,665 to 7,133 syntax tree leaves, down 6.94%. |
| What did protection cost? | Production code lost 93 physical lines. A regression test and its registration added 142, for a net increase of 49. |
| What was verified? | Both versions of `colored` matched the independent test oracle on all 16,777,216 RGB inputs in limited-colour mode. Styled output was sampled. The solver did not cover this operation. |

See [report sets](report-set.md) for the grouping of metrics and
[checked steps](steps.md) for how tests and mutation results enter a verdict.
