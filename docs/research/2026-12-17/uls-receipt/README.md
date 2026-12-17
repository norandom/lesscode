# Replay the observation comparison

Read the [frozen protocol](protocol.md) and [input manifest](inputs.sha256).
From the checkout root use Bash, GNU tar and patch, Git, sha256sum
and the [pinned Linux image](../uls-receivers/run.sh). Use fresh
disposable storage within the project limits. No upstream writes.
The container mounts Cargo cache and index read-only.

## Prepare for either mode

```bash
set -euo pipefail
export K=$PWD/docs/research/2026-12-17/uls-receipt
export A=$PWD/docs/research/2026-12-17/uls-criterion
export C=$PWD/docs/research/2026-12-17/uls-cursor
export B=$PWD/docs/research/2026-12-17/uls-binding
export P=$PWD/docs/research/2026-12-17/uls-receivers
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-receipt-replay.XXXXXX")
(cd "$K" && sha256sum --quiet -c SHA256SUMS && sha256sum --quiet -c freeze.hash)
bash "$K/setup.sh"
cp "$K"/{audit.py,build.sh} "$W/kit/"
run_trial() { K="$W/kit" bash "$P/run.sh" "$@"; }
run_trial python3 -B /kit/cases.py > "$W/heads"
cmp "$W/heads" "$K/heads.txt"
(cd "$W" && grep '  kit/' "$K/frozen.sha256" | sha256sum --quiet -c -)
```

## Audit without the native binary

```bash
tar xf "$K/records.tar.xz" -C "$W"
for i in 1 2; do
    run_trial timeout 30 python3 -Bu /kit/audit.py > "$W/audit$i"
    cmp "$W/audit$i" "$K/audit.txt"
done
```

[Audit](audit.py) compares the original R314 receipts, observations
and mutations with the six check directories and verifies committed
objects from the publication bundles. The [archive](records.tar.xz)
includes live.txt, records/commands (label, working directory, argv,
start and end in epoch nanoseconds, exit), stdout, stderr, ledgers
and working copies for the two disk controls. Inspect the latter
alongside the corresponding bundles. Only the repair commits the
new ledger. See [R314](../uls-criterion/README.md) for prior data.

## Fresh checks

Start with preparation in a different empty directory. Use the
pinned Rust toolchain with the locked crate archives and uv packages
already cached. The [patch](native.patch) applies only to the export.
Check the new binary identity against the [historical build](build.txt).
Preserve a changed identity separately before comparing results.

```bash
mkdir "$W/source"
git archive 98fac0c2d85ae6c9b3525c5a92816e5b6998cf48 native .kiro/vocabulary.toml | tar xf - -C "$W/source"
patch -s -p1 -d "$W/source" < "$K/native.patch"
bash "$P/packages.sh"
run_trial sh /kit/build.sh > "$W/build.txt" 2>&1
(cd "$W" && sha256sum --quiet -c "$K/frozen.sha256")
run_trial timeout 480 python3 -Bu /kit/run.py > "$W/live.txt" 2>&1
```

The [controller](run.py) uses the [same runner and observer](../uls-criterion/inputs.sha256).
Compare verdicts, mutation identities, public outcomes and publication
answers. Durations, dates, worker order and new ledger commits can vary.
Use a fresh preparation for auditing new records so the reconstructed
check heads still precede publication. Preserve evidence and remove
only your isolated copy after checking mounts and active users.
