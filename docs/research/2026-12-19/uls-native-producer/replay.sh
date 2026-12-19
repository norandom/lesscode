# From the repository root with V pointing to an empty disposable directory.
set -euo pipefail
: "${V:?set V to an empty scratch directory}"
test -z "$(ls -A "$V")"
export V
D=$PWD/docs/research/2026-12-18
K=$D/uls-selected-workers
T=$PWD/docs/research/2026-12-19/uls-native-producer
export D K T
bash "$T/setup.sh" > "$V/setup.log" 2>&1
cp "$T/prepare.py" "$T/execute.py" "$V/"
(cd "$V" && python3 -B prepare.py)
mkdir "$V/cargo"
cp "$T/selected.rs" "$V/native/src/adapters/driver/"
docker run --rm --cpus=3 --memory=3g -u "$(id -u):$(id -g)" -v "$V:/trial" -v "$V/cargo:/cargo" -e HOME=/trial -e CARGO_HOME=/cargo -e CARGO_PROFILE_DEV_DEBUG=0 -e CARGO_INCREMENTAL=0 -w /trial rust:1.98.1-bookworm cargo build --locked --manifest-path native/Cargo.toml --bin lesscode-core > "$V/build.log" 2>&1 || { tail -34 "$V/build.log";exit 1; }
cp "$V/native/target/debug/lesscode-core" "$V/core"
sha256sum "$V/core";date -Iseconds
cd "$V"
sha256sum --quiet -c setup.sha256
sha256sum core probe.py oracle.json execute.py native/src/adapters/driver/{selected,run_command}.rs > evaluated.sha256
for lang in js py; do
  docker run --rm --cpus=2 --memory=2g --network=none --user "$(id -u):$(id -g)" \
    -e HOME=/tmp -e PYTHONDONTWRITEBYTECODE=1 -w /trial -v "$V:/trial" \
    "$(head -1 images.txt)" python execute.py "$lang" > "results-$lang.log" 2>&1
done
python3 -B "$T/audit.py"
