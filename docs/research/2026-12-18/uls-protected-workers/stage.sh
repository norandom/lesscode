set -eu
D=$PWD/docs/research/2026-12-18
cp "$D/uls-selected-workers/capture.py" "$V/capture_worker.py"
cp "$D/uls-js-undefined-regression/added-test.js" "$D/uls-protected-workers/protect.py" "$V/"
sed 's/url: urls\[0\]/url: urls[process.env.ALTERNATE === "1" ? 2 : 0]/' "$D/uls-selected-workers/watch.cjs" > "$V/watch.cjs"
cd "$V"
sha256sum --quiet -c inputs.txt
sha256sum watch.cjs capture_worker.py added-test.js protect.py > harness.sha256
