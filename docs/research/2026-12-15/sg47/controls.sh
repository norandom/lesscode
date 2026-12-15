#!/usr/bin/env bash
set -euo pipefail
export CARGO_NET_OFFLINE=true
source probes.sh
out=/trial/results
contract=$out/reply.json
prior=$out/scheduled.json
z3=/trial/solver/usr/bin/z3
cd reply
test "$(git rev-parse HEAD)" = 5447a3166a56d89194de1671ca7b0675ac8fbed6
baseline
echo '# changed' >> Cargo.toml
probe dirty 1 "$z3"
grep -q 'dirty checkout' "$out/dirty.log"
test ! -s "$out/dirty.json"
drift manifest 3
git switch -q main
echo '# changed' >> Cargo.lock
drift lock 3
git switch -q main
echo '// changed' >> tests/repair.rs
drift tests 3
git switch -q main
git show 523fef3:tests/repair.rs > tests/repair.rs
drift regression 0
git switch -q main
sed -i '/requests.push(asked.clone());/a\        eprintln!("request sent");' src/main.rs
drift effect 3
timeout 240 cargo nextest run --locked --test repair > "$out/ordinary.log" 2>&1
git switch -q main
sed '/"judgments":\[/d' "$contract" > "$out/omitted-profile.json"
probe omitted 3 "$z3" - "$out/omitted-profile.json"
grep -q 'unmapped judgments' "$out/omitted.json"
probe restored 0 "$z3" "$prior"
git bundle create "$out/probes.bundle" main manifest lock refs/heads/tests regression effect --
discover with_repairs > "$out/config.json"
git rev-parse HEAD > "$out/base"
python3 -B /trial/replay47.py controls
