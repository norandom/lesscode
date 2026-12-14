# R270 · Reply-loop transfer exposed a gap between checking and recording

**Keep the prototype gate at revise.** A syntax-derived model admitted a smaller Rust reply loop and helped reject a faulty one of exactly the same size. The released commands then recorded and accepted five invalid evidence sets. Even a failed criterion in the declared evidence file did not prevent acceptance. Stop expansion until record and guard can verify the selected check.

Written 2026-12-14 at 20:38 CET. Setup began at 20:26:22. The stream rerun and reply trials ran from 20:27:25 to 20:35:54 CET. Archive verification completed at 20:37. This is a completed exploratory experiment under [the transfer test](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#effect-coverage-transfer-test) and [requirement 10](../../../.kiro/specs/solver-guided-reduction/requirements.md#10-validate-the-observable-effect-boundary). Production tasks remain unapproved.

## Hypothesis and falsification

SG38 tests whether the [R269](28-stream-proof-repair-proposal.md) acceptance rule can transfer beyond a reviewed stream template. Derive both programs from source, refuse unexplained edits before solving, reproduce a modeled failure missed by the first panel, accept a useful structural edit and preserve the decision through record and guard. A missed regression, rejected clean control, hand-written candidate model or accepted invalid evidence defeats the corresponding claim. The [protocol](sg38/protocol.md) and [edits](sg38/variants.py) preceded evaluation. The experimenter knew the controls. This was not a blind trial.

## Scope and method

Source was MIT-licensed lesscode at `e9ae411c779db8ffb3ddd6c95fc8ed1ab5308235`. Inputs came from Git objects, independent of unrelated working-tree changes. [Setup](sg38/setup.sh) extracted the original Rust repair, request and error modules and all twelve integration tests from `model/tests/repair.rs`. A small library root and [scripted caller](sg38/main.rs) replaced the rest of the crate. The measured scope and declaration include all five Rust source files together. The original and repaired graphs both contain seven functions, three edges and one module hop, including caller → with_repairs → repair_request.

The check and measure commands and guide optimizer call this loop. This trial ends at its public callback boundary. It excludes downstream command behavior, other crate tests, live endpoints and other platforms. Python orchestrates the builds, interprets admitted syntax and compares the JSON records. The project graph does not resolve the dynamic judge or network callback. Concrete replay checks those boundaries separately.

The Linux trial used the SG20 pinned Rust 1.98.1 container, locked SG28 dependencies, nextest, lesscode-core 2.5.1, Tree-sitter 0.25.2 with Rust 0.24.0 and Z3 4.8.12. The budget was two hours, 15 minutes per released check and ten seconds per solver invocation. The [archive](sg38/receipts.tar.xz) retains tool and harness hashes, Git bundles including the dependency lock, declarations, run reports, concrete and predicted records, syntax-derived programs, queries, assignments and verdicts. No random inputs were sampled.

The alphabet in order is valid, invalid, cut off, refused, call failure, blank complete and other stop. Enumerate every word of one to three events with the retry allowance set to length minus one. The first five symbols give 155 words. All seven give 399. Record each request, judge input, attempt with reasons, stop and token counts, termination and returned reply or error reason. Compare the baseline twice. Replay each shortest divergent word and any solver witness in fresh processes.

**Driver amendment at 20:32 CET.** Clearing the attempts vector allowed a call past the end of the script. The first driver panicked while indexing it. The archive retains that attempt in `initial/`. The revised driver records the extra request and answers with an explicit exhaustion error. We restarted the entire reply study with a new baseline, unchanged edits, cases, model and limits. Results below use that restart only.

[The interpreter](sg38/lower.py) lowers each final function body separately, freezes the helper and declaration prefix, restricts calls and syntax, and compares nesting and order for selected effects. It interprets assignments, branching, match arms, calls, vector operations and returns. Callback behavior and the unchanged prompt helper have supplied semantics. No candidate body or edit label enters the interpreter. [The criterion](sg38/criterion.py) compares each admitted program's predictions against its own compiled Rust observations. It interns complete predicted records by value and asks Z3 for a shared history index with unequal results. This finite table query has the same reach as the census. It adds no coverage outside the enumerated domain.

## Results

The [R268](27-stream-criterion-adoption-decision.md) source and test hashes reproduced. Clearing findings changed 314 of 441 outputs, and omitting a key changed 56. Both lost coverage. The third-event control passed the short panel and failed its longer witness. Wrong-slot remained modeled and SAT with 294 differences. Rename, reorder and the clean reduction passed. The separate regression pin failed on both faulty edits and passed on the original and clean versions. The stream CLI refused the previous false acceptance and accepted the repair.

| Reply edit | Differences in 155 | Differences in 399 | Shortest witness | Direct result | Released check |
| --- | ---: | ---: | --- | --- | --- |
| Clear attempts | 0 | 90 | Other | Withheld | Size refused |
| Skip judge | 0 | 90 | Other | Withheld | Size refused |
| Suppress feedback | 35 | 77 | Invalid, valid | Withheld | Size refused |
| Early rejection | 20 | 112 | Invalid, invalid, valid | Withheld | Size refused |
| Broaden feedback guard | 0 | 77 | Other, valid | SAT | Criterion refused |
| Use last attempt | 0 | 0 | — | UNSAT | Accepted |

The write and suppressed-feedback edits hit unsupported string literals first. The skipped judge hit an unsupported match pattern. Changed control nesting caught the early return. These observations establish conservative refusal for these programs. They do not establish a general detector for hidden writes or skipped calls. The four larger programs stopped at the CLI size check. Their coverage evidence came from direct execution of the identical declared criterion.

The faulty guard sent feedback about an incomplete answer. On the shortest example both versions ultimately accepted blue, but the second requests differed. Z3 independently selected cut off, other, cut off. Rust reproduced the difference. Every admitted program matched its own records on every history. [A regression test](sg38/regression.rs) captured the shorter case in a separate test-only commit. It passed on the original and failed on the faulty guard. The protected CLI refused that edit during testing. The repair passed all 13 tests and two complete checks on the identical commit. [Replay](sg38/replay.py) repeated all eleven pairs of compiled runs and every admitted query.

The clean edit reads the last attempt immediately after an unconditional push and removes the explicit length subtraction, index and extra binding. Scope tokens fell from 2,001 to 1,995 (6, or 0.30%) and nodes from 1,591 to 1,588. There is no new production dependency. Both sides detected ten of eleven planted faults in the loop. The surviving order swap exchanges the retry-limit check and prompt construction. The scripted caller also retained one unnoticed fault and two invalid mutations. These counts give no evidence of improved fault detection. The small saving is a structural control, insufficient on its own to justify the research machinery.

## What survived record and guard

[Two checks](sg38/protect.py) received fresh external attempt IDs before launch. The released verdict and provisional evidence were byte-identical across those runs. A separate research manifest pairs the ID and pinned plan and revisions with file lengths and SHA-256 digests. The expected selection lives outside the proposed bundle. [Nine copies](sg38/challenge.py) used the same checked commit as their starting point. Each guard inspected a committed snapshot. Where record refused, guard received the clean control ledger to isolate its decision.

| Input | Released record and guard | External artifact comparison |
| --- | --- | --- |
| Selected clean bundle | Accepted | Match |
| Declared evidence missing or changed to failure | Both accepted in both cases | Mismatch |
| Query missing or solver answer changed to SAT | Both accepted in both cases | Mismatch |
| Previous attempt on identical source | Accepted | Mismatch |
| Verdict absent, source changed or base moved | Both refused in all three cases | Artifact bytes unchanged |

The plain released workflow also recorded and guarded the clean repair without the external manifest. The external comparison only checks the selected artifacts. It does not enforce ledger ancestry or authenticate the expected selection. The released commands enforce verdict and input freshness but do not bind this proof bundle. These are false acceptances under the amended contract. The experiment found no accepted behavioral regression in the new reply panel.

## Decision and replay

Keep this subset diagnostic. The next bounded experiment should test the [receipt contract](../../../.kiro/specs/solver-guided-reduction/design-proposal.md#what-travels-with-an-accepted-step) against these saved snapshots. Select the attempt before checking, bind its verified manifest to the verdict, and require the same selection at record and guard. A failed retry must invalidate the old selection. Require refusal without a ledger append and retain the valid repair. No wider language or production rollout follows from this result.

From the repository root set `TRIAL` to a new absolute directory under `~/.cache/lesscode` and run `bash docs/research/2026-12-14/sg38/run.sh`. This replays the amended protocol, including a separate stream directory. To verify the retained results offline, extract the archive to a fresh scratch directory, check `SHA256SUMS` inside the extracted sg38 directory and run [audit.py](sg38/audit.py) with that directory as its argument. Run the [stream audit](sg37/audit.py) on its `stream/sg37` subdirectory. The archive SHA-256 is `1e74fb90140c0c62e12391d2d7eadf892ff618bf83147c738127320faa73a7d8`.
