# Replay the R310 planning evidence

The [protocol](protocol.md) fixes the controls. Read the
[setup and Python cost notes](decisions.md) and [Rust cost notes](cost.md).
The [records](records.tar.xz) include the failed setup logs, build
and nextest output, four command lines with Unix nanosecond start
and end, exit codes, stdout, stderr, independent Python history,
work snapshots and selection JSON. The selection output is research
data. It is not a step or solver result. The upstream files remain
under the [Pallets licence](itsdangerous-LICENSE.txt) and the
[Lesscode licence](../../../../LICENSE).

## Audit without building or running either specimen

Use Bash at the repository root, GNU tar, patch, sha256sum and the
local pinned Linux x64 Docker image in [container.sh](container.sh).
Allocate only a fresh directory within the storage limits.

```bash
set -euo pipefail
export J=$PWD/docs/research/2026-12-17/uls-planning
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-planning-review.XXXXXX")
(cd "$J" && sha256sum --quiet -c SHA256SUMS && sha256sum --quiet -c probe.sha256 && sha256sum --quiet -c accounting.sha256)
sha256sum --quiet -c "$J/inputs.sha256"
mkdir "$W"/{prev,sg,split}
tar xf "$J/../uls-cursor/results.tar.xz" -C "$W/prev"
tar xf docs/research/2026-12-15/sg56/receipts.tar.xz -C "$W/sg"
(cd "$W/sg" && sha256sum --quiet -c SUMS)
cp "$J"/{fixture,study,account}.py "$W/split/"
(cd "$W/split" && patch -p0 < "$J/split.patch")
tar xf "$J/records.tar.xz" -C "$W"
for mode in audit challenge; do
    bash "$J/container.sh" python3 -Bu split/account.py "$mode" > "$W/$mode.txt"
    cmp "$W/$mode.txt" "$J/$mode.txt"
done
```

The audit prints command name, microseconds through selection,
microseconds through enumeration, wall milliseconds, selected sites
and job count. The Python rows show reviewed sites and jobs, ordinary
sites and jobs and equality. The Python summary appears twice because
the second check also verifies that the time failure is retained.
The [challenges](challenge.txt) change copies in memory.

## Reconstruct the measured path

For a separate reproduction start with a fresh directory and the
same commands up to the extraction of records. Use the cached crates
from the locked native build. Obtain Z3 as in [R309](../uls-cursor/README.md#fresh-comparison).
Place the verified binary in the scratch tools directory. No Python
test packages or upstream installation are needed.

```bash
git archive 75bb9b5 native .kiro/vocabulary.toml | tar xf - -C "$W"
git clone -q -b main "$W/prev/logs/review.bundle" "$W/py"
mkdir -p "$W"/{results,tmp,cargo/registry}
CARGO_HOME="$W/cargo" TMPDIR="$W/tmp" bash tools/install_nextest.sh
bash "$J/container.sh" build
bash "$J/container.sh" python3 -B /kit/fixture.py
(cd "$W" && sha256sum -c "$J/frozen.sha256")
bash "$J/container.sh" timeout 120 python3 -Bu split/study.py run
```

These last commands describe the fresh path, with control checks
before cost. Inspect any differing binary identity before comparing
results. A cost failure stops the wrapper. Keep the output. The
archived run used the frozen study, then the accounting wrappers
for the remaining cases only. The wrappers assume the recorded
cost failures and are specific to this archive. Never relaunch a
completed case. Remove only the allocated scratch after checking
ownership and active use.
