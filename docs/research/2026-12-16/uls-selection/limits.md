# Test selection · First freeze · 2026-12-16 UTC

Start 20:17 UTC. Finish execution by 20:47. Follow
[R305](../16-executed-tests-and-modules.md) and the
[gate](../../../../.kiro/specs/unified-language-support/prototype-gate.md#executed-tests-and-modules--2026-12-16).
Compare two bounded alternatives with the earlier output glob. Keep
the original TypeScript source slices, fault and legitimate regression.
Require both stale files to be excluded, a newly added test to run, a
missing output to block the check and restoration to be repeatable.
Use independent evidence of what ran. A silent omission disqualifies
an approach even if all the executed tests passed.

Limit disposable storage to 2 GiB and each offline container to six
CPUs and 6 GiB memory. Use at most two workers per check, 16 checks
of 360 seconds each, 24 independent builds and 48 direct test commands
of 60 seconds each, 600 observed calls and 1,000 project files per
tree. One documented correction per setup failure. No semantic retries.
Freeze the complete schedule before execution. Stop and diagnose a
false acceptance before expanding the mechanism. Never record a
faulty or incomplete attempt.

Seek to remove both manual directory inspection and a permanent
runtime hook from routine test selection. Limit each proposed runner
change to 35 physical lines, the active new study code to 450 lines
including the runners. Count reused support and generated costs
separately. No product edits, new dependencies or approvals.
