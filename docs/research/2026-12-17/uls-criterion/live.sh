set -euo pipefail
(cd "$W" && sha256sum --quiet -c "$K/frozen.sha256")
for arm in original equivalent fault protected repair; do
    (cd "$W/cases/$arm" && sha256sum --quiet -c "$K/$arm.sha256")
done
K="$W/kit" bash "$P/run.sh" timeout 420 python3 -Bu /kit/study.py direct original equivalent fault protected repair \
    publish-fault publish-protected publish-repair publish-stale publish-substitute
