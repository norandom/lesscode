# Replay static discovery

Use the [limits](protocol.md), Linux image and offline prerequisites
from [R320](../uls-snapshot/README.md). From the repository root in
Bash run an archive audit without a compiler or project runtime.

```bash
set -euo pipefail
export L=$PWD/docs/research/2026-12-16
r=$PWD/docs/research/2026-12-17
export P=$r/uls-receivers G=$r/uls-grammar E=$r/uls-entry K=$r/uls-discovery
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-discovery-audit.XXXXXX")
mkdir -p "$W"/{kit,cargo/registry}
(cd "$K" && sha256sum --quiet -c SHA256SUMS)
tar xf "$K/records.tar.xz" -C "$W"
cp "$K/audit.py" "$W/kit/"
trial(){ K="$W/kit" bash "$P/run.sh" "$@"; }
trial python3 -Bu /kit/audit.py | diff -u "$K/audit.txt" -
```

For a live comparison use a separate empty W. The original build
failed because a pack error could not convert to String. Apply the
recorded conversion before compiling. Check times separately from
the results. Preserve different results and verify ownership and
inactivity before cleanup.

```bash
export NODE=$HOME/.nvm/versions/node/v24.22.1/bin/node
bash "$K/setup.sh"
bash "$K/wire.sh"
(cd "$W" && sha256sum --quiet -c "$K/build.sha256")
bash "$K/correction.sh"
cp "$K/"*.py "$W/kit/"
(cd "$W" && sha256sum --quiet -c "$K/corrected.sha256")
(cd "$r/uls-transfer" && sha256sum --quiet -c SHA256SUMS)
mkdir "$W/r322"
tar xf "$r/uls-transfer/records.tar.xz" -C "$W/r322" --wildcards 'records/*/base/manifest'
trial sh /kit/build.sh
trial timeout 125 python3 -Bu /kit/scan.py
trial sh /kit/test.sh
trial python3 -Bu /kit/audit.py
```
