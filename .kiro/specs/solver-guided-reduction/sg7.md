# SG7 · Include attempted calls in the observable result

Frozen 2026-12-13 after [R231](../../../docs/research/2026-12-13/09-source-transitions.md).
Repeat [SG6](sg6.md) on the same 1,365 words and five versions, with the
identical frozen source trees and test records. Extend the event contract
to count requests from the scripted concrete input, including a failed
request. The schedule supplies one request for direct success or failure
and two for repaired success or rejection. This mapping is manual. Let
the extracted guards decide which events execute. Add attempts as a fourth
field in radix eleven. Observe actual requests from the runner's call trace.

Require matching projections on all 6,825 observations, unchanged clean
and rename results and exact agreement between the projected and full sets
of divergent words for all four pairs, including the 45 missed by SG6.
Require fresh replay on every SAT witness. Any disagreement stops the claim.
The same per-length timeout and resource limits apply. No claim beyond the
frozen corpus, no implication that equal counts prove equal request payloads.

## Outcome · 2026-12-13

[R232](../../../docs/research/2026-12-13/10-attempted-requests.md) matched all
four divergent sets on the fixed corpus. Attempt counts use the supplied
event contract. The original full trace remains the independent check.
