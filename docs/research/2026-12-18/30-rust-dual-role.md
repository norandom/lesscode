# R361 · Rust source file with embedded tests

- Written and executed: 2026-12-18 UTC
- Status: bounded dual-role prototype passed
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#rust-dual-role)
- Hypothesis: [frozen protocol](uls-rust-dual-role/protocol.md), following [R347](16-full-distribution-inventory.md)
- Type: preregistered

## Decision

The pinned arrayvec `src/char.rs` contains product declarations and two embedded tests. An ast-grep/Tree-sitter Rust walk assigned both product and test roles. Removing only its two `#[test]` attributes changed the file hash and removed the test role while preserving the product role. This supports a role-set model for this file. The current native scope selector still needs integration, and the feature gate remains **revise**.

## Hypothesis and falsification

Syntax nodes should preserve product and test evidence in the same file. Removing the test attributes should leave product evidence and remove test evidence. A missed declaration, parser error, unchanged hash or unchanged role set would reject the claim.

## Frozen inputs and method

The exact SHA-verified R347 arrayvec crate supplied `src/char.rs` and `src/lib.rs`; the latter declares `mod char`. The scratch [parser](uls-rust-dual-role/main.rs) used pinned ast-grep-core and Rust-enabled ast-grep-language 0.51.0. It emitted top-level node kinds, line numbers and text from the syntax tree. The [classifier](uls-rust-dual-role/classify.py) attached `#[test]` attribute nodes to the following function item and marked public struct or function items as product. The control removed exactly two `#[test]` lines in a disposable copy. No project test or build ran in this group; only the scratch parser was built.

## Evidence and results

The [original result](uls-rust-dual-role/original.json) assigns roles `product` and `test`, citing `EncodeUtf8Error`, `encode_utf8`, `test_encode_utf8` and `test_encode_utf8_oob`. It records the `#[cfg_attr(miri, ignore)]` attribute as an execution limit. The [control result](uls-rust-dual-role/control.json) retains the two product declarations and no test role. Both AST analyses exited zero. The [raw nodes](uls-rust-dual-role/original.tsv) and [control nodes](uls-rust-dual-role/control.tsv) show the two removed attribute nodes and unchanged declaration kinds. The [hash receipt](uls-rust-dual-role/hashes.txt) records both source variants, the module context and parser binary.

## Limits and next gate

One scratch build and two analyses stayed inside the four-minute budget. Scratch reached 248,108 KiB. The prototype added 24 Rust lines and 36 Python lines plus a small manifest. It did not determine whether the tests execute under every feature or Miri mode, and it did not select a whole project scope. Integrate role sets into native inventory and invalidate reviewed scopes when a test attribute or source file changes. No production edit, new production dependency or push.

## COBESY check

The conflicting role evidence and its negative control are explicit. Source and parser hashes are retained. The model stays limited to this file until broader selection is checked.
