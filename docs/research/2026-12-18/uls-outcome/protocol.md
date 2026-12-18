# R343 · Does an earlier outcome comparison preserve a stalled state read?

H-ULS-261 · 2026-12-18 · Owner approved the
[A–D post-error observation bundle](../../../../.kiro/specs/unified-language-support/remaining-work.md#post-error-observation).
The prototype remains provisional. Use archived R341 inputs and fixed
reference, Java timeout sites 248–249, and unchanged 15 second
mutation deadlines. Keep all earlier receipts immutable.

## Prediction and controls

For each generated Java case, compare the operation outcome with the
reference before reading state. On an unexpected exception, retain
its class and case index as a confirmed difference. On an expected
exception, require the state read and its comparison. Do not accept
an error class alone as a full state observation. A stalled read
without a confirmed earlier difference remains unresolved.
Test the two archived wraparound mutations, an expected null error
with a prior write and one without, plus a no-difference stall.
Keep Python, JavaScript, TypeScript and Rust archived comparisons and
the equal-reply crossing as transfer controls. Bind any changed
publication result to exact code, plan, test and policy. Old receipts
must keep their meanings.

## Bounds and stop conditions

Use one offline container at a time, two CPUs, 2 GiB and 4 GiB
scratch. At most one tool build of 420 seconds and 30 focused
nextest seconds. At most 20 Java test commands of 30 seconds each
with one diagnosed apparatus correction. At most 10 native check
commands, 480 seconds each, and 900 summed seconds per language.
At most two independently extracted audits of 90 seconds each.
No extension of the 15 second mutation deadline. Stop an affected
claim on a false acceptance, unbound evidence, a changed checkout,
contradictory reference, missing load, deadline or budget limit.
Preserve partial observations and continue independent controls.
Report elapsed time, support lines, changed bytes, retained
evidence and excluded cases. No installed qualification.

The first run must freeze the reference and exact specimen hashes.
A changed plan or observer requires a new digest and review policy.
Only explicit local publication may create outputs.
