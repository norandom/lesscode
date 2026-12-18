# R343 · Earlier outcome comparison on the Java queue

**Revise.** An isolated probe compared operation outcomes with the
archived independent reference before reading the queue. Both
wraparound edits produced an unexpected
ArrayIndexOutOfBoundsException in the first case. The reference
completed all four cases. A null error with and without a prior
write still required and passed a state read.

H-ULS-261 · [Frozen protocol](uls-outcome/protocol.md) at f5fff24c.
Owner approved the [one A–D bundle](../../../.kiro/specs/unified-language-support/remaining-work.md#post-error-observation).
Written and executed 2026-12-18 UTC.

## Inputs and result

The [probe](uls-outcome/probe.py) cloned the archived R341 Java
history and used its reference string. It compiled the original
source and two edits at the recorded lines 248–249 with the pinned
offline JDK. [Raw output](uls-outcome/probe.txt) and
[structured results](uls-outcome/probe.json) preserve the outcomes.
The first attempt could not locate the JDK. One apparatus correction
used its existing absolute path. The corrected probe completed.

| Source | Outcome before state read | Result |
| --- | --- | --- |
| Original | All four outcomes matched | State matched after the expected null error |
| Changed wrap condition at 248 | Unexpected array index exception in case 0 | Difference confirmed before state read |
| Removed reset at 249 | Unexpected array index exception in case 0 | Difference confirmed before state read |
| Original, prior write then null | Expected null error | State read showed A was removed |

The three corrected commands each finished in about one second
including compilation. The pinned container used two CPUs and 2 GiB.
The original 15 second mutation deadline was unchanged.

## Boundary of the result

The edit bytes do not match the hashes of the two archived mutation
receipts. That comparison stops the claim that these are the exact
native generated mutants. The archived worker instruments source
and tests, while this direct probe compiles a minimal class against
the committed source. The result supports the proposed ordering of
outcome and state observations. It does not reclassify either R341
timeout, show a native receipt, or qualify publication.

The earlier [reader comparison](11-replay-readers.md) already
preserved all 30 publication decisions. R343 made no new
publication. The equal reply crossing and four other languages
retain their R341 results. A fresh native run would need to bind
the amended generator, observer, plan, test and policy to exact
mutant bytes, then repeat the crossing and reader controls.
A synthetic no-difference stall remains untested. Keep the affected
claim open under 6.3. No installed qualification or phase approval.

## Dated amendment · 2026-12-18 at 10:57 UTC

[R344](13-exact-java-mutations.md) identified CRLF normalization in
this probe. Byte-preserving edits reproduce both archived mutation
hashes and the same early exception outcomes. The earlier mismatch
remains in this report as evidence of the apparatus error. Its claim
that the edited source represented different mutations is withdrawn.
Both original timeout receipts and the native publication gap remain.
