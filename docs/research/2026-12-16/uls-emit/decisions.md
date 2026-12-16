# Decisions during execution · 2026-12-16 UTC

## Direct evidence and first worker checks · 20:37

All four independent CLI references matched R306. In eight direct
controls the new compiler path produced the same expected JS digests
before intervention. An uncompiled but byte-identical old file, a
missing file and substituted contents each produced a distinct stop
with exit 2. Selection based on observed directory contents alone
would have no evidence of the missing compiler root.

The first four native stages excluded the stale passing duplicate
and stale regression, then refused the legitimate test on the faulty
revision. A preliminary audit read logs/silent/log before that
command had finished and stopped with FileNotFoundError. The
completed stage passed the same audit. Only audit closed stages.
There was no change to the experiment or retry of the native check.

## Worker preflight · 20:39

The [eight checks](preflight.txt) covered 111 wrapped calls. The
restored candidate passed eleven. The old matching file, missing
output and changed bytes stopped four, three and four candidate
calls respectively before any observed Node test. Both workers
stopped in each case. Old and missing still had twenty reused rows
each, early had none. None ran fresh mutations. Preserve the narrower
preflight result and challenge the execution claim separately.

## Direct change after preflight · 20:39

The runner compared the correct regression digest beginning 397872ef.
After replacement both paths held the suite beginning 09cd9bf7.
Twenty tests passed on the faulty revision. The check had finished
before Node read the file. Reject the inference from matched preflight
to actual execution. Use the independent worker control to determine
the ordinary verdict and actual loaded bytes. No change to the runner.

## Worker change after preflight · 20:40

Native accepted c17b36d. All four candidate baseline calls passed
twenty. All twenty candidate calls including the sixteen mutation
launches showed changed snapshots, the correct digest at preflight
and duplicate suite bytes at load with top-level execution. The
test path and successful comparison concealed a different suite.
Keep the ordinary acceptance as a counterexample. No publication.
Proceed only to the scheduled recovery and archive checks.

## Recovery and independent replay · 20:41

After removing the substitution, the two candidate workers again
failed the original assertion. The refusal matched added byte for
byte. The recovery receipt still had twenty reused mutation rows and
no fresh mutations. Restoring the original source again produced
eleven passes with the same verdict as fixed. Execution ended at
20:40:48 UTC. Archive extraction reproduced the audit. Altering the
manifest bytes, misreporting the loaded bytes and withholding the
corresponding V8 report each failed separately on a disposable copy.
A final audit reproduced the same transcript.
