# Replay the worker evidence comparison

Use Bash from the checkout root and the [pinned image](../uls-receivers/run.sh).
The [protocol](protocol.md) fixes scope. No compiler or test invocation
is necessary for the audit. It checks observed events against the
[R322](../uls-transfer/README.md) test results and counts every command.

```bash
set -euo pipefail
export L=$PWD/docs/research/2026-12-16
r=$PWD/docs/research/2026-12-17
export P=$r/uls-receivers B=$r/uls-binding U=$r/uls-transfer K=$r/uls-witness
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-witness-audit.XXXXXX")
(cd "$K"; sha256sum --quiet -c SHA256SUMS)
bash "$K/replay.sh" | diff -u "$K/audit.txt" -
```

The archive contains both output streams, commands in execution order,
the extra Rust setup attempt, previous regression logs, generated runner
filters, tool identities, per-process records and runner decisions.
The [audit rows](audit.txt) give target, UTC start, command count,
summed seconds and plain then observed regression seconds for original
and fault. Attempt IDs, processes, work paths and timings vary.

For a separate live comparison start with a new empty W. Supply
[R322 prerequisites](../uls-transfer/README.md). Run setup.sh and
prepare.sh with Bash. The recorded first stage used only watch.py,
watch.mjs, run.py and judge.py from this kit. Verify start.sha256 in W.
Use the same helper as in the other studies.

```bash
trial(){ K="$W/kit" bash "$P/run.sh" "$@"; }
trial timeout 1100 python3 -Bu /kit/run.py py ts js
```

Inspect STOP messages and the plain and observed results before
transfer. Check transfer.sha256 in W and use the same command with
java rs only after meeting the transfer gate. Only for the recorded
Rust flag incompatibility before any Rust test, run correction.sh
with Bash. Check corrected.sha256 and run the command with rs alone.
The audit expects this historical setup error. Never rerun completed
outcomes. Stop on discrepancies. Preserve logs and remove only verified
inactive scratch.
