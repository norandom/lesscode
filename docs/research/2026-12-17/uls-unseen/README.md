# Replay the held-out evaluation

Use Bash in the checkout root and the [pinned Linux image](../uls-receivers/run.sh).
The two archives contain selected files and the live records. The
audit checks the hashes, selector results, inserted bytes, state,
mutations, Git histories, local decisions and loaded module bytes.
It replays evidence offline without rebuilding the projects.

```bash
set -euo pipefail
export L=$PWD/docs/research/2026-12-16
r=$PWD/docs/research/2026-12-17
export P=$r/uls-receivers K=$r/uls-unseen
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-unseen-audit.XXXXXX")
(cd "$K" && sha256sum --quiet -c SHA256SUMS)
bash "$K/replay.sh" | diff -u "$K/audit.txt" -
```

## Historical live procedure

The [scope](inputs.md) and [protocol](protocol.md) give the frozen
controls and budgets. For a separate reproduction use the
[offline prerequisites](../uls-discovery/README.md) and the
[tool setup](../uls-transfer/tools.sh). The setup scripts obtain
pinned packages. Live tests run offline. Use the archived inputs.
The [extraction script](materialize.py) documents how the originals
from [these locations](origin.txt) with [these hashes](dist.sha256)
became fresh, ready and oracle. It expects unpacked roots under
W/raw without the outer tar directory. The TS, JS and Java sources
for tests and the selected published distributions are distinct.

```bash
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-unseen-live.XXXXXX")
export F=$r/uls-discovery G=$r/uls-grammar E=$r/uls-entry N=$r/uls-native
export D=$r/uls-receipt T=$r/uls-selection NODE=$HOME/.nvm/versions/node/v24.22.1/bin/node
export B=$r/uls-binding U=$r/uls-transfer
trial(){ K="$W/kit" bash "$P/run.sh" "$@"; }
mkdir -p "$W"/{kit,cargo/registry,tools}
bash "$K/prepare.sh"
bash "$F/wire.sh"
cp "$N/tests.sh" "$W/kit/test.sh"
(cd "$W" && sha256sum --quiet -c "$K/build.sha256")
bash "$K/correction.sh"
(cd "$W" && sha256sum --quiet -c "$K/corrected.sha256")
trial sh /kit/build.sh
trial sh /kit/test.sh
tar xf "$K/inputs.tar.xz" -C "$W"
(cd "$W" && sha256sum --quiet -c "$K/inputs.sha256")
cp "$K/"*.py "$K"/{runner.sh,trace.mjs} "$W/kit/"
trial python3 -Bu /kit/discover.py js ts py java rs
trial python3 -Bu /kit/compare.py js base equal fault repair
bash "$U/tools.sh"
(cd "$W" && sha256sum --quiet -c "$U/nextest.sha256")
trial env PYTHONPATH=/trial/tools/py python3 -Bu /kit/compare.py py base equal fault repair
for l in ts java rs; do
    trial python3 -Bu /kit/compare.py "$l" base equal fault repair
done
trial python3 -Bu /kit/publication.py js rs py ts java
trial python3 -Bu /kit/cross.py
```

The corrected build uses a borrowed pack digest. See
[the original error](compile-failure.txt). The live Python run
omitted PYTHONPATH on the first suite. Only for that exact failure
use `trial env PYTHONPATH=/trial/tools/py python3 -Bu /kit/pyfix.py py base equal fault repair`
to continue from the saved scan. The archived audit includes this
failure. The original boundary commands ran in the same container
during the Rust checks. The command log records actual order and
timings. The example runs them sequentially. Compare outcomes
separately from times and attempt IDs. Preserve different results.
Use a new archive destination when collecting another run. Before
removing isolated copies, verify ownership and inactivity.
