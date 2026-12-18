# Group 328 · Existing four-language baseline clarification · 2026-12-18

The owner corrected the interpretation of the unified-language gate:
Lesscode entered this spec with installed structural packs for Python,
TypeScript, Java and Rust. The [baseline](specs/unified-language-support/alignment.md#starting-point)
also records ordinary measurement, mutation and configured test execution
for those four, plus bounded Python discovery. Independent JavaScript
support and one end-to-end unified workflow are additions still to qualify.

The [gate](specs/unified-language-support/prototype-gate.md#current-disposition),
[remaining-work bundle](specs/unified-language-support/remaining-work.md),
[finite bundle](specs/unified-language-support/next-gate-bundle.md) and
[R403 dated clarification](../docs/research/2026-12-18/72-replacement-preflight.md#clarification--2026-12-18-utc-after-owner-correction)
now distinguish the existing four paths from the stopped whole-replacement
candidate. R403's read-only stop and prior evidence are preserved; no
installed capability was removed or reclassified. The earlier recommendation
to seek an owner change merely to allow additive language support was
incorrect. The approved requirements already call for that extension.

The feature gate remains `revise`, design unapproved and tasks absent.
Next eligible work within the provisional phase is to frame a bounded
capability-extension gate against the four installed paths, independent
JavaScript and the unified behavior, with explicit cost and compatibility
checks. This handover does not approve the design or a production plan.
No build, test, experiment, product edit or push occurred in this group.
Kiro status and check passed with zero errors and warnings; graph has
44 criteria and no tasks or unresolved references. Review was inline.
Home has about 232 GiB free; lesscode disposable cache is 1,693,332
KiB and shared `native/target` is 11,485,932 KiB. No disposable output
was created or cleaned. Existing frozen binaries and evidence remain.
