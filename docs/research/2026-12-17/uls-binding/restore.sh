set -euo pipefail
sha256sum --quiet -c "$K/inputs.sha256"
(cd "$K" && sha256sum --quiet -c probe.hash && sha256sum --quiet -c SHA256SUMS)
mkdir -p "$W"/{cargo/registry,probe/src,tools}
tar xf "$K/../uls-cursor/results.tar.xz" -C "$W" --wildcards 'logs/*.bundle' logs/heads.json 'logs/*-plain.out'
for arm in original equivalent fault protected repair; do
    git clone -qb main "$W/logs/$arm.bundle" "$W/$arm"
    test "$(git -C "$W/$arm" rev-parse HEAD)" = "$(jq -r ".$arm" "$W/logs/heads.json")"
done
bash "$K/prepare.sh"
patch -s "$K/study.py" -o "$W/study.py" < "$K/review.patch"
