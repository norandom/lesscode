set -eu
(cd "$V";sha256sum --quiet -c SHA256SUMS)
K="$V" bash "$V/setup.sh"
K="$V" python3 "$V/wire.py"
K="$V" bash "$V/prepare.sh"
(cd "$W";grep kit/ "$V/live.sha256"|sha256sum --quiet -c -)
mkdir "$W/before"
cp "$A"/{mod,selection,verdict,collection,observation,check_runs,attempt}.rs "$A"/../adapters/driver/runner.rs "$W/before/"
