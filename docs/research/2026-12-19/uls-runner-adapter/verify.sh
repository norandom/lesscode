set -euo pipefail
diff -rq native/src/adapters/driver "$V/native/src/adapters/driver"
cd "$V"
runner(){ docker exec --user "$(id -u):$(id -g)" "$(cat "$V/container")" "$@"; }
sha256sum core > candidate.sha256
find native/src -name '*.rs' -print0 |sort -z|xargs -0 sha256sum >> candidate.sha256
sha256sum native/complexity-budgets.json native/tests/{observed_override.rs,fixtures/{oracle.json,py.bundle,js.bundle}} >> candidate.sha256
cp candidate.sha256 evaluated352
for lang in js py;do
  sed -i 's/stderr=sp.STDOUT,env=env)/stderr=sp.STDOUT,env=env,timeout=240)/' "new-$lang/execute.py"
  grep -q 'timeout=240' "new-$lang/execute.py"
done
runner cargo nextest run --locked --manifest-path native/Cargo.toml --test threshold_workflow --test cli_hook --test cli --test observed_override --test step_guard --test driver_parity --lib --test-threads 4 --no-fail-fast > "tests-$1.log" 2>&1 || { tail -n 24 "tests-$1.log";exit 1; }
tail -n 3 "tests-$1.log"
sha256sum --quiet -c candidate.sha256
date -Iseconds
