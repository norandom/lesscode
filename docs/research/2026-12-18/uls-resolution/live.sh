set -euo pipefail
trial(){ K="$W/kit" bash "$P/run.sh" "$@"; }
bash "$J/unseal.sh"
bash "$J/publish.sh"
(cd "$W"; sha256sum --quiet -c "$J/drivers.sha256" "$K/scripts.sha256" frozen.sha256)
trial python3 -Bu /kit/challenge.py java js rs py ts 2>&1 |tee "$W/challenge.log"
trial python3 -Bu /kit/reverse.py 2>&1 |tee "$W/reverse.log" || echo 'reverse stopped'
trial python3 -Bu /kit/cross.py 2>&1 |tee "$W/cross.log" || echo 'crossing stopped'
for l in java js rs py ts; do
    if test -f "$W/logs/$l/eligible";then
        trial python3 -Bu /kit/publication.py "$l" 2>&1 |tee -a "$W/publication.log" || echo "$l stopped"
    fi
done
