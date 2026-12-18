# R388 · Rust error-before-write fault

- Written and executed: 2026-12-18 UTC
- Status: bounded same-error state control supported
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#rust-preerror-fault)
- Hypothesis: [frozen protocol](uls-rust-preerror-fault/protocol.md)
- Type: preregistered

## Decision

The original arrayvec test_string passed. A safe disposable edit added a capacity-checked push of 'x' just before try_push_str returns its existing CapacityError on overflow. The rebuilt test failed because the string was now "x" where the original test expected "". The error return expression remained unchanged. This demonstrates one same-error, different-state boundary in the original Rust responsibility. It does not show native automatic observation or ordinary step refusal; the feature gate remains **revise**.

## Hypothesis and falsification

R348 located the capacity error before writes; R358 verified the success-path length write. This trial asked whether a safe write before the same capacity error changes the public state and is caught by the selected original test. A baseline failure, unsafe edit, unchanged executable, mutant pass or changed test/lock identity would reject the claim.

## Frozen inputs and method

The R347 arrayvec 0.7.6 archive SHA-256 was 7c02d123… and was verified and extracted once. The retained R358 Cargo.lock was copied to the disposable root. Host Cargo 1.100.0 and cargo-nextest 0.9.152 ran the selected test_string through cargo nextest once on the baseline and once after the exact [fault diff](uls-rust-preerror-fault/fault.diff), reusing the workspace-default target directory. The [summary](uls-rust-preerror-fault/summary.json), [baseline log](uls-rust-preerror-fault/base.log.gz), [mutant log](uls-rust-preerror-fault/mutant.log.gz), executable hashes and frozen test binaries are retained.

## Evidence and results

The baseline selected one test and passed with 48 skipped. The mutant selected the same one test and failed at the original empty-string assertion, with left "x" and right "". The source hash changed from 9840c5b9… to f9ce2136…; the test, Cargo.toml and lock hashes stayed fixed. The test executable changed from da408908… to a932ea2f…, with both compressed binaries retained. The capacity error expression remains return Err(CapacityError::new(s)). The inserted try_push('x') is a defined capacity-checked operation, not a write of uninitialized memory.

## Limits and cost

The selected project test already catches this fault, so it is not the required missed-test then protected-refusal chain. The result does not cover all capacity branches, unsafe pointer semantics, features, doctests or other callers. R348's native lead remains incomplete and its test macro gap open. The fault adds one statement in scratch; it adds no product helper and changes no product checkout caller. Scratch peaked at 56,120 KiB and was removed; compressed baseline and mutant test executables are retained as evidence. No production edit or push.

## Tool/spec consequence and next gate

The B-group can use this same-error different-state control for the selected Rust path. A native observer and ordinary comparison must identify that state write despite equal error results and preserve the original test/executable identity. The five-language gate remains **revise**.

## COBESY check

The exact safe edit, unchanged test and error expression, distinct executables, passing baseline, failing changed state and unverified native path are visible. One selected test is not generalized to all Rust configurations.
