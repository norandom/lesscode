#!/usr/bin/env bash
# From the repository root with TRIAL set to a new absolute scratch path.
set -euo pipefail
day=docs/research/2026-12-14
s="$day/sg41"
d=${TRIAL:?}
container="$day/sg20/container.sh"
mkdir "$d"
mkdir -p "$d"/{results,calendar,verifier/src/bin,cargo}
tar xf "$s/receipts.tar.xz" -C "$d/results"
e="$d/results/sg41"
(cd "$e" && sha256sum --quiet -c SHA256SUMS)
sha256sum --quiet -c "$e/harness.sha256"
cp "$day/sg22/Cargo.lock.example" "$d/verifier/Cargo.lock"
sed -n '/^\[package\]/,/^TOML$/{ /^TOML$/!p; }' "$day/sg22/replay.sh" > "$d/verifier/Cargo.toml"
cp "$day/sg40/replay.rs" "$d/verifier/src/main.rs"
cp "$s/lifecycle.rs" "$d/verifier/src/bin/"
cp "$s"/{calendar.sh,matrix.py} "$d/"
SG20_NET=bridge bash "$container" cargo fetch --locked --manifest-path verifier/Cargo.toml
bash "$container" cargo build --locked --offline --manifest-path verifier/Cargo.toml --bin lifecycle
tar xf "$day/sg40/receipts.tar.xz" -C "$d/calendar"
bash "$container" bash calendar.sh > "$d/calendar.log"
cmp "$d/calendar.log" "$e/calendar.log"
for name in archive fresh; do
    archive="$day/sg40/receipts.tar.xz"
    if [[ "$name" == fresh ]]; then archive="$e/live.tar.xz"; fi
    tar xf "$archive" -C "$d/results"
    r="$d/results/sg39"
    (cd "$r" && sha256sum --quiet -c SHA256SUMS)
    sha256sum --quiet -c "$r/harness.sha256"
    python3 "$day/sg39/audit.py" "$r"
    git clone -q --mirror "$r/trials.bundle" "$d/history-$name"
    git -C "$d/history-$name" fsck --full --strict --no-dangling
    bash "$container" python3 -B matrix.py > "$d/$name.log"
    cmp "$d/$name.log" "$e/$name.log"
    mv "$d/matrix" "$d/matrix-$name"
    mv "$r" "$d/results/$name"
    tail -1 "$d/$name.log"
done
