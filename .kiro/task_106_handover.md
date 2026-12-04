# Handover: the owner's decisions of 2026-12-04, the push, and the endpoint guard on GLM 5.3

Written 2026-12-04, about 18:15 Europe/Berlin (work from about 10:25, the GLM run 17:27 to 18:02). Start
the next session from here. Before: [task_105](task_105_handover.md).

## The owner's decisions (menu, 2026-12-04)

1. Requirement 11, the endpoint guard: approved as proposed. It is now in
   [requirements.md](specs/model-seam/requirements.md) (Amendment 3), with its open points.
2. Paid calls to measure the spread of GLM 5.3: go, about 850.
3. The seam records the model name the endpoint reports (11.2): yes, in `Reply` and in every record line.
4. Push: yes. I first said 18 commits; it was 50, and the owner confirmed again after the correction.

## What was done

- `6ae0e9e`: Amendment 3 and `spec.json`. The plain-wording pass before the push found that
  `docs/report-set.md` (task 2.5) sent the reader to `step set` to check a set; the command that reads a set
  is `step set-pdf`. Corrected there, in the index, in an amendment to R212 and in `task_104_handover.md`.
- **Pushed** `bd77684..6ae0e9e` (51 commits) to `origin/main`.
- `c08eb24`: the real-endpoint gate preregistered (R1 to R4) before any call. `5b5614f`: the prototype's
  real mode. A free test of it against a closed port ran through all 41 measurements (scratchpad, not
  kept).
- **GLM 5.3 spread** (owner started Docker Desktop and the proxy): 796 calls, 2,061 s. R1 to R4 hold, R3
  at its limit. Recorded in [R214](../docs/research/2026-12-04/01-endpoint-guard-real-spread.md), with the
  gate's result, the index, a forward note in R213 and `spec.json`.

## Evidence

`D:\BuildArtifacts\lesscode\endpoint-guard\run4-glm\` (records of all 755 calls, `runs.jsonl`,
`summary.json`, `run.log`). Earlier runs as in task_105.

## Open with the owner

1. **The design of Requirement 11** may now be written; it needs the owner's approval before tasks. R214
   proposes three points for it: time as the median seconds per call; a floor for the tolerances of
   failures and waits; reference and spread taken again when the task set changes.
2. 11.2 (the reported name) is part of that design and its tasks.
3. From task_104: the look at the report-set PDFs (G8), then task 9.

## Current state

- `main` holds the records commit after the push; it is ahead of `origin/main` by the commits since
  `6ae0e9e` (push on the owner's word).
- No production code changed.
- The owner's proxy and Docker Desktop are left running as the owner started them.
- The PowerShell redirection of the prototype's standard error delivered nothing to `run.log` until the
  end, so a watch on it stayed silent; the records showed the progress. Use the records to watch a run.

## Storage

D: 81.3 GiB free at the start of the run (91.7 the day before; Docker Desktop's start is the likely
cause, not measured). `lesscode-cargo-test` 31.9 GiB, `D:\BuildArtifacts\lesscode` 6.2 GiB. Within limits.
