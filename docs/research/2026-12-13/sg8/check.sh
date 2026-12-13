set -eu
mkdir -p empty
export PATH=/trial/empty
for n in "$@"; do
 status=0
 /usr/bin/timeout 60 ./core deconvolute bound-check --target "/trial/n$n.json" --out "/trial/run$n" >"summary$n.json" || status=$?
 echo "length $n exit $status"
 if [ "$n" -lt 3 ]; then test "$status" = 0; else test "$status" = 1;fi
done
