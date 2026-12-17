# Replay the local reference trial

From the repository root use Bash, the [pinned image](../uls-receivers/run.sh)
and a new empty directory. The offline audit reads the archived inputs,
including licence files, and checks the retained adverse plans. It does
not apply or execute generated code.

```bash
set -euo pipefail
export L=$PWD/docs/research/2026-12-16
r=$PWD/docs/research/2026-12-17
export P=$r/uls-receivers N=$r/uls-native K=$r/uls-locals
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-locals-audit.XXXXXX")
for kit in "$N" "$K"; do (cd "$kit"; sha256sum --quiet -c SHA256SUMS); done
bash "$K/replay.sh" | diff -u "$K/audit.txt" -
```

## Historical live procedure

The [protocol](protocol.md) and [additional shadow check](capture.md)
are closed. For independent reproduction use the prerequisites and
exported variables of [R328](../uls-native/README.md), keeping N
and K as above. Use a fresh W. The shared build and all comparisons
ran in isolated containers. Setup uses the same pinned downloads.
The R328 correction is applied to the collector before the first use.

```bash
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-locals-live.XXXXXX")
export F=$r/uls-discovery G=$r/uls-grammar E=$r/uls-entry X=$r/uls-witness
export D=$r/uls-receipt T=$r/uls-selection NODE=$HOME/.nvm/versions/node/v24.22.1/bin/node
export B=$r/uls-binding U=$r/uls-transfer
trial(){ K="$W/kit" bash "$P/run.sh" "$@"; }
for stage in export merge wire; do K="$N" bash "$N/$stage.sh"; done
bash "$K/apply.sh"
(cd "$W"; sha256sum --quiet -c "$K/build.sha256")
trial sh /kit/build.sh
bash "$K/drivers.sh"
(cd "$W"; sha256sum --quiet -c "$K/driver.sha256")
trial python3 -Bu /kit/node.py js
trial python3 -Bu /kit/challenge.py js
bash "$U/tools.sh"
(cd "$W"; sha256sum --quiet -c "$U/nextest.sha256")
trial sh /kit/test.sh
trial python3 -Bu /kit/node.py ts
trial python3 -Bu /kit/challenge.py ts
for lang in py java rs; do
    trial python3 -Bu /kit/other.py "$lang" | tee "$W/$lang.txt"
    if grep -q STOP "$W/$lang.txt"; then continue; fi
    trial python3 -Bu /kit/names.py "$lang"
    trial python3 -Bu /kit/challenge.py "$lang"
done
bash "$K/prepare-audit.sh"
cp "$K/"{capture,audit}.py "$W/kit/"
(cd "$W"; sha256sum --quiet -c "$K/capture.sha256")
```

In this run all five targets reached the additional shadow check.
Run `trial python3 -Bu /kit/capture.py LANGUAGE` separately in
the order js, ts, py, java, rs. For js only move the disposable
tools/node_modules to held-modules in W and restore it before ts.
The original py and java commands intentionally asserted refusal
and failed on emitted plans. Preserve the plan, stop that target
and do not install the edits. The last Rust check is independent.

To inspect the live records use `trial timeout 40 python3 -Bu /kit/audit.py`.
Timings, identifiers and hashes from separate builds may vary.
Archive logs, licences, previous/logs and command output before
cleaning inactive disposable copies under the storage rule.
