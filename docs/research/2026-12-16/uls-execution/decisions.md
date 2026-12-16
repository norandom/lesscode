# Decisions during execution · 2026-12-16 UTC

## Clean replay · 20:10

The original faulty source again passed. All 40 observed suite
launches across base and step matched load and V8 paths. The selected
mutation totals were unchanged at 13 noticed, three unnoticed and
four other. C already localized the missing array comparison. No
record or guard. The worker input manifests contain no dist paths.
Continue only with the scheduled test identity controls.

## Extra passing test · 20:10

Reject native input identity as proof of the executed set. Both
candidate workers ran v4.test.js and retired.test.js in both opening
and closing calls. Each reported 20 passes. The second test file had
the same bytes at a distinct path. Both base workers ran only the
original. The clean and expanded verdicts are byte-identical. The
source, config and test digests and synchronized file lists agree.
All 20 candidate mutation outcomes were reused. The driver keys the
run to configured inputs and the test glob is expanded later by the
shell. This is a counterexample to inferring a test list from an
accepted verdict, without a change in observed fault counts. Stop
that inference. Keep the remaining controls as separate diagnostics.
