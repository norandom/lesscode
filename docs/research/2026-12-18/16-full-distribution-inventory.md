# R347 · Full-distribution scope reconstruction

**Revise.** Full pinned upstream distributions exposed enough context
to identify Python, JavaScript and Rust operation declarations, and
to preserve TypeScript and Java ambiguity. They did not establish a
single reviewed responsibility across all five. Java source and test
jars lack the project build root. The role scanner also missed Rust
tests embedded in a product source file.

H-ULS-265 · [Frozen A-group protocol](uls-inventory/protocol.md).
The owner requested completion of the full specification. Written
and executed 2026-12-18 UTC. No production code or project tests ran.

## Inputs and result

The six [pinned distributions](uls-inventory/dist/SHA256SUMS) matched
R331's published SHA-256 values before extraction. The inventory
covered 869 files and 6,047,256 expanded bytes under the declared
limits. [Raw rows](uls-inventory/inventory.json) retain each tree
snapshot, manifest, role count and candidate span. The Java source
and test jars are separate archives for the same Maven artifact.

| Target | Build and module context | Candidate declarations for requested method | Test and role evidence |
| --- | --- | ---: | --- |
| Python · more-itertools | pyproject with Flit | One relative_seek | tests/test_more.py exists |
| JavaScript · yocto-queue | package export index.js, ES module | One enqueue | test.js uses enqueue and package test script names AVA and tsd |
| TypeScript · typescript-collections | package main points to dist, compiler emits CommonJS into dist | Queue and PriorityQueue both declare dequeue | queueTest.ts exists, selection remains ambiguous |
| Java · Commons Collections | Embedded Maven metadata in source and test jars, no build root | 77 textual add declarations | CircularFifoQueueTest is in a separate test archive, no inferred project build command |
| Rust · arrayvec | Cargo manifest with std and default features | One try_push_str after generic-lifetime pattern correction | tests/tests.rs uses it, src/char.rs also contains test functions |

The first Rust scan required `(` immediately after the method name
and found nothing. [The bounded correction](uls-inventory/rust-correction.py)
recognized the lifetime parameter and found the declaration at
src/array_string.rs line 284. Preserve the empty first result in
the [run log](uls-inventory/inventory.txt).

[Manifest and test controls](uls-inventory/controls.json) changed
the whole-tree snapshot when inputs changed or were omitted. The
control selected the first path resembling a test, including
Python tests/__init__.py, a JavaScript type test and an unrelated
TypeScript test. It therefore did not establish invalidation of the
actual operation's test lead. A synthetic nested-manifest control
showed two separate manifest paths. The source distributions in this
trial supplied no real nested package case.

[Context rows](uls-inventory/contexts.json) recovered package and
compiler declarations. Its Rust role check looked only for
`#[cfg(test)]` and returned false for src/char.rs, which contains
two `#[test]` functions. This is a scanner failure, not evidence that
the file is product-only. No second apparatus correction was allowed
in this group. The relevant source and test paths were inspected
read-only and remain explicit gaps.

## Decision and cost

The trial used 108 new Python lines and no dependency or build.
The compressed inputs were 1,564 KiB in scratch. The full inventory
kit is 1,628 KiB. No target project command ran. This evidence
supports a reviewed, component-aware selector with explicit
alternatives and dual roles. It does not qualify automatic selection
for the full specification. Carry Python, JavaScript and Rust
reviewed slices into B independently. TypeScript needs declaration
choice and Java needs a project build root or an explicit partial
coverage result. The feature gate remains **revise**.
