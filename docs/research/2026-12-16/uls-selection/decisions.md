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
