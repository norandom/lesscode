# R286 · Rust withheld the repair's query on the faulty edit

**Keep the gate at revise.** The adapter rejected the exact clean
[R285](10-reply-completion.md) query before Z3 ran on the fault. Fresh
execution still showed 77 concrete differences. All 21 changes before
the first solver call blocked. The restored checks reproduced the SAT
witness and the repair's bounded UNSAT. The adapter depends on the
executables that the supplied Python criterion builds.

Exploratory SG53 for [requirements 5.1 and 10](../../../.kiro/specs/solver-guided-reduction/requirements.md#5-enforce-and-ship).
Executed 2026-12-15 12:35:03–12:38:48 UTC. Written at 12:39 UTC.
The [protocol](sg53/protocol.md) froze known controls before setup on
375ce4a. See the [gate decision](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#reply-relation-before-solving--2026-12-15).

## Hypothesis and falsification

R285 identified the bytes passed to Z3. Can the adapter check them
against all ordered public records before accepting the input for
execution? Accepting a changed prediction, history, observation, mapping
or comparison, losing concrete differences, launching Z3 on a challenged
input or failing to reproduce the original outcomes rejects the claim.

## Frozen inputs and method

One serial Linux x64 trial within 25 minutes, no harness repairs.
The MIT Lesscode reply specimen kept reference 5447a31. All three source
and test pairs and the protected selection ab6b0a2 matched the R285
trees. The seven native plan rows matched, including 10 noticed faults
and one missed for with_repairs. Initial and protected plan hashes begin
f99ac37c and 460ae330. See live/*/start.json for full IDs. The 42 unrelated
paths retained their bytes. The initial checksum list's SHA-256 was
`0628964e4e45a00ab2ff6fe6e37ff314e9af46d17248ee47a12c3f97d77b0dd2`.

[Build](sg53/build.sh) adds a Rust check to the SG52 adapter and a test
hook before the first invocation. The SG38 lowering, event meanings,
compiled observer, nextest, fault runs, Z3 4.8.12 and ten-second solver
limit remain unchanged. [Earlier Rust replay](../2026-12-14/32-rust-reply-lifecycle.md)
used rebuilt arms. Here the [adapter](sg53/relation.rs) reruns both
executables from the current check before storing the first query.
It enumerates the seven events in order at lengths one, two and three
and compares each arm's predictions and saved observations with all
399 fresh records, including requests, judgments, attempts, termination
and payload. It computes the concrete difference indices first.

Rust assigns equal records the same integer in first occurrence order
across both arms. It reconstructs the value table and canonical SG38
query from the fresh runs, including the history bound, both functions,
the difference predicate and the check command. Only matching bytes
reach SG52 capture and hashing. A second call requires SAT and the
first query with the history request appended.

[Injection](sg53/inject.py) changes the files after Python prepares the
query. Each probe invokes the actual Rust solver entry point. The scorer
checks the precise refusal and the full difference list, absence of the
first capture and completion, unchanged pending state, no contract or
ledger, and record and guard refusal. The files are then restored.
[Check](sg53/check.sh) takes the clean query from the pinned R285 archive.

## Evidence and results

[Receipts](sg53/receipts.tar.xz) SHA-256
`f0598289eaa2827ae08084802d867c122a7fa6f93cb0638d7116a4545cbb6bae`.
Inspect out/relation-1.log, out/relation-3.log and out/substitution.smt2,
then live/1 and live/3 for relation.json, both streams, inputs, public
values, calls and receipts. See results/checks.log and each check.log
for the native outcome and pending controls.

| Reply check on Linux x64 | Before first invocation | Restored outcome |
| --- | --- | --- |
| 1 · 0bc776c, original db09747 | 11 changes refused, all 77 difference indices retained | Passed control. Native tests and faults passed. Criterion refused after SAT and concrete replay of witness 198 [2,6,2]. Shortest difference [6,0]. |
| 2 · ff4d7af, original f043691 | No solver input | Passed control. Pinned test failed with exit 100. |
| 3 · 2d1cdb5, original 0b4af29 | 10 changes refused, zero concrete differences | Passed bounded comparison. One UNSAT. |
| 4 · same repair and plan | Interrupted before solving | Passed control. Record and guard withheld the earlier success. |

The ten common changes were a wrong prediction on each side, a wrong
base observation, a matching wrong observation and prediction on the
step, one omitted history, two exchanged histories, exchanged public
values, a changed step mapping, a smaller bound and an equality test in
place of the difference test. The additional fault probe substituted
the repair query before capture. The 21 record and 21 guard refusals
at this stage were for an absent contract. The Rust solver entry point
identified the mismatches. These probes are repeated controls on two
checks.

A separate read of the archived SMT assertions decoded all 798 mappings
per comparison. Resolving each integer through the value table recovered
the complete ordered records. The fault used 203 distinct values and
the repair 147. Comparing the integers at each index recovered the
same 77 and zero differences respectively. All three executed input
and output pairs matched R285 byte for byte.

All 17 SG52 completion probes and 29 publication cases passed again.
The latter preserved ledger absence or bytes on 56 record and 29 guard
refusals. Contract f3391937 covered 42 capture files. Record appended
once and repeated unchanged before the evidence commit. Guard accepted
5897859. The native comparison accepted 4dfbd29 with the same tree
and ledger and refused the stale declaration a17112b. The research
verifier rejected the exact [R282](07-generated-criterion.md) query
bytes on 6a4ba6b and 350dc12 with identical trees and different parents.
See out/publication.log, out/decisions.log and the Git bundles. Native
query substitution remains open.

## Replay and cost

Verify SUMS from the extracted archive and out/harness.sha256 from
the project root. [Replay](sg53/replay.sh) gathers the stages used here.
Use the SG52 Docker image and downloads, lesscode-core 2.5.1 and pinned
cargo-nextest. Run from the root with a fresh path. Compare trees and
outcomes because timestamps affect commit and plan IDs.

```bash
export TRIAL="$HOME/.cache/lesscode/sg53-replay"
timeout 1500 bash docs/research/2026-12-15/sg53/replay.sh
cat "$TRIAL/run/sg46/out/decisions.log"
(cd "$TRIAL/run/sg46" && sha256sum --quiet -c SUMS)
```

[Collection](sg53/collect.sh) preserves the assembled source, locks,
hashes and nine grouped measurements for Rust research, Python support,
native lifecycle and tests, and six specimen trees. New research support
occupies 144 Rust, 98 Python and 58 shell lines. In scratch live.rs
and criterion.py each grew by two lines. Completion copies three more
files. Kiro against 375ce4a measured two new Rust and Python files with
zero errors or warnings, +119 statements and +195 code lines. Shell
and assembled sources fall outside that check. The full baseline had
631 errors and four parse failures. No new dependency, production or
specimen change, reduction assessment or adoption.

## Limits and next decision

The check recognizes one encoding of a finite relation. It can reject
equivalent alternative encodings. It trusts the selected binaries and
event meanings, the serial writer and local store. Rerunning the same
binaries cannot establish their source identity independently. Python
still builds both arms and supplies the source model. General lowering,
other targets, remote guard, concurrency and installed enforcement
remain open. Keep R268 in force. [SG54](../../../.kiro/specs/solver-guided-reduction/research-loop.md#next-decision-after-sg53)
should test whether Rust can own the build of both arms from the
selected Git inputs before relying on the resulting observations.
