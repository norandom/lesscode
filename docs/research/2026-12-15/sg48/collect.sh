#!/usr/bin/env bash
set -euo pipefail
s=docs/research/2026-12-15/sg48
prev=docs/research/2026-12-15/sg47
old=docs/research/2026-12-14
d=${TRIAL:?}
r=$d/planning
cp "$d/sg43.tar.xz" "$r/"
sha256sum "$s"/*.{sh,json,md} "$prev"/{schedule.rs,probes.sh} "$old"/sg43/{collect.sh,setup.sh,jvm.sh} "$old/sg20/container.sh" > "$r/harness.sha256"
(cd "$d" && sha256sum schedule sg46/schedule java/{invoke,io.jar,z3,csv.tar.gz,GuardReplay.java,compile.sh} > planning/runtime.sha256)
lesscode-core deconvolute measure-scope --lang rust --root . --file "$prev/schedule.rs" --file "$old/sg43/model.rs" --file "$old/sg42/invoke.rs" --file docs/research/2026-12-13/sg8/trial.rs > "$r/rust.metrics"
mkdir "$d/scoring"
sed -n "/^python3 - <<'PY'/,/^PY$/ { /^python3 /d; /^PY$/d; p; }" "$s/controls.sh" > "$d/scoring/control.py"
cp "$old/sg43/audit.py" "$d/scoring/"
(cd "$d/scoring" && lesscode-core deconvolute measure-scope --lang python --root . --file control.py --file audit.py > "$r/python.metrics")
(cd "$r" && sha256sum * > SUMS && sha256sum --quiet -c SUMS)
tar -C "$d" -cJf "$s/receipts.tar.xz" planning
sha256sum "$s/receipts.tar.xz"
