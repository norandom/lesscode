set -eu
cd /trial
export LD_LIBRARY_PATH=/trial/z3/usr/lib/x86_64-linux-gnu
timeout=$(command -v timeout)
mkdir -p empty-path
export PATH=/trial/empty-path
for n in 0 1 2 3 4 5; do
    status=0
    "$timeout" 60 ./core deconvolute bound-check --target "/trial/n$n.json" --out "/trial/run$n" >"summary$n.json" || status=$?
    echo "length $n exit $status"
    if [ "$n" = 0 ]; then test "$status" = 0; else test "$status" = 1;fi
done
