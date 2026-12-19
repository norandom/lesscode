# Invoke at checkout root with a separately approved replication budget.
set -euo pipefail
export V=${V:?isolated directory} BASE=${BASE:?Group B executable}
export D=$PWD/docs/research/2026-12-18
export K=$D/uls-selected-workers
export T=$PWD/docs/research/2026-12-19/uls-native-producer
export U=$PWD/docs/research/2026-12-19/uls-selected-publication
export J=$PWD/docs/research/2026-12-19/uls-review-version
export I=$PWD/docs/research/2026-12-19/uls-installed-routing
export A=$PWD/docs/research/2026-12-19/uls-runner-adapter
export B=$PWD/docs/research/2026-12-19/uls-artifact-identity
test -z "$(ls -A "$V")"
(cd "$A";sha256sum --quiet -c SHA256SUMS)
bash "$A/setup.sh"
bash "$A/compiler.sh"
(cd "$V"
 mkdir verify
 tar xf "$A/results.tar.xz" -C verify
 sed -n '/^tar xf/,$p' "$B/stage.sh" | bash -eu)
bash "$A/preflight.sh" 1
python3 -c 'import json,sys; assert not json.load(open(sys.argv[1]))["summary"]["exceeded"]' "$V/budget-1.json"
bash "$V/verify355.sh" 1
bash "$B/export.sh" & installed=$!
bash "$J/legacy.sh" & matrix=$!
bash "$J/worker.sh" js & js=$!
bash "$J/worker.sh" py & py=$!
result=0
for id in "$js" "$py" "$matrix" "$installed";do
  wait "$id" || result=1
done
(cd "$V"; cp native/tests/fixtures/vectors.json .; python3 -B "$B/audit.py") || result=1
exit "$result"
