#!/usr/bin/env bash
# Dagger's private Linux x64 filesystem only. Project tools never enter
# the clean installation root. Keep the two stages on the same CLI.
set -euo pipefail
stage=${1:?}
out=${2:?}
mkdir -p "$out" /sg56/home
out=$(realpath "$out")
prefix=/sg56/tools
package=/sg56/home/.local/bin
full=/sg56/full
fixture=native/tests/fixtures/sg56/full.tar.xz

fetch_deb() {
  local archive=/sg56/package.deb
  curl -fsSL --connect-timeout 20 --retry 3 "https://deb.debian.org/debian/pool/main/$1.deb" -o "$archive"
  echo "$2  $archive" | sha256sum --check
  dpkg-deb -x "$archive" "$prefix"
}

run_tests() {
  local label=$1 filter=$2 count=$3
  local trace=$out/$label.exec log=$out/$label.log
  # Only the project sees Cargo. chroot clears this environment for the CLI.
  env -i HOME=/sg56/home PATH="$PATH" RUSTUP_HOME="$RUSTUP_HOME" CARGO_HOME="$CARGO_HOME" \
    CARGO_NET_OFFLINE=true CARGO_INCREMENTAL="${CARGO_INCREMENTAL:-0}" \
    CARGO_PROFILE_DEV_DEBUG="${CARGO_PROFILE_DEV_DEBUG:-2}" CARGO_PROFILE_TEST_DEBUG="${CARGO_PROFILE_TEST_DEBUG:-2}" \
    SG56_OUT="$out" SG56_PACKAGE="$package" SG56_FULL="$full" SG56_Z3="$prefix/usr/bin/z3" \
    LD_LIBRARY_PATH="$prefix/usr/lib/x86_64-linux-gnu" \
    "$prefix/usr/bin/strace" --seccomp-bpf -qq -f -e signal=none -e trace=execve,execveat -s 256 -o "$trace" \
    cargo +1.98.1 nextest run --locked --offline --manifest-path native/Cargo.toml \
    --test threshold_workflow --run-ignored only --success-output immediate --test-threads 2 \
    --no-fail-fast -E "$filter" 2>&1 | tee "$log"
  grep -Eq "Summary .*\\] $count tests? run: $count passed" "$log"
  grep -q 'execve(' "$trace"
  if grep -Ei 'execve(at)?[(]([^"]*, )?"([^"]*/)?(python|pypy|pip|uvx?)([0-9.]*)"' "$trace"; then
    echo "Unexpected interpreter or package helper in $label" >&2
    exit 1
  else
    test "$?" -eq 1
  fi
}

if [[ $stage == install ]]; then
  for program in python python3 pip pip3; do
    if command -v "$program"; then exit 1; fi
  done
  fetch_deb libu/libunwind/libunwind8_1.6.2-3_amd64 7b297868682836e4c87be349f17e4a56bc287586e3576503e84a5cb5485ce925
  fetch_deb s/strace/strace_6.1-0.1_amd64 1942d086a6244a1a9643489d3b0aa604ac44b88991d6c69217a63a193671bd4f
  run_tests install 'test(=threshold::installed_help_without_python)' 1
  grep -F 'package /home/tester/.local/bin/lesscode-core SHA-256' "$out/install.log" >"$out/package.txt"
  grep -F /home/tester/.local/bin/lesscode-core "$out/install.exec" >/dev/null
  cmp native/target/debug/lesscode-core "$package/lesscode-core"
  exit 0
fi
[[ $stage == project ]]
fetch_deb z/z3/z3_4.8.12-3.1_amd64 ea6f8b31e4ab7912b9293f7a8acbbc3b74f3c36162fa3ce578d6bf17d2164e53
echo "3452459b0f3af9f87f2e16275bd38b59a6b0de645455d2d67160197edcafc258  $fixture" | sha256sum --check
mkdir "$full"
tar -xJf "$fixture" -C "$full"
cargo +1.98.1 fetch --locked --target x86_64-unknown-linux-gnu --manifest-path "$full/model/Cargo.toml"
run_tests suites 'test(=threshold::installed::reviewed_suites)' 1
# Only this temporary specimen owns the target. Its tests have exited.
cargo +1.98.1 clean --manifest-path "$full/model/Cargo.toml" --target-dir "$full/model/target"
run_tests workflow 'test(=threshold::installed::first_fault) | test(=threshold::preflight::installed_literal_and_two_repairs)' 2
run_tests publication 'test(=threshold::matrix::publication_matrix) | test(=threshold::cost::cost_audit)' 2
run_tests compatibility 'test(/^threshold::compat::/) | test(=threshold::supplied_target_still_runs_independently)' 4
for action in plan check record guard; do
  grep -F "\"$package/lesscode-core\", \"step\", \"$action\"" "$out/workflow.exec" >/dev/null
done
grep -F "\"$prefix/usr/bin/z3\", \"-smt2\"" "$out/workflow.exec" >/dev/null
for result in package.txt {install,suites,workflow,publication,compatibility}.{log,exec} {first,literal}.json {fault,repair,repeat}.tar.gz {repair,repeat}.jsonl \
    {repair,repeat}-scope.json {before,after}-cost.json density.json refusals.log \
    legacy-plan.json legacy.jsonl missing-project.log missing-solver.json \
    {original,first,literal,pin,pin-first,pin-literal,repair}.log fixture-{pin,pin-first,pin-literal,repair}.log; do
  test -s "$out/$result" || { echo "Missing SG56 result $result" >&2; exit 1; }
done
test "$(grep -c '^record ' "$out/refusals.log")" = 12
test "$(grep -c '^guard ' "$out/refusals.log")" = 8
gzip -1 "$out"/*.exec
(cd "$out" && sha256sum ./* >../sg56.sha256)
