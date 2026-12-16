# Decisions during execution · 2026-12-16 UTC

## Normal controls and audit correction · 20:23

Both direct controls kept ten original tests, excluded the two
stale names and failed the new regression on the faulty revision.
The original source with that regression passed eleven tests.
The clean workers reproduced the same outcomes. Only v4.test.js
remained on disk in both stale scenarios.

The initial offline audit assumed two calls per failing worker.
R305 saw two. Here one clean worker attempted the new regression
twice and the other once. The [first run logic](../../../../native/src/adapters/driver/first_run.rs)
can cancel a pending retry once another retry has failed. A message
announcing a retry precedes the cancellation check. The next audit
assumed all reports contain retried, which is omitted when absent.
Keep both audit failures. Require the exact observed call count
predicted by each worker report, including actual retries, and two
calls with a closing pass on successful baselines. No experiment
was repeated and no test selection rule changed.

## Both policies · 20:26

The [normal comparison](normal.txt) accounts for all 175 calls.
Both list workers still had the extra file in each seeded scenario.
Neither executed it. Both policies ran the regression once it was
in source. The repaired revision passed eleven tests on each worker.
Proceed to the frozen omission control.

## Direct omission · 20:26

Both builds succeeded. With failure.test.js withheld, the clean
glob passed ten tests and returned zero. It has no expected list to
compare against the remaining outputs. Disqualify it for completeness.
The list exited 2 naming the missing file. The scheduled worker
checks can independently test the consequence for an ordinary verdict.

## Worker omission · 20:27

The clean verdict is byte-identical to the eleven-pass verdict.
All four candidate baseline launches ran ten tests with the regression
missing. List stopped three candidate calls before Node and refused
the check. Both receipts still include 20 reused rows. The list
diagnostic and exit 2 distinguish this from a failed assertion.
Proceed only with restoration and the separate wrong-content control.

## Restoration and clean substitution · 20:28

Both workers under each policy passed eleven tests after restoration.
The direct clean substitution then passed twenty on faulty source.
Moving aside the old directory cannot protect the replacement
between build and test. The regression path contained a second v4
suite. Check the same control independently on list.

## List substitution · 20:28

List also passed twenty with the duplicate contents. Both paths
exist and both name the same bytes. Disqualify path checks alone
for content identity. End execution. These are direct controls only.
No substitution was run through the native command.
