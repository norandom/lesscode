# R284 · An interrupted reply check blocked the earlier success

**Keep the gate at revise.** The Rust research adapter retained the
first SAT call, its witness request and the repair's UNSAT call. When
we interrupted another check on the same revision and plan, record and
guard both refused the earlier success. All 29 adverse cases blocked.
The verifier still depends on a trusted local store and a contract
assembled after check. Installed enforcement remains open.

Exploratory SG51 for [requirement 5.1](../../../.kiro/specs/solver-guided-reduction/requirements.md#5-enforce-and-ship).
Executed 2026-12-15 11:54:38–11:59:04 UTC. Written at 12:01 UTC.
The [protocol](sg51/protocol.md) froze known controls before setup at
de9accf. [R283](08-reply-evidence.md) used archived evidence and simulated
supersession. The [gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#live-reply-evidence--2026-12-15)
remains open for production.

## Hypothesis and falsification

A serial adapter can preserve each invocation and distinguish attempts
even when the plan, declaration and source revision are identical. Loss
of the first pair, mismatch with the observed witness, acceptance of a
changed submission or any ledger write on refusal rejects the hypothesis.
A new attempt must take precedence before a new verdict exists.

## Frozen inputs and method

We reused the MIT Lesscode reply specimen, SG49 selection, nextest,
faults, two test trees, SG38 Python model and Rust observer. The reference
stayed at 5447a31. The protected selection used 0636242. Its source and
tests matched 0cac8be and the plan differed only in that commit ID. All
three edit pairs matched the [R282](07-generated-criterion.md) source and
test trees. The changed command binds a new adapter list and binary.
The 42 unrelated paths retained their bytes. The SHA-256 of their initial
checksum list was
`0628964e4e45a00ab2ff6fe6e37ff314e9af46d17248ee47a12c3f97d77b0dd2`.

[Build](sg51/build.sh) adds [attempt and call capture](sg51/live.rs) to
the disposable SG49 adapter. After validating the declaration it publishes
a pending ID by rename before starting native check. The criterion writes
to a per-attempt directory and calls the adapter. Z3 4.8.12 reads a new
file for each call with a ten-second limit. The adapter saves stdout,
stderr and status before returning control to Python. After native exit
it checks the final pair against the criterion files and hashes the
captures, retaining the previous attempts' hashes. Each start and end
record survives separately. No production source changed.

[Audit](sg51/audit.py) compares independent archived and fresh outputs.
[Native record and guard](sg51/native.sh) run in a clone so the check
checkout stays at the repair. The [SG50 verifier](sg51/verifier.sh)
now [checks live bytes](sg51/check_live.rs) against the completed state
on both operations. The [driver](sg51/run.sh) independently checks the
seven submitted files against that state and supplies the contract digest
and allowed clean parent. [Controls](sg51/challenge.py) use the actual
working files and committed Git objects. All ran serially on Linux x64
within the 25-minute budget. No harness repair or solver retry beyond the
scheduled witness request.

## Evidence and results

[Receipts](sg51/receipts.tar.xz) SHA-256
`f5290499ee1ae4ea61df0afb8e4eae0efcbd9fa93e7f14886ceabadc40f5a8bc`.
See results/checks.log, results/plan.json, out/audit.log,
out/decisions.log, out/contract.json and live/1 through live/4. The
seven native plan rows matched, including 10 noticed faults and one
missed for with_repairs. The initial plan SHA-256 begins f99ac37c and
the protected plan begins 30293b01. Full IDs are in each start.json.

| Reply check on Linux x64 | Solver and concrete observations | Outcome |
| --- | --- | --- |
| 1 · 791d1a3, original db09747 | First SAT, then SAT with history 198, [2,6,2]. Both real arms reproduced the witness. Shortest difference [6,0]. | Passed control. Tests and faults passed, criterion refused 77 differences in 399 histories. |
| 2 · ad437ef, original f043691 | No proof directory or call. | Passed control. Pinned test failed with exit 100. |
| 3 · 03008ad, original 0b4af29 | One UNSAT, zero differences in 399 histories. | Passed within the supplied model. |
| 4 · 03008ad again | Terminated the process group once native check created its base workspace. Pending ID 4, no end record. | Passed control. Old success blocked on empty and populated ledger and at committed guard. |

Every modeled history matched its concrete observation on each arm of
checks 1 and 3. The second SAT input differs from the first only by
the witness request. Both final pairs match R282 byte for byte. The
fresh native command evidence matches the generated declaration.

| Publication check | Outcome |
| --- | --- |
| Native clean record and repeat, guard 0328856, declaration 43a1c4e | Passed. One ledger row, clean accepted, stale declaration refused. Native changed-query guard unrun here. R282's false acceptance stands. |
| Research clean record, next-day repeat and guard | Passed. Ledger identical to the native row. Guard accepted despite changed working query. |
| 14 SG50 adverse cases | Passed. 26 record and 14 guard refusals, including the simulated supersession. |
| 14 live file changes | Passed. Each of three inputs and three outputs removed and substituted separately, plus stale attempt and replay. 28 record and 14 guard refusals. Clean guard recovered after restoration. |
| Interrupted check 4 | Passed. Two record refusals and one guard refusal for incomplete check. |

All 56 record and 29 guard refusals preserved ledger absence or bytes.
The new c6adbc7 on the clean commit and cdc5a42 directly on the repair
have identical trees. Both change only query.smt2 relative to clean.
The substituted bytes match ed517e1 and the R283 direct child. Both
operations named the changed query. See out/cases.bundle for submissions,
out/inputs.bundle for the selection and edit branches, and
results/history.bundle for native publication.

## Replay and cost

Verify SUMS from the extracted archive and out/harness.sha256 from the
project root. To rerun, use Docker with the [pinned image](../2026-12-14/sg20/container.sh),
lesscode-core 2.5.1, the pinned cargo-nextest and SG49 setup downloads.
Run from the root with a fresh path. Compare trees and decisions across
runs because timestamps change commit and plan IDs.

```bash
export TRIAL="$HOME/.cache/lesscode/sg51-replay"
timeout 1500 bash docs/research/2026-12-15/sg51/replay.sh
cat "$TRIAL/run/sg46/out/decisions.log"
(cd "$TRIAL/run/sg46" && sha256sum --quiet -c SUMS)
```

[Replay](sg51/replay.sh) gathers the stages used here. The wrapper and
native ledger date substitution were added after execution. Regenerating
the driver for the execution date reproduced its bytes. The archive
includes assembled source, locks, runtime hashes and nine grouped
measurements covering the research Rust and Python, native lifecycle
and tests, and six specimen trees. Shell and subprocess boundaries
were checked by execution. Kiro against de9accf measured four new
Rust and Python files with zero errors or warnings, +180 statements
and +246 code lines. The full baseline had 631 errors and four parse
failures. The additions occupy 149 physical Rust, 160 Python and 168
shell lines. The assembled bind.rs grew by five lines, verifier main.rs
by three and criterion.py by one in scratch. No new dependency, product
or test delta, new reduction assessment or adoption.

## Limits and next decision

The fixture trusts its single writer, local state and invoker. It hashes
call files at completion. The adverse file probes ran after completion.
Python still checks the expected call counts, matches replay and builds
the contract after the clean commit exists. This leaves omissions before
completion, concurrent publication, remote guard and installed behavior
open. The manual model, supplied effects and 399 histories limit the
semantic claim. R268 remains in force. [SG52](../../../.kiro/specs/solver-guided-reduction/research-loop.md#next-decision-after-sg51)
should test whether the same adapter can enforce the required evidence
before declaring a check complete.
