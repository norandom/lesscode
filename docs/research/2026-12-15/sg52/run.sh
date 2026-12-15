#!/usr/bin/env bash
# Score and publish Rust's contract before running the native comparison.
set -euo pipefail
s=docs/research/2026-12-15
d=${TRIAL:?}
w=$d/sg46
mkdir "$d/old"
echo "0e1004e3641dc00ed4a9c6af5947bef16c931b314f5f053d37dcb195a6e486b0  $s/sg49/receipts.tar.xz" | sha256sum -c -
tar xf "$s/sg49/receipts.tar.xz" -C "$d/old"
(cd "$d/old/results" && sha256sum --quiet -c SUMS)
python3 -B "$s/sg51/audit.py" "$d" | tee "$w/out/audit.log"
cp "$s/sg52/publish.sh" "$w/"
TRIAL="$w" bash docs/research/2026-12-14/sg20/container.sh bash publish.sh > "$w/out/publication.log" 2>&1
bash "$s/sg51/native.sh"
cmp "$w/out/precommit.ledger" "$w/results/first.ledger"
test "$(git -C "$w/repo" rev-parse step/replies^{tree})" = "$(git -C "$w/publication" rev-parse HEAD^{tree})"
# SG51's scorer now reads the already-issued contract without writing one.
sed '/^    write(contract,/,/format="Native"))/c\    assert read(contract)["pins"] == pins' "$s/sg51/run.sh" | bash
(cd "$w/out" && echo "$(cat contract.sha256)  contract.json" | sha256sum -c -)
