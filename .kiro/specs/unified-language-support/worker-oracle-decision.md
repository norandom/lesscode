# Group R · Java adverse state within the two-worker gate

**2026-12-19 · [R432](prototype-gate.md#java-prediction) passed the combined prototype gate.**
Production R may proceed. Release qualification remains separate.

**A approved on 657c702c · 2026-12-19.** The [amendment](../../../docs/research/2026-12-19/uls-java-prediction/protocol.md)
applies only to further Java evaluations within the original allowance.
The first evaluation remains a failed prediction.

**Proposed on 052adb0a.** Keep the [approved follow-up](integrated-route-decision.md)
and [whole release matrix](release-closure.md). The frozen prototype
planned all five original scopes. Python, JavaScript and Rust completed
protected replay. Both corrected workers now verify the project loads.
Mocha reported three failures and exit 3 for the selected TypeScript
omission. [R431](../../../docs/research/2026-12-19/16-worker-proof.md)
completed TypeScript protection and fresh replay on its second evaluation.
Java is the only remaining prototype history. The four-hour window ends
on 2026-12-19 at 22:46:54 CET.

## Why the Java run stopped

All 52 named JUnit tests passed on the unchanged class and missed
the sentinel fault. Both class locations and hashes were verified.
The original queue reported one item, the separate alternate receiver
reported zero, and the faulty queue reported five. Each then raised
NullPointerException and returned the same size as before the exception.
The [registered control](../../../docs/research/2026-12-19/uls-worker-proof/protocol.md)
predicted zero for the faulty queue. That prediction was false.
Java evaluation one is closed. No result from it can count as a
protected history.

The capacity is five. The original source at lines 62–98 initializes
both indices to zero and the full flag to false. The specific fault
at line 246 skips the store and the increment. The indices are still
equal at line 252, which sets the full flag. Lines 159–168 then
report capacity. The null check at line 238 throws before any write.
By contrast, the alternate receiver returns before changing the flag.
It really does report zero. A missing write cannot be modeled here
as an empty queue.

## Single decision

**A · Recommended.** Keep the normal oracle at one, the alternate at
zero and the regression requiring one. Correct only the Java negative
prediction to five before and after the exception. Require the exact
same failing source, input, class path, worker, ordinary mutations and
first difference. A pass requires the regression to reject the fault,
followed by full fresh replay. Use the existing remaining allowance,
at most two more Java evaluations before the original four-hour
deadline. Preserve the failed prediction. No reset, relaxed comparisons,
other project repetitions or dependency changes.

**B · Hold.** Keep the current prediction and leave the major release
blocked. Changing the injected code to make the earlier prediction
true would replace the adversarial example. Reject that approach.

The approved task plan remains in force. Both real histories and all
previous gates must pass before production. Release remains a separate
decision after installed qualification.
