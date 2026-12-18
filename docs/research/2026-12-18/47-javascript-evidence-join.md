# R378 · Join changed JavaScript test scope to worker effects

- Written and executed: 2026-12-18 UTC
- Status: bounded partial evidence match; producer console output failed after artifacts
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#javascript-evidence-join)
- Hypothesis: [frozen protocol](uls-js-evidence-join/protocol.md)
- Type: preregistered

## Decision

The R377 added test changed the full-distribution snapshot: the frozen native lead command refused R348's old snapshot, then found one `enqueue` declaration and one changed-test lead with matching original source and test hashes. A scratch partial record joined that scope to R377's original and mutant Inspector events, keeping fifteen original calls, one selected mutant call and five open obligations. Five altered records were refused. The producer's final console summary failed on an undefined local variable after its record and controls were written; it was not rerun. These are bounded validated artifacts, not ordinary native publication. The feature gate remains **revise**.

## Hypothesis and falsification

The changed test bytes must invalidate the old native snapshot. A fresh partial scope should match the worker's original source and test bytes, while the mutant source and effects remain separate. A false complete claim, changed digest, erased mutant effect or mixed attempts must be refused.

## Frozen inputs and method

The SHA-pinned R347 yocto-queue 1.1.1 archive received the exact [R377 added test](uls-js-undefined-regression/added-test.js). One pre-run setup correction added the two newlines used in R377 so the test SHA-256 matched exactly. The frozen R346 lead binary matched the R348 recorded digest `d2b7e797…`. The [native run record](uls-js-evidence-join/runs.json) and [stale error](uls-js-evidence-join/stale.stderr) preserve the old-snapshot refusal and fresh output. The [fresh native result](uls-js-evidence-join/current.json) remains `complete=false`. The 76-line [scratch producer](uls-js-evidence-join/trial.py) joins that result to R377's pinned input hashes, Inspector event files, summary and AVA logs. Configuration names those artifacts, while source and test paths derive from the native declaration and lead.

## Evidence and results

The old snapshot exited 3 as `stale input`; the fresh native snapshot is `ecbef99b…`, with one `index.js` declaration, one `test.js` lead and exact changed test hash `59a474bb…`. The [record](uls-js-evidence-join/record.json) uses `uls-shared-v2` with partial status. It records fifteen observed original calls and the seven-test pass, one mutant call and the selected-test failure. It retains `native-incomplete`, `binding-unverified`, `current-attempt-unbound`, `mutant-native-unreviewed` and `effect-order-incomplete`. The [five altered-copy controls](uls-js-evidence-join/controls.json) were all refused before the script reached its final print. Read-only inspection verified the saved status, counts and five refusals. The [apparatus error](uls-js-evidence-join/run-error.txt) records the final `NameError`; the producer was not rerun or corrected within this trial.

## Limits and cost

The scratch helper is 4,575 bytes and the record 2,820 bytes. No existing product code or manual review was removed. The native lead binary is frozen research apparatus, not the current installed discovery command. The mutant had no fresh native scope run, so its native binding remains explicitly unreviewed. The validator regenerates from pinned artifacts; it is not an ordinary current-attempt reader. Scratch peaked at 108 KiB and was removed after evidence copying. There was no dependency install, build, target project command, production edit or push in this group.

## COBESY check

The stale refusal, exact fresh hashes, original/mutant split, five adverse refusals, producer print failure and open obligations are preserved. The claim is restricted to partial evidence transfer on these pinned JavaScript attempts.
