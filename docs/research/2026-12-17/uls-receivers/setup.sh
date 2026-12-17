set -euo pipefail
sha256sum --quiet -c "$K/inputs.sha256"
(cd "$B" && sha256sum --quiet -c SHA256SUMS)
mkdir -p "$W"/{prev,records,probe/src,cargo/registry,tools}
tar xf "$B/results.tar.xz" -C "$W/prev"
tar xf "$B/../uls-cursor/results.tar.xz" -C "$W" --wildcards 'logs/*.bundle' logs/heads.json
for arm in original equivalent fault protected repair; do
    git clone -qb main "$W/logs/$arm.bundle" "$W/$arm"
    test "$(git -C "$W/$arm" rev-parse HEAD)" = "$(jq -r ".$arm" "$W/logs/heads.json")"
    cp "$B/providers.py" "$W/$arm/tests/"
    (cd "$W/$arm" && sha256sum --quiet -c "../prev/logs/$arm.sha")
done
cp "$B/manifest.toml" "$W/probe/Cargo.toml"
cp "$B/lock.txt" "$W/probe/Cargo.lock"
cp "$K/receiver.rs" "$W/probe/src/main.rs"
