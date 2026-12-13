# Run after produce.sh has closed produce.log. Never mount /trial in the verifier.
set -eu
D=${TRIAL:?}
P=$PWD/docs/research/2026-12-13
Q=$P/sg13
sha256sum -c "$Q/checks.sha256"
. "$D/container.sh"
verify() {
    docker run --rm --network none --read-only --tmpfs /tmp:rw,noexec,nosuid,size=512m \
        -u "$(id -u):$(id -g)" -e HOME=/tmp -e PYTHONDONTWRITEBYTECODE=1 \
        -e LD_LIBRARY_PATH=/trace/usr/lib/x86_64-linux-gnu -e PATH=/usr/bin:/bin \
        -v "$D/trace:/trace:ro" -v "$D/transfer:/transfer:ro" \
        -v "$D/bin/core:/core:ro" -v "$Q/checkout.py:/checkout.py:ro" \
        rust:1.98.1-bookworm python3 /checkout.py "$1"
}
container none python3 -B /day/sg13/package.py >"$D/package.log"
verify clean >"$D/clean.jsonl"
container none python3 -B /day/sg13/variants.py >"$D/variants.log"
verify controls >"$D/controls.jsonl"
