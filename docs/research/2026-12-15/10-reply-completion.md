# R285 · Rust issued the reply contract before the evidence commit

**Keep the gate at revise.** The Rust adapter refused 17 changes while
the checks were pending. Only the restored repair produced a publication
contract. With no evidence commit available, record appended one ledger
row and left it unchanged on repeat. Guard then accepted the committed
tree. All 29 [SG51](09-live-reply.md) adverse cases blocked again.
The result applies to a serial research fixture using the supplied model.

Exploratory SG52 for [requirement 5.1](../../../.kiro/specs/solver-guided-reduction/requirements.md#5-enforce-and-ship).
Executed 2026-12-15 12:05:08–12:08:47 UTC. Written at 12:10 UTC.
The [protocol](sg52/protocol.md) carries the 12:04 drafting time. Its
checksum was saved immediately before setup at 12:05:08 UTC on
4f7e13e. See the [gate decision](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#reply-completion-before-publication--2026-12-15).

## Hypothesis and falsification

R284 depended on a driver that knew the clean commit and checked call
counts after completion. We tested whether Rust could derive the
required files from the selected comparison and native outcome, bind
each invocation and decide completeness before publication. A completed
state or issued contract on a challenged attempt, a changed verdict,
a ledger write on refusal or a need for a future commit rejects the
claim. The native checker can still return success while the adapter
withholds completion.

## Frozen inputs and method

Linux x64, one serial trial, 25 minutes, no harness repairs. Keep the
MIT Lesscode reply specimen, SG49 selection, nextest, faults, SG38
observer and Python lowering, 399 histories and Z3 4.8.12 with ten
seconds per call and one witness request on SAT. No sampling. The
original reference stayed at 5447a31. All three source and test trees
and the protected selection matched SG51. Protected plan identity
changed with the new regression commit. All 42 unrelated paths retained
their bytes. The SHA-256 of their initial checksum list was
`0628964e4e45a00ab2ff6fe6e37ff314e9af46d17248ee47a12c3f97d77b0dd2`.

[Build](sg52/build.sh) inserts the [completion decision](sg52/completion.rs)
into the isolated adapter. It stores the solver and input hashes before
each invocation. It saves stdout, stderr and status hashes before
returning control to the criterion. On native return it checks the
current attempt, selected plan, declaration, revision, final native
check, command evidence, receipt and required calls. On SAT it checks
that the second query adds exactly the witness request and compares the
returned index, input and both replay records with the concrete history.

[Fault injection](sg52/before.py) changes pending files one case at a
time, invokes the same Rust completion function, checks the exact
refusal, pending state, untouched native verdict and absence of an end
record, ledger and contract, then restores the bytes. These probes reuse
the real native outcome. They do not rerun tests or Z3 for each change.
The adapter issues the seven-file contract and digest in its local store
only on complete acceptance. Python scores the resulting contract.

[Publication](sg52/publish.sh) starts in a clone with no ledger history.
The [verifier](sg52/verifier.sh) reads the issued contract directly.
For a child of a publication, it [checks the parent](sg52/parent.rs)
against the candidate, files and ledger before checking the submission.
The prior fixture needed the clean parent's ID in the contract.

## Evidence and results

[Receipts](sg52/receipts.tar.xz) SHA-256
`d350a01dcb732bbec8bb7fb118b6b11aa11f47df6226adcb1a40738402f8f370`.
See results/checks.log and each results/*/check.log for positive and
negative outcomes, live/1 through live/4 for attempt records, and
out/audit.log for independent comparison. The seven native plan rows
matched again. Tests noticed 10 faults in with_repairs and missed one.
Plan hashes begin f99ac37c and 8fea8bed. Full hashes appear in start.json.

| Linux reply attempt | Restored outcome | Changes refused before completion |
| --- | --- | --- |
| 1 · a8399d5, original db09747 | Passed control. Native tests and faults passed. Criterion refused 77 differences. SAT followed by witness 198 [2,6,2]. Shortest difference [6,0]. | 10 · extra call file, each pair removed or replaced, each result changed, missing and changed replay, changed command |
| 2 · 6095446, original f043691 | Passed control. Pinned test failed with exit 100 before solving. | 2 · unexpected call file and command evidence |
| 3 · 5f004cf, original 0b4af29 | Passed bounded comparison. One UNSAT, zero differences. | 5 · extra call file, pair removed or replaced, changed result and command with native acceptance intact |
| 4 · same repair and plan | Passed interruption control. The earlier success could no longer publish. | Tested at record and guard after native work started |

The three saved query and answer pairs matched R284 byte for byte.
Both modeled arms matched their respective concrete records on all 399
histories in attempts 1 and 3. Rust's contract digest began c60ad3cb
before record and remained identical after all challenges. It covers
36 stored captures including the earlier attempts. The submission
contains the seven SG50 outputs. The other captures stay in the local
store.

| Publication boundary | Result |
| --- | --- |
| Research verifier before native publication | Passed. Appended then unchanged on 5f004cf. Accepted a201a9e. See out/publication.log, precommit.ledger and publication.bundle. |
| Native comparison in a separate clone | Passed clean repeat and guard c82d6bb. Identical ledger and Git tree to a201a9e. Refused the changed declaration 14fbd2c. Native query substitution unrun here. [R282](07-generated-criterion.md) still applies. |
| SG51 publication matrix | Passed all 29 controls, including interrupted attempt 4. All 56 record and 29 guard refusals preserved ledger absence or bytes. See out/decisions.log and cases.bundle. |

The submissions cdd8339 on the native clean commit and 552360c directly
on the repair have identical trees. Both change only query.smt2 relative
to clean, using the exact ed517e1 bytes. Both operations refused each
for the query itself. Repetition adds no new target coverage.

## Replay and cost

Check SUMS in the extracted archive and out/harness.sha256 from the
project root. The archive retains assembled source, lock, runtime hashes,
trees and grouped measurements. [Replay](sg52/replay.sh) gathers the
stages used here. Use the same Docker image, SG49 setup downloads,
lesscode-core 2.5.1 and pinned cargo-nextest as SG51. From the project
root use a new directory. Compare trees and decisions across runs.

```bash
export TRIAL="$HOME/.cache/lesscode/sg52-replay"
timeout 1500 bash docs/research/2026-12-15/sg52/replay.sh
cat "$TRIAL/run/sg46/out/publication.log"
(cd "$TRIAL/run/sg46" && sha256sum --quiet -c SUMS)
```

[Collection](sg52/collect.sh) measures the Rust experiment, Python
harness, native lifecycle with tests and six specimen trees separately.
The new research files occupy 261 Rust, 80 Python and 119 shell lines.
In scratch the reused bind.rs and live.rs grew by one and four lines,
verifier main.rs shrank by six and capture.py by two. Kiro against
4f7e13e measured three Rust and Python files, +173 statements and +294
code lines. Zero errors, two warnings about repeated root paths. Shell
and generated sources are outside its changed-file check. The full
baseline had 631 errors and four parse failures. No production or
specimen change, new dependency, net reduction or adoption claim.

## Limits and next decision

The Rust decision recognizes this reply protocol. Python still drives
the edits, negative probes and supplied model. The adapter assumes a
trusted serial writer. Concurrent use, remote guard, installed enforcement
and transfer remain untested. The original source-model and usefulness
gates remain open. R268 remains in force.

Hashing an input identifies the bytes Z3 read. It does not check whether
the input encoded the right records in the first place. The Python
criterion compares predictions with observations and constructs the
query. Rust checks the witness, but it does not reconstruct the relation
or verify both full prediction streams before the first call.
[SG53](../../../.kiro/specs/solver-guided-reduction/research-loop.md#next-decision-after-sg52)
should challenge that link on the same edit before widening the claim.
