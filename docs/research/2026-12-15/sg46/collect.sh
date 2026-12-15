#!/usr/bin/env bash
set -euo pipefail
day=docs/research/2026-12-14
s=docs/research/2026-12-15/sg46
d=${TRIAL:?}
w=$d/sg46
out=$w/results
cp "$w"/{plan-work/plan-run.json,tools.sha256,step.json} "$out/"
cp "$w/config.json" "$out/reference-config.json"
cp "$w/plan.json" "$out/reference-plan.json"
cp "$d-archive/specimen.bundle" "$out/"
sha256sum "$s"/*.{sh,py,md,rs} "$day"/sg38/{criterion.py,lower.py,receipts.tar.xz} > "$out/harness.sha256"
(cd "$w" && sha256sum discover core cargo-nextest criterion.py lower.py specimen.bundle > results/runtime.sha256)
lesscode-core deconvolute measure-scope --lang rust --root . --file "$s/discover.rs" --file "$day/sg42/invoke.rs" --file "$day/sg40/replay.rs" > "$out/engine.metrics"
lesscode-core deconvolute measure-scope --lang python --root . --file "$s/check.py" --file "$day/sg38/criterion.py" --file "$day/sg38/lower.py" > "$out/harness.metrics"
for arm in missed pinned repair; do
    src="$w/check-$arm"
    cp "$src"/*.json "$out/$arm/"
    for side in base step; do
        run=$src/$side-run
        if test -d "$run"; then
            mkdir -p "$out/$arm/$side-run"
            find "$run" -maxdepth 1 -type f -name '*.log' -exec cp -t "$out/$arm/$side-run" {} +
        fi
        (cd "$src/$side" && lesscode-core deconvolute measure-scope --lang rust --root . --file src/error.rs --file src/lib.rs --file src/main.rs --file src/repair.rs --file src/request.rs --file tests/repair.rs) > "$out/$arm/$side.metrics"
    done
done
(cd "$out" && find . -type f ! -name SUMS -print0 | sort -z | xargs -0 sha256sum > SUMS && sha256sum --quiet -c SUMS)
tar -C "$w" -cJf "$d/sg46.tar.xz" results
cp "$d/sg46.tar.xz" "$s/receipts.tar.xz"
sha256sum "$s/receipts.tar.xz"
