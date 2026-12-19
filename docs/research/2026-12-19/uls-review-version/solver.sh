set -euo pipefail
git archive bac92016 docs/research/2026-12-15/sg56/{domain.rs,receipts.tar.xz} tools/install_nextest.sh|tar xf - -C "$V"
cd "$V"
docker run --rm --cpus=3 --memory=3g -v "$V:/trial" -v "$V/cargo:/cargo" -e HOME=/trial -e CARGO_HOME=/cargo -e CARGO_PROFILE_DEV_DEBUG=0 -e CARGO_INCREMENTAL=0 -w /trial rust:1.98.1-bookworm bash -ec '
  useradd -M -u "$1" trial
  bash tools/install_nextest.sh
  export PATH="/cargo/bin:$PATH"
  setpriv --reuid "$1" --regid "$2" --clear-groups cargo +1.98.1 nextest run --locked --manifest-path native/Cargo.toml --lib --test threshold_workflow -E "test(/^threshold_plan::/) | test(/^step::(attempt|obligation)::/)" --test-threads 2 --no-fail-fast
' run "$(id -u)" "$(id -g)" > "$V/solver.log" 2>&1 || { tail -26 "$V/solver.log";exit 1; }
tail -n 4 "$V/solver.log"
