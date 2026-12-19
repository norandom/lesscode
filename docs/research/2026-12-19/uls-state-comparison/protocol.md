# H-ULS-347 · Can real equal-error cases use the common observation mechanism?

2026-12-19 CET. [Group B](../../../../.kiro/specs/unified-language-support/prototype-gate.md#production-group-gates)
2.2–2.3, requirements 4.2–4.7, 5.1–5.4 and 9.6–9.7.
Follow [R416](../01-native-producer.md) and [R300](../../2026-12-16/11-bindings-and-effects.md).
Use [R300's frozen kit](../../2026-12-16/uls-b/README.md) with all
source, observer and build context present. Two independent questions.

1. Can fe3869d6 select the real provider and caller from R300 using
   reviewed discovery alone? Require the specific call and definition
   in effects.md, competitors, a relevant test lead and no unresolved
   binding at that site. For JS preserve both arms of the callback.
   Any unresolved call rules out direct reuse on that row. A wrong
   affirmative stops that rule. Never turn a graph match into a binding.
2. Can one order-sensitive Rust comparison check the independent
   caller observations when the error is the same? Use the recorded
   unmodified and traced outputs. Inspect each language's observations
   separately under a fixed schema. Supply the comparator with events
   and their required positions without arm labels or expected values.
   Preserve input state, error and subsequent read, including the second
   Java witness. Require reference, equivalent and restored agreement,
   six contrasting state results despite equal errors and refusal on
   removed state, reordered error/read and unresolved provider. Keep a
   witnessed difference even with an independent gap. Compare to the
   prior oracle only after computing the outcomes. Refuse an inconsistent
   trace/plain pair. No promotion of prior samples to fresh worker loads.

One read-only production command per language at 45 seconds each, one
replay of the previous audit, one disposable standalone Rust build,
up to 120 paired comparisons and two diagnosed setup corrections.
Offline Linux containers, two CPUs, 2 GiB memory, at most 512 MiB scratch,
5 MiB compressed results and 300 new support lines. Finish within 15
minutes. No new dependencies, suite reruns or solver work. Require a
single shared state comparison to replace per-arm expected-value checks
in the assessed subset. No reuse for an unobserved mechanism. A failed
adverse case stops that mechanism. Keep unsupported producers blocked.
Record direct resolution and comparison separately before adoption.
