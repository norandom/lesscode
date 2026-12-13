set -eu
set -- model/src/guard.rs model/src/measure.rs model/src/repair.rs model/src/main.rs model/src/guard_run.rs model/src/guard_report.rs model/src/guard_cli.rs
for f in "$@"; do grep -n -F '#[cfg(test)]' "$f" || true;done
for f in "$@"; do sed '/^#\[cfg(test)\]/,$d' "$f"; done > all.rs
sed '/^    let (mut ran, mut failed) = /,/^    counts.not_run = trials - ran;$/ {/^    let (mut ran, mut failed) = /d; /^        match outcome {$/,/^        }$/d; /^    counts.not_run = trials - ran;$/d;}' all.rs > ceiling.rs
diff all.rs ceiling.rs || true
args=""
for f in "$@";do args="$args --file $f";done
tar xzf /release/lesscode-core-x86_64-unknown-linux-gnu.tar.gz
./lesscode-core-*/lesscode-core deconvolute measure-scope --lang rust --root . $args >scope.json
./lesscode-core-*/lesscode-core deconvolute density --lang rust --baseline all.rs --candidate ceiling.rs >density.json || test "$?" -eq 1
