# Replay the compensating edits

Use the [frozen protocol](protocol.md) and Bash at checkout root.
The archive contains both output streams, traces, manifests, exits,
command arguments and times. The independent audit requires Python
in the [offline image](../uls-receivers/run.sh).

```bash
set -euo pipefail
export L=$PWD/docs/research/2026-12-16
r=$PWD/docs/research/2026-12-17
export P=$r/uls-receivers K=$r/uls-crossing
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-crossing-replay.XXXXXX")
(cd "$K" && sha256sum --quiet -c SHA256SUMS)
mkdir -p "$W"/{kit,cargo/registry}
tar xf "$K/records.tar.xz" -C "$W"
cp "$K/audit.py" "$W/kit/"
trial(){ K="$W/kit" bash "$P/run.sh" "$@"; }
trial python3 -Bu /kit/audit.py | diff -u "$K/audit.txt" -
```

For a live comparison use a separate empty W, R320's retained core,
Node 24.22.1 and the locked compiler from R300. From the same shell
use the commands below. Expect different times. Inspect gaps before
interpreting the trace. Verify ownership and inactivity before cleanup.

```bash
cd "$W"
mkdir -p kit cargo/registry tools
tar xf "$L/uls-a/inputs.tar.xz"
bash "$L/uls-b/fetch.sh"
tar xf "$L/uls-d/inputs.tar.xz"
sha256sum --quiet -c "$L/uls-d/inputs.sha256"
cp "$HOME/.cache/lesscode/uls-snapshot-238-evidence/core" tools/
cp "$HOME/.nvm/versions/node/v24.22.1/bin/node" tools/
cp "$K"/*.py "$L/uls-d/probe.mjs" kit/
sha256sum --quiet -c "$K/inputs.sha256"
find tools/node_modules -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum | sha256sum | cmp - "$K/modules.sha256"
trial timeout 330 python3 -Bu /kit/cross.py > live.txt
trial python3 -Bu /kit/audit.py
```
