# R287 · Rust builds from the two selected revisions
**Keep the gate at revise.** Rust built both observers from Git and
withheld the clean binary on the faulty step. All 19 build probes
blocked. Python still supplied the criterion and predictions.
Executed 2026-12-15 12:44:35–12:49:43 UTC. Written at 12:50 UTC.

Exploratory SG54 for [requirement 5.1](../../../.kiro/specs/solver-guided-reduction/requirements.md#5-enforce-and-ship).
The [protocol](sg54/protocol.md) froze known controls before setup at
e8c701f. The [group decision](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#reply-observer-builds--2026-12-15)
covers the build boundary.

## Hypothesis and falsification

[R286](11-reply-relation.md) verified a finite query by executing two
supplied binaries. That check could lose its independent comparison if
both paths pointed at the same program. A Rust adapter that builds each
arm from the selected revision should reject an inconsistent worker,
driver, dependency input, build receipt or binary before observation.
Any challenged program producing a record, a solver capture or a
publication, or losing the original outcomes, rejects this claim.

## Frozen inputs and method

Keep the MIT Lesscode reply specimen, 5447a31, SG49 selection, nextest,
source faults, SG38 Python lowering and observer, 399 histories and
Z3 4.8.12. The reference and step each have five Rust files plus the
manifest and lock. The 42 unrelated paths retained their bytes. The
SHA-256 of their initial checksum list was
`0628964e4e45a00ab2ff6fe6e37ff314e9af46d17248ee47a12c3f97d77b0dd2`.

The [R273 replay](../2026-12-14/32-rust-reply-lifecycle.md) used the
[Python rebuild](../2026-12-14/sg40/validate.py). We reused its
committed-file boundary. The [Rust adapter](sg54/observers.rs) reads
Git blobs as bytes, checks the worker against the step and requires
all files except repair.rs to match main. It materializes both arms
and uses the locked offline Cargo build with a separate reusable target
per arm. The active attempt holds the build record digest. Both arms'
source and executable hashes must match before the adapter starts
either observer, replays for Z3 or accepts the final receipt.
[Assembly](sg54/build.sh) removes Python's build and direct execution.

The [independent repair](sg54/control.sh) comes from R286 commit 2d1cdb5
in a separate mount. Its executable matched the archived binary hash
a4cabd5a. The [driver](sg54/substitute.py) challenges the same input
function used before build and the actual observer and solver entry
points after build. The probes run before the first observation on
each comparison. They preserve the pending attempt and require both
publication operations to refuse in the absence of a contract.

## Evidence and results

[Receipts](sg54/receipts.tar.xz) SHA-256
`f55098d66c9434eab126c9047436e3baf250d23b352ce16ce8b6a0c1d5fdb345`.
See live/1 and live/3 for build.json and end.json, out/build-1.log
and out/build-3.log for challenges, and out/inputs.bundle and
out/cases.bundle for Git objects. All seven files on each arm matched
their committed blobs. Executables, ordered observations, predictions,
value tables and three solver pairs matched R286. Seven native plan
rows matched, with 10 noticed faults and one missed. Plan hashes begin
f99ac37c and 70da80e4. Full identities appear in the start records.

| Linux x64 check | Result |
| --- | --- |
| First harness attempt 6b21cfb | Inconclusive. The changed driver probe failed on a missing SG51 environment variable before the intended solver check. No solver capture. |
| Fault ad53f9f | Passed control. Ten build probes blocked. The restored check refused 77 differences with shortest [6,0], SAT and witness 198. |
| Pinned 8544dff | Passed control. Test failure before criterion build or solver. |
| Repair 8496fa1 | Passed bounded comparison. Nine build probes blocked. Restored UNSAT and zero differences across 399 histories. |
| Retry on repair | Passed control. The interrupted attempt superseded success. |

The initial driver ran too early to inherit the active ID from the
criterion. Reproduction returned NotPresent. Passing the same ID to
the probe restored the expected refusal. We tested the repair on the
saved attempt and restarted the sequence from main. See out/first
for the initial driver, failure and reproduction logs. One harness
repair used. No assertion or acceptance change.

The common probes changed four worker files, the staged base driver,
the staged step lock and the build record, exchanged the executables
and used the base executable twice. The additional fault probe installed
the independently built repair. All 21 input and 17 completion controls
passed again. Record appended and repeated unchanged. Guard accepted
5e4313e. Native 72d9379 matched its ledger and tree. The 29 publication
cases preserved ledger absence or bytes on 56 record and 29 guard
refusals. Both a23bb01 and 244a18f used the original R282 query.

## Replay, costs and next decision

Check SUMS from the extracted archive and out/harness.sha256 from the
root. With the SG53 Docker image, setup downloads, lesscode-core 2.5.1
and pinned cargo-nextest, run the [corrected sequence](sg54/replay.sh)
from the root with a new path. Compare trees and outcomes across runs.

```bash
export TRIAL="$HOME/.cache/lesscode/sg54-replay"
timeout 1500 bash docs/research/2026-12-15/sg54/replay.sh
(cd "$TRIAL/run/sg46" && sha256sum --quiet -c SUMS)
```

[Collection](sg54/collect.sh) preserves the actual sources and separate
grouped measurements of the engine, Python support, native lifecycle
and six specimen trees. New research support occupies 123 Rust, 83
Python and 73 shell lines. In scratch criterion.py shrank from 144 to
124 lines. Rust callers also changed. Kiro against e8c701f measured
two files, +108 statements and +158 code lines with zero errors and
one repeated path warning. Shell and generated files were outside its
changed check. The full baseline had 631 errors and four parse failures.

This serial fixture trusts the Git and Cargo environment and the local
writer. It does not show general lowering, concurrent use or installed
enforcement. No product, specimen, dependency or adoption change.
[SG55](../../../.kiro/specs/solver-guided-reduction/research-loop.md#next-decision-after-sg54)
can now isolate the remaining Python criterion on the same pair.
