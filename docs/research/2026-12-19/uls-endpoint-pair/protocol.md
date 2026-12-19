# H-ULS-360 · Is an exact pair of independent artifacts sufficient?

Frozen 2026-12-19 CET for [D.1](../../../../.kiro/specs/unified-language-support/prototype-gate.md#production-group-gates)
and criteria 7.1–3, 9.3. [H-ULS-359](../uls-portable-replay/protocol.md)
stopped the clean combined compiler trial after its fourth build
timed out at 30 seconds. Preserve that result. No more compiler calls
in this trial. The native tree, executable, licenses and selector are
unchanged. This independent trial asks whether a reviewed **pair** of
already emitted artifacts can be checked without trusting a submitted
combined build. It cannot certify the failed build or a new release.

[R426](../11-integrated-candidate.md) archived a full independent
manifest for each arm. The current separate baseline, caller and
callee builds completed before the timeout. The source launcher and
its verbatim copy are the only caller changes. The TypeScript module
and its emit are the only callee changes. Reject any other change in
these builds before assembly. Require byte identity at every path in
all six R426 manifests, including the independent combined build.
Never use any file emitted by the timed-out job. Freeze the expected
pairs in a separate operator Git revision before execution.

Assemble the compensating pair in a disposable copy using the actual
launcher, real handler and both sources. Challenge the pair by swapping
only the handler, only the launcher and only the source. Require each
substitution to fail before execution even when the file is a known
artifact from another arm. Require the exact R426 command decisions
and 20 exact traces, four changed receives despite equal downstream
results, the bad namespace error, restored behavior, isolated syntax
and 19 suite passes in all arms, stale and missing refusal, no runtime
and omitted review controls. Keep the explicit structural limitations.

One pair assembly, 89 original non-build commands and six narrower
negatives, 30 seconds each, 270 seconds for the main sequence and
300 seconds cumulative. Two offline audits and one apparatus correction.
Stop on any wrong binding, unknown file, changed observation, failure
or timeout. Up to 15 minutes from staging, two CPUs, 2 GiB memory,
600 MiB scratch, 150 new executable lines, 2 MiB committed evidence.
No added runtime or dependency. This can only address the crossing
portion of the integrated gate. The five bounded fixtures, migration,
installed SG56 and all hosted jobs on the same native tree remain
independent requirements.
