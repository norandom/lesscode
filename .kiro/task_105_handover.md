# Handover: the endpoint guard's prototype gate (R203 → R213)

Written 2026-12-03, about 21:30 Europe/Berlin (work from 20:33). Start the next session from here.
Spec: [model-seam](specs/model-seam/), with two new files beside its approved ones:
[endpoint-guard-requirements.md](specs/model-seam/endpoint-guard-requirements.md) (Requirement 11,
**proposed, not approved**) and [endpoint-guard-gate.md](specs/model-seam/endpoint-guard-gate.md).
Record: [R213](../docs/research/2026-12-03/01-endpoint-guard-gate.md).

## Why this work

Report-set waits only on the owner (task_104). R203's amendment set the order: after report-set, the
guard gets its requirements and a prototype gate on a stand-in endpoint. R203 allows the proposal and the
gate, and no production work or paid call without the owner's go. None was made.

## What was done

- **Requirement 11 proposed** (`6724b54`): reference, short check before and after, counts of the run's
  calls, full measurement on movement, breach report, own exit code, verdict in every report. One change
  after the gate (11.7: the full measurement is pooled with the run's counts) and two open points.
- **Gate preregistered** before each run (`6724b54`, `b7a2474`, `75db937`): a stand-in endpoint with five
  changes (renamed, cut off, 30 % refused, ten times slower, weaker) and an exploratory slightly weaker
  one; tolerances from the spread of the unchanged stand-in, one-sided towards worse; G1 to G7.
- **Prototype** `docs/experiments/endpoint-guard/` (Rust; seam used as a library, unchanged; own
  workspace, seam's lock plus its package). Commits `01e756d` (design 0), `5a78923` (revision 1),
  `31dc53a` (run N).
- **Results** (20 guard runs per condition):
  - Design 0, a short check of five trials and a full measurement only when it moves: **rejected**.
    Refused 7 of 20, weaker 16 of 20 (targets 19). Everything else held.
  - Revision 1, the run's own counts as a second trigger and the decision pooled over 40 trials:
    **G1 to G7 hold**. 20 of 20 each, 0 false breaches, 1 full measurement started on the unchanged
    endpoint; slightly weaker caught 2 of 20.
  - Run N, revision 1 on a noisy base (per-task chances, 1 % refusals and cut-offs, jitter): G1 to G7
    hold, refused at exactly 19 of 20, 3 full measurements started on the unchanged endpoint, no false
    breach.
  - Gate assessed **proceed for the stand-in subset**.
- **Found:** the seam cannot see a renamed model. `Reply` and the call record hold the name sent; genai
  0.7.4 reads the reported one (`provider_model_iden`) and the seam drops it. Proposed 11.2.
- R203 has a forward note; the research index has R213.

## Evidence

`D:\BuildArtifacts\lesscode\endpoint-guard\` (0.006 GiB): `run1\` (design 0), `run2-r1\`, `run3-n\`, each
with `runs.jsonl`, `summary.json`, `run.log`, `records\`. Binary:
`D:\BuildArtifacts\lesscode-cargo-test\release\endpoint-guard-prototype.exe` (built from `31dc53a`).
Runs 1 and 2 reproduce at `5a78923` (the stand-in draws differently from `31dc53a` on). Command:
`endpoint-guard-prototype <out> [r1|n]`.

## Open with the owner

1. Requirement 11: approve, change or reject (open points listed in the file: optimiser 11.8, exit code
   5, the run's work must be of the integration point's own kind, a floor for tolerances).
2. A go for paid calls to measure GLM 5.3's spread (about 700 trials, about 850 calls) — the next gate.
3. Whether the seam may record the reported model name (11.2).
4. From task_104: the G8 look at the report-set PDFs, then tick task 9; push.

## Current state

- `main` ahead of `origin/main`; nothing pushed. Tracked tree clean after the records commit.
- No production code changed. The prototype is not in Dagger's source and not under the budgets.
- Mistake made and undone: a PowerShell .NET call with a relative path wrote an empty `main.rs` at the
  repository root (20:49); it was removed at once and never committed.
- No containers started.

## Storage

D: 91.7 GiB free. `lesscode-cargo-test` 31.9 GiB (the prototype's release build added about 0.8 GiB to
the shared lesscode directory), `D:\BuildArtifacts\lesscode` 6.2 GiB. Together under 40 GiB. No new
target directory.
