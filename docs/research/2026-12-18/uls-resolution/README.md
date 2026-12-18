# Replay receiver selection

Start in Bash at the repository root. See the [limits](protocol.md)
and [R332 environment](../uls-generated/README.md). The archive
audit checks the sealed plans against the later clients, entry
intervals, Git objects, state changes, mutations and crossing.
The pinned Linux image runs without a network.

```bash
set -euo pipefail
export L=$PWD/docs/research/2026-12-16
r=$PWD/docs/research/2026-12-17
y=$PWD/docs/research/2026-12-18
export P=$r/uls-receivers Q=$r/uls-unseen J=$y/uls-generated K=$y/uls-resolution
for kit in "$Q" "$J" "$K"; do (cd "$kit"; sha256sum --quiet -c SHA256SUMS); done
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-resolution-audit.XXXXXX")
bash "$K/replay.sh" | diff -u "$K/audit.txt" -
```

## Historical live procedure

Use the [R331 inputs](../../2026-12-17/uls-unseen/inputs.md) and
the isolated prior binary and pinned packages from the R332 setup.
The setup stages original sources and tools only. Use separate
empty scratch and a writable copy of K outside the repository to
keep any new evidence apart from the recorded results. The native
overlay transforms only the disposable engine. Driver scripts reuse
the earlier controls with additional assertions on the receiver.
Capture outputs and retain any differences.

```bash
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-resolution-live.XXXXXX")
export F=$r/uls-discovery G=$r/uls-grammar E=$r/uls-entry N=$r/uls-native
export D=$r/uls-receipt T=$r/uls-selection NODE=$HOME/.nvm/versions/node/v24.22.1/bin/node
export B=$r/uls-binding U=$r/uls-transfer
trial(){ K="$W/kit" bash "$P/run.sh" "$@"; }
bash "$J/setup.sh" >"$W/setup.log" 2>&1
bash "$U/tools.sh" >>"$W/setup.log" 2>&1
bash "$K/wire.sh"
bash "$K/drivers.sh"
(cd "$W"; sha256sum --quiet -c "$K/build.sha256" "$K/scripts.sha256" "$U/nextest.sha256")
trial sh /kit/build.sh
trial sh /kit/test.sh
trial python3 -Bu /kit/freeze.py java js rs ts py 2>&1 | tee "$W/freeze.log"
```

The first trace comparison incorrectly combined all Java variants
into one interval. The constructor calls addAll before each variant.
Only for that recorded assertion, use the saved trace. The correction
requires three constructor calls per variant, four original calls
outside the generated client and exactly the requested entries in
each interval. The original controller resumed Java during the
independent Python checks. The commands below run sequentially.

```bash
cp "$K/resume.py" "$W/kit/"
trial python3 -Bu /kit/resume.py 2>&1 | tee "$W/resume.log"
test "$(find "$W/logs" -name frozen | wc -l)" = 5
bash "$J/seal.sh"
bash "$K/live.sh" >"$W/live.log" 2>&1
```

The original seal is at eaa82631. Compare attempts independently
of IDs, ordering of unrelated tests and duration. Inspect each
language's logs even if the outer driver succeeds. Before cleanup
verify all archived hashes, ownership and inactivity.

### Java timeout diagnostic

After publication and before collection run the independent
[diagnostic](diagnose.py) on the original and the two exact
mutant digests. Preserve the recorded timeouts. The diagnostic
uses a [bounded test](WindowTest.java) and adds no retries.

```bash
cp "$K"/{WindowTest.java,diagnose.py} "$W/kit/"
trial python3 -Bu /kit/diagnose.py 2>&1 | tee "$W/diagnosis.log"
bash "$K/collect.sh"
trial timeout 40 python3 -Bu /kit/audit.py
```
