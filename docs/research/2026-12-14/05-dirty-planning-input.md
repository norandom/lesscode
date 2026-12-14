# R246 · Source identity in a dirty accounting plan

**The prototype issued a complete plan for two different versions of the
measurement source.** Its SMT classification identified the committed
helper. Its mutation receipt identified the working copy. Keep the
prototype gate at **revise**.

Written and executed on 2026-12-14 UTC. The two plan calls ran from
09:50:24 to 09:55:47. This exploratory comparison follows the control
specified in R245. Source repository at `6ccd5c6`.

## Question and method

[R245](04-accounting-recognition.md) exercised three clean baselines.
The [design](../../../.kiro/specs/solver-guided-reduction/design-proposal.md#what-the-plan-covers)
requires plan to reject a dirty planning input. If the private-layout
plan succeeds with its original SMT classification while its fault run
records the dirty helper's bytes, the prototype fails that requirement.
A refused dirty arm or an unrelated change in input would prevent that
conclusion.

The [replay](sg15/replay.sh) rebuilds the R245 prototype from its pinned
Rust specimen and applies the same private accounting patch in a disposable
Linux x86-64 Docker checkout. The [comparison](sg15/compare.sh) invokes
native step plan twice at the same commit, in distinct work directories,
with the same seven Rust source files, function selection, mutation pack,
nextest command and pinned Z3 preflight. Each plan has 900 seconds.
The second arm inserts one comment before the measure function. The
comment preserves Rust behavior and gives the measurement source a
distinct identity and line numbering.

Compare Git blob IDs within the classification and SHA-256 digests within
the fault receipt. Independently hash each arm's helper with both algorithms
before planning. Check the source maps, configuration, pack, and test
identities across arms. This exercises the Rust CLI, model and process
boundary. Shell constructs the specimen and Python audits the receipts.

## Evidence and decision

Both commands exited zero at specimen commit
`09e64e8b14c42be9dfa4bd845ba62887d2432d32`. The complete SMT objects
matched, including the seven blob IDs. The three source hashes reported
by mutation testing cover guard_run.rs, main.rs and measure.rs. Only the
last changed. The configuration, tests and pack retained their identities.

| Observation | Clean | Dirty |
| --- | --- | --- |
| SMT blob for measure.rs (prefix) | 782762b0 | 782762b0 |
| Working blob for measure.rs (prefix) | 782762b0 | 6bb81dfc |
| Mutation source SHA-256 (prefix) | 59724248 | dbbca108 |
| First recorded mutation in measure.rs (line) | 193 | 194 |
| Detected / surviving faults | 10 / 17 | 10 / 17 |

The comment shifted the mutation location by one line. The unchanged
fault counts alone would have missed the discrepancy. All 13 native
step regressions passed on the rebuilt prototype. The [archive](sg15/receipts.tar.xz)
contains both plans, run receipts, helper sources, diffs, independently
computed hashes, command logs and the regression summary. Extract it and
run `python3 sg15/verify.py <extracted-directory>/comparison` from this
report's directory to check the identities.

This finding covers one configured Rust source on the private layout at
plan time. It establishes a source-binding failure even with equivalent
behavior. It measures neither a change in behavior nor a reduction in
product code. Applying it to check, record, guard, other languages or
other input types requires separate evidence.

The next prototype should compare the selected input bytes with the
resolved base before launching mutation testing or issuing a plan.
Repeat the clean and dirty arms, then add an unrelated dirty file as a
scope control. A clean selected scope should still plan, and a mismatch
should identify the path. Broader input coverage remains open.
