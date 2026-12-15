# R283 · The verifier rejected the changed query at record and guard

**Keep the gate at revise.** The adapted Rust verifier refused the exact
[R282](07-generated-criterion.md) substitution in ed517e1 because the
query bytes differed. It accepted c310f2c and wrote the original ledger
line once. This result depends on the separately archived execution.
The installed guard still has the R282 gap.

Exploratory SG50 for [requirement 5.1](../../../.kiro/specs/solver-guided-reduction/requirements.md#5-enforce-and-ship).
Completed 2026-12-15 11:43:47–11:48:35 UTC. Written at 11:50 UTC.
The [protocol](sg50/protocol.md) froze known controls before setup on
9cc5f63. No harness repairs. See the [gate decision](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#archived-reply-evidence--2026-12-15).

## Hypothesis and falsification

A verifier supplied with the actual check outputs can distinguish the
repaired reply evidence from the same commit contents with the fault's
SAT query beside the repair's UNSAT answer. Acceptance of a changed
submission, a write on refusal or loss of the original clean decision
rejects this hypothesis. Refusal on parentage alone leaves it open.

## Frozen inputs and method

[Setup](sg50/setup.sh) checks the published digest of the R282 archive
and its internal checksums. The MIT Lesscode reply specimen, tools,
supplied Python model, Rust observer and 399 histories are those of
R282. We reused its outcomes. No fresh tests of the specimen or solver
calls ran. The 42 unrelated paths stayed unchanged. The SHA-256 of
their initial checksum list was
`0628964e4e45a00ab2ff6fe6e37ff314e9af46d17248ee47a12c3f97d77b0dd2`.

[Capture](sg50/capture.py) checks the base, predecessors, original source
and test trees for 3edc331, 0b35904 and 3dc8a5c. The protected plan
uses 0cac8be for discovery with the added test. The comparison still
uses 5447a31. The recorded commands bind the plan, adapter list and
binary digest for the missed fault and repair. The pinned attempt
stopped at the failing test before the solver. Its plan matches the
repair, so checking only the plan would miss the earlier attempt.

The expected hashes come from regression.json, protected.json and the
separate repair capture made by [SG49 replay](sg49/replay.py) before
[SG49 guard](sg49/guard.sh). The driver supplies the external contract
digest and active selection. [SG44](sg44/verify.rs) expected a manifest
and a binding inside the verdict. The [patch](sg50/sg44.patch) and
[byte comparison](sg50/native.rs) support the seven existing outputs
and unmodified native verdict instead. Record reads the working files
on the repair revision. Guard reads the committed tree against the
repair, allowing the repair or the pinned clean commit as parent.
SG41 supplies the ledger serialization and Git helpers.

## Evidence and results

[Receipts](sg50/receipts.tar.xz) SHA-256
`cb8510f9356e56f2e7ce812815ae68bd08bc0b54aefb57cf659d8d0f4eaaafab`.
See decisions.log, contract.json, both ledgers, the assembled Rust
sources, runtime hashes and cases.bundle in out/. The original two
changed commits remain in R282 history.bundle.

| Submission | Record | Guard |
| --- | --- | --- |
| Clean repair | Appended once, identical repeat with next day's date argument | Accepted c310f2c despite different working query |
| ed517e1 and the same tree directly on 3dc8a5c | Refused changed query twice per tree | Refused changed query on each commit |
| Stale declaration 49b1c6b | Refused working declaration | Refused changed input |
| Missing query, plan or answer | Refused inventory | Refused missing output |
| Earlier plan, answer, receipt, command evidence, verdict or attempt | Named the changed file | Named the changed file |
| Duplicate ledger or superseded selection | Refused both | Refused both |

The [driver](sg50/exercise.py) challenged 14 cases at both operations.
Twelve also ran with a preexisting clean ledger at record. All 26
record refusals and 14 guard refusals preserved ledger absence or bytes.
The supersession probe changed the active revision to the pinned
attempt while keeping the clean evidence. It simulated a mismatch,
without running a concurrent writer. An independent Git comparison
confirmed identical query challenge trees and the single changed path.

From the root use a fresh directory, Docker with the [pinned image](../2026-12-14/sg20/container.sh),
a populated local crates.io sparse registry for the [lock](../2026-12-14/sg22/Cargo.lock.example)
and lesscode-core 2.5.1. The build is offline. Generated commit times
can vary. Compare trees and decisions.

```bash
export TRIAL="$HOME/.cache/lesscode/sg50-replay"
s=docs/research/2026-12-15/sg50
for stage in setup build run collect; do
    bash "$s/$stage.sh" || exit 1
done
cat "$TRIAL/out/decisions.log"
git -C "$TRIAL/repo" diff --exit-code ed517e1 direct-query
```

For the preserved run, extract the archive separately and run
`sha256sum -c SUMS` from out/. Verify out/harness.sha256 from the
project root. The patch was repacked without context lines after the
run and reproduced the compiled source byte for byte.

## Limits, costs and next decision

The Rust verifier uses 206 adapted SG44 lines, 104 reused SG41 lines
and 18 lines for native output checks. The patch adds 11 and removes
seven lines in SG44's 202-line file in scratch. Python adds 217 lines
and shell 81. The grouped Rust and Python measurements are separate
from the native lifecycle and test scope. Shell and the diff are outside
Kiro's changed-file check. Three files measured, zero errors and three
warnings about repeated path definitions. The full baseline had 631
errors and four parse failures. No product, caller or test changes,
new dependencies, net reduction or transfer claim.

The archive is trusted. The [criterion](../2026-12-14/sg38/criterion.py)
writes query and answer paths again for the SAT witness. Only the last
pair survives for that fault. The repair made one UNSAT call. The native
command receipt does not identify those file bytes at invocation time.
The archive also supplies no live authority for the latest attempt.
[SG51](../../../.kiro/specs/solver-guided-reduction/research-loop.md#next-decision-after-sg50)
should capture each call during the same ordinary edit before testing
publication again. Production planning remains closed.
