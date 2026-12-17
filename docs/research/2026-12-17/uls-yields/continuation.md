# Build and execution record · 2026-12-17 14:42 UTC

The [initial build](failed-build.txt) failed before the program
freeze. An insertion matched Ok(load) in both the validator and a
match arm. Removed the second insertion at line 59. This used the
single build setup correction. The [locked build](build.txt)
finished in the same isolated target. No further build.

The [controller](live.txt) stopped after four successful commands.
I staged R312's archive but omitted the separately pinned
[comparison](../uls-receivers/omission.json) from the prior directory.
The earlier SHA256SUMS already verified that file. Supply those exact
bytes before calling the pending controls. This was an additional
manual intervention during execution. Treat the unattended setup as
failed. Retain all time, build, command and cost limits.

The [continuation](continue.sh) reads completed outputs for plain,
original, single and challenges and invokes only pending commands.
Preserve the first four commands and streams. Keep the frozen
identity calculation, observed worker data, programs and oracle.
The scratch controller differs from the frozen one in its skip
condition only. Replay both audits with the frozen one.
