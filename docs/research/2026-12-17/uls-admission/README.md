# Replay the compiler and launcher controls

Use Bash from the repository root with the [pinned image](../uls-receivers/run.sh).
Check the project storage limits and allocate a fresh directory.
The [protocol](protocol.md) fixes the expected scope. No JavaScript
grammar package enters this trial.

```bash
set -euo pipefail
export K=$PWD/docs/research/2026-12-17/uls-admission L=$PWD/docs/research/2026-12-16
export P=$PWD/docs/research/2026-12-17/uls-receivers
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-crossing.XXXXXX")
mkdir -p "$W"/{kit,cargo/registry,tools,replay}
(cd "$K" && sha256sum --quiet -c SHA256SUMS)
trial(){ K="$W/kit" bash "$P/run.sh" "$@"; }
cp "$K/check.py" "$W/kit/"
tar xf "$K/results.tar.xz" -C "$W/replay"
trial sh -ec 'cd replay && python3 -B /kit/check.py' | diff -u "$K/audit.txt" -
```

The archive contains build manifests, compiler results, process logs,
streams and ordered events. The offline check verifies the recorded
outcomes. Rebuilding the compiler evidence requires the live run below.
Set NODE to the absolute path of the original Linux x64 Node 24.22.1.
Only the pinned package download uses the network.

```bash
(cd "$W"
 tar xf "$L/uls-d/inputs.tar.xz"
 sha256sum --quiet -c "$L/uls-d/inputs.sha256"
 tar xf "$L/uls-a/inputs.tar.xz"
 cp "$NODE" tools/node
 bash "$L/uls-b/fetch.sh"
 grep -E 'tools/node$|deps/' "$L/uls-d/tools.sha256" | sha256sum --quiet -c -)
bash "$K/prepare.sh"
(cd "$W" && sha256sum --quiet -c "$K/freeze.sha256")
trial sh /kit/execute.sh > "$W/out.log" 2>&1
tail -6 "$W/out.log" | diff -u "$K/audit.txt" -
```

[Preparation](prepare.sh) expands the original run matrix and adds
the name-only edit. The [compiler check](bind.cjs) uses a virtual
second body in the checker. The [controller](execute.sh) runs both
negative controls after the real crossing. The [audit](check.py)
compares all five arms with independently derived observations.
