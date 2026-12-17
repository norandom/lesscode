# Replay the five comparisons

Follow the [limits](protocol.md) and [input provenance](../../2026-12-16/uls-c/README.md).
Use Bash at the repository root with the pinned Linux Docker image.
The audit reads the command records and diagnostics. It does not
execute any tests.

```bash
set -euo pipefail
export L=$PWD/docs/research/2026-12-16
r=$PWD/docs/research/2026-12-17
export P=$r/uls-receivers B=$r/uls-binding K=$r/uls-transfer
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-transfer-audit.XXXXXX")
(cd "$K" && sha256sum --quiet -c SHA256SUMS)
mkdir -p "$W"/{cargo/registry,kit}
tar xf "$K/records.tar.xz" -C "$W"
cp "$K/audit.py" "$W/kit/"
K="$W/kit" bash "$P/run.sh" python3 -Bu /kit/audit.py | diff -u "$K/audit.txt" -
```

For a new run set W to a separate empty directory. Use the same
verified Node, local Temurin image and offline pytest wheels. The
setup retrieves the locked npm packages and the four test jars.

```bash
for dir in uls-{a,b,c}; do (cd "$L/$dir" && sha256sum --quiet -c SHA256SUMS); done
cd "$W"
tar xf "$L/uls-a/inputs.tar.xz"
tar xf "$L/uls-b/sources.tar.xz"
tar xf "$L/uls-c/inputs.tar.xz"
sha256sum --quiet -c "$L/uls-c/inputs.sha256"
bash "$K/tools.sh"
cp "$K/compare.py" "$L/uls-c/runner.sh" kit/
sha256sum --quiet -c "$K/nextest.sha256"
sha256sum --quiet -c "$K/live.sha256"
K="$W/kit" bash "$P/run.sh" timeout 550 python3 -Bu /kit/compare.py > live.txt
```

Only for the recorded TS2722 setup failure run
`bash "$K/correction.sh"` then run the same container with
`timeout 45 python3 -Bu /kit/corrected.py` and append to live.txt.
Keep the first failed build. Compare the audit decisions separately
from timings. Preserve any discrepancy. Verify ownership and inactivity
before removing scratch.
