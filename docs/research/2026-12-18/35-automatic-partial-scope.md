# R366 · Automatic partial scope across five distributions

- Written and executed: 2026-12-18 UTC
- Status: bounded representation prototype passed; scope binding remains open
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#automatic-partial-scope)
- Hypothesis: [frozen protocol](uls-partial-scope/protocol.md)
- Type: preregistered

## Decision

A language-neutral scratch producer derived partial candidate and test records from five pinned native lead receipts without naming a source or test in its configuration. It retained both TypeScript declarations, thirty Java alternatives and the native parser gaps. Five altered records were refused. This establishes automatic **representation** of the native receipts, not reviewed selection, binding, effects or publication. The feature gate remains **revise**.

## Hypothesis and falsification

The five earlier native receipts should supply source paths, spans, hashes, test leads and explicit open obligations. A false complete claim, lost alternative or gap, changed source digest or fabricated Java test lead must be rejected against those receipts. Acceptance of any altered copy or loss of a known alternative would stop the claim.

## Frozen inputs and method

The [producer](uls-partial-scope/trial.py) reads the R348 Python, JavaScript and Rust full-root receipts, R349 TypeScript full-root receipt and R352 Java selected-component receipt. Its configuration names only those artifact files. It derives declaration identities and test leads from native fields and checks them against the same receipt's file hashes. It records the input snapshot and artifact SHA-256. The [record](uls-partial-scope/record.json) is a scratch `uls-scope-proto-v1` structure. The [controls](uls-partial-scope/controls.json) compare altered copies against freshly derived values. No target command or production code ran.

## Evidence and results

The [run summary](uls-partial-scope/run.json) records Python 1 candidate/1 test lead, JavaScript 1/1, TypeScript 2/2, Java 30/1 and Rust 1/1. All five are partial. TypeScript retains declaration and test ambiguity. Java and Rust retain native parser gaps. Every component retains native incompleteness, unreviewed roles, unverified binding and unobserved effects. The Java lead is unrelated `CollectionUtilsTest`; the actual `CircularFifoQueueTest` was **not** inferred. All five specified altered copies were refused: false completion, removed TypeScript alternative, removed Java gap, changed JavaScript source digest and fabricated Java direct test lead.

## Limits and cost

The scratch helper is 3,436 bytes and the record 17,360 bytes; controls and run summary add 1,659 bytes. No existing product code or manual review was removed. The Java input covers the selected 114-file component because the combined 728-file root exceeded the native 256-file cap. The producer inherits native omissions and does not discover or verify actual test bindings. There was no runtime effect observation, native producer/reader integration, publication or five-language installed path. Scratch stayed below 256 MiB, was removed after verification and no new dependency or build output was created. No push.

## COBESY check

The exact inputs, open obligations, five rejection controls, cost and non-claims are recorded. The next meaningful test is whether a native workflow can reconstruct the reviewed scope and actual test/call bindings on the original distributions while preserving these obligations.
