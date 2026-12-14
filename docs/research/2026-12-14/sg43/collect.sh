#!/usr/bin/env bash
set -euo pipefail
day=docs/research/2026-12-14
s="$day/sg43"
a=${TRIAL:?}/java
j=docs/research/2026-12-13/sg8
cp "$j/verified.json" "$a/"
python3 "$s/audit.py" "$a"
sha256sum "$s"/*.{sh,awk,py,rs,md} "$j"/{compile.sh,trial.rs,verified.json} "$day/sg42/invoke.rs" > "$a/harness.sha256"
lesscode-core deconvolute measure-scope --lang rust --root . --file "$s/model.rs" --file "$day/sg42/invoke.rs" --file "$j/trial.rs" > "$a/rust.metrics"
lesscode-core deconvolute measure-scope --lang python --root . --file "$s/audit.py" --file "$day/sg42/audit.py" > "$a/audit.metrics"
cd "$a"
for arm in base clean changed; do
    args=()
    while read -r f; do args+=(--file "$f"); done < <(find "$arm/java" -name '*.java' | sort)
    lesscode-core deconvolute measure-scope --lang java --root . "${args[@]}" --file GuardReplay.java > "$arm.metrics"
done
sha256sum invoke z3 io.jar csv.tar.gz GuardReplay.java expression.rs model model.rs > runtime.sha256
find results -type f -print0 | sort -z | xargs -0 sha256sum > SUMS
sha256sum *.metrics *.log *.request *.sha256 verified.json >> SUMS
tar -cJf ../sg43.tar.xz results SUMS *.metrics *.log *.request *.sha256 verified.json
