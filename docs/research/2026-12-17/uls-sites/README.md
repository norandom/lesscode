# Replay the static site review

Use the [frozen controls](protocol.md) from the checkout root in
Bash. No compiler, new grammar or live test is involved.

```bash
set -euo pipefail
export L=$PWD/docs/research/2026-12-16
r=$PWD/docs/research/2026-12-17
export P=$r/uls-receivers K=$r/uls-sites
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-sites-replay.XXXXXX")
for d in "$K" "$r"/uls-{discovery,witness} "$L"/uls-{b,c}; do (cd "$d"; sha256sum --quiet -c SHA256SUMS); done
mkdir -p "$W"/{cargo/registry,kit,discovery,witness}
cp "$K/check.py" "$W/kit/"
cd "$W"
for a in discovery witness; do tar xf "$r/uls-$a/records.tar.xz" -C "$a" records; done
tar xf "$L/uls-b/sources.tar.xz"
tar xf "$L/uls-c/inputs.tar.xz"
sha256sum --quiet -c "$L/uls-c/inputs.sha256"
K="$W/kit" bash "$P/run.sh" timeout 30 python3 -IB /kit/check.py | diff -u "$K/check.txt" -
```

All JavaScript comparisons use verified ASCII text. The archived
source spans have one-based lines and zero-based columns. The printed
probe offsets are zero-based. Inspect discrepancies before removing
inactive disposable inputs.
