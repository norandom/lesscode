# Handover: the endpoint guard (model-seam group 9), tasks 9.1 to 9.6 implemented

Written 2026-12-05, about 10:06 Europe/Berlin (work from about 09:10). Start the next session from here.
Before: [task_107](task_107_handover.md). Carried out by an Opus subagent on the owner's word ("approved, use
opus sub agents for group 9 as a whole until 9.7"), in the foreground of that subagent, one commit per task.
No paid or live model call was made; every test uses the local stub endpoint.

## What was done, per task

| Task | Commit | What |
| --- | --- | --- |
| 9.1 | `95cb1b1` | `Reply.reported_model`; the record line gains `reported_model` and writes `seconds` to the millisecond; the reply of `call` carries the field (protocol stays 1); the stub can name a model of its own or none |
| 9.2 | `965b730` | `model/src/guard.rs`: `TrialCounts`, `Observed::from_record`, pooling, the six measures, the tolerance rule with its floor, the size rule, `moved`, `GuardVerdict` |
| 9.3 | `c461f6d` | `model/src/reference.rs`: the form `lesscode-endpoint-reference-1`, the fingerprint, reading with the tolerances computed again |
| 9.4 | `bf9f321` | `model/src/guard_run.rs` (adopt, begin, end, check) and `guard_report.rs` (lines, JSON, exit 5); the stub's scripted behaviour |
| 9.5 | `09b8225` | `guard adopt` and `guard check` in `model/src/guard_cli.rs` (a module of the binary) |
| 9.6 | `3a1ba4e` | `docs/model-endpoint.md` section 7; the report's wording; Dagger check green on this commit's tree |

## Evidence, by "Done when" clause

- 9.1 (`model/tests/`): `call.rs::the_name_the_endpoint_reports_is_in_the_reply_beside_the_name_sent`,
  `call.rs::a_reply_that_names_no_model_has_no_reported_name`,
  `record.rs::the_record_holds_the_reported_name_beside_the_name_sent_and_seconds_to_the_millisecond`,
  `call_command.rs::the_reply_of_call_carries_the_reported_name_when_the_endpoint_gave_one`,
  `receipt_fact.rs::a_reported_name_leaves_the_call_fact_of_a_receipt_as_it_was` (the core's launcher
  over the real binary gives the same call fact with or without a reported name; the native receipt
  tests are unchanged and ran in the Dagger run).
- 9.2 (unit tests in `guard.rs`): `the_tolerance_is_the_largest_distance_in_the_spread_plus_one_trial_or_a_tenth`,
  `the_failure_shares_have_a_floor_of_two_trials_at_each_size`,
  `a_better_endpoint_is_no_breach_and_a_worse_one_names_what_moved`, `the_median_of_odd_even_and_no_calls`,
  `a_run_of_33_trials_is_held_against_the_tolerances_for_20`, `counts_below_five_trials_are_not_compared`,
  `a_reported_name_outside_the_reference_is_a_breach_at_once`,
  `a_record_line_without_a_reported_name_reads_as_not_reported`, plus the pooled reference and the
  trial collector. Parity, outside the repository and without calls: on GLM 5.3's recorded run 4
  (`D:\BuildArtifacts\lesscode\endpoint-guard\run4-glm`) the production code gives the pooled reference and
  all 18 tolerances of the prototype's revision 3 recheck (`run8-glm-recheck3`) to four decimals.
- 9.3 (unit tests in `reference.rs`): `a_written_file_reads_back_equal`,
  `each_part_of_the_fingerprint_changes_the_hash`, `a_file_with_altered_tolerances_is_refused`,
  `neither_the_host_nor_the_key_appears_in_the_file`, `what_differs_is_named`.
- 9.4 (`tests/guard.rs`): `replies_cut_off_lower_the_process`, `refused_requests_lower_the_process`,
  `a_weaker_model_lowers_the_process`, `a_slower_endpoint_lowers_the_process`,
  `another_reported_model_lowers_the_process_without_a_full_measurement`,
  `the_unchanged_stub_is_as_at_the_reference_without_a_full_measurement` (the stub saw 15 requests: 5
  before, 5 of the run, 5 after), `an_endpoint_that_changes_during_the_run_is_caught_by_the_check_after_it`,
  `one_failed_trial_in_40_is_no_breach`, `a_changed_task_set_and_a_missing_file_give_no_valid_reference`;
  each asserts the run's results returned and marked. Adoption:
  `adopting_measures_the_spread_one_call_at_a_time_and_gives_a_reference_begin_accepts`,
  `adopting_stops_at_the_call_limit`,
  `no_reference_when_a_measurement_had_more_than_a_fifth_of_its_trials_not_run`,
  `no_reference_when_two_model_names_were_reported`.
