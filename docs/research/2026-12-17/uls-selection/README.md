# Replay the repeated check

Read the [protocol](protocol.md) and [controller correction](continuation.md).
Use the checkout root, Bash, GNU patch and tar, Git, sha256sum and
the [pinned Linux image](../uls-receivers/run.sh). Use fresh scratch
under the project limits. Git operations affect only disposable copies.

## Preparation

```bash
set -euo pipefail
export K=$PWD/docs/research/2026-12-17/uls-selection
export D=$PWD/docs/research/2026-12-17/uls-receipt
export A=$PWD/docs/research/2026-12-17/uls-criterion
export C=$PWD/docs/research/2026-12-17/uls-cursor
export B=$PWD/docs/research/2026-12-17/uls-binding
export P=$PWD/docs/research/2026-12-17/uls-receivers
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-selection-replay.XXXXXX")
(cd "$K" && sha256sum --quiet -c SHA256SUMS && sha256sum --quiet -c freeze.hash)
bash "$K/setup.sh"
cp "$K"/{audit.py,live.py} "$D/build.sh" "$W/kit/"
run_trial() { K="$W/kit" bash "$P/run.sh" "$@"; }
run_trial python3 -B /kit/prepare.py > "$W/heads"
cmp "$W/heads" "$K/heads.txt"
(cd "$W" && grep '  kit/' "$K/frozen.sha256" | sha256sum --quiet -c -)
bash "$K/adapt.sh"
(cd "$W" && grep -E '  kit/(worker|run).py' "$K/continuation.sha256" | sha256sum --quiet -c -)
```

## Offline audit

```bash
tar xf "$K/records.tar.xz" -C "$W"
for i in 1 2; do
    run_trial timeout 30 python3 -Bu /kit/audit.py > "$W/audit$i"
    cmp "$W/audit$i" "$K/audit.txt"
done
```

The [archive](records.tar.xz) retains live.txt, resumed.txt and finish.txt,
records/commands (label, working directory, argv, start and end in
epoch nanoseconds, exit), both streams, selections and Git bundles.
Inspect pub-first and pub-current in repair.bundle. The original
candidate is main. Disk and rescue each include a separate working
file. The [audit](audit.py) checks refs and receipts against the
[historical results](../uls-receipt/README.md) with no native binary.
The first repair uses records/first and the second records/repair.

## New checks

Repeat preparation in a new directory. Use the cached Rust crates
and uv packages from R315. Both patches are for the export only.

```bash
mkdir "$W/source"
git archive 98d1402aa12ec03df181b49bf7b0e0b937ca1a5f native .kiro/vocabulary.toml | tar xf - -C "$W/source"
patch -s -p1 -d "$W/source" < "$D/native.patch"
patch -s -p1 -d "$W/source" < "$K/selection.patch"
bash "$P/packages.sh"
run_trial sh /kit/build.sh > "$W/build.txt" 2>&1
(cd "$W" && grep -E '  (source/|tools/)' "$K/frozen.sha256" | sha256sum --quiet -c -)
sed -i 's/^    commit(tree, key)$/    if key != "stale": commit(tree, key)/' "$W/kit/live.py"
run_trial timeout 480 python3 -Bu /kit/live.py > "$W/live.txt" 2>&1
```

Preserve any changed binary identity separately. Compare the decisions,
observations, mutation identities and relations among runs. IDs, timing,
worker retries and commits containing receipts may differ. The
[controller](live.py) transfers selection explicitly for clone controls.
The sed edit omits the duplicate commit described in the
[interruption log](continuation.md). The fresh uninterrupted sequence
has not been timed or run as a whole.
Do not infer automatic distribution. Reconstruct the unmodified heads
in a separate preparation before auditing a new records directory.
Preserve evidence before cleaning only your inactive scratch.
