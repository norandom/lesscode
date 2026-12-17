# Replay the native placement evidence

Use Bash from the checkout root with the [pinned image](../uls-receivers/run.sh).
The archive audit needs no compiler or project tests. It checks the
command log, recorded event sequences, three interference diagnostics,
selection and evidence hashes and the committed ledger in the Git bundle.
It expects the failures in the [report](../20-native-probes.md).

```bash
set -euo pipefail
export L=$PWD/docs/research/2026-12-16
r=$PWD/docs/research/2026-12-17
export P=$r/uls-receivers B=$r/uls-binding U=$r/uls-transfer K=$r/uls-native
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-native-audit.XXXXXX")
(cd "$K"; sha256sum --quiet -c SHA256SUMS)
bash "$K/replay.sh" | diff -u "$K/audit.txt" -
```

## Historical live procedure

The [protocol](protocol.md) and [rename controls](names.md) are closed.
For independent reproduction, use a **new empty W** and the prerequisites
of [R320](../uls-snapshot/README.md), [R324](../uls-discovery/README.md) and [R322](../uls-transfer/README.md),
including the frozen prior binary, registry cache, pinned images and tools.
The setup scripts fetch pinned archives. Live commands run offline.
Preserve the order so JavaScript runs before TypeScript is installed.

```bash
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-native-live.XXXXXX")
export F=$r/uls-discovery G=$r/uls-grammar E=$r/uls-entry X=$r/uls-witness
export D=$r/uls-receipt T=$r/uls-selection NODE=$HOME/.nvm/versions/node/v24.22.1/bin/node
trial(){ K="$W/kit" bash "$P/run.sh" "$@"; }
bash "$K/export.sh"
bash "$K/merge.sh"
bash "$K/wire.sh"
(cd "$W"; sha256sum --quiet -c "$K/build.sha256")
trial sh /kit/build.sh
bash "$K/support.sh"
(cd "$W"; sha256sum --quiet -c "$K/node.sha256" "$K/other.sha256")
trial python3 -Bu /kit/node.py js
bash "$U/tools.sh"
(cd "$W"; sha256sum --quiet -c "$U/nextest.sha256")
trial python3 -Bu /kit/node.py ts
cp "$K/tests.sh" "$W/kit/test.sh"
trial sh /kit/test.sh
trial python3 -Bu /kit/other.py py java rs
```

Inspect all STOP messages. The original collector searched for
`event.raw*` and missed the existing `events.raw*` for both compiled
baselines. Only for that exact failure, preserve those files and run
the following recovery. It consumes the original records and runs
the outstanding edits without repeating any completed test.

```bash
bash "$K/resume.sh"
(cd "$W"; sha256sum --quiet -c "$K/resumed.sha256")
trial python3 -Bu /kit/resume.py
trial python3 -Bu /kit/cross.py
trial timeout 330 python3 -Bu /kit/publish.py
trial python3 -Bu /kit/names.py
```

Keep all three adverse rename diagnostics. Do not repair them in this
run. To audit the live logs include the six mutation receipts.

```bash
for key in first stale second; do
    mkdir -p "$W/logs/publication/$key"
    cp "$W/publication/$key/"{step,base}-run.json "$W/logs/publication/$key/"
done
trial timeout 40 python3 -Bu /kit/audit.py
```

Attempt IDs, times, processes and commit hashes can vary. Preserve
evidence and remove only verified inactive scratch under the storage
rule. The archived replay checks the original observations only.
