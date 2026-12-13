set -eu
cd /trial/metrics
set -- model/src/guard.rs model/src/measure.rs model/src/repair.rs model/src/main.rs model/src/guard_run.rs model/src/guard_report.rs model/src/guard_cli.rs
args=""
for f in "$@"; do args="$args --file $f"; done
for arm in original candidate; do
    case "$arm" in
      original) cp /trial/original/measure.rs model/src/measure.rs;;
      candidate) cp /trial/candidate.rs model/src/measure.rs;;
    esac
    lesscode-core deconvolute measure-scope --lang rust --root . $args >"/trial/$arm.json"
    for f in "$@"; do sed '/^#\[cfg(test)\]/,$d' "$f"; done >"/trial/$arm.rs.out"
done
lesscode-core deconvolute density --lang rust --baseline /trial/original.rs.out --candidate /trial/candidate.rs.out >/trial/density.json || test "$?" -eq 1
