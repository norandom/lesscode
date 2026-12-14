# SG40 · Can independent replay replace known good outputs?

Frozen at 21:23 CET on 2026-12-14 at 5a9aa2e. Apply the
[research loop](../../../../.kiro/specs/solver-guided-reduction/research-loop.md).
Use the SG39 setup, pinned SG38 Git bundle, pair and exact declaration,
plan, SG20 Linux image, tool hashes, tests, fault checks and criterion.
Keep the five-file scope and the requirement for fewer tokens and nodes
on this repair. No new reduction or change to the adapter.

Rebuild both programs from the committed inputs separately. Have Rust
enumerate all 399 histories over symbols 0 through 6 at lengths 1 to 3,
compare every ordered public record with the observations and predictions,
repeat the baseline, reconstruct the complete value table and difference
query, and run pinned Z3 again. Recheck lowering from the sources using the
frozen parser and interpreter. Trust the local serial native check to run
the ordinary tests and fault checks. Do not use any saved successful
output as a check oracle. The archive supplies inputs and challenge cases.

Keep two successes, failed retry, one idempotent append, native ledger
agreement, 15 paired refusals without ledger changes, six malformed sets
and five tree refusals. Before sealing, change a public request field in
both arms, predictions, repeated baseline and interned values together,
preserving the entire equality relation and UNSAT. Require a specific
concrete replay disagreement even though the submitted records agree.
Reject a different query returning UNSAT too. Retain the challenges.

Any false acceptance blocks expansion. Any missed control, unexplained
failure or reliance on known outputs defeats the corresponding claim.
Two hours, at most two harness repairs, 900 seconds per native check,
10 seconds per solver call. Count research support separately.
