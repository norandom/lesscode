# Handover: the design of the endpoint guard (Requirement 11), written and waiting for approval

Written 2026-12-04, about 21:08 Europe/Berlin (work from about 20:10). Start the next session from here.
Before: [task_106](task_106_handover.md).

## The owner's decisions (menu, 2026-12-04 evening)

Seven design decisions, recorded at the end of [design.md](specs/model-seam/design.md): the median seconds
per call; a floor of two trials for the tolerances of failures; the guard as a library with
`guard adopt` and `guard check`, 11.2 included, the optimiser deferred; the full spread at adoption; a
fingerprint, with "no valid reference" on a mismatch; the reference file committed in the project; exit
code 5. Then: "ok, amend the design".

## What was done

- `250309d`: the decisions recorded.
- `a797b86`, `ce6f9d8`: revision 2 (decisions 1 and 2) preregistered and built. It **failed G5** on the
  plain stand-in (weaker model 17 of 20); the noisy stand-in and GLM 5.3's recorded run held.
- `a340b6e`, `bc90745`: revision 3 (the reference pooled over eleven measurements of 20 trials)
  preregistered and built. It passes every expectation.
- The design of Requirement 11 (design Amendment 13 and two sections at the end), on revision 3.
  [R215](../docs/research/2026-12-04/02-endpoint-guard-design-revisions.md), the gate's results, the
  index, `spec.json`, an amendment to R214.

## Evidence

`D:\BuildArtifacts\lesscode\endpoint-guard\`: `run5-glm-recheck`, `run6-r2`, `run7-n2` (revision 2),
`run8-glm-recheck3`, `run9-r3`, `run10-n3` (revision 3). No paid call was made.

## Open with the owner

1. **Approve, change or reject the design of Requirement 11.** No task exists before that.
2. **Criterion 11.1** says the reference is "one full measurement"; the design pools eleven. Reword 11.1
   or return to one measurement.
3. The commits since `6ae0e9e` are not pushed (push on the owner's word).
4. From task_104: the look at the report-set PDFs (G8), then task 9.

## Current state

- No production code changed. The prototype has the modes `r2`, `n2`, `r3`, `n3` and `recheck`.
- The record's seconds are rounded to a tenth; the design asks for milliseconds. Until then a median call
  time cannot be read from records of a fast endpoint.
- A heredoc with an apostrophe inside a `perl -e '...'` argument fails in the Bash tool here; use the
  Edit tool or a script file.

## Storage

D: 81.3 GiB free before the runs. The six new run directories are small (records of local calls).
Within limits.

## Added about 21:20: the owner approved the design

The owner answered "approved". The design is marked approved (design Amendment 13), criterion 11.1 is
reworded (requirements Amendment 4), and the tasks of Requirement 11 are generated as group 9 of
[tasks.md](specs/model-seam/tasks.md): 9.1 to 9.7, **not approved**. Open point 1 is now the approval of
those tasks; point 2 is settled. Task 9.7 makes about 800 paid calls and needs the owner's word of its own.
