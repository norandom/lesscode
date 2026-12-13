#!/bin/sh
# Run from the checkout root. Keep the private scanner private in the shipping crate.
set -eu
spec=$(dirname "$0")
work=$(mktemp -d "$HOME/.cache/lesscode/import-reduction/order.XXXXXX")
trap 'rm -rf "$work"' EXIT
git archive "${1:-HEAD}" native .kiro/vocabulary.toml > "$work/source.tar"
tar -xf "$work/source.tar" -C "$work"
cat "$spec/event_order.rs" >> "$work/native/src/surface.rs"
docker exec -w "$work" lc-import-reduction cargo nextest run --locked \
    --manifest-path native/Cargo.toml --lib -E 'test(=surface::import_event_order_before_aggregation)'
