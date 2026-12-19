# Invoke at the checkout root in a separately authorized replication.
set -euo pipefail
export V=${V:?empty isolated directory} BASE=${BASE:?frozen Group B executable}
export D=$PWD/docs/research/2026-12-18
export K=$D/uls-selected-workers
export T=$PWD/docs/research/2026-12-19/uls-native-producer
export U=$PWD/docs/research/2026-12-19/uls-selected-publication
export J=$PWD/docs/research/2026-12-19/uls-review-version
export I=$PWD/docs/research/2026-12-19/uls-installed-routing
export A=$PWD/docs/research/2026-12-19/uls-runner-adapter
test -z "$(ls -A "$V")"
bash "$A/setup.sh"
bash "$A/compiler.sh"
(cd "$V"; CYCLE=3 python3 -B "$A/stage.py")
bash "$A/preflight.sh" 3
bash "$A/verify.sh" 1 & focused=$!
until test -s "$V/evaluated352";do kill -0 "$focused"; sleep 1;done
bash "$J/legacy.sh" & archived=$!
bash "$J/worker.sh" js & js=$!
bash "$J/worker.sh" py & py=$!
bash "$A/export.sh" & installed=$!
result=0
for id in "$js" "$py" "$archived" "$focused" "$installed";do
  wait "$id" || result=1
done
(cd "$V"; python3 -B "$A/audit.py") || result=1
exit "$result"
