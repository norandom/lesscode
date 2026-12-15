#!/usr/bin/env bash
# Collect even on a failed native guard challenge. Preserve its actual exit code.
set -euo pipefail
day=docs/research/2026-12-14
today=docs/research/2026-12-15
s=$today/sg49
d=${TRIAL:?}
w=$d/sg46
out=$w/results
cp "$w"/{check.py,controls.sh,plan-work/plan-run.json,tools.sha256,adapter.sha256} "$out/"
cp -r "$w/edits" "$out/"
cp "$d/oracle/step.json" "$out/reference-declaration.json"
cp "$d/oracle/plan.json" "$out/reference-plan.json"
sha256sum "$s"/*.{sh,py,md,rs,sha256} "$today"/sg47/{setup.sh,build.sh,controls.sh,probes.sh,schedule.rs,reply.json} "$today"/sg46/{setup.sh,discover.rs,check.py} "$day"/sg38/{criterion.py,lower.py,receipts.tar.xz} "$day"/{sg39,sg38,sg28}/setup.sh "$day/sg20/container.sh" > "$out/harness.sha256"
(cd "$w" && sha256sum bind schedule discover core cargo-nextest criterion.py lower.py check.py main.bundle > results/runtime.sha256)
lesscode-core deconvolute measure-scope --lang rust --root . --file "$s/bind.rs" --file "$today/sg47/schedule.rs" --file "$today/sg46/discover.rs" > "$out/engine.metrics"
lesscode-core deconvolute measure-scope --lang python --root . --file "$s/compare.py" --file "$s/probe.py" --file "$s/replay.py" --file "$today/sg46/check.py" --file "$day/sg38/criterion.py" --file "$day/sg38/lower.py" > "$out/harness.metrics"
for arm in missed pinned repair; do
    src="$w/check-$arm"
    cp "$src"/*.json "$out/$arm/"
    for side in base step; do
        run=$src/$side-run
        if test -d "$run"; then
            mkdir -p "$out/$arm/$side-run"
            find "$run" -maxdepth 1 -type f -name '*.log' -exec cp -t "$out/$arm/$side-run" {} +
        fi
        (cd "$src/$side" && lesscode-core deconvolute measure-scope --lang rust --root . --file src/error.rs --file src/lib.rs --file src/main.rs --file src/request.rs --file src/repair.rs --file tests/repair.rs) > "$out/$arm/$side.metrics"
    done
done
(cd "$out" && find . -type f ! -name SUMS -print0 | sort -z | xargs -0 sha256sum > SUMS && sha256sum --quiet -c SUMS)
tar -C "$w" -cJf "$s/receipts.tar.xz" results
sha256sum "$s/receipts.tar.xz"
