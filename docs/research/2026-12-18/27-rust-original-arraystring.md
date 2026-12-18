# R358 · Rust original ArrayString test

- Written and executed: 2026-12-18 UTC
- Status: bounded length-effect control passed
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#rust-original-arraystring)
- Hypothesis: [frozen protocol](uls-rust-original/protocol.md), following [R348](17-full-distribution-bindings.md)
- Type: preregistered

## Decision

The pinned arrayvec 0.7.6 crate's actual integration test `test_string` passed under cargo-nextest. Changing only `try_push_str`'s post-copy length update to set length zero rebuilt the test executable and failed the visible string assertion, returning `""` where `"hello world"` was expected. The capacity guard stayed intact. This supports one Rust source-to-test length effect path. The full feature gate remains **revise**.

## Hypothesis and falsification

The actual test should exercise the original `try_push_str` and observe its length update. A missing test, unchanged executable, baseline failure or passing changed source would reject the claim.

## Frozen inputs and method

The complete SHA-verified R347 arrayvec crate was extracted into a disposable workspace. The host used Cargo 1.100.0 and cargo-nextest 0.9.152. Its default `std` feature was active. Both commands ran `cargo nextest run --test tests -E 'test(=test_string)'` against that workspace manifest, reusing the same workspace-default target directory. The [baseline source hashes](uls-rust-original/evidence/baseline-input-hashes.json), generated [Cargo lock](uls-rust-original/evidence/Cargo.lock) and [control hashes](uls-rust-original/evidence/control-input-hashes.txt) are retained. The mutation changed the sole `self.set_len(newl)` in `try_push_str` to `self.set_len(0)` after the pointer copy. It did not weaken the capacity check or introduce an out-of-bounds copy.

## Evidence and results

The [baseline nextest log](uls-rust-original/evidence/base-test.log) reports one pass and 48 filtered tests. The [control log](uls-rust-original/evidence/control-test.log) reports one failure at `tests/tests.rs:531`, comparing empty text with `hello world`. The baseline test executable SHA-256 was `d2e2e3480332bbb600077a3290fbaca89425125ac4da8fd35dafb97eb0dcbaef`; the rebuilt executable SHA-256 was `1a1b78b85869fa09916f115b7edbb8f4ff2433a2e992f2fd8e353baf1cc8f82b`. Both paths are recorded in the [binary receipts](uls-rust-original/evidence/base-binary-hashes.txt) and [control receipts](uls-rust-original/evidence/control-binary-hashes.txt). The selected test name and different binary identity bind the behavior to this changed build.

## Limits and next gate

The two nextest commands completed inside the six-minute budget. Scratch reached 47,176 KiB. Only one integration test ran; no doctest claim is made. The result does not prove every unsafe pointer condition, error-before-write branch, feature configuration or macro argument. R348's native lead remains incomplete and its dual-role Rust source classification still needs correction. No project dependency or production file changed, and no push occurred.

## COBESY check

The source and executable hashes, real test name, baseline pass and changed assertion are retained. The capacity-preserving fault and the limited coverage are explicit. An unchanged executable or passing control would have rejected the claim.
