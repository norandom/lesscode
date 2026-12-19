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
was a feasibility result. The next two sections cover the production
checks for the pre-error state contrast and unresolved effects.

## 2.2 Ordered observation · 2026-12-19

[R418](../../../../docs/research/2026-12-19/03-direct-effects.md)
ran 25 direct cases in five toolchains. The production
[adapter](../../../../native/src/adapters/effects.rs) and
[replay](../../../../native/src/step/effect_replay.rs)
read independent, reviewed plans and a separate worker capture per arm.
They bind the selected caller and source, test, tool and build inventory,
loaded identity and sequence. One logical input names the mutable
object. A checked transition precedes the error. A read through the
alias must agree with the resulting state. The omitted write is a
reviewed conditional absence. A missing required event gives a gap.

The supported contract is one denial path with integer state.
Python uses an explicit imported alias and a false initial value.
The JS and TS observers record property presence, undefined, null
and a later read after an await. TS also verifies a separate emitted
target. Java selects a unique static signature and updates an array
before throwing. Rust mutates a reference and returns an error early.
The observer reports the denial message. Exception type, general alias
analysis and arbitrary asynchronous histories are outside this bound.
Unsupported rebinding, type erasure, virtual calls, coercions, dispatch,
feature and integer behavior must remain identified by review. Tests
retain those open operations even when the observed samples agree.

The tracked [fixture](../../../../native/adapters/fixtures/direct-effects.json)
comes from R418 records.json with an explicit empty unsupported list for
each closed path. Its replay tests cover changed test and artifact
identities, every event deletion and adjacent swap, different attempts
and inconsistent writes or reads. One setup missed a passwd entry for
the disposable container UID. Repeated the two affected signature tests
with a local account as part of the full focused rerun.
The [budget receipt](2.2-budgets.json.xz) covers 166 files.
This is the internal Rust observation boundary. Neither ordinary command
publication nor project-specific observer generation is claimed. C owns
the live selected attempt and validation in both readers.

One follow-up test used language names in shared replay code. The
driver parity control caught this. Moved the language-specific cases
to the adapter. Final inline review, formatting, Clippy with warnings
denied, 336 focused tests and separate doctests (zero) passed. The
whole-file receipt has seven existing dispositions and no failures.
Replay lives in a separate portable step module because the existing
threshold replay is restricted to Linux x86-64.

## 2.3 Unresolved effects and combined result · 2026-12-19

[R419](../../../../docs/research/2026-12-19/04-conditional-dispatch.md)
ran 15 project tests on unchanged source and test bytes. The
[replay fixture](../../../../native/adapters/fixtures/conditional-effects.json)
retains separate snapshots for the two repeats and the other provider.
On each language, one observed provider leaves both choices at the call
site. The load gap affects the later read. Earlier input remains visible.
The alternate run confirms the read can differ. The aggregate review
test preserves five agreements and five differences alongside five
incomplete cases. Empty evidence cannot agree. Event removal and order
controls run with the direct cases.

Inline review, formatting, Clippy with warnings denied, 338 focused
nextest cases and zero doctests passed in the same Linux toolchain.
The [final receipt](2.3-budgets.json.xz) covers 166 files, 159 within
budget and seven existing dispositions. No exceedances or missing or
unlisted files. Native source including tests added 1,335 lines and
removed five against 993382ed. No new dependencies in B.

B passes for these closed contracts. The five larger project sites in
[R417](../../../../docs/research/2026-12-19/02-equal-error-comparison.md)
remain unresolved. Reviewed project logs and static selection cannot
by themselves qualify installed behavior or authorize publication.
C still needs fresh ordinary checks, refusal, repair and both readers.
