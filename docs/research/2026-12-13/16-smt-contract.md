# R238 · The SG12 guard cannot accept the normal evidence commit

Written 2026-12-13 UTC. Completed exploratory inline review of
[R237](15-native-step-smt.md) at 9f2fbd5. Archive checks ran between
18:22:37 and 18:22:56 UTC. No new solver trial. See the
[proposed disposition](../../../.kiro/specs/solver-guided-reduction/design-proposal.md#smt-evidence-review)
and [requirements 1–3 and 5.1](../../../.kiro/specs/solver-guided-reduction/requirements.md).

## Decision and disproof

Keep **revise**. The hypothesis was that an accepted SG12 result could
follow the [documented record and push sequence](../../steps.md) on a
clean checkout. A committed bundle accepted by the unchanged patched
guard at the new tip would disprove this finding.

The [control script](sg12/controls.sh) calls guard before committing the
bundle. It then advances by an empty commit and records a
[stale revision refusal](sg12/evidence/controls.log). The
[patch](sg12/native.patch) compares the verdict revision directly with
the judged commit before reading local proof files. Committing evidence
also changes that ID. This last case follows from code inspection. The
original control did not commit evidence. Preserve its refusal as a
negative test alongside a new positive case.

## Coverage and limits

| Boundary | Evidence and remaining gap |
| --- | --- |
| Rust step planner and guard | Compare schedule, eligible and verify in the patch. A different selected operation can share the same baseline blob. The patch also treats only step/trial as required when its declaration disappears. |
| Rust record and ledger | [accepted](../../../native/src/step/record.rs) calls [standing](../../../native/src/step/guard.rs), then reopens the verdict. [Existing tests](../../../native/tests/step_guard.rs) distinguish disk and committed verdicts. They do not establish that the appended bytes were validated. No concurrent mutation trial ran. |
| Rust model, shell observer and Z3 | [SG11](sg11/criterion.sh) builds the two copies and [driver inputs](sg11/check.rs). The Int projection in the patch applies beyond these inputs. Compatibility with other report shapes remains unverified. |
| Git, JSON and CI | A local trial directory supplies the plan and proofs. No clean-machine transfer, trusted CI registration, hosted platform, installer or other target language was tested. |

## Archive check

Use [outputs.sha256](sg12/evidence/outputs.sha256) as an inventory of
96 distinct paths. Split the repair and rounding receipt streams into
six JSON objects each. Match each result's original bytes against its
result digest, its target digest against the corresponding target row
and its count against four raised to the history length.

For each repair length concatenate the recorded lowercase hex digests
of result.json, comparison query and answer, census query and answer,
then base and edit reports in patch order. SHA-256 of those ASCII bytes
matched all six [verdict](sg12/evidence/repair-verdict.json) bindings.
The raw plan and verdict hashes matched their references. The
[ledger](sg12/evidence/saved-ledger) agreed on base, revision and the
whole SMT binding. This checks internal consistency using retained
hashes. The original trial files were removed. It cannot establish
artifact availability, authenticity or fresh model fidelity.

Keep the same Rust case for the next positive and negative controls.
No new compression measurement, adoption, production change or approval.
