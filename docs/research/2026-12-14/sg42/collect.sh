#!/usr/bin/env bash
set -euo pipefail
day=docs/research/2026-12-14
s="$day/sg42"
d=${TRIAL:?}
e="$d/results/sg42"
cp "$d/request.json" "$e/"
cp "$s/audit.py" "$d/audit42.py"
sha256sum "$s"/*.{sh,py,rs,md} "$day"/sg41/{bridge.py,calendar.sh,lifecycle.rs,matrix.py} "$day"/sg40/{collect.sh,sg39.patch,replay.rs} > "$e/harness.sha256"
(cd "$d" && sha256sum verifier/{Cargo.lock,Cargo.toml,src/main.rs,src/bin/*.rs,target/debug/{invoke,lifecycle,lesscode-core}} *.py > "$e/runtime.sha256")
lesscode-core deconvolute measure-scope --lang rust --root . --file "$s/invoke.rs" --file "$day/sg40/replay.rs" --file "$day/sg41/lifecycle.rs" > "$e/engine.metrics"
(cd "$d" && lesscode-core deconvolute measure-scope --lang python --root . --file reply.py --file interleave.py --file audit42.py --file matrix.py --file lifecycle.py --file check.py --file bind.py --file challenge.py --file validate.py --file probes.py --file lower.py --file criterion.py --file audit39.py) > "$e/harness.metrics"
python3 "$s/audit.py" "$d/results"
(cd "$d/results" && find sg39 sg42 -type f ! -name SUMS -print0 | sort -z | xargs -0 sha256sum > SUMS)
tar -C "$d/results" -cJf "$d/sg42.tar.xz" sg39 sg42 SUMS