- 9.5 (`tests/guard_command.rs`): `adopt_writes_the_reference_file_and_nothing_else_and_check_accepts_it`,
  `check_ends_with_0_as_at_the_reference_and_with_5_when_the_endpoint_lowered_the_process`,
  `check_takes_the_counts_and_the_record_of_a_run_already_made`,
  `no_valid_reference_ends_with_5_and_says_how_to_adopt`,
  `adopt_ends_with_3_when_the_endpoint_cannot_be_measured_and_writes_no_file`,
  `a_command_line_an_endpoint_file_or_a_reference_file_that_cannot_be_used_ends_with_2`.
- 9.6: the commands of the new section were run by hand against the test stub (a scratch program in the
  session's scratchpad that serves `model/tests/stub_endpoint`): adopt (720 calls, 5 s), check on the
  unchanged stub (exit 0), on a slow, a renamed and a weaker stub (exit 5), without a reference (exit 5),
  and with the counts and record of a run made through `call --record` (exit 0). Humanizer pass done.
  Budgets: 20 of 20 files within the default ceilings. Dagger: `dagger call evidence` and `check`
  (native Windows CLI 0.21.12 against Docker Desktop, through `D:\Source\PowerShell\scripts\Invoke-Dagger.ps1`)
  on an export of the staged tree `4a3c416` (`git archive` with `core.autocrlf=false`, so the two
  untracked files under `native/` that are not this group's stayed out), which is the tree of `3a1ba4e`:
  every step exit 0, `All native checks passed`, 679 s; model-test 124 of 124, the core's suite 662 passed and
  1 skipped, model-budgets 20 of 20. Evidence: `D:\BuildArtifacts\lesscode\native-evidence-model-seam-9.6`.

Last local suite: `cargo nextest run` on `model/`, 124 tests, 124 passed, 0 skipped (13.2 s); the guide
optimiser's 3 tests pass; clippy with warnings denied and `cargo fmt --check` clean on both crates.

## Choices the design left open

1. **No name versus the name sent.** genai 0.7.4 puts the name sent into `provider_model_iden` when the
   response names none, so the client also keeps the response as it came (`with_capture_raw_body`, not sent)
   and reports a name only when the response has a `model` field. Side effect: the detail of an unreadable
   reply may now include the response body, cut to 300 characters as before.
2. **`calls` equals `answered`.** Both count the answered calls of the record, as `measure` counts calls and
   as the prototype did; the design's two fields are kept.
3. **Tolerances at 20 trials** come from the ten measurements after the reference measurement (as the gated
   prototype did); the file still stores all eleven, the first one first.
4. **The fingerprint** also stores a hash of the tasks alone (`task_set_hash`), so a mismatch can say "the
   task set changed" apart from the check, repairs, model, style, level and host. Line ends of the requests
   count as LF. The task set's name (a path for `--task-set`) is not part of it.
5. **Reading a reference** also refuses a stated reference that does not follow from the spread, besides
   stated tolerances; numbers compare to rounding (1e-9).
6. **`Caller`** is a struct (endpoint, limits, notice, a line sink for adoption progress); `begin` takes no
   separate endpoint; `adopt` keeps its `records` and `max_calls` parameters. No call past the call limit is
   made: the limit refuses the call, and adopt reports the measurement it stopped in.
7. **Records:** adopt writes `adopt-NN-TT.jsonl` into `--records DIR` (an earlier file of that name is
   replaced) or into a temporary directory that is removed; the guard's own short and full measurements use
   temporary files that are removed.
8. **`check(reference, caller, point, run)`** in the library makes one short check for a run already made or
   none, as the command does; `begin`/`end` make the two.
9. **GuardReport** also holds the point and the reference used, for its lines and JSON. JSON gives every
   measurement with each measure's value, reference, tolerance, limit and whether it moved; infinite values
   are written as "infinite".
10. **The guard's exit code** is `EXIT_GUARD = 5` in `protocol.rs`, beside the others.
11. **Command line:** `--endpoint-env` is optional as in the other commands (default endpoint file); `--point`
    is required and must be a name, not a path; `--run-counts` accepts any JSON with the four counts (the
    file of `measure --out` works); a run record that is not a file is a usage error (exit 2); an adoption
    whose records cannot be written ends with 2, the other refusals with 3. The commands live in
    `guard_cli.rs`, a module of the binary, so `main.rs` stays within its budget; `guard_report.rs` is split
    from `guard_run.rs` for the same reason.
12. **Point name:** a reference file of another point is "no valid reference".
13. **Tests:** the decision tests hold a scripted reference of the unchanged stub (`write_reference` in the
    stub module) whose time tolerance is wide (4.1), because a stub call takes about 3 ms and the record
    rounds to the millisecond, so a reference adopted on the stub moves in time by chance. The adoption tests
    adopt for real and assert only that the reference is accepted (the verdict on the stub was "as at the
    reference" in three probe runs). The built-in set's passing answers moved from `tests/measure.rs` to
    `tests/stub_endpoint/built_in.rs`.
14. **The guide optimiser** (`tools/guide-optimizer`) states `reported_model: None` in its two scripted
    replies, so the pipeline still builds it. The frozen spike under `docs/experiments/model-simplification/`
    constructs a `Reply` too and would not build against the seam now; it was left as it is (frozen evidence,
    outside the pipeline).

## Current state

- 9.1 to 9.6 committed on `main`, not pushed (push on the owner's word). 9.7 is open.
- Requirement 11 except 11.8 (deferred) has code and tests; 11.12 (the verdict in every report) is met by
  `GuardReport::json` and `guard check --out`; showing it on a page belongs to `report-set`.
- The research entry of group 9 is due with 9.7 (the group's result); none was written for 9.1 to 9.6.

## Next

**Task 9.7 needs the owner's word: about 800 paid calls** (`guard adopt` against the owner's proxy with the
built-in set, then `guard check` twice; on GLM 5.3 an adoption took 796 calls and 34 minutes). Then the
research entry and the group's handover. A check that reports a breach on the unchanged endpoint is a
finding and goes back to the design.

## Addendum, 2026-12-05 about 11:00: task 9.7 done

The owner said "go for 9.7 when 9.6 is done". Run in the foreground of the main session, binary from
`7f5eccd`:

- `guard adopt` on GLM 5.3 (built-in task set): 41 measurements, 764 calls, 10:16 to 10:48, exit 0. The
  reference is `.lesscode/endpoint/built-in.json`, committed.
- `guard check` twice: "endpoint as at the reference", exit 0, 6 and 5 calls. 775 paid calls in all.
- Tolerances at 40 trials: first-reply share 0.064, share not run 0.05, median time 0.21 (R215: 0.064,
  0.05, 0.24).
- Evidence: `D:\BuildArtifacts\lesscode\endpoint-guard\run11-adopt\` and `run12-check\`. Entry:
  [R216](../docs/research/2026-12-05/01-endpoint-guard-live-adoption.md).
- Not shown: a changed real endpoint; the full measurement after a suspicious short check on the real
  endpoint; `guard check` with a run's counts on the real endpoint.

Group 9 is done. Open in the seam: 11.8 (deferred) and the guard inside an integration point. Commits
since `871a778` are not pushed. Before the next heavy build: the cargo directory was at 38.1 GiB of 40.

## Storage

Measured at the start: D: 81.4 GiB free, `D:\BuildArtifacts\lesscode-cargo-test` 31.9 GiB. At the end: D:
75.6 GiB free, the cargo directory 38.1 GiB (the seam's test builds; two scratch packages built into it were
removed with `cargo clean -p`, 0.47 GiB). Both limits held (at least 50 GiB free, at most 40 GiB of caches),
but the cargo directory is close to its limit. Retained evidence: the Dagger evidence, 0.47 MiB. No other
directory was created; the scratch programs and the export lived in the session's scratchpad.
