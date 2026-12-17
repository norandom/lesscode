# Replay the observer checks

Use Bash in the checkout root and the [pinned image](../uls-receivers/run.sh).
The archive audit checks the retained source, declaration and event
records, the expression inventory, helper identities, crossing and
publication evidence. It does not execute instrumented tests.

```bash
set -euo pipefail
export L=$PWD/docs/research/2026-12-16
r=$PWD/docs/research/2026-12-17
export P=$r/uls-receivers N=$r/uls-native H=$r/uls-locals K=$r/uls-helpers
for kit in "$N" "$H" "$K"; do (cd "$kit"; sha256sum --quiet -c SHA256SUMS); done
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-helpers-audit.XXXXXX")
bash "$K/replay.sh" | diff -u "$K/audit.txt" -
```

## Historical live procedure

Use the [R329 prerequisites](../uls-locals/README.md) including
the isolated prior binary, pinned local images, packages and registry.
The [protocol](protocol.md) fixes the limits and the
[reference inventory](references.md) describes the trusted sources.
Setup fetches the same pinned packages. The live checks run offline.
Start with a separate empty W. Each target gets one run. Inspect
errors before moving on and preserve all results.

```bash
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-helpers-live.XXXXXX")
export F=$r/uls-discovery G=$r/uls-grammar E=$r/uls-entry X=$r/uls-witness
export D=$r/uls-receipt T=$r/uls-selection NODE=$HOME/.nvm/versions/node/v24.22.1/bin/node
export B=$r/uls-binding U=$r/uls-transfer
trial(){ K="$W/kit" bash "$P/run.sh" "$@"; }
for stage in export merge wire; do K="$N" bash "$N/$stage.sh"; done
K="$H" bash "$H/apply.sh"
K="$H" bash "$H/drivers.sh"
(cd "$W"; sha256sum --quiet -c "$H/build.sha256" "$H/driver.sha256")
python3 "$K/prepare.py"
cmp "$K/contracts.json" "$W/source/native/src/contracts.json"
(cd "$W"; sha256sum --quiet -c "$K/build.sha256")
trial sh /kit/build.sh
bash "$K/driver.sh"
(cd "$W"; sha256sum --quiet -c "$K/driver.sha256"
 grep '  tools/node$' "$L/uls-c/tools.sha256" | sha256sum -c -)
bash "$K/target.sh" js
bash "$U/tools.sh"
(cd "$W"; sha256sum --quiet -c "$U/nextest.sha256")
trial sh /kit/test.sh
for lang in ts py java rs; do bash "$K/target.sh" "$lang"; done
trial timeout 200 python3 -Bu /kit/cross.py
trial timeout 330 python3 -Bu /kit/publish.py
```

The original driver stopped on a missing mapping from the substituted
branch to its report after guard-incomplete. Only for that exact
KeyError, use the saved checkout and command log. The recovery
checks the eight completed commands, candidate and committed report,
then resumes at record-substituted without repeating any check.

```bash
cp "$K/resume.py" "$W/kit/"
trial timeout 70 python3 -Bu /kit/resume.py
bash "$K/collect.sh"
trial timeout 40 python3 -Bu /kit/audit.py
```

The provider controls use separate read-only kit mounts. The missing
case omits the provider and the substitution changes only a comment.
The other controls use the ordinary mount. JS runs before the TypeScript
toolchain is present. The additional publication case changes a single
provider digest in a report from the current attempt.

Timings and run identifiers can vary. Preserve logs, previous/logs,
licences, command streams and the frozen binary before removing only
verified inactive copies under the storage rule.
