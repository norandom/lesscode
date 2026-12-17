set -euo pipefail
sha256sum --quiet -c "$K/inputs.sha256"
mkdir -p "$W"/{prev,tools,work,records,cargo/registry}
tar xf "$C/results.tar.xz" -C "$W/prev" --wildcards 'logs/*.bundle' 'logs/*-plain.out' 'logs/heads.json' 'logs/*/specs/trial/*' 'logs/*/step-run.json' 'logs/*/base-run.json' 'logs/commands'
for arm in original equivalent fault protected repair; do
    git clone -qb main "$W/prev/logs/$arm.bundle" "$W/$arm"
done
