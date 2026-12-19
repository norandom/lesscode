# Group B · Binding and observation

## 2.1 Direct calls · 2026-12-19

[Reviewed discovery](../../../../docs/driver.md#reviewed-discovery)
retains name edges and separately reports direct static choices, competing
paths, configuration and a located gap for each unsupported use. Test
roles are separate from enclosing caller positions, mutation boundaries
and runtime observations. The latter remain absent at discovery time.

The five [adapter tests](../../../../native/src/adapters/binding.rs)
select the later and earlier declarations, change the receiver or
provider to an unknown target and shadow the reserved observer name.
Python also rebinds an alias and TypeScript removes a type-only import
from consideration. The first run exposed the missing Rust caller in
a test function. Retaining syntax ownership independently fixed it.
An early test harness passed an extra argument to discover and failed
to compile. The correction uses the existing four-argument interface.

The extra CLI matrix passed five direct and ten adverse cases including
a changed export, receiver capture, compiler resolution, feature and
overload controls. Same-line overloaded Java declarations first caused
ambiguous seed refusal. Repeated with distinct lines and an explicit
seed to reach downstream overload refusal. The cases cover closed
syntactic rules. Arbitrary object dispatch, emitted identity, observer
installation and runtime evidence remain open.

Inline review, locked Rust 1.98.1 and nextest 0.9.143 ran in a Linux
container. Initial integration run had eleven missing toy_check errors.
Built the examples and repeated the library, budgets, discovery,
language_alignment, driver_admission, driver_parity, cli_deconvolute,
driver_run, driver_functions and driver_contract tests. All 332 passed.
Doctests found zero examples. Format and all-target Clippy passed with
warnings denied. Three functions initially exceeded their existing
syntax leaf caps. Extracted caller, receiver and truncation checks.
[Final whole-file budgets](2.1-budgets.json.xz) covered 164 files,
157 within budget and seven existing dispositions. No exceedances,
missing or unlisted paths. All changed files fit 400/300/80.

The local archive ~/.cache/lesscode/uls-binding-347-evidence retains
38,908 KiB of logs, CLI matrix, evaluator and receipts. See the
[cleanup record](../../../task_345_handover.md). No runtime dependency
change. The shared producer in [R416](../../../../docs/research/2026-12-19/01-native-producer.md)
was a feasibility result. The public pre-error state contrast and
unresolved effect checks in 2.2–2.3 still require production evidence.
