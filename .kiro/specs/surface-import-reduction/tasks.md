# Consolidate plain Python import handling

[Requirements](requirements.md), [design](design.md) and tasks approved.
Use the [checked step workflow](../../../docs/steps.md) with
separate commits for the declaration, any pins, the reduction and the evidence.

## 1. Establish the baseline and declare the step

- [x] **1.1** Record the exact approved base, available storage, tool versions
  and Kiro baseline. Work from a clean copy of the commit. Preserve existing
  evidence files in the original checkout. Use a fresh external work directory
  for fault results and isolated build output per worker. (Requirement 3)
- [x] **1.2** Build the locked `scripted_model` example in the Linux container.
  Confirm repeatable surface and regenerator cargo-nextest results. Run
  `deconvolute measure-scope` once for all six Rust files in the design.
  Trace the CLI, both callers of the decoder, alias writes and report output.
  Save the baseline production metrics. (Requirements 1–3)
- [x] **1.3** Run `step plan` with that joint file list and separate
  `native/tests/` paths. Check coverage of `scan_imports`, `imported_names`
  and callers. Compare timeouts with faults 17, 28, 29 and 48 from the
  [protection handover](../../task_135_handover.md) by fault identity.
  Commit a declaration naming the actual checked branch and base, with
  `scan_imports` in focus and `max_token_growth` set to zero. (Requirements 2–3)

## 2. Capture behavior before editing the scanner

[Baseline observations, replay and caller pins](behavior.md)

- [x] **2.1** Freeze all seven fixture groups from the [comparison table](design.md#comparison).
  Save the exact arguments, input files, raw output streams and exit codes.
  Confirm the expected markers and subsequent valid reads on the baseline.
  Compare each relative-import root separately. Run `surface check-syntax`
  on malformed importers as well as deriving their reports. Never execute
  the fixtures. (Requirement 1)
- [x] **2.2** Check whether report aggregation hides event order. If it does,
  assert the sequence directly in Rust and ensure the test command runs that
  assertion on both revisions. For relevant missed faults, commit tests
  separately and confirm each pin with `step pin`. Revisit protection if
  the refreshed plan exposes broader gaps. (Requirements 1, 3)

## 3. Reuse the decoder and compare results

[Candidate comparison](comparison.md)

- [x] **3.1** Replace only the plain import decoding loop with the approved
  `imported_names(node)` loop and update its documentation. Keep filtering,
  traversal, alias updates and serialization intact. Format and commit the
  production change separately. (Requirements 1–2)
- [x] **3.2** Replay the frozen cases at identical absolute paths. Require
  byte-identical stdout and stderr and equal exit codes for every pair.
  Rerun both suites and any added checks. Investigate any difference before
  continuing. (Requirements 1, 3)
- [x] **3.3** Repeat joint measurement and run the Kiro changed-file check
  against the base. Compare production lines, statements, decisions and
  tokens including all helpers and callers. Report test growth separately.
  Require a net reduction and no token growth. (Requirements 2–3)

## 4. Verify the committed result

- [x] **4.1** Require `step check` exit zero and inspect per-function fault
  outcomes, including timeouts. Record with `step record`, commit the verdict,
  evidence and ledger, then run `step guard` against the declared branch and
  committed revision. Require exit zero and explicit acceptance. The guard
  also exits zero for an undeclared branch. (Requirement 3)
- [x] **4.2** Review the diff inline, run the full Linux nextest suite and
  report any missing platform coverage. Document the temporary allocation,
  unresolved faults, evidence paths, storage cleanup and adoption decision
  still owed by the owner in the next handover. (Requirements 1–3)

[Fault results and receipt hashes](fault-evidence.md) cover both accepted
runs. The guard explicitly accepted `main` at `f237b90`. Inline review
confirmed the [comparison](comparison.md) still applies. The only later
test change writes the same permission mode in octal.

The Linux x86-64 container ran `tools/check_native.sh` with Rust 1.98.1
and nextest 0.9.143 at `f237b90`. All 685 selected tests passed. One
ignored run-page test needs an external record. There were no doctests.
Format and all-target Clippy passed. An earlier concurrent run timed out
in the branch push test. It passed in 202 seconds with the fault workers
stopped and the same 300-second limit. Hosted runners remain unchecked.

## Owner adoption

On 2026-12-13 the owner approved the plain Python import reduction at
`63c1fd7` on local `main` after reviewing the [comparison](comparison.md)
and [fault evidence](fault-evidence.md). The [verdict](verdict.json) for
`b8440a7` covers the same production code and tests. The four traversal
timeouts remain unresolved. The [step declaration](step.json) remains
active on `main`.
