# Target languages and evidence

Rust implements the engine, adapters, input generator and solver driver.
The [product scope](../../steering/product.md) includes seven target languages.
There is no default. Follow the selected responsibility across all its
components, including code a pack cannot yet analyze.

**Priority amendment, 2026-12-16.** See the separate
[unified language support specification](../unified-language-support/brief.md)
for alignment of Python, TypeScript, JavaScript, Java and Rust. It
precedes resumption of the experiment stream. C and C++ remain a later
extension. Preserve the following evidence at its recorded scope.

## Capabilities at v2.5.1

The [pack registry](../../../native/src/adapters/driver/registry.rs) and
[CLI](../../../native/src/cli_deconvolute.rs) expose different capabilities.
A pack provides language rules for operations such as measurement and
mutation. The separate bound-check command accepts supplied expressions
and commands. Neither capability establishes automatic solver extraction.

| Target | Built-in pack | Function-seeded discover | Evidence to carry into adapter evaluation |
| --- | --- | --- | --- |
| C | No | No | [SG8](sg8.md) recovered a clean zlib parse after preprocessing. Require build flags, source mapping and checked integer semantics. |
| C++ | No | No | [SG8](sg8.md) found a valid GoogleTest declaration that still fails to parse. Require independent qualification. |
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

[SG8](sg8.md) transferred a closure guard to JVM replay with supplied
iterator transitions. See [R233](../../../docs/research/2026-12-13/11-java-iterator-transfer.md)
for the Java and C family controls. Qualify targets independently.

For mixed projects, measure related files together per language and verify
the actual boundary separately. Compare the serialized request, result,
errors, ordering and side effects where relevant. Require one real mixed
responsibility before claiming cross-language coverage. Preserve partial
results and withhold the overall claim when an essential crossing is unknown.
Target runtimes belong to the projects being executed. Installing Lesscode
and analyzing a different language must remain possible without Python.

## C and C++ qualification

[SG9](sg9.md) checked a GoogleTest reference with Clang and replayed
one zlib stream test through the C API on Linux. See [R234](../../../docs/research/2026-12-13/12-compiler-binding.md)
for the scope and adverse controls. The built-in pack inventory is unchanged.

Start with read-only scope evidence. Enable the two grammars separately.
Use the actual translation unit and build configuration to select language,
standard, includes, defines and active branches. A header can participate
in both languages and multiple configurations. Record unresolved variants.
Never infer a header's language solely from its extension. Treat build
metadata as data and avoid executing arbitrary compile database commands.

* **Syntax**. Compare definitions and call sites with source spans against
  a compiler reference. Keep recovered trees diagnostic. Preserve macro
  spelling and expansion locations. Refuse an essential unresolved scope.
* **Binding**. Evaluate a compiler-backed path for ambiguous syntax, types,
  function pointers, overloads, templates and virtual calls. Check an actual
  C API called from C++ through the linker and a replay harness.
* **Behavior**. Begin with deterministic pure functions with explicit
  widths, conversions and defined inputs. Compare a clean rewrite and an
  adverse control with compiled executions. Withhold equivalence for
  unmodeled overflow, aliasing, lifetime, exceptions or destructor effects.
  Check Windows and Linux separately, including differences in long width
  and compiler flags. Keep the driver in Rust.

These are proposed evidence gates. Measurement, discovery, mutation and
automatic SMT extraction each need their own evidence before release.

### Source-derived C behavior and C++ replay · 2026-12-14

[R259](../../../docs/research/2026-12-14/18-compiler-derived-byte-order.md)
lowered the two actual inflate macro expansions under Clang's Linux LP64
types. Z3 agreed with the independent reference, and a C++ public-API
caller reproduced the narrowing witness on the three GCC-built libraries.
The ordinary and 64-bit upstream tests passed on original and candidate.
Windows LLP64 failed this extractor's width precondition. Native Windows
execution, general binding, portable adoption and production packs are open.

[R261](../../../docs/research/2026-12-14/20-win64-byte-order.md) qualified
a separately guarded LLP64 extractor with Win64 PE programs and the upstream
C++ caller under Wine on Linux. Native Windows verification remains open.

### Native hosted replication · 2026-12-14

[R262](../../../docs/research/2026-12-14/21-native-platform-verification.md) records the platform evidence. The hosted C/C++ probes qualified both data models with native programs. The LLP64 witness yielded dictionary IDs 1, 1 and 0. The LP64 witness yielded 256, 256 and 0. Both search arms reproduced all frozen Linux decisions.

### Selection and sealing on Java · 2026-12-14

[R275](../../../docs/research/2026-12-14/34-java-invoker-transfer.md)
used the same invoker binary as the Rust reply trial. The Commons CSV
observer matched all 121 histories per arm under supplied SG8 semantics.
A submitted positive verdict could not override JVM disagreement. This
qualifies only the experimental invocation boundary. Ordinary Java step
execution, automated lowering and Java ledger enforcement remain open.
The other five target languages have no new evidence from these two runs.

### Two layouts at record and guard · 2026-12-15

[R277](../../../docs/research/2026-12-15/02-plan-driven-verification.md)
checked Rust reply evidence and a Java CSV fixture ledger with one
executable. The Java fixture uses source digests and supplied semantics.
The ordinary Java workflow, other five targets and mixed execution
remain open. The separate calendar regression used the legacy binary.

### Rust planning input · 2026-12-15

[R279](../../../docs/research/2026-12-15/04-discovery-to-repair.md)
generated the run configuration from one function name in a conventional
Cargo package. This external prototype uses the existing Rust scope graph
and Cargo metadata. The installed discover command and the other six
targets are unchanged. SMT scheduling still requires the declaration.

### Preflight for two reviewed observers · 2026-12-15

[R280](../../../docs/research/2026-12-15/05-obligation-planning.md)
and [R281](../../../docs/research/2026-12-15/06-csv-obligation.md)
used one external Rust executable to qualify supplied Rust reply and
Java CSV profiles before checking solver availability. Both retained
the obligation under tool failure. Unreviewed sources withheld the
comparison. This establishes no general source inference. Rust used
ordinary checks with an existing declaration. Java used the SG43 JVM
fixture. The other five targets and mixed execution remain open.
