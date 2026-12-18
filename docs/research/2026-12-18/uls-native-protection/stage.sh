set -eu
D=$PWD/docs/research/2026-12-18
K=$D/uls-selected-workers
T=$D/uls-native-protection
date -Iseconds > "$V/start"
bash "$K/setup.sh"
bash "$D/uls-protected-workers/stage.sh"
cp "$D/uls-protected-workers/results.tar.xz" "$V/oracle.tar.xz"
cp native/target/debug/lesscode-core "$V/core"
cp "$T"/*.py "$V/"
sed -e 's/::SeekableTest::/::/' -e 's/--match=.enqueue()/--match=undefined occupancy/' \
    -e "s/'namesake.' + lang/('more_itertools\/namesake.py' if py else 'namesake.js')/" \
    "$D/uls-native-attempts/probe.py" > "$V/probe.py"
cd "$V"
sed '/^image = Path/,$d' protect.py > inputs.py
sha256sum core *.py *.cjs added-test.js oracle.tar.xz > frozen.sha256
(cd "$TOOLS" && sha256sum --quiet -c trial.sha256)
cmp images.txt "$TOOLS/images.txt"
sha256sum "$TOOLS/bin/node" | cut -d' ' -f1 > node.sha256
for f in pip node_modules
do
  (cd "$TOOLS/$f" && find . -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum | sha256sum) > "$f.sha256"
done
