# R407 · Shared relative paths fit the limits with identical CLI results

- Written 2026-12-18 CET. Local comparison ran from 19:34:14 to 19:36:16
- Status is revise for [Group A](../../../.kiro/specs/unified-language-support/prototype-gate.md#production-group-gates)
- Preregistered [H-ULS-335](uls-scope-limits/protocol.md) follows [R405](74-required-js-review.md)

## Decision

The shared relative-path lookup and separated syntax checks clear
both R405 budget failures. Keep this selector as the candidate for
platform verification. The results do not authorize production adoption.

## Hypothesis and falsification

R405 duplicated the relative lookup in inventory and command checks.
Share it and separate gap classification, bin identity and site
collection into bounded functions. Require unchanged statuses,
environments and output bytes on the frozen 60 commands, the full
registered budgets, no new dependency, at most 60 additional formatted
lines and all required Linux evidence. Reject a changed decision or a
limit breach. Missing evidence withholds the affected claim.

## Inputs and evidence

Use the [complete delta](uls-scope-limits/revised.diff.xz) from 85261a25.
The [replay](uls-scope-limits/README.md) freezes the same upstream archives,
licenses, tools and real project inputs as R405, excluding working edits.
The [comparison](uls-scope-limits/compare.py) matched all 60 commands and
both output streams byte for byte, including negative decisions.
The [second archive](uls-scope-limits/evidence.tar.xz) retains native
budget and CLI evidence. The checker reported 144 within budget,
seven existing dispositions, no missing, unlisted or exceeded files.
The longest functions fell from 848 to 443 syntax leaves in entry.rs
and from 862 to 479 in inventory.rs. The 560 limit is unchanged.

## Cost and limits

The nine-file disposable diff adds 502 and removes three lines against
the clean native tree. The two modules occupy 417 formatted lines in
total, 28 more than R405. The dev executable is 38,391,192 bytes,
2,264 bytes above R405. The same 35-line experimental rule pack and
pinned grammar are included. The comparison archive is 60,128 bytes.
Only one static measurement and one CLI batch were needed.
The release still requires actual platform, migration and SG56 evidence,
an independently reviewed production scope and all downstream gates.
No production source was changed.

## Linux evidence and COBESY check

The [second Dagger log](uls-scope-limits/dagger.txt.xz) covers
19:45:12–19:59:12 CET. The native suite passed all 740 executed tests,
including all four R405 failures. It skipped 31. Doctests found zero
examples. SG56's installation, reviewed suites and first fault passed.
The installed literal and two repairs test was still active after
540 seconds. The 25-minute overall experiment window included waiting
for the first Dagger run to release its shared target. Its deadline
stopped the second command with exit 143. The test itself returned no
verdict. The export, publication matrix and enforcement remain unverified.
Keep the time limit and the failure to qualify visible. The older hosted
green revision 177b3003 predates this candidate. No hosted candidate
result was available.
