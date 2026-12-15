#!/usr/bin/env bash
set -euo pipefail
day=docs/research/2026-12-14
s=docs/research/2026-12-15/sg44
d=${TRIAL:?}
e=$d/results/sg44
cp "$d"/{sg42.tar.xz,sg43.tar.xz,calendar44.sh,matrix44.py,verifier/src/bin/verify/shared.rs} "$e/"
cp "$s/audit.py" "$d/audit44.py"
sha256sum "$s"/*.{sh,py,md,rs} "$day"/sg41/{lifecycle.rs,matrix.py,calendar.sh} "$day"/sg4{2,3}/receipts.tar.xz > "$e/harness.sha256"
(
    cd "$d"
    sha256sum verifier/{Cargo.lock,Cargo.toml,src/bin/verify/*.rs,target/debug/{verify,lifecycle}} > "$e/runtime.sha256"
    lesscode-core deconvolute measure-scope --lang rust --root . --file verifier/src/bin/verify/main.rs --file verifier/src/bin/verify/shared.rs --file verifier/src/bin/invoke.rs --file verifier/src/main.rs > "$e/engine.metrics"
    args=()
    for f in *.py; do args+=(--file "$f"); done
    lesscode-core deconvolute measure-scope --lang python --root . "${args[@]}" > "$e/harness.metrics"
)
for label in archived fresh; do
    for name in reply csv; do
        repo="$d/cases-$label/$name"
        python3 -c 'import json,sys
for i,line in enumerate(open(sys.argv[1])):
    r=json.loads(line)
    if r["target"]==sys.argv[2]:
        print("update refs/heads/probes/"+str(i),r["commit"])' "$e/$label/decisions.jsonl" "$name" | git -C "$repo" update-ref --stdin
        git -C "$repo" bundle create "$e/$label/$name.bundle" --branches='probes/*'
        git -C "$repo" bundle verify "$e/$label/$name.bundle" >/dev/null
    done
done
python3 "$s/audit.py" "$e"
(cd "$e" && find . -type f ! -name SUMS -print0 | sort -z | xargs -0 sha256sum > SUMS && sha256sum --quiet -c SUMS)
tar -C "$d/results" -cJf "$d/sg44.tar.xz" sg44
cp "$d/sg44.tar.xz" "$s/receipts.tar.xz"
sha256sum "$s/receipts.tar.xz"
