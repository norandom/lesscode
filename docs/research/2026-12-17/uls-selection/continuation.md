# Worker log comparison amendment

2026-12-17, 15:53 UTC. The [interruption](interrupted.tar.xz)
followed the protected refusal. The inherited reader compared the
full void reason to R314. Worker two stopped at its first failed
baseline. Its filename ended in w2-1.log where the older run named
w2-2.log. The [driver](../../../../native/src/adapters/driver/first_run.rs)
can skip a retry once another retry fails. Both workers stopped
on the regression and worker one retried. Preserve the difference.

Use [worker.py](worker.py) only on that void reason. Require the
two stopped workers, zero candidate mutations, at least one retry,
the exact filenames from their receipts, identical failure and 41
passes in every log. Keep the remaining reason and all other checks
unchanged. No verdict change, new budget or repeated check. This
is the one controller correction. [Resume](resume.py) verifies the
saved refusal and completes its publication controls. Append the
frozen live.py loop from "for arm in controls" through the end,
dedented four spaces, with only repair and missing left in the loop.
The [hashes](continuation.sha256) identify the assembled files.
Fresh trials use the corrected comparison from the start.
