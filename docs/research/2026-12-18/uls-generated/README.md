# Replay automatic state checks

The [protocol](protocol.md) gives the hypothesis and limits. Use Bash
in the checkout root and the [pinned image](../../2026-12-17/uls-receivers/run.sh).
The [inputs](../../2026-12-17/uls-unseen/inputs.md) retain source identities,
licences, adaptations and exclusions. The archive audit compares the
sealed reference observations and test bytes with the later evidence,
including Git histories, mutation receipts, first-run failures and
ordered boundary traces. It executes no project code.

```bash
set -euo pipefail
export L=$PWD/docs/research/2026-12-16
r=$PWD/docs/research/2026-12-17
export P=$r/uls-receivers Q=$r/uls-unseen K=$PWD/docs/research/2026-12-18/uls-generated
for kit in "$Q" "$K"; do (cd "$kit"; sha256sum --quiet -c SHA256SUMS); done
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-generated-audit.XXXXXX")
bash "$K/replay.sh" | diff -u "$K/audit.txt" -
```

## Historical live procedure

Use a separate empty W, the [R331 prerequisites](../../2026-12-17/uls-unseen/README.md)
and a writable copy of this kit outside the checkout for new results.
The setup obtains pinned packages. The live container has no network.
The selector and generator share one build. The reference stage sees
only fresh and ready from the prior archive. The controller supplies
language and operation from the earlier study. Its unused lookup helper
cannot load the absent oracle. The generator receives no prior predicted
values, test role list or fault description.

```bash
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-generated-live.XXXXXX")
export F=$r/uls-discovery G=$r/uls-grammar E=$r/uls-entry N=$r/uls-native
export D=$r/uls-receipt T=$r/uls-selection NODE=$HOME/.nvm/versions/node/v24.22.1/bin/node
export B=$r/uls-binding U=$r/uls-transfer
trial(){ K="$W/kit" bash "$P/run.sh" "$@"; }
bash "$K/setup.sh" >"$W/setup.log" 2>&1
bash "$U/tools.sh" >>"$W/setup.log" 2>&1
bash "$K/wire.sh"
(cd "$W"; sha256sum --quiet -c "$K/build.sha256" "$U/nextest.sha256")
trial sh /kit/build.sh
trial sh /kit/test.sh
cp "$K"/{measure,freeze}.py "$W/kit/"
trial python3 -Bu /kit/freeze.py js ts java py rs 2>&1 | tee "$W/freeze.log"
bash "$K/seal.sh"
```

Review gaps before exposing comparison inputs. The following commands
describe the four eligible paths and the separate Java control for the
recorded result. Preserve changed outcomes. The original freeze is
in commit 596eefd7. The publication wrappers adapt the earlier native
driver to consume the sealed test and its measured reference.

```bash
bash "$K/unseal.sh"
trial python3 -Bu /kit/challenge.py js rs py ts 2>&1 | tee "$W/challenge.log"
trial python3 -Bu /kit/unsupported.py 2>&1 | tee "$W/unsupported.log"
bash "$K/publish.sh"
(cd "$W"; sha256sum --quiet -c "$K/drivers.sha256" frozen.sha256)
trial python3 -Bu /kit/cross.py 2>&1 | tee "$W/cross.log"
for l in js rs py ts; do
    trial python3 -Bu /kit/publication.py "$l" 2>&1 | tee -a "$W/publication.log"
done
bash "$K/collect.sh"
trial timeout 40 python3 -Bu /kit/audit.py
```

Compare outcomes separately from timestamps, attempt identifiers
and durations. Validate ownership and inactivity before removing
the disposable copies. Preserve the frozen executable and records.
