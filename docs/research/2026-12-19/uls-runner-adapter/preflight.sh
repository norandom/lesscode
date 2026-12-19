set -euo pipefail
cd "$V"
runner(){ docker exec --user "$(id -u):$(id -g)" "$(cat "$V/container")" "$@"; }
date -Iseconds
runner cargo fmt --manifest-path native/Cargo.toml --all
runner cargo build --locked --manifest-path native/Cargo.toml --bins --examples > "build-$1.log" 2>&1 || { tail -n 40 "build-$1.log";exit 1; }
cp native/target/debug/lesscode-core core
runner ./core budgets --config native/complexity-budgets.json --root native/src --out "budget-$1.json" > "budget-$1.log" 2>&1 || tail "budget-$1.log"
runner cargo clippy --locked --manifest-path native/Cargo.toml --all-targets -- -D warnings > "lint-$1.log" 2>&1 || { tail -n 32 "lint-$1.log";exit 1; }
runner cargo fmt --manifest-path native/Cargo.toml --all -- --check
date -Iseconds
