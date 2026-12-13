# R236 · SMT refused an edit that passed the measure tests

Written 2026-12-13 UTC. Completed on Linux x86-64. The faulty step ran
16:59:36–17:10:50 UTC, repair 17:10:53–17:15:11, controls through 17:15:25.
[SG11](../../../.kiro/specs/solver-guided-reduction/sg11.md) frozen at
80c0aa2 after [R235](13-integer-fidelity.md). This resumes
[R232](10-attempted-requests.md) for [requirements 1–3](../../../.kiro/specs/solver-guided-reduction/requirements.md).

## Decision and disproof

The installed step check invoked the solver through a declared criterion.
Only that criterion refused the rounding edit. Restoring the original
threshold while keeping the shared counter passed every step check.
Use this case as a workflow regression. Keep **revise** for production.
A missing witness, wrong prediction, incorrect full difference set,
uncaught control or failure to accept the repair would defeat this claim.

## Replay

From the repository root with Docker, Git, curl and the pinned Linux
lesscode-core and cargo-nextest on PATH, use a fresh directory on the
build volume. The directory retains the checkout, build cache and receipts.

```sh
TRIAL="$HOME/.cache/lesscode/sg11-$(date +%s)" sh docs/research/2026-12-13/sg11/replay.sh
```

[Replay](sg11/replay.sh) assembles the commands used here. It fetches
locked dependencies and [pinned inputs](sg11/inputs.sha256) before offline
execution. Use the [R234 image](12-compiler-binding.md#frozen-inputs-and-method).
The recorded setup seeded a private registry from the local cache.
Offline compilation initially lacked genai. Fetching the locked model
dependencies resolved it. The replay fetches both locks from scratch.
Bookworm lacked GLIBC_2.39 for the installed binary. The [launcher](sg11/core)
uses an isolated Debian runtime. No system libraries changed. The [solver
preflight](sg11/preflight.sh) was checked during the trial and placed
before editing in the replay. The combined wrapper was syntax checked.
Its parts were run in stages, without a second cold build.

## Method

[Setup](sg11/setup.sh) uses the MIT-licensed 69d8764 snapshot with
model, native and the vocabulary. The [seven-file declaration](sg11/step.json)
covers the SG4 measure and guard callers, loop, repair and reporting.
Run the unchanged measure integration suite via nextest and allow the
native step to compare planted faults including callers. The [step](sg11/step.sh)
changes only measure.rs in disposable Git commits. Reuse its work directory
and create separate solver outputs per attempt. No live service.

The [criterion](sg11/criterion.sh) checks working sources against the
revision, then builds each arm with SG7's observer extended to retain the
full record. The [Rust driver](sg11/check.rs) uses SG5–7 extraction on
each version, generates targets, pins source, binary and solver, runs
2.5.1 bound-check and checks its receipts. The count projection includes
attempts under the supplied one-repair event contract. Compare predictions
to each compiled arm and require the solver difference IDs to equal the
full report differences including actual request order. No user formulas.
Budgets were 15 minutes per step, 240 seconds for the criterion and
60 seconds per length. Each step completed within budget.

## Evidence

| Step | Lengths 0, 1, 2, 3, 4, 5 in order | Verdict |
| --- | --- | --- |
| [Rounding](sg11/evidence/rounding-receipts.txt) | 0, 0, 4, 28, 148, 0 differences | [Refused](sg11/evidence/rounding-verdict.json) |
| [Repair](sg11/evidence/repair-receipts.txt) | All six UNSAT, zero differences | [Accepted](sg11/evidence/repair-verdict.json) |

Each attempt checked 2,730 predictions on 1,365 histories. The same 17
planted faults survived on both sides. The [first input](sg11/evidence/witness-2-inputs.json)
starts with a failed call. The [baseline](sg11/evidence/witness-2-base.json)
stops because one failure exceeds 20% of two. The [fault](sg11/evidence/witness-2-edit.json)
rounds the threshold up to one and sends a second request. Z3 also returned
300 and 0030. [All three replays](sg11/evidence/controls.log) matched the
original on repair. See [queries](sg11/evidence/witness-2.smt2), [recorded
hashes](sg11/evidence/outputs.sha256) and [controls](sg11/controls.sh).
Local executable and Git hashes can vary between builds.

Adding one to both model outputs left the [pair verdict](sg11/evidence/wrong-result.json)
at same. The [predictions](sg11/evidence/wrong-census.txt) were both one
and the [actual baseline](sg11/evidence/wrong-base.json) returned zero.
Per-arm validation refused the first row. Existing output and a missing
solver also stopped the driver. These controls ran directly on the driver.
Missing-file handling still gives a generic error.

## Limits and next decision

The repaired step counted 15,044 to 15,009 tokens across all seven files
including tests. [SG4](07-shared-trial-counter.md) measured the identical
production change separately. The shared counter adds a dependency on
guard. No adoption. SG11 adds 306 physical lines of research scripts,
declaration and Rust beyond reused apparatus. No release changes.

The hook is opt-in. The [criterion receipt](sg11/evidence/repair-criterion.json)
binds the command result to the revision but leaves solver details outside
the ledger. Reusing an output directory was rejected. Removing a criterion
or substituting a receipt at record time remains untested. This is one
known Rust loop on Linux. No general extraction, installer, other language,
input generation or platform claim. Inline review only.

Next carry the required check from plan to verdict and bind the actual
solver receipts through record and guard. Preserve the shared-error test.
See the [gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md).
