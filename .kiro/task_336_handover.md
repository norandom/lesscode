# Group 336 · Compact digest controls · 2026-12-18

[R408](../docs/research/2026-12-18/77-compact-digest-vectors.md)
exercised the old R365 digests and R406 actual worker values separately.
The Rust and Python encoders agreed on 89 vectors. All 15 invalid cases
were refused and reversing all 28 observed call sequences changed their
hashes. The 29,306-byte vector file is retained in the repository along
with programs, input hashes and logs. Inline review checked pointer
locations, escaping, numbers, duplicate keys and order sensitivity.

The example reused the offline target in group 333's disposable tree.
Only the example and its output were added, outside either Dagger source.
Home had 231 GiB free, the project cache was under 3 GiB and the shared
native target remained 11,485,932 KiB. See the combined cleanup checkpoint.
No new product dependency or hosted change.

The [C gate](specs/unified-language-support/prototype-gate.md#evidence-after-plan-approval)
still needs ordinary selected-attempt evidence and both reader decisions.
No partial observation can fill an absent complete attempt. Continue
with the real regression and history checks that do not depend on
native publication.
