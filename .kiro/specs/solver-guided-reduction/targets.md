# Target languages and evidence

Rust implements the engine, adapters, input generator and solver driver.
The [product scope](../../steering/product.md) includes five target languages.
There is no default. Follow the selected responsibility across all its
components, including code a pack cannot yet analyze.

## Capabilities at v2.5.1

The [pack registry](../../../native/src/adapters/driver/registry.rs) and
[CLI](../../../native/src/cli_deconvolute.rs) expose different capabilities.
A pack provides language rules for operations such as measurement and
mutation. The separate bound-check command accepts supplied expressions
and commands. Neither capability establishes automatic solver extraction.

| Target | Built-in pack | Function-seeded discover | Evidence to carry into adapter evaluation |
| --- | --- | --- | --- |
| Java | Yes | No | [Iterator guard](../../../docs/research/2026-11-18/12-commons-csv-closure-guard.md) and [look-ahead](../../../docs/research/2026-11-18/13-commons-csv-lookahead.md) research. Preserve exception order and state after each call. |
| JavaScript | No separate pack | No | Qualify independently, including coercion, missing properties and undefined values. TypeScript results cannot qualify JavaScript. |
| Python | Yes | Yes | [State discovery](../../../docs/research/2026-11-18/06-rust-job-machine-discovery.md) research. Check truthiness, exceptions and state against actual execution. |
| Rust | Yes | No | [SG6](sg6.md) and [SG7](sg7.md) cover one known loop and a supplied event contract. |
| TypeScript | Yes | No | Validate runtime behavior after type erasure, optional values and asynchronous effects where relevant. |

No row has demonstrated automatic end-to-end solver verification in the
installed step workflow. When discover cannot seed a scope, trace callers,
helpers, effects and tests from the build and entry points. Never substitute
another component because its files are easier to analyze.

## Shared contract and next transfer

Each adapter translates supported source semantics into typed inputs, state,
guards, updates, exceptions and observable effects with source locations.
Keep language-specific parsing and binding in the adapter. The shared engine
owns scheduling, solving, witness replay and receipts. Neither Rust syntax
nor a particular specimen's event alphabet belongs in the shared contract.

The next transfer should use Java's Commons CSV iterator because it has
existing concrete observations and an adverse guard change. Freeze its
sources, operations, independent oracle and limits before execution. Derive
the model from Java and replay against the JVM. Keep the existing Rust
case as a regression control. Record exactly what is shared and which
parts remain manual. Qualify each remaining language independently without
requiring completion of the Rust target first.

For mixed projects, measure related files together per language and verify
the actual boundary separately. Compare the serialized request, result,
errors, ordering and side effects where relevant. Require one real mixed
responsibility before claiming cross-language coverage. Preserve partial
results and withhold the overall claim when an essential crossing is unknown.
Target runtimes belong to the projects being executed. Installing Lesscode
and analyzing a different language must remain possible without Python.
