#!/usr/bin/env bash
set -euo pipefail
d=${TRIAL:?}
e=$d/out
day=docs/research/2026-12-15
old=docs/research/2026-12-14
s=$day/sg50
sha256sum --quiet -c "$e/freeze.sha256"
sha256sum "$s"/*.{sh,py,md,patch,rs} "$day"/sg49/{receipts.tar.xz,replay.py,guard.sh,bind.rs} \
    "$day/sg44/verify.rs" "$old"/{sg41/lifecycle.rs,sg38/criterion.py,sg22/Cargo.lock.example,sg22/replay.sh,sg20/container.sh} > "$e/harness.sha256"
(cd "$d" && sha256sum --quiet -c out/runtime.sha256 && cmp exercise.py "$OLDPWD/$s/exercise.py" && cmp capture.py "$OLDPWD/$s/capture.py")
cp "$d"/verifier/src/bin/verify/{main,shared,native}.rs "$e/"
lesscode-core --version > "$e/version"
sha256sum "$(command -v lesscode-core)" >> "$e/version"
measure() {
    local group=$1 lang=$2
    shift 2
    local files=()
    printf '%s\n' "$@" > "$e/$group.scope"
    for path in "$@"; do files+=(--file "$path"); done
    lesscode-core deconvolute measure-scope --lang "$lang" --root . "${files[@]}" > "$e/$group.metrics"
}
(cd "$e" && measure verifier rust main.rs shared.rs native.rs)
measure harness python "$s"/{capture,exercise}.py
measure lifecycle rust native/src/main.rs native/src/step/{mod,check,check_runs,context,declaration,guard,ledger,record,revisions,trees,verdict}.rs native/tests/step_guard.rs
git -C "$d/repo" bundle verify "$e/cases.bundle" > "$e/cases.log" 2>&1
cmp "$e/first.ledger" "$d/results/first.ledger"
cmp "$e/repeat.ledger" "$e/first.ledger"
(cd "$e" && find . -type f ! -name SUMS -print0 | sort -z | xargs -0 sha256sum > SUMS && sha256sum --quiet -c SUMS)
tar -C "$d" -cJf "$s/receipts.tar.xz" out
sha256sum "$s/receipts.tar.xz"
